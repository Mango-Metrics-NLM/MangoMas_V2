# Spec-0037: Agent2Agent (A2A) interoperability as an opt-in boundary adapter

- **Status:** In progress — go 2026-12-15 for Phase 1 (server); Phase 2 (client) deferred (see "Go / no-go gate" and "Phase 1 as built")
- **Linked ADR:** ADR-0037
- **Linked CHANGELOG entry:** `[Unreleased]` › `Added — A2A interoperability decision record (ADR-0037)`

## Problem

Every Mango-Mas agent is in-process, and the only way to reach one is the
bespoke `POST /agents/{name}/invoke|stream` surface with its own SSE framing.
Nothing outside this service can discover an agent or delegate a task to it,
and no pipeline here can delegate a hop to an agent that lives elsewhere. The
Agent2Agent protocol (A2A, Linux Foundation / AAIF, spec v1.0.1, Python SDK
`a2a-sdk` 1.2.x) is the agent↔agent complement of MCP, which this repository
already uses for tooling. Two earlier decisions deferred A2A
(`docs/analysis/20260912-council-peer-review-rewrite.md`, "[Reject] A2A this
quarter"; `docs/plans/20260916T214636Z-reliability-evidence-plan.md`, "revisit
after C4"). This spec records *where* and *how* A2A fits so that, when a
consumer appears, the work starts from a reviewed design rather than a blank
page. It does not override the deferral.

## Requirements

- R1 — A2A is a **boundary adapter**, never a core change: no edit to
  `core/agent.py`, `core/orchestrator/`, `core/tools.py`. A2A `Part`s are
  projected onto the string-only `Message`/`AgentRequest`/`AgentResponse` at
  the edge.
- R2 — **Server** (Phase 1): publish an Agent Card at
  `/.well-known/agent-card.json` and a JSON-RPC 2.0 endpoint for
  `SendMessage`, `SendStreamingMessage`, `GetTask`, `SubscribeToTask`,
  `CancelTask`, backed by the
  existing `Orchestrator.dispatch` / `stream_dispatch`. Skill `id` is the
  registry agent name (operator-controlled, stable); the card advertises only
  controls the code enforces (ADR-0033).
- R3 — **Client** (Phase 2): a `RemoteA2AAgent` satisfying `Agent` +
  `StreamingAgent`, registered through `orch.register()` under an
  **operator-chosen local name bound to a configured URL**, so every topology
  (`dispatch_pipeline`, `dispatch_fan_out`, workflow `agent` nodes, eval
  targets) reaches a remote peer with zero core edits. The remote card's
  `name` is presentation metadata only (arXiv 2609.27624).
- R4 — Same auth and tenancy as the rest of the API: the JSON-RPC route sits
  behind `require_auth` and inside `TenancyMiddleware`; the card route is
  public by A2A convention. Because `require_auth` is a single shared secret
  with no principal, v1 task/context ownership is `(tenant, "shared")` and
  documented as such; per-principal auth (ADR-0014 revisit) is a prerequisite
  for multi-party deployments (arXiv 2609.10871, finding 3). Mechanism: the
  SDK's `add_a2a_routes_to_fastapi` is **not** used (its routes cannot carry a
  `Depends`); a Mango-Mas `APIRouter` declares `dependencies=[Depends(require_auth)]`
  and forwards the JSON-RPC body to the SDK's request handler, with a custom
  `ServerCallContextBuilder` carrying the resolved tenant — so the 401 envelope
  and `TenancyMiddleware` apply exactly as on every other guarded route.
- R5 — v1 **excludes** push notifications (`pushNotifications=false`; removes
  the webhook-SSRF class, spec §13.2), `input-required` / `auth-required`
  (agents are single-shot; removes the unbounded-interrupted-state class),
  gRPC and the extended card. Each returns only behind its own spec.
- R6 — Inbound A2A text is **untrusted user content**: it enters as
  `role="user"` or as delimited data with provenance, never as `system`
  (ties to the trust-boundary work the reliability plan reserves as
  spec-0036).
- R7 — Observability: `X-Request-ID` and W3C `traceparent` are propagated on
  every outbound call and mirrored into `message.metadata` inbound; A2A has
  no super-task id of its own.
