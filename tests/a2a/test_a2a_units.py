"""Unit tests for the A2A mapping, executor, store and router guards (spec-0037)."""

from __future__ import annotations

import subprocess
import sys
from typing import Any

import pytest
from a2a.helpers import new_text_message, new_text_part
from a2a.server.agent_execution import RequestContext
from a2a.server.context import ServerCallContext
from a2a.types import Part, SendMessageRequest, Task, TaskState, TaskStatus
from a2a.utils.errors import ContentTypeNotSupportedError, InvalidParamsError
from hypothesis import given
from hypothesis import strategies as st
from tests.constants import TENANT_A
from tests.constants.a2a import A2A_AGENT, A2A_MAX_TASKS_SMALL, A2A_PROMPT

import mangomas.errors as errors_module
from mangomas.api.a2a.executor import OrchestratorExecutor
from mangomas.api.a2a.mapping import (
    INTERNAL_FAILURE_TEXT,
    failure_text,
    request_from_message,
)
from mangomas.api.a2a.router import BoundedTaskStore, build_a2a_router
from mangomas.config import A2ASettings
from mangomas.core import AgentRequest, AgentResponse, Orchestrator
from mangomas.errors import ConfigError, MangomasError
from mangomas.tenancy import get_tenant


def _message(*texts: str) -> Any:
    message = new_text_message(A2A_PROMPT)
    del message.parts[:]
    message.parts.extend(new_text_part(text) for text in texts)
    return message


# ── Mapping ───────────────────────────────────────────────────────────────────


@given(st.lists(st.text(), min_size=1, max_size=5))
def test_text_parts_join_into_one_user_turn(texts: list[str]) -> None:
    request = request_from_message(_message(*texts))
    assert [(m.role, m.content) for m in request.messages] == [("user", "\n".join(texts))]


def test_a_message_without_parts_is_invalid() -> None:
    with pytest.raises(InvalidParamsError):
        request_from_message(_message())


def test_a_data_part_is_unsupported() -> None:
    message = _message(A2A_PROMPT)
    message.parts.append(Part(raw=b"\x00"))
    with pytest.raises(ContentTypeNotSupportedError, match="raw"):
        request_from_message(message)


def _error_classes() -> list[type[MangomasError]]:
    return [
        cls
        for cls in vars(errors_module).values()
        if isinstance(cls, type) and issubclass(cls, MangomasError)
    ]


@pytest.mark.parametrize("cls", _error_classes(), ids=lambda cls: cls.__name__)
def test_every_typed_error_reports_its_code_and_hides_detail(cls: type[MangomasError]) -> None:
    exc = cls.__new__(cls)
    MangomasError.__init__(exc, "visible message", detail="hidden detail")
    text = failure_text(exc)
    assert text == f"{cls.code}: visible message"
    assert "hidden detail" not in text


def test_an_untyped_error_reports_fixed_text() -> None:
    assert failure_text(RuntimeError("internals")) == INTERNAL_FAILURE_TEXT


# ── Executor ──────────────────────────────────────────────────────────────────


class _Queue:
    def __init__(self) -> None:
        self.events: list[Any] = []

    async def enqueue_event(self, event: Any) -> None:
        self.events.append(event)


class _TenantRecordingOrchestrator:
    """Records the tenant active during dispatch; nothing else of Orchestrator."""

    def __init__(self) -> None:
        self.tenants: list[str] = []

    async def dispatch(self, agent: str, request: AgentRequest) -> AgentResponse:
        self.tenants.append(get_tenant())
        return AgentResponse(content=request.messages[-1].content, agent=agent)


def _context(message: Any | None, tenant: str = TENANT_A) -> RequestContext:
    request = None if message is None else SendMessageRequest(message=message)
    return RequestContext(ServerCallContext(tenant=tenant), request=request)


def _executor(orch: object) -> OrchestratorExecutor:
    return OrchestratorExecutor(A2A_AGENT, lambda: orch)  # type: ignore[arg-type, return-value]


