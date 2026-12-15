"""The A2A server end to end: card, round trip, auth, tenancy (spec-0037 Phase 1)."""

from __future__ import annotations

import json
from collections.abc import Callable
from typing import Any

import httpx
import pytest
from a2a.client import ClientConfig, create_client
from a2a.helpers import get_text_parts, new_text_message
from a2a.types import GetTaskRequest, Part, SendMessageRequest, TaskState
from a2a.utils.errors import ContentTypeNotSupportedError, TaskNotFoundError
from fastapi import FastAPI
from fastapi.testclient import TestClient
from tests.constants import AUTH_SECRET_REF_ENV, AUTH_TOKEN, TENANT_A, TENANT_B, TENANT_HEADER
from tests.constants.a2a import (
    A2A_AGENT,
    A2A_FILE_URL,
    A2A_PROMPT,
    A2A_PUBLIC_URL,
    A2A_UNEXPOSED_AGENT,
    A2A_UNKNOWN_AGENT,
)
from tests.fakes import FakeLLM

import mangomas.api.app as app_module
from mangomas.api.a2a.card import AGENT_CARD_PATH, agent_path
from mangomas.api.app import create_app
from mangomas.config import get_settings
from mangomas.core import Orchestrator
from mangomas.errors import ConfigError, LLMUnavailable

_A2A_VERSION_HEADER = {"A2A-Version": "1.0"}


async def _send(client: Any, text: str = A2A_PROMPT) -> Any:
    task = None
    async for event in client.send_message(SendMessageRequest(message=new_text_message(text))):
        task = event.task
    return task


async def test_round_trip_completes_with_the_agent_reply(
    a2a_client: Callable[..., Any], a2a_llm: FakeLLM
) -> None:
    async with a2a_client() as client:
        task = await _send(client)
        assert task.status.state == TaskState.TASK_STATE_COMPLETED
        assert get_text_parts(task.artifacts[0].parts) == [a2a_llm.reply]
        fetched = await client.get_task(GetTaskRequest(id=task.id))
        assert fetched.status.state == TaskState.TASK_STATE_COMPLETED
    # Inbound text entered as a user turn, never as system (R6).
    assert [m.role for m in a2a_llm.calls[0] if m.content == A2A_PROMPT] == ["user"]


async def test_card_advertises_what_the_server_enforces(
    a2a_http: Callable[..., httpx.AsyncClient],
) -> None:
    async with a2a_http() as http:
        card = (await http.get(f"{agent_path(A2A_AGENT)}{AGENT_CARD_PATH}")).json()
    assert card["capabilities"] == {"streaming": True, "pushNotifications": False}
    assert card["supportedInterfaces"][0]["url"] == f"{A2A_PUBLIC_URL}{agent_path(A2A_AGENT)}"
    assert [skill["id"] for skill in card["skills"]] == [A2A_AGENT]
    assert "securitySchemes" not in card


@pytest.mark.parametrize("agent", [A2A_UNEXPOSED_AGENT, A2A_UNKNOWN_AGENT])
async def test_unexposed_agent_is_a_404_before_the_sdk(
    a2a_http: Callable[..., httpx.AsyncClient], agent: str
) -> None:
    async with a2a_http() as http:
        card = await http.get(f"{agent_path(agent)}{AGENT_CARD_PATH}")
        rpc = await http.post(agent_path(agent), json={}, headers=_A2A_VERSION_HEADER)
    assert (card.status_code, rpc.status_code) == (404, 404)
    assert rpc.json()["error"] == "agent_not_found"


async def test_a_file_part_is_refused(a2a_client: Callable[..., Any]) -> None:
    message = new_text_message(A2A_PROMPT)
    del message.parts[:]
    message.parts.append(Part(url=A2A_FILE_URL))
    async with a2a_client() as client:
        with pytest.raises(ContentTypeNotSupportedError):
            async for _ in client.send_message(SendMessageRequest(message=message)):
                pass


async def test_typed_failure_reports_code_but_never_detail(
    a2a_client: Callable[..., Any], a2a_llm: FakeLLM
) -> None:
    a2a_llm.raise_on_complete = LLMUnavailable("upstream down", detail="secret-host:1234")
    async with a2a_client() as client:
        task = await _send(client)
    assert task.status.state == TaskState.TASK_STATE_FAILED
    text = " ".join(get_text_parts(task.status.message.parts))
    assert text.startswith("llm_unavailable: upstream down")
    assert "secret-host" not in text


async def test_untyped_failure_reports_fixed_text(
    a2a_client: Callable[..., Any], a2a_llm: FakeLLM
) -> None:
    a2a_llm.raise_on_complete = RuntimeError("stack detail")
    async with a2a_client() as client:
        task = await _send(client)
    assert task.status.state == TaskState.TASK_STATE_FAILED
    assert "stack detail" not in " ".join(get_text_parts(task.status.message.parts))