- R8 — Remote hops are measurable: an eval target (`remote_agent`) registered
  in `target_registry`, so "does the remote hop beat `chat`" is answered by
  the same machinery as C4.
- Must remain **additive & default-OFF**: `MANGOMAS_A2A__ENABLED=false` keeps
  the route table, the OpenAPI snapshot and `import mangomas` byte-identical
  (no `a2a` import on the disabled path).

## Phase 1 as built (2026-12-15)

Implementation against `a2a-sdk` 1.4.1 refined the requirements above. Where
this section and an earlier line disagree, this section holds for Phase 1.

- **One A2A agent per exposed agent** (refines R2). Each name in
  `EXPOSE_AGENTS` is served at `/a2a/<name>`, with its own card at
  `/a2a/<name>/.well-known/agent-card.json` and a single skill whose `id` is
  the registry name. A generic A2A client needs no Mango-specific selector.
- **`dispatch` only** (refines R2). Every message is one `Orchestrator.dispatch`,
  because only `dispatch` applies the per-step timeout, `VALIDATE_OUTPUT`,
  CognitiveSignal emission and failure recording. `SendStreamingMessage` and
  `SubscribeToTask` work and carry task events, not tokens.
- **Where it lives** (refines "Protocol / contract impact"). The façade is
  `src/mangomas/api/a2a/` (`card`, `mapping`, `executor`, `router`): every
  module needs the SDK and it is an HTTP boundary, so there is no top-level
  `src/mangomas/a2a/` package. `api/app.py` imports it only inside
  `_install_a2a`, when enabled, so a disabled app never loads the SDK.
- **Refusals happen before the SDK.** An unexposed or unknown agent gets the
  standard 404 envelope from our route, so no task is stored; a misnamed
  `EXPOSE_AGENTS` entry fails `build_orchestrator` (`composition/a2a.py`). The
  SDK does not reject non-text parts, so the executor raises
  `ContentTypeNotSupportedError` before creating a task.
- **Ownership is the tenant** (refines R4). A call-context builder binds each
  call to the tenant `TenancyMiddleware` set, the task store is keyed by it,
  and the executor binds it again around `dispatch`. Another tenant's task is
  reported as *not found*, not as an authorization error, so ids cannot be
  probed. With tenancy off every caller shares the `default` scope. The
  tenant header is client-asserted (ADR-0033): this partitions tasks, it does
  not authorise them.
- **Failures** (refines the test plan). A `MangomasError` ends the task
  `failed` with `"<code>: <message>"` and never its `detail`; any other
  exception ends it `failed` with fixed text and is logged.
- **Card honesty.** `streaming` true, push notifications false; security
  schemes (bearer and `X-API-Key`, the two `require_auth` accepts) only when
  auth is enabled. Auth is not forced on, matching `/agents/{name}/invoke`.
- **Observability** (refines R7). The existing middleware already handles
  `X-Request-ID` and `traceparent`; mirroring them into message metadata is
  not done in Phase 1. The SDK's legacy tracer, deprecated and on by default,
  is switched off unless the operator sets
  `OTEL_INSTRUMENTATION_A2A_SDK_ENABLED`.
- **Configuration** (refines the env table). Phase 1 has four settings:
  `ENABLED`, `PUBLIC_URL`, `EXPOSE_AGENTS`, `MAX_TASKS`. `PATH_PREFIX` was
  speculative; `TASK_STORE` and `TASK_TTL_SECONDS` are replaced by
  `MAX_TASKS` (finished tasks kept per process, oldest evicted first); the
  `PEERS`/`PEER_*`/`TRUST_ANCHOR_*` rows return with Phase 2.
- **Dependency.** `a2a = ["a2a-sdk[http-server]>=1.4,<2"]`, also in `dev` so
  CI measures `api/a2a/`. Not in `requirements.lock` or the Cloud Run image:
  serving A2A from Cloud Run is a follow-up.
- **Not in Phase 1:** token streaming, the Phase 2 client, push
  notifications, the `RUN_A2A` live suite.

## Scenarios (WHEN/THEN)