async def test_dispatch_runs_under_the_callers_tenant() -> None:
    orch = _TenantRecordingOrchestrator()
    queue = _Queue()
    before = get_tenant()
    await _executor(orch).execute(_context(_message(A2A_PROMPT)), queue)  # type: ignore[arg-type]
    assert orch.tenants == [TENANT_A]
    assert get_tenant() == before  # the binding is reset, never leaked
    states = [e.status.state for e in queue.events if hasattr(e, "status")]
    assert states[-1] == TaskState.TASK_STATE_COMPLETED


async def test_an_existing_task_is_not_enqueued_again() -> None:
    message = _message(A2A_PROMPT)
    existing = _task("existing", TaskState.TASK_STATE_WORKING)
    context = RequestContext(
        ServerCallContext(tenant=TENANT_A),
        request=SendMessageRequest(message=message),
        task_id=existing.id,
        context_id=existing.context_id,
        task=existing,
    )
    queue = _Queue()
    await _executor(_TenantRecordingOrchestrator()).execute(context, queue)  # type: ignore[arg-type]
    assert not any(isinstance(event, Task) for event in queue.events)


async def test_execute_without_a_message_is_invalid() -> None:
    with pytest.raises(InvalidParamsError):
        await _executor(object()).execute(_context(None), _Queue())  # type: ignore[arg-type]


async def test_execute_without_ids_is_invalid() -> None:
    context = _context(_message(A2A_PROMPT))
    context._task_id = None  # the SDK always assigns one; prove the guard holds
    with pytest.raises(InvalidParamsError):
        await _executor(object()).execute(context, _Queue())  # type: ignore[arg-type]


async def test_cancel_marks_the_task_canceled() -> None:
    queue = _Queue()
    await _executor(object()).cancel(_context(_message(A2A_PROMPT)), queue)  # type: ignore[arg-type]
    assert queue.events[-1].status.state == TaskState.TASK_STATE_CANCELED


# ── Store ─────────────────────────────────────────────────────────────────────


def _task(task_id: str, state: int) -> Task:
    return Task(id=task_id, context_id="c", status=TaskStatus(state=state))  # type: ignore[arg-type]


async def test_store_evicts_the_oldest_finished_tasks_only() -> None:
    store = BoundedTaskStore(A2A_MAX_TASKS_SMALL)
    ctx = ServerCallContext(tenant=TENANT_A)
    await store.save(_task("running", TaskState.TASK_STATE_WORKING), ctx)
    for n in range(A2A_MAX_TASKS_SMALL + 1):
        await store.save(_task(f"done-{n}", TaskState.TASK_STATE_COMPLETED), ctx)
    assert await store.get("done-0", ctx) is None
    assert await store.get("done-1", ctx) is not None
    assert await store.get("running", ctx) is not None


async def test_store_is_partitioned_by_tenant() -> None:
    store = BoundedTaskStore(A2A_MAX_TASKS_SMALL)
    await store.save(_task("t", TaskState.TASK_STATE_COMPLETED), ServerCallContext(tenant=TENANT_A))
    assert await store.get("t", ServerCallContext(tenant="other")) is None


# ── Router and disabled path ──────────────────────────────────────────────────


def test_router_refuses_settings_without_a_public_url() -> None:
    settings = A2ASettings.model_construct(enabled=True, public_url=None, expose_agents=[A2A_AGENT])
    with pytest.raises(ConfigError, match="PUBLIC_URL"):
        build_a2a_router(settings, orchestrator=Orchestrator, version="0", auth_enabled=False)  # type: ignore[arg-type]


def test_disabled_app_never_imports_the_sdk() -> None:
    probe = (
        "import sys, mangomas.api.app; "
        "print(any(m == 'a2a' or m.startswith('a2a.') for m in sys.modules))"
    )
    result = subprocess.run(  # noqa: S603 — fixed argv, our own interpreter
        [sys.executable, "-c", probe], capture_output=True, text=True, check=True
    )
    assert result.stdout.strip() == "False"
