"""Fixtures for the A2A server tests: an enabled app over a FakeLLM orchestrator."""

from __future__ import annotations

import os

# Before any SDK import: these tests import ``a2a`` directly, ahead of
# ``mangomas.api.a2a``, which would otherwise be the first to set this.
os.environ.setdefault("OTEL_INSTRUMENTATION_A2A_SDK_ENABLED", "false")

import json
from collections.abc import AsyncIterator, Callable
from contextlib import asynccontextmanager

import httpx
import pytest
from a2a.client import Client, ClientConfig, create_client
from fastapi import FastAPI
from tests.constants.a2a import (
    A2A_AGENT,
    A2A_PUBLIC_URL,
    ENV_A2A_ENABLED,
    ENV_A2A_EXPOSE_AGENTS,
    ENV_A2A_PUBLIC_URL,
)
from tests.fakes import FakeLLM, FakeRepository

from mangomas.agents import ChatAgent
from mangomas.api.a2a.card import agent_path
from mangomas.api.app import create_app
from mangomas.core import AgentContext, Orchestrator

ClientFactory = Callable[..., "AsyncIterator[Client]"]


@pytest.fixture
def a2a_env(monkeypatch: pytest.MonkeyPatch) -> pytest.MonkeyPatch:
    """Enable A2A for ``chat``; returns the monkeypatch for further changes."""
    monkeypatch.setenv(ENV_A2A_ENABLED, "true")
    monkeypatch.setenv(ENV_A2A_PUBLIC_URL, A2A_PUBLIC_URL)
    monkeypatch.setenv(ENV_A2A_EXPOSE_AGENTS, json.dumps([A2A_AGENT]))
    return monkeypatch


@pytest.fixture
def a2a_llm() -> FakeLLM:
    return FakeLLM()


@pytest.fixture
def a2a_orchestrator(a2a_llm: FakeLLM) -> Orchestrator:
    orch = Orchestrator(AgentContext(llm=a2a_llm, repo=FakeRepository()))
    orch.register(ChatAgent())
    return orch


@pytest.fixture
def a2a_app(a2a_env: pytest.MonkeyPatch, a2a_orchestrator: Orchestrator) -> FastAPI:
    assert a2a_env is not None  # requested for its environment
    return create_app(orchestrator=a2a_orchestrator)


@pytest.fixture
def a2a_http(a2a_app: FastAPI) -> Callable[..., httpx.AsyncClient]:
    def _make(**headers: str) -> httpx.AsyncClient:
        return httpx.AsyncClient(
            transport=httpx.ASGITransport(app=a2a_app), base_url=A2A_PUBLIC_URL, headers=headers
        )

    return _make


@pytest.fixture
def a2a_client(a2a_http: Callable[..., httpx.AsyncClient]) -> Callable[..., object]:
    """The official SDK client, resolving our card, over the in-process app."""

    @asynccontextmanager
    async def _client(headers: dict[str, str] | None = None) -> AsyncIterator[Client]:
        async with a2a_http(**(headers or {})) as http:
            client = await create_client(
                f"{A2A_PUBLIC_URL}{agent_path(A2A_AGENT)}",
                ClientConfig(httpx_client=http, streaming=False),
            )
            yield client

    return _client