- WHEN `MANGOMAS_A2A__ENABLED` is unset THEN `app.openapi()` equals today's
  snapshot and `sys.modules` has no `a2a` entry after `import mangomas`.
- WHEN enabled without `MANGOMAS_A2A__PUBLIC_URL` THEN `Settings` validation
  fails at parse, the same shape as `ALLOWED_MODELS` (ADR-0033); the URL
  cannot be inferred behind Cloud Run.
- WHEN the official `a2a` client resolves our card and calls `send_message`
  THEN it receives `Task(submitted)` → `artifactUpdate`(s) → stream closure;
  WHEN it calls `tasks/get` afterwards THEN the task is `completed`.
- WHEN a request names an agent not in `EXPOSE_AGENTS` THEN a JSON-RPC error
  is returned **before** any task is created.
- WHEN a message carries a file part THEN `ContentTypeNotSupportedError`.
- WHEN a JSON-RPC call has no valid token and auth is enabled THEN the
  response is the existing 401 `error_envelope`, never an SDK auth error.
- WHEN a `tasks/get` names a task owned by another tenant THEN the A2A
  authorization error; WHEN same tenant THEN the task.
- WHEN `tasks/cancel` arrives mid-stream THEN the executor's `aclosing`
  releases `stream_dispatch` and the task ends `canceled`; WHEN the SSE
  client merely disconnects THEN the agent runs to completion (documented).
- WHEN two peers, or a peer and a built-in, share a local name THEN
  `build_orchestrator` raises `ConfigError` (fail closed); WHEN names are
  distinct THEN both register.
- WHEN a peer is configured with `require_signed_card=true` and the card's
  signature does not verify against the configured trust anchor THEN the
  peer is not registered; WHEN it verifies THEN it is.

## Config / env additions

| Env var (`MANGOMAS_*`) | Default | Purpose |
|------------------------|---------|---------|
| `MANGOMAS_A2A__ENABLED` | `false` | Mount the Agent Card + JSON-RPC routes |
| `MANGOMAS_A2A__PUBLIC_URL` | _(none)_ | Base URL written into `supportedInterfaces[].url`; required when enabled |
| `MANGOMAS_A2A__PATH_PREFIX` | `/a2a` | JSON-RPC endpoint path |
| `MANGOMAS_A2A__EXPOSE_AGENTS` | `[]` | Explicit allow-list of agents published as skills; empty = none |
| `MANGOMAS_A2A__TASK_STORE` | `memory` | `memory` \| `sql` (`sql` needs the `a2a-sql` extra + `a2a-db` migrations) |
| `MANGOMAS_A2A__TASK_TTL_SECONDS` | `3600` | Eviction age for finished tasks in the memory store (the SDK store has none) |
| `MANGOMAS_A2A__PEERS` | `[]` | Phase 2: JSON list of `{name, url, secret_ref?, require_signed_card?}` |
| `MANGOMAS_A2A__PEER_TIMEOUT_SECONDS` | `60.0` | Phase 2: httpx timeout for remote calls |
| `MANGOMAS_A2A__TRUST_ANCHOR_JWKS_URL` | _(none)_ | Phase 2: JWKS for card-signature verification; a card-supplied `jku` is never trusted |

All tunables are `DEFAULT_*` module constants in `config/a2a.py` — **no
hard-coded values**. Rows land in `AGENTS.md`, `.env.example` and
`deploy/README.md` when the group lands (`tests/deploy/test_env_example_contract.py`).

## Protocol / contract impact

- New/changed protocols: `adapters/a2a/base.py::RemoteAgentClient`
  (`@runtime_checkable`, Phase 2). No existing Protocol gains a method.
- New error types (Phase 2, protected path): `RemoteAgentError` (502) ⊃
  `RemoteAgentUnavailable` (503), `RemoteAgentTimeout` (504) — `errors.py`,
  `api/errors.py::_ERROR_STATUS` and `tests/test_errors.py` in lock-step.
- Registry additions: `target_registry` → `remote_agent` (Phase 2). Peers
  register as agents on the orchestrator, not in `agent_registry`.
