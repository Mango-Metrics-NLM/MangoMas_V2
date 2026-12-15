"""The A2A executor: one orchestrator ``dispatch`` per message.

``dispatch``, not ``stream_dispatch``: only ``dispatch`` applies the per-step
timeout, ``VALIDATE_OUTPUT``, CognitiveSignal emission and failure recording,
which a peer calling ``planner`` or ``reviewer`` relies on. Streaming RPCs
still work; they carry task events, not tokens.
"""

from __future__ import annotations

import logging
from typing import TYPE_CHECKING

from a2a.helpers import new_task, new_text_part
from a2a.server.agent_execution import AgentExecutor, RequestContext
from a2a.server.tasks import TaskUpdater
from a2a.types import TaskState
from a2a.utils.errors import InvalidParamsError

from mangomas.api.a2a.mapping import failure_text, request_from_message
from mangomas.errors import MangomasError
from mangomas.tenancy import set_tenant, tenant_id

if TYPE_CHECKING:  # pragma: no cover
    from collections.abc import Callable

    from a2a.server.events import EventQueue

    from mangomas.core import Orchestrator

logger = logging.getLogger(__name__)


def _ids(context: RequestContext) -> tuple[str, str]:
    """The task and context ids; the SDK assigns both before calling us."""
    if context.task_id is None or context.context_id is None:
        raise InvalidParamsError(message="the request has no task or context id")
    return context.task_id, context.context_id


class OrchestratorExecutor(AgentExecutor):
    """Serve one registered agent. The orchestrator is looked up per call.

    A provider rather than an instance, because the app factory builds routes
    before its lifespan builds the orchestrator.
    """

    def __init__(self, agent: str, orchestrator: Callable[[], Orchestrator]) -> None:
        self._agent = agent
        self._orchestrator = orchestrator

    async def execute(self, context: RequestContext, event_queue: EventQueue) -> None:
        """Map, dispatch, and report the outcome as one artifact or a failure."""
        if context.message is None:
            raise InvalidParamsError(message="the request carries no message")
        # Mapping first: a refused part is a JSON-RPC error, before any task.
        request = request_from_message(context.message)
        task_id, context_id = _ids(context)
        if context.current_task is None:
            await event_queue.enqueue_event(
                new_task(
                    task_id, context_id, TaskState.TASK_STATE_SUBMITTED, history=[context.message]
                )
            )
        updater = TaskUpdater(event_queue, task_id, context_id)
        await updater.start_work()
        # The SDK runs this on its own asyncio task; bind the caller's tenant
        # explicitly so storage scoping never rests on context inheritance.
        token = set_tenant(context.call_context.tenant)
        try:
            response = await self._orchestrator().dispatch(self._agent, request)
        except Exception as exc:
            if not isinstance(exc, MangomasError):
                logger.exception("a2a dispatch failed", extra={"agent": self._agent})
            await updater.failed(updater.new_agent_message([new_text_part(failure_text(exc))]))
            return
        finally:
            tenant_id.reset(token)
        await updater.add_artifact([new_text_part(response.content)])
        await updater.complete()

    async def cancel(self, context: RequestContext, event_queue: EventQueue) -> None:
        """Mark the task canceled; the SDK then cancels the running ``execute``."""
        task_id, context_id = _ids(context)
        await TaskUpdater(event_queue, task_id, context_id).cancel()
