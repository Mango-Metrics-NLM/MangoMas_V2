"""Constants for the A2A server tests (spec-0037 Phase 1)."""

from __future__ import annotations

from mangomas.config import (
    DEFAULT_A2A_ENABLED,
    DEFAULT_A2A_EXPOSE_AGENTS,
    DEFAULT_A2A_MAX_TASKS,
    DEFAULT_A2A_PUBLIC_URL,
)

__all__ = [
    "DEFAULT_A2A_ENABLED",
    "DEFAULT_A2A_EXPOSE_AGENTS",
    "DEFAULT_A2A_MAX_TASKS",
    "DEFAULT_A2A_PUBLIC_URL",
]

# The base URL ``httpx.ASGITransport`` serves the in-process app under.
A2A_PUBLIC_URL = "http://testserver"
A2A_AGENT = "chat"
A2A_UNEXPOSED_AGENT = "summarize"
A2A_UNKNOWN_AGENT = "no-such-agent"
A2A_PROMPT = "hello over a2a"
A2A_FILE_URL = "https://files.example.com/report.pdf"
A2A_MAX_TASKS_SMALL = 2

ENV_A2A_ENABLED = "MANGOMAS_A2A__ENABLED"
ENV_A2A_PUBLIC_URL = "MANGOMAS_A2A__PUBLIC_URL"
ENV_A2A_EXPOSE_AGENTS = "MANGOMAS_A2A__EXPOSE_AGENTS"
ENV_A2A_MAX_TASKS = "MANGOMAS_A2A__MAX_TASKS"
ENV_OTEL_A2A = "OTEL_INSTRUMENTATION_A2A_SDK_ENABLED"
