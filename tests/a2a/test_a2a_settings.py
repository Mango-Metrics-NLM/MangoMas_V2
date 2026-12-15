"""``A2ASettings``: defaults and the enabled-requires validator (spec-0037)."""

from __future__ import annotations

import json

import pytest
from pydantic import ValidationError
from tests.constants.a2a import (
    A2A_AGENT,
    A2A_PUBLIC_URL,
    DEFAULT_A2A_ENABLED,
    DEFAULT_A2A_EXPOSE_AGENTS,
    DEFAULT_A2A_MAX_TASKS,
    DEFAULT_A2A_PUBLIC_URL,
    ENV_A2A_ENABLED,
    ENV_A2A_EXPOSE_AGENTS,
    ENV_A2A_MAX_TASKS,
    ENV_A2A_PUBLIC_URL,
)

from mangomas.config import A2ASettings, Settings


def test_defaults_are_off() -> None:
    cfg = A2ASettings()
    assert cfg.enabled is DEFAULT_A2A_ENABLED
    assert cfg.public_url is DEFAULT_A2A_PUBLIC_URL
    assert cfg.expose_agents == list(DEFAULT_A2A_EXPOSE_AGENTS)
    assert cfg.max_tasks == DEFAULT_A2A_MAX_TASKS


def test_enabled_parses_from_env(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv(ENV_A2A_ENABLED, "true")
    monkeypatch.setenv(ENV_A2A_PUBLIC_URL, A2A_PUBLIC_URL)
    monkeypatch.setenv(ENV_A2A_EXPOSE_AGENTS, json.dumps([A2A_AGENT]))
    monkeypatch.setenv(ENV_A2A_MAX_TASKS, "7")
    cfg = Settings(_env_file=None).a2a  # type: ignore[call-arg]
    assert (cfg.enabled, cfg.public_url, cfg.expose_agents, cfg.max_tasks) == (
        True,
        A2A_PUBLIC_URL,
        [A2A_AGENT],
        7,
    )


def test_enabled_requires_public_url() -> None:
    with pytest.raises(ValidationError, match="public_url"):
        A2ASettings(enabled=True, expose_agents=[A2A_AGENT])


def test_enabled_requires_exposed_agents() -> None:
    with pytest.raises(ValidationError, match="expose_agents"):
        A2ASettings(enabled=True, public_url=A2A_PUBLIC_URL)


@pytest.mark.parametrize("url", ["ftp://host", "http://", "not a url", "/relative"])
def test_public_url_must_be_http_with_a_host(url: str) -> None:
    with pytest.raises(ValidationError, match="http"):
        A2ASettings(public_url=url)


def test_duplicate_agents_are_refused() -> None:
    with pytest.raises(ValidationError, match="duplicates"):
        A2ASettings(expose_agents=[A2A_AGENT, A2A_AGENT])


def test_max_tasks_must_be_positive() -> None:
    with pytest.raises(ValidationError):
        A2ASettings(max_tasks=0)


def test_valid_enabled_settings_pass() -> None:
    cfg = A2ASettings(enabled=True, public_url=A2A_PUBLIC_URL, expose_agents=[A2A_AGENT])
    assert cfg.enabled
