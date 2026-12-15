# Specs — spec-driven development for Mango-Mas V2

This directory holds **feature specifications**. A spec is a short, reviewable
design written **before** the code for any non-trivial change. It answers *what*
and *why* (and the contract/backwards-compat impact); the *how* lives in the
diff, and the *decision* — when a boundary changes — lives in an
[ADR](../docs/adr/).

## Why this exists

The project already has `docs/adr/` (decisions) and `docs/plans/` (multi-step
delivery plans). Specs sit between them: one file per feature, capturing the
requirements and acceptance criteria so implementation and tests have a fixed
target. Specs are intentionally **thin** and **not CI-enforced** — they are a
thinking tool, not a gate.

## Workflow (spec-before-code)

1. **Copy** [`TEMPLATE.md`](TEMPLATE.md) to `specs/NNNN-kebab-slug.md`
   (next free integer, zero-padded to 4 digits — mirror the ADR numbering
   convention).
2. **Fill it in** — Problem, Requirements, Config/env additions,
   Protocol/contract impact, Backwards-compat, Test plan, Acceptance criteria.
3. **Link an ADR** when the change introduces or moves a boundary (new provider,
   new protocol, new error type, composition-root change). Author the ADR from
   `docs/adr/_template.md`.
4. **Implement** against the spec; keep the spec updated if the design shifts.
5. **Release** via the `mango-release` skill — reference the spec + ADR from the
   `CHANGELOG.md` entry.

## Relationship to existing docs

| Artifact | Answers | Lives in |
|----------|---------|----------|
| Spec | What & why for one feature; acceptance criteria | `specs/` |
| ADR | The decision when a boundary changes | `docs/adr/` |
| Plan | Multi-milestone delivery sequencing | `docs/plans/` |
| CHANGELOG | What shipped, per release | `CHANGELOG.md` |

## Index

