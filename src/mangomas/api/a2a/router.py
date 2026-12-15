"""The A2A routes: one card and one JSON-RPC endpoint per exposed agent.

The SDK's own FastAPI helper is not used: its routes cannot carry a
``Depends``, so they would bypass ``require_auth``. Here the JSON-RPC route is
an ordinary path operation guarded like ``/agents/{name}/invoke``, which hands
the request to the SDK's dispatcher. An unknown or unexposed agent gets the
standard 404 envelope before the SDK is reached, so no task is ever stored
for it.
"""

from __future__ import annotations

from collections import OrderedDict
from contextlib import asynccontextmanager
from dataclasses import dataclass
from typing import TYPE_CHECKING, Any

from a2a.server.request_handlers import DefaultRequestHandler
from a2a.server.routes.common import DefaultServerCallContextBuilder
from a2a.server.routes.jsonrpc_dispatcher import JsonRpcDispatcher
from a2a.server.tasks import InMemoryTaskStore
from a2a.utils.constants import TERMINAL_TASK_STATES
from fastapi import APIRouter, Depends, Request
from fastapi.responses import JSONResponse
from google.protobuf.json_format import MessageToDict

from mangomas.api.a2a.card import A2A_PATH_PREFIX, AGENT_CARD_PATH, build_agent_card
from mangomas.api.a2a.executor import OrchestratorExecutor
from mangomas.api.auth import require_auth
from mangomas.errors import AgentNotFound, ConfigError
from mangomas.tenancy import get_tenant

if TYPE_CHECKING:  # pragma: no cover
    from collections.abc import AsyncIterator, Callable

    from a2a.server.context import ServerCallContext
    from a2a.types import Task
    from fastapi import FastAPI, Response

    from mangomas.config.a2a import A2ASettings
    from mangomas.core import Orchestrator


class TenantCallContextBuilder(DefaultServerCallContextBuilder):
    """Bind each call to the request's tenant, as ``TenancyMiddleware`` set it.

    Setting it here means a request naming another tenant is refused by the
    SDK, and every task is stored under the caller's tenant. The tenant header
    is client-asserted (ADR-0033): this partitions tasks, it does not
    authorise them.
    """

    def build(self, request: Request) -> ServerCallContext:
        context = super().build(request)
        context.tenant = get_tenant()
        return context


def _tenant_owner(context: ServerCallContext) -> str:
    return context.tenant


class BoundedTaskStore(InMemoryTaskStore):
    """The SDK's in-memory store, keyed by tenant, keeping ``max_tasks`` finished tasks.

    The SDK store never evicts. Here a task enters the eviction queue once it
    reaches a terminal state, and the oldest are deleted through the public
    ``delete`` once there are more than ``max_tasks``. Running tasks are never
    evicted.
    """

    def __init__(self, max_tasks: int) -> None:
        super().__init__(owner_resolver=_tenant_owner)
        self._max_tasks = max_tasks
        self._finished: OrderedDict[str, ServerCallContext] = OrderedDict()

    async def save(self, task: Task, context: ServerCallContext) -> None:
        await super().save(task, context)
        if task.status.state not in TERMINAL_TASK_STATES:
            return
        self._finished[task.id] = context
        self._finished.move_to_end(task.id)
        while len(self._finished) > self._max_tasks:
            task_id, owner_context = self._finished.popitem(last=False)
            await self.delete(task_id, owner_context)


@dataclass(frozen=True)
class _A2AAgent:
    card: dict[str, Any]
    handler: DefaultRequestHandler
    dispatcher: JsonRpcDispatcher


def _build_agent(
    agent: str,
    *,
    public_url: str,
    max_tasks: int,
    orchestrator: Callable[[], Orchestrator],
    version: str,
    auth_enabled: bool,
) -> _A2AAgent:
    card = build_agent_card(
        agent, public_url=public_url, version=version, auth_enabled=auth_enabled
    )
    handler = DefaultRequestHandler(
        agent_executor=OrchestratorExecutor(agent, orchestrator),
        task_store=BoundedTaskStore(max_tasks),
        agent_card=card,
    )
    dispatcher = JsonRpcDispatcher(handler, context_builder=TenantCallContextBuilder())
    return _A2AAgent(card=MessageToDict(card), handler=handler, dispatcher=dispatcher)


def build_a2a_router(
    settings: A2ASettings,
    *,
    orchestrator: Callable[[], Orchestrator],
    version: str,
    auth_enabled: bool,
) -> APIRouter:
    """Build the A2A router for every agent in ``settings.expose_agents``.

    Both routes stay out of the OpenAPI schema: A2A has its own discovery (the
    card), and the published snapshot must not change with the flag.
    """
    if settings.public_url is None:
        raise ConfigError("MANGOMAS_A2A__PUBLIC_URL is required to serve A2A")
    agents = {
        name: _build_agent(
            name,
            public_url=settings.public_url,
            max_tasks=settings.max_tasks,
            orchestrator=orchestrator,
            version=version,
            auth_enabled=auth_enabled,
        )
        for name in settings.expose_agents
    }

    def _agent(name: str) -> _A2AAgent:
        try:
            return agents[name]
        except KeyError:
            raise AgentNotFound(name) from None

    @asynccontextmanager
    async def _lifespan(_app: FastAPI) -> AsyncIterator[None]:
        try:
            yield
        finally:
            for served in agents.values():
                await served.handler.aclose()

    router = APIRouter(prefix=A2A_PATH_PREFIX, lifespan=_lifespan)

    @router.get(f"/{{agent}}{AGENT_CARD_PATH}", include_in_schema=False)
    async def agent_card(agent: str) -> JSONResponse:
        """The Agent Card. Public by A2A convention, like a well-known document."""
        return JSONResponse(_agent(agent).card)

    @router.post("/{agent}", include_in_schema=False, dependencies=[Depends(require_auth)])
    async def agent_rpc(agent: str, request: Request) -> Response:
        """JSON-RPC 2.0, guarded by the same dependency as every data route."""
        return await _agent(agent).dispatcher.handle_requests(request)

    return router
