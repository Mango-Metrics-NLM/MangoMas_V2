"""FastAPI application factory.

Slim assembly point (spec 0014 / M11): middleware ordering, opt-in CORS /
tenancy / auth state, the lifespan, and router inclusion. The pieces live in
sibling modules — ``api/errors.py`` (status mapping + envelope + handler),
``api/models.py`` (workflow bodies), ``api/routes/`` (system / agents /
workflows router factories) — and their previously importable names are
re-exported here permanently (ADR-0019).
"""

from __future__ import annotations

import importlib.util
import logging
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from typing import TYPE_CHECKING

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from mangomas import DEFAULT_PACKAGE_VERSION, package_version
from mangomas.api.auth import resolve_auth_state
from mangomas.api.errors import (
    _ERROR_STATUS,
    _error_status,
    error_envelope,
    register_error_handler,
)
from mangomas.api.health import PROBE_PATHS
from mangomas.api.middleware import (
    AccessLogMiddleware,
    ConcurrencyLimitMiddleware,
    MaxBodySizeMiddleware,
    TenancyMiddleware,
)
from mangomas.api.models import (
    WorkflowRunRequest,
    WorkflowValidateRequest,
    WorkflowValidateResponse,
)
from mangomas.api.routes import (
    build_agent_router,
    build_llm_router,
    build_system_router,
    build_workflow_router,
)
from mangomas.api.tracing import TraceMiddleware
from mangomas.composition import build_orchestrator, ensure_secrets_provider
from mangomas.config import get_settings
from mangomas.errors import ConfigError
from mangomas.telemetry import configure_metrics, configure_telemetry

if TYPE_CHECKING:  # pragma: no cover
    from mangomas.config import APISettings
    from mangomas.core import Orchestrator

# Permanent facade (ADR-0019): names that were importable from this module
# before the M11 split stay importable — tests and downstream code pin them.
__all__ = [
    "_ERROR_STATUS",
    "WorkflowRunRequest",
    "WorkflowValidateRequest",
    "WorkflowValidateResponse",
    "_error_status",
    "app",
    "create_app",
    "error_envelope",
]

logger = logging.getLogger(__name__)

# The OpenAPI ``info.version`` derives from the same package-metadata helper
# as ``mangomas.__version__`` — one source of truth for both surfaces. The
# aliases preserve this module's previously importable names (ADR-0019).
DEFAULT_APP_VERSION = DEFAULT_PACKAGE_VERSION
_package_version = package_version


def _install_backpressure(app: FastAPI, api_cfg: APISettings) -> None:
    """Install the opt-in backpressure guards (no-op when both limits are 0).

    Installed *inner* to the access/trace loggers (see ``create_app``) so a
    rejected 413/503 still flows back through ``AccessLogMiddleware`` and carries
    its ``X-Request-ID`` + access-log line (ADR-0015). The body-size guard is
    added after the concurrency guard so it sits outer — an oversized request is
    rejected before it consumes a concurrency slot.
    """
    if api_cfg.max_concurrent_requests > 0:
        app.add_middleware(
            ConcurrencyLimitMiddleware,
            max_concurrent=api_cfg.max_concurrent_requests,
            # Liveness/readiness are never capped: a saturated instance must
            # still answer the platform's probes or it is restarted (spec-0038).
            exempt_paths=PROBE_PATHS,
        )
    if api_cfg.max_body_bytes > 0:
        app.add_middleware(MaxBodySizeMiddleware, max_bytes=api_cfg.max_body_bytes)


def _install_tenancy(app: FastAPI) -> None:
    """Install the opt-in `TenancyMiddleware` (no-op when tenancy is disabled).

    Sets the per-request tenant `ContextVar` the storage repos read; default-OFF
    ⇒ not installed ⇒ every row uses the implicit ``"default"`` tenant (ADR-0017).
    """
    cfg = get_settings().tenancy
    if cfg.enabled:
        app.add_middleware(TenancyMiddleware, header=cfg.header, default=cfg.default)


# The import name of the optional SDK behind ``mangomas[a2a]``.
_A2A_SDK_MODULE = "a2a"


