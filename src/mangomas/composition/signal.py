"""Wire the cognitive sink onto AgentContext.extras when enabled."""

from __future__ import annotations

import importlib
import logging
from typing import Any

from mangomas.config.signal import SignalSettings
from mangomas.errors import ConfigError

_PRODUCER_MODULE = "mangomas.cognitive.producer"

logger = logging.getLogger(__name__)


def _attach_cognitive_extras(extras: dict[str, Any], settings: SignalSettings) -> None:
    """Attach sink + settings when enabled; no-op (and no contracts import) otherwise."""
    if not settings.enabled:
        return
    # The producer is imported lazily by planner/reviewer on their first
    # request. Probe it here so a missing contracts package fails the build
    # with a ConfigError instead of that first request with a bare 500.
    try:
        importlib.import_module(_PRODUCER_MODULE)
    except ImportError as exc:
        raise ConfigError(
            "MANGOMAS_SIGNAL__ENABLED=true needs the mango-integration-contracts "
            "package: pip install -e ./mango-integration-contracts",
            detail=f"import failed: {exc}",
        ) from exc
    from mangomas.cognitive.constants import (  # noqa: PLC0415
        COGNITIVE_SETTINGS_EXTRAS_KEY,
        COGNITIVE_SINK_EXTRAS_KEY,
    )
    from mangomas.cognitive.sink import build_sink  # noqa: PLC0415

    extras[COGNITIVE_SINK_EXTRAS_KEY] = build_sink(settings)
    extras[COGNITIVE_SETTINGS_EXTRAS_KEY] = settings
    logger.info(
        "cognitive sink attached",
        extra={
            "event": "cognitive_sink_attached",
            "dir": settings.dir,
            "http": bool((settings.http_url or "").strip()),
            "genai_spans": settings.genai_spans,
        },
    )