- New package `src/mangomas/a2a/` (pure domain: card, mapping, executor) joins
  the import-linter independence contract and gets a 95 % floor.
- Dependency: optional extra `a2a = ["a2a-sdk[fastapi]>=1.2,<2"]` (pulls
  `protobuf`, `google-api-core`; raises floors to `httpx>=0.28.1`,
  `pydantic>=2.11.3`). `pyproject.toml` is a protected path →
  `BREAKING-CHANGE: pyproject.toml — …`.

## Backwards-compatibility

- Disabled: route table, OpenAPI snapshot, `AgentContext` and every public
  signature are unchanged; the `a2a` package is never imported.
- Enabled: purely additive routes; the existing `/agents/*` surface and its
  SSE framing are untouched.
- No deprecations.

## Test plan

- Unit: `tests/a2a/test_card.py`, `test_mapping.py` (Hypothesis over parts →
  request; every `MangomasError` subclass maps to a terminal state without
  leaking `detail`), `test_executor.py` (FakeLLM-backed orchestrator;
  `MaxStepsExceeded` → `failed`; cancel mid-stream → `canceled`),
  `test_disabled.py` (flag-off identity).
- Self-interop: `tests/a2a/test_roundtrip.py` drives the official `a2a`
  client over `httpx.ASGITransport` into `create_app(...)`. Phase 2 reverses
  it (`RemoteA2AAgent` → in-process SDK server with a scripted executor).
- Fakes: `FakeRemoteAgentClient` in `tests/fakes.py`.
- Gated: `RUN_A2A=1 pytest tests/integration/test_a2a_live.py` against the
  a2a-samples Hello World agent.
- Gates both directions: the self-interop test must fail when the card
  omits `streaming`, when auth is bypassed, or when ownership scoping is
  removed (`mango-mutation-proof`).
- Coverage: 95 % global, `a2a/**` 95 %, `adapters/**` 85 %.

## Go / no-go gate

Implementation starts when **one** of these holds, recorded on the PR:

1. A named partner or framework (ADK, Microsoft Agent Framework, BeeAI, …)
   needs to call Mango-Mas agents over A2A.
2. A pipeline needs a specialist that exists only as a remote A2A agent.

Until then this spec stays **Draft** and the reliability plan's "revisit
after C4" stands.

**Outcome, 2026-12-07 — no-go.** Neither condition holds (owner
determination). Both earlier deferrals stand: the council "[Reject] A2A this
quarter" (`docs/analysis/20260912-council-peer-review-rewrite.md`) and
"revisit after C4" (`docs/plans/20260916T214636Z-reliability-evidence-plan.md`)
— C4 has not run, so there is no router-eval data to revisit with. This is the
written go/no-go owed by D-4 / gate G3 of the Studio delivery plan
(`docs/plans/20261031T000000Z-studio-two-plane-delivery-plan.md`); Studio v1
keeps the bespoke SSE (ADR-0038 §5). Re-opening needs one of the two
conditions above and a fresh check of the A2A spec and `a2a-sdk` versions
(research dated 2026-10).

**Outcome, 2026-12-15 — go, Phase 1 (server) only.** Condition 1 holds: the
Mango Code Agent Harness needs to call Mango-Mas agents over A2A (owner
determination; the harness repository is not visible from this one). The
direction is harness → Mango-Mas, so INV-16 (ADR-0029) is untouched. The SDK
was re-checked at 1.4.1 (see "Phase 1 as built"). Condition 2 does not hold,
so Phase 2 stays deferred.

## Acceptance criteria

- [x] Design reviewed (SDLC / AI-ML / Product panel + independent reviewer; see ADR-0037).
- [x] Go / no-go gate met and recorded (Phase 1, 2026-12-15).
- [x] Feature off by default → no behaviour change (`tests/a2a/test_a2a_units.py`, `tests/a2a/test_a2a_server.py`).
- [x] Feature on via env → documented behaviour (self-interop test: `tests/a2a/test_a2a_server.py`).
- [ ] `ruff`, `mypy`, `pytest` (95% gate), `frontmatter-lint`, `protected-paths` clean.
- [ ] CHANGELOG updated; ADR-0037 moves from Proposed to Accepted.