def _install_a2a(app: FastAPI) -> None:
    """Mount the opt-in A2A routes (no-op, and no SDK import, when disabled).

    Called after ``app.state.auth`` is resolved, because each Agent Card states
    whether ``require_auth`` guards its endpoint (spec-0037).
    """
    cfg = get_settings().a2a
    if not cfg.enabled:
        return
    if importlib.util.find_spec(_A2A_SDK_MODULE) is None:
        raise ConfigError(
            "MANGOMAS_A2A__ENABLED=true needs the A2A SDK: pip install 'mangomas[a2a]'"
        )
    from mangomas.api.a2a import build_a2a_router  # noqa: PLC0415 — loads the SDK

    app.include_router(
        build_a2a_router(
            cfg,
            orchestrator=lambda: app.state.orchestrator,
            version=_package_version(),
            auth_enabled=app.state.auth.enabled,
        )
    )


# ── Lifespan ──────────────────────────────────────────────────────────────────


@asynccontextmanager
async def _lifespan(app: FastAPI) -> AsyncIterator[None]:
    settings = get_settings()
    configure_telemetry(
        log_level=settings.log_level,
        log_format=settings.log.format,
        exporter=settings.telemetry.exporter,
    )
    configure_metrics(
        exporter=settings.telemetry.exporter,
        enabled=settings.telemetry.metrics_enabled,
    )
    app.state.orchestrator = build_orchestrator(settings)
    logger.info("Application started")
    try:
        yield
    finally:
        # Delegate to the orchestrator's single tested teardown path so the
        # FastAPI lifespan, the CLI, and the demo scripts cannot diverge on
        # close ordering or async/sync dispatch rules.
        await app.state.orchestrator.aclose()
        logger.info("Application shut down")


# ── Application factory ───────────────────────────────────────────────────────


def create_app(orchestrator: Orchestrator | None = None) -> FastAPI:
    """Application factory. Pass *orchestrator* to inject a stub for tests."""
    app = FastAPI(
        title="Mango-Mas V2",
        version=_package_version(),
        lifespan=None if orchestrator is not None else _lifespan,
    )

    if orchestrator is not None:
        app.state.orchestrator = orchestrator

    # Backpressure guards are installed FIRST so they end up *inner* to the
    # log/trace middlewares added next — a rejected 413/503 still flows back
    # through AccessLog (X-Request-ID + access-log line). CORS is added last so
    # it sits outermost (correct for preflight).
    api_cfg = get_settings().api
    app.state.ready_timeout_seconds = api_cfg.ready_timeout_seconds
    _install_backpressure(app, api_cfg)
    app.add_middleware(AccessLogMiddleware)
    app.add_middleware(TraceMiddleware)

    # Opt-in CORS: installed only when an allow-list is configured, so the
    # default (empty) keeps the response headers byte-identical to before. All
    # knobs are env-driven (no hard-coded policy); credentials default off.
    if api_cfg.cors_allow_origins:
        app.add_middleware(
            CORSMiddleware,
            allow_origins=api_cfg.cors_allow_origins,
            allow_credentials=api_cfg.cors_allow_credentials,
            allow_methods=api_cfg.cors_allow_methods,
            allow_headers=api_cfg.cors_allow_headers,
        )

    _install_tenancy(app)

    # Resolve the expected API token once (default-OFF → a no-op pass-through).
    #
    # The provider must be registered *first*. This runs during app
    # construction, strictly before the lifespan calls ``build_orchestrator``,
    # so relying on that call to register a cloud backend left this lookup
    # failing closed to ``expected_token=None`` — a 401 on every request of a
    # correctly configured GCP + auth deployment.
    _settings = get_settings()
    ensure_secrets_provider(_settings.secrets)
    app.state.auth = resolve_auth_state(_settings)

    # This module's logger keeps the historical "mangomas.api.app" record name.
    register_error_handler(app, handler_logger=logger)

    # Routers are built here (not at import time) so per-app config such as the
    # /history Query bounds reads the settings active at create_app call time.
    app.include_router(build_system_router())
    app.include_router(build_agent_router(api_cfg))
    app.include_router(build_workflow_router())
    app.include_router(build_llm_router())
    _install_a2a(app)

    return app


app = create_app()
