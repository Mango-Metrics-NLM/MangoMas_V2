"""Opt-in Agent2Agent server façade over the orchestrator (spec-0037 Phase 1).

Imported only by ``api.app`` when ``MANGOMAS_A2A__ENABLED`` is true, so a
disabled build never loads the ``a2a-sdk``.

The SDK's legacy tracer is switched off unless the operator set it: it is
deprecated, warns on import, and would open spans outside the orchestrator's
own ``agent.invoke`` span. ``os.environ.setdefault`` has to run before the SDK
is imported, hence the import order below.
"""

from __future__ import annotations

import os

os.environ.setdefault("OTEL_INSTRUMENTATION_A2A_SDK_ENABLED", "false")

from mangomas.api.a2a.router import build_a2a_router

__all__ = ["build_a2a_router"]
