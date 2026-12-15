"""The startup exposure check (``composition.a2a``; spec-0037)."""

from __future__ import annotations

import pytest
from tests.constants import IN_MEMORY_SQLITE_URL
from tests.constants.a2a import A2A_AGENT, A2A_PUBLIC_URL, A2A_UNKNOWN_AGENT

from mangomas.composition import build_orchestrator
from mangomas.composition.a2a import check_a2a_exposure
from mangomas.config import A2ASettings, Settings
from mangomas.errors import ConfigError


def _enabled(*agents: str) -> A2ASettings:
    return A2ASettings(enabled=True, public_url=A2A_PUBLIC_URL, expose_agents=list(agents))


def test_disabled_checks_nothing() -> None:
    check_a2a_exposure(A2ASettings(expose_agents=[A2A_UNKNOWN_AGENT]), [])


def test_registered_agents_pass() -> None:
    check_a2a_exposure(_enabled(A2A_AGENT), iter([A2A_AGENT]))


def test_unknown_agent_fails_naming_it() -> None:
    with pytest.raises(ConfigError, match=A2A_UNKNOWN_AGENT) as info:
        check_a2a_exposure(_enabled(A2A_AGENT, A2A_UNKNOWN_AGENT), iter([A2A_AGENT]))
    # A one-shot iterable must still be reported in full.
    assert A2A_AGENT in info.value.detail


def test_build_orchestrator_refuses_an_unknown_exposed_agent() -> None:
    settings = Settings(_env_file=None)  # type: ignore[call-arg]
    settings.db.url = IN_MEMORY_SQLITE_URL
    settings.a2a = _enabled(A2A_UNKNOWN_AGENT)
    with pytest.raises(ConfigError, match=A2A_UNKNOWN_AGENT):
        build_orchestrator(settings)
