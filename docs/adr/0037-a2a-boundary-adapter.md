# ADR-0037: A2A is an opt-in boundary adapter, not a core protocol

## Status

Accepted 2026-12-15 for Phase 1 (server); Phase 2 (client) stays Proposed.
The 2026-12-07 no-go and this go are both recorded in spec-0037.

## Context

Agents are in-process, reachable only through `/agents/{name}/invoke|stream`.
A2A (v1.0.1; `a2a-sdk` 1.4.1 at acceptance) is the agent↔agent complement
of MCP. Research for spec-0037 found: A2A costs ~50 % more code and
pays off only for stateful delegation (arXiv 2607.23884); eleven protocol-level
gaps persist with every optional safeguard on — unowned `contextId`s, unverified
webhook URLs, multi-hop identity loss (arXiv 2609.10871); routing by card `name`
dispatches to the wrong peer (arXiv 2609.27624). Here `require_auth` is a shared
secret with no principal and the tenant header is client-asserted.

## Decision

A2A lives at the boundary only: an SDK-backed server façade over the existing
`Orchestrator` under `api/` + a new pure-domain `a2a/` package, and a
`RemoteA2AAgent` under `adapters/a2a/` + `agents/` that satisfies the `Agent`
protocol and is registered under an operator-chosen name bound to a configured
URL. Default-off; no `core/` edit.

Amended on acceptance: the server lives in `api/a2a/` alone (every module
needs the SDK), one A2A agent per exposed agent, via `dispatch` only
(spec-0037, "Phase 1 as built").

## Consequences

### Positive

- Every topology could reach a remote peer via `orch.register()` (Phase 2).
- Flag-off builds are byte-identical; the SDK is optional.
- Excluding push notifications and `input-required` removes the two worst
  A2A threat classes.

### Negative / Trade-offs

- Task ownership is the tenant alone; no principal exists (ADR-0033).
  Multi-party use needs ADR-0014 revisited.
- The SDK pulls `protobuf`/`google-api-core`, raises `httpx`/`pydantic`
  floors, and broke compatibility 0.3 → 1.0.
- The task store is per-instance; on scaled Cloud Run `tasks/get` is
  best-effort.

### Neutral

- INV-16 (ADR-0029) is untouched: the cognitive layer never speaks A2A.
- "No agent-to-agent calls inside agents" holds: only the orchestrator
  dispatches.

## Alternatives Considered

- **Hand-rolled JSON-RPC server** — rejected: conformance drift outweighs
  the dependency saved.
- **Multi-part `Message` in `core/agent.py`** — rejected: breaks every caller
  for a boundary-only need.
- **`remote_agent` workflow node kind** — rejected: edits the closed
  `WorkflowNode` union (ADR-0011).
- **MCP-only interop** — no task lifecycle; kept for tooling.
- **Route peers by card `name`** — rejected (arXiv 2609.27624).

## References

- Spec: `specs/0037-a2a-interop.md` (phases, env table, test plan, gate)
- Code: `src/mangomas/api/a2a/`, `src/mangomas/api/auth.py::require_auth`
- Related ADRs: ADR-0001 (swap matrix), ADR-0008, ADR-0011, ADR-0014,
  ADR-0029, ADR-0033
- External: https://a2a-protocol.org/latest/specification/ ·
  https://github.com/a2aproject/a2a-python · arXiv ids in spec-0037
