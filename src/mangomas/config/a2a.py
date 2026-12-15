"""Agent2Agent server settings (`MANGOMAS_A2A__*`; spec-0037 Phase 1).

Default-off: with ``enabled`` false no A2A route is mounted and the optional
``a2a-sdk`` is never imported, so the app is byte-identical to a build
without this group."""

from __future__ import annotations

from urllib.parse import urlsplit

from pydantic import BaseModel, Field, model_validator

DEFAULT_A2A_ENABLED: bool = False


# Base URL written into each Agent Card. It cannot be inferred: behind Cloud
# Run or any proxy the request's own host is not the address callers use.
DEFAULT_A2A_PUBLIC_URL: str | None = None


# Explicit allow-list of agents published over A2A. Empty publishes nothing,
# so turning the group on never exposes an agent nobody named.
DEFAULT_A2A_EXPOSE_AGENTS: tuple[str, ...] = ()


# Tasks kept per process. The SDK's in-memory store never evicts, so finished
# tasks beyond this count are dropped oldest-first; running ones never are.
DEFAULT_A2A_MAX_TASKS: int = 1000


_URL_SCHEMES = frozenset({"http", "https"})


class A2ASettings(BaseModel):
    """Opt-in A2A server façade over the orchestrator (spec-0037 / ADR-0037).

    ``enabled`` mounts one A2A agent per name in ``expose_agents`` at
    ``/a2a/<name>``, with its card at ``/a2a/<name>/.well-known/agent-card.json``.
    Names are checked against the registered agents at startup
    (``composition.a2a``), not per request.
    """

    enabled: bool = DEFAULT_A2A_ENABLED
    public_url: str | None = DEFAULT_A2A_PUBLIC_URL
    expose_agents: list[str] = Field(default_factory=lambda: list(DEFAULT_A2A_EXPOSE_AGENTS))
    max_tasks: int = Field(default=DEFAULT_A2A_MAX_TASKS, ge=1)

    @model_validator(mode="after")
    def _validate_a2a(self) -> A2ASettings:
        """Refuse a public URL that cannot be a card URL, and an empty exposure."""
        if self.public_url is not None:
            parts = urlsplit(self.public_url)
            if parts.scheme not in _URL_SCHEMES or not parts.hostname:
                raise ValueError(
                    f"a2a.public_url must be an http(s) URL with a host, got {self.public_url!r}"
                )
        if len(set(self.expose_agents)) != len(self.expose_agents):
            raise ValueError(f"a2a.expose_agents has duplicates: {self.expose_agents!r}")
        if self.enabled:
            if self.public_url is None:
                raise ValueError(
                    "a2a.enabled requires a2a.public_url (set MANGOMAS_A2A__PUBLIC_URL)"
                )
            if not self.expose_agents:
                raise ValueError(
                    "a2a.enabled requires a2a.expose_agents (set MANGOMAS_A2A__EXPOSE_AGENTS)"
                )
        return self