# ── Auth ──────────────────────────────────────────────────────────────────────


@pytest.fixture
def auth_a2a_app(a2a_env: pytest.MonkeyPatch, a2a_orchestrator: Orchestrator) -> FastAPI:
    a2a_env.setenv("MANGOMAS_AUTH__ENABLED", "true")
    a2a_env.setenv("MANGOMAS_AUTH__SECRET_REF", AUTH_SECRET_REF_ENV)
    a2a_env.setenv(AUTH_SECRET_REF_ENV, AUTH_TOKEN)
    get_settings.cache_clear()
    return create_app(orchestrator=a2a_orchestrator)


async def test_rpc_is_guarded_and_card_is_public(auth_a2a_app: FastAPI) -> None:
    transport = httpx.ASGITransport(app=auth_a2a_app)
    async with httpx.AsyncClient(transport=transport, base_url=A2A_PUBLIC_URL) as http:
        card = await http.get(f"{agent_path(A2A_AGENT)}{AGENT_CARD_PATH}")
        denied = await http.post(agent_path(A2A_AGENT), json={}, headers=_A2A_VERSION_HEADER)
    assert card.status_code == 200
    assert set(card.json()["securitySchemes"]) == {"bearer", "apiKey"}
    assert denied.status_code == 401
    assert denied.json()["error"] == "authentication_error"


async def test_authorised_client_round_trips(auth_a2a_app: FastAPI) -> None:
    transport = httpx.ASGITransport(app=auth_a2a_app)
    headers = {"Authorization": f"Bearer {AUTH_TOKEN}"}
    async with httpx.AsyncClient(
        transport=transport, base_url=A2A_PUBLIC_URL, headers=headers
    ) as http:
        client = await create_client(
            f"{A2A_PUBLIC_URL}{agent_path(A2A_AGENT)}",
            ClientConfig(httpx_client=http, streaming=False),
        )
        task = await _send(client)
    assert task.status.state == TaskState.TASK_STATE_COMPLETED


# ── Tenancy ───────────────────────────────────────────────────────────────────


async def test_another_tenant_cannot_read_a_task(
    a2a_env: pytest.MonkeyPatch, a2a_orchestrator: Orchestrator
) -> None:
    a2a_env.setenv("MANGOMAS_TENANCY__ENABLED", "true")
    get_settings.cache_clear()
    app = create_app(orchestrator=a2a_orchestrator)

    def _http(tenant: str) -> httpx.AsyncClient:
        return httpx.AsyncClient(
            transport=httpx.ASGITransport(app=app),
            base_url=A2A_PUBLIC_URL,
            headers={TENANT_HEADER: tenant},
        )

    url = f"{A2A_PUBLIC_URL}{agent_path(A2A_AGENT)}"
    async with _http(TENANT_A) as http_a, _http(TENANT_B) as http_b:
        client_a = await create_client(url, ClientConfig(httpx_client=http_a, streaming=False))
        client_b = await create_client(url, ClientConfig(httpx_client=http_b, streaming=False))
        task = await _send(client_a)
        assert (await client_a.get_task(GetTaskRequest(id=task.id))).id == task.id
        with pytest.raises(TaskNotFoundError):
            await client_b.get_task(GetTaskRequest(id=task.id))


# ── Lifecycle and the disabled path ───────────────────────────────────────────


def test_handlers_close_with_the_app(a2a_app: FastAPI) -> None:
    with TestClient(a2a_app) as client:
        assert client.get(f"{agent_path(A2A_AGENT)}{AGENT_CARD_PATH}").status_code == 200


def test_missing_sdk_is_a_config_error(
    a2a_env: pytest.MonkeyPatch, a2a_orchestrator: Orchestrator
) -> None:
    a2a_env.setattr(app_module, "_A2A_SDK_MODULE", "mangomas_absent_sdk_for_test")
    with pytest.raises(ConfigError, match=r"mangomas\[a2a\]"):
        create_app(orchestrator=a2a_orchestrator)


def test_openapi_is_identical_with_a2a_on_and_off(
    a2a_app: FastAPI, orchestrator: Orchestrator, monkeypatch: pytest.MonkeyPatch
) -> None:
    on = json.dumps(a2a_app.openapi(), sort_keys=True)
    monkeypatch.delenv("MANGOMAS_A2A__ENABLED")
    get_settings.cache_clear()
    off = json.dumps(create_app(orchestrator=orchestrator).openapi(), sort_keys=True)
    assert on == off