| Spec | Title |
|------|-------|
| [0001](0001-telemetry-exporter.md) | Telemetry exporter selection |
| [0002](0002-harness-metrics-exporter.md) | Harness metrics-exporter routing |
| [0003](0003-secrets-strict-mode.md) | `SecretsSettings.strict` + `SecretsResolutionError` |
| [0004](0004-cloud-run-deploy.md) | Cloud Run deployment pipeline |
| [0005](0005-declarative-agent-workflows.md) | Declarative multi-agent workflow graph |
| [0006](0006-dynamic-agent-loading.md) | Dynamic agent loading via entry points |
| [0007](0007-multi-tenancy.md) | Multi-tenancy |
| [0008](0008-workflow-http-endpoint.md) | Workflow HTTP endpoint |
| [0009](0009-otel-metrics.md) | OpenTelemetry metrics (MeterProvider) |
| [0010](0010-application-auth-seam.md) | Application authentication seam |
| [0011](0011-request-backpressure.md) | Request backpressure |
| [0012](0012-conditional-branch-node.md) | Conditional branch node |
| [0013](0013-composite-fan-out-branches.md) | Composite fan_out branches |
| [0014](0014-code-hygiene-modularity.md) | Code hygiene & modularity overhaul |
| [0015](0015-package-decomposition.md) | Package decomposition (deferred spec-0014 scope) |
| [0016](0016-claude-code-ecosystem-tooling.md) | Claude Code ecosystem tooling integration |
| [0017](0017-protected-path-governance.md) | Protected-path governance contract |
| [0018](0018-live-claude-code-corpus.md) | Live Claude Code corpus (`.github/` → `.claude/`) |
| [0019](0019-corpus-ownership-completion.md) | Corpus ownership completion (the deferred "B5" agents) |
| [0020](0020-gate-integrity-and-corpus-completion.md) | Gate integrity and corpus completion |
| [0021](0021-ci-makefile-parity-and-corpus-validation.md) | CI/Makefile parity and corpus-validation completion |
| [0022](0022-governance-hardening-adoptions.md) | Governance-hardening adoptions (SSD-pack Tier 1 + 2) |
| [0023](0023-post-review-hardening.md) | Post-review hardening (peer review of spec-0022) |
| [0024](0024-deploy-manifest-application.md) | Deploy-manifest application + post-deploy smoke |
| [0025](0025-streaming-turn-persistence.md) | Streaming turn persistence + metrics (governed Batch B-a) |
| [0026](0026-orchestrator-metrics-loop-wiring.md) | Orchestrator-level metrics + LoopSettings wiring (governed Batch B-b) |
| [0027](0027-pipeline-acceptance-and-settled-fan-out.md) | Pipeline acceptance threading + settled fan-out (governed Batch B-c) |
| [0028](0028-per-agent-model-override.md) | Per-agent LLM model override (`MODEL_OVERRIDE` wiring) |
| [0029](0029-hardware-agnostic-e2e-suites.md) | Hardware-agnostic end-to-end suites for the Phase-1 deliveries |
| [0030](0030-cognitive-authority-plugin.md) | Cognitive/execution boundary plugin (`mango-integration-contracts` 1.1.0) |
| [0031](0031-code-quality-and-enterprise-readiness.md) | Code quality, tech-debt reduction and enterprise readiness |
| [0032](0032-structured-acceptance-predicates.md) | Structured acceptance predicates (`json_field`) |
| [0033](0033-gate-falsifiability-probe.md) | Gate falsifiability probe (`make guard-probe`) |
| [0034](0034-structured-acceptance-enforcement.md) | Structured-acceptance enforcement |
| [0035](0035-environment-branching-and-deploy.md) | Environment branches and per-environment deploy |
| [0037](0037-a2a-interop.md) | Agent2Agent (A2A) interoperability as an opt-in boundary adapter (Phase 1 server built 2026-12-15, Phase 2 client deferred; 0036 is reserved by the reliability plan for the trust boundary) |
| [0038](0038-cloud-image-closure-and-manifest-contract.md) | Cloud image closure (extras + one lock) and manifest provider contract |
| [0039](0039-origin-delta-aqa.md) | Origin-delta AQA and the CUDA placement gate |
| [0040](0040-llm-provider-profiles.md) | LLM provider profiles and the Studio boundary (`MANGOMAS_LLM_PROFILES__*`, `PROVIDER_ALLOWLIST`, `GET /llm/profiles`) |
| [0041](0041-studio-contract-aqa.md) | Studio-contract E2E and AQA: live two-profile scenario, `MUT-STUDIO` replays, consumer probe (`make studio-probe-mock`) |
| [0042](0042-origin-delta-aqa-20261106.md) | Origin-delta AQA for PR #111 + PR #115: dual-population, CUDA, Postgres, live LM Studio, and `ConfigError` translation on invalid SQLite URLs |
| [0043](0043-harness-tool-and-coding-sandbox.md) | MangoMas harness tool-execution policy, repair-loop staging sandbox, and destructive-`Bash` hook gate (ADR-0039; 0042 is allocated to the origin-delta AQA PR) |
| [0044](0044-oracle-isolation-backend.md) | Pluggable repair-loop oracle isolation backends (`docker`, `wsl`/`bubblewrap`, `none`) and `MANGOMAS_REPAIR__*` settings (ADR-0040) |
| [0045](0045-measured-eval-and-governance-mechanisation.md) | Measured evaluation and governance mechanisation (ADR-0041) |
| [0046](0046-pass-pow-k-trials.md) | `pass^k` trials as the reliability metric of record |
| [0047](0047-judge-calibration-record.md) | Judge calibration record — `llm_judge` reported, not gated, until calibrated |
| [0048](0048-judge-prompt-controls.md) | Judge prompt controls, and calibration pinned to the prompt |
| [0049](0049-gcp-integration-demonstration.md) | GCP local-CLI demonstration: `.env.gcp-demo`, read-only `make gcp-preflight` (billing-account-open, required APIs), runbook and offline contract suites |
| [0050](0050-origin-delta-aqa-20261112.md) | Origin-delta AQA for spec-0043..0049: dual-population (`mypy --strict` with `[cloud]`), dual-GPU, Docker/WSL oracle isolation, live LM Studio E2E, and `D-1`..`D-13` hardening |
| [0051](0051-origin-delta-aqa-20261115.md) | Post-cutover origin-delta AQA, live/GPU/no-mock E2E, and `D-1`..`D-4` remediation (`google.genai` smoke, `/readyz` timeout budget, `MANGOMAS_EVAL__OUTPUT_DIR`, RAG/Vertex docs sync) |
| [0052](0052-loop-trusted-base-scope-check.md) | Loop trusted base and base-anchored scope check (ADR-0042, milestone M1) |
| [0053](0053-machine-readable-backlog.md) | Machine-readable backlog (ADR-0042, milestone M2) |
| [0054](0054-architecture-proposal-pipeline.md) | Architecture-proposal pipeline, the propose stage (ADR-0042, milestone M3) |
| [0055](0055-loop-evidence-ledger.md) | Loop evidence ledger and the false-accept rate (ADR-0042, milestone M4) |

Note: spec and ADR numbers advance independently ("next free integer" applies
within each directory), so the two sequences do not line up. On this branch
`docs/adr/` has no `0006`/`0007`. The `main` branch allocated those numbers
differently (`0007` = declarative agent workflows, `0011` = harness-hook-hardening)
— reconciled by `docs/adr/0021-protected-path-governance-contract.md` (supersedes
`main`'s ADR-0011) and `docs/adr/0023-workflow-implementation-reconciliation.md`
(supersedes `main`'s ADR-0007). `docs/adr/` also has no `0022`: that number was
forward-referenced by ADR-0021 for a separate "harness governance port" ADR that
ADR-0021 ended up absorbing, so it was never written and is left as a gap rather
than reused. Next free spec on this branch: **0056** (0036 is reserved); next free ADR: **0043**.
