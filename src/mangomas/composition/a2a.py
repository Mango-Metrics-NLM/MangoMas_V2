"""Startup check for the opt-in A2A server (`MANGOMAS_A2A__*`; spec-0037).

The API layer serves exposed agents; this module only makes a misconfigured
exposure fail the build, so a typo surfaces at startup instead of as a 404 on
the first call a peer makes.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from mangomas.errors import ConfigError

if TYPE_CHECKING:  # pragma: no cover
    from collections.abc import Iterable

    from mangomas.config.a2a import A2ASettings


def check_a2a_exposure(settings: A2ASettings, registered: Iterable[str]) -> None:
    """Raise ``ConfigError`` if an exposed agent is not registered (no-op when off)."""
    if not settings.enabled:
        return
    known = frozenset(registered)
    unknown = sorted(set(settings.expose_agents) - known)
    if unknown:
        raise ConfigError(
            f"MANGOMAS_A2A__EXPOSE_AGENTS names agents that are not registered: {unknown}",
            detail=f"registered={sorted(known)}",
        )
