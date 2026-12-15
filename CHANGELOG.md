# Changelog

All notable changes to Mango-Mas V2 are documented here.

Format: [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).
Versioning: [Semantic Versioning](https://semver.org/).

---

## [Unreleased]

### Added — A2A server, Phase 1 (spec-0037 / ADR-0037)

- Opt-in Agent2Agent server over the orchestrator, default-off
  (`MANGOMAS_A2A__ENABLED`; extra `mangomas[a2a]`, `a2a-sdk[http-server]>=1.4,<2`).
  Each agent in `MANGOMAS_A2A__EXPOSE_AGENTS` is served at `/a2a/<name>`
  (JSON-RPC, behind `require_auth`) with its Agent Card at
  `/a2a/<name>/.well-known/agent-card.json`. Messages run through
  `Orchestrator.dispatch`; tasks are partitioned by tenant; non-text parts
  are refused; a failure reports the error code, never its `detail`.
- Go recorded 2026-12-15 for Phase 1 (consumer: the Mango Code Agent
  Harness); the 2026-12-07 no-go entry below stands as history. ADR-0037 is
  Accepted for Phase 1; Phase 2 (the client) stays deferred.
- Disabled, the app is unchanged: the SDK is never imported and the OpenAPI
  schema is identical with the flag on or off. A misnamed exposed agent
  fails startup. Not yet in the Cloud Run image.
- Locked in by `tests/a2a/` (official-client round trip, auth, tenancy,
  card, failure mapping, store eviction, disabled path) and guard-probe
  entries `MUT-0037-01`…`06`.

### Fixed — Signal producer probe, `.env.example` values (salvage of PR #102)

- `composition/signal.py` now fails the build with `ConfigError` when
  `MANGOMAS_SIGNAL__ENABLED=true` and the producer cannot be imported
  (missing `mango-integration-contracts`). Previously the build succeeded and
  the first planner or reviewer request answered a bare 500. Flag-off is
  unchanged. Locked in by `tests/cognitive/test_composition_signal.py`.
- `.env.example` stated `API__READY_TIMEOUT_SECONDS=5.0`,
  `API__HISTORY_DEFAULT_LIMIT=50` and `API__HISTORY_MAX_LIMIT=500` against
  real defaults of `2.0`, `10` and `1000`. Corrected, and
  `tests/deploy/test_env_example_contract.py` now compares the file's values
  to the `Settings` defaults (spec-0031 S11).

### Removed — dead `MANGOMAS_LOG__BODY_TRUNCATE` setting

- `LogSettings.body_truncate` and `DEFAULT_LOG_BODY_TRUNCATE` are removed
  along with their `AGENTS.md` row and env-template lines. Nothing ever read
  the value, so no behaviour changes; a stale variable in an existing
  environment is ignored (spec-0031 S12).
### Changed — Loop specs refined after review (spec-0052..0055)

- Docs only; no code, test, CI or configuration change. Five gaps found in
  review of the Draft loop specs are closed in the requirements: spec-0052
  gains R12 (verifier integrity: code under test must not be able to alter
  the files a verdict is computed from, including untracked verdict artifacts
  such as `.coverage`), widens R5 so a proposal branch may
  not add any trusted-base tool-configuration or startup-hook file, and makes
  a scope-check pass valid only for the `LOOP_ENABLED` / `LOOP_STAGE` values
  it was computed under (R6); spec-0053 R5 and spec-0054 R4 limit red-first
  to proposals that add a contract directory, so an activation-only proposal
  must pass instead; spec-0055 R5–R7 count only PRs whose 14-day
  escaped-defect window has closed and report the rest as pending.

### Changed — A2A go / no-go recorded: no-go (spec-0037 / ADR-0037)

- Docs only; no code, test, CI or configuration change. spec-0037's
  "Go / no-go gate" records the outcome (no-go, 2026-12-07): neither gate
  condition holds and both earlier deferrals stand, since milestone C4 has
  not run. The spec stays Draft and ADR-0037 stays Proposed, its status line
  dated. Decision D-4 of the Studio two-plane delivery plan is Settled:
  Studio v1 keeps the bespoke SSE.

### Added — Governed self-improvement loop: decision records (ADR-0042 / spec-0052..0055)

- Docs only; no code, test, CI or configuration change. A deep dive checks a
  proposal to let MangoMas improve its own repository in a loop against the
  code and the 2025–26 literature, and records the resulting design.
  ADR-0042 (Proposed): agents propose, code from the base branch verifies, the
  maintainer promotes. Draft specs: 0052 (trusted base and base-anchored scope
  check), 0053 (machine-readable backlog), 0054 (architecture-proposal
  pipeline, the propose stage) and 0055 (evidence ledger and false-accept
  rate). References: `docs/analysis/20261123-self-improvement-loop-deep-dive.md`,
  `docs/plans/20261123T000000Z-governed-self-improvement-loop-plan.md`,
  `docs/adr/0042-governed-self-improvement-loop.md`. Locked in by
  `tests/tooling/test_decision_record_numbering.py` (record numbering) and
  `tests/tooling/test_doc_links.py` (links in `NEXT_STEPS.md` and
  `specs/README.md`).

## [0.5.1] — 2026-11-21

### Fixed — Origin-delta AQA hardening, NumPy scalar safety & boolean edge cases (`2026-11-20`)

- Import-order / lazy-import lint parity (`D-1`, `scripts/_logging.py`, `tests/harness/test_isolation.py`): parenthesized multi-line lazy import with `# noqa: PLC0415` and hoisted `reject_candidate_python_startup_hooks` to fix `ruff I001`.
- Fail-closed gate thresholds & NumPy scalar handling (`D-2`, `src/mangomas/eval/gate.py`): normalized every threshold and metric (`min_mean_score`, `min_pass_rate`, `min_pass_pow_k`, `max_mean_cost_usd`, `max_mean_score_drop`, `max_pass_rate_drop`, `pass_rate`, and deltas) via shared `finite_number` (`_normalize_threshold`) with warning logs so `NaN`/`±Inf`/`bool`/`np.bool_` fail closed while finite `numbers.Real` / NumPy scalars pass accurately.
- Eval runner & strict JSON serializer parity (`D-3`, `src/mangomas/eval/{runner.py,_serialize.py}`): reused `finite_number` in `_row_cost_usd` (fixes silent drop of `np.float32`/`np.int64` row costs), rejected boolean `parallelism`/`trials` in `EvalRunner.__init__`, and normalized dataclasses, `Mapping` (`MappingProxyType`), NumPy reals/integrals/bools in `_serialize._finite_only`.
- LLM judge & repair sandbox boolean/overflow guards (`D-4`, `D-5`, `src/mangomas/eval/scorers/llm_judge.py`, `src/mangomas/harness/repair_sandbox.py`): rejected boolean JSON scores and `OverflowError` int payloads (`10**400`) in `LLMJudgeScorer.score` with structured debug logs, and validated `run_oracle_and_promote(..., timeout_seconds=...)` via `finite_number` with warning logs.
- Deploy registry boolean schema guard (`D-6`, `scripts/_deploy_registry.py`): rejected `schema_version: true` (`isinstance(version, bool)`) in `parse_registry`.
- PR #156 review hardening (`2026-11-21`): preserved exact `numbers.Real` / `Fraction` operands in `eval/gate.py` (`finite_real` / `to_exact_fraction` in `utils/json_path.py`), validated gate threshold ranges (`[0.0, 1.0]` / `>= 0.0`) up front even when an uncalibrated judge or empty dataset is present, validated regression deltas before unary negation, propagated overflowing reported `cost_usd` (`10**400` -> `±inf`) via `coerce_real_preserving_overflow` in `eval/runner.py`, normalized values at the `SqliteResultsSink` boundary via `serialize_json` / `finite_scalar`, restored full PEP 562 backwards-compatible attribute lookup on `scripts/deploy_environment.py` and `scripts/verify_gcp_prerequisites.py` with `\A...\Z` anchors across deploy regexes, scrubbed `MANGOMAS_LLM__BASE_URL` before `uvicorn-log` artifact upload in `.github/workflows/eval-gate.yml`, and wired a dedicated `numpy-regression` CI job (`RUN_NUMPY=1` / `make numpy-regression`).

### Changed — Script decomposition, reusable skills & enterprise governance parity

- God-file decompositions behind permanent backwards-compatible facades (`scripts/verify_gcp_prerequisites.py` → `scripts/_gcp_preflight_plan.py` + `scripts/_gcp_preflight_probes.py` + `scripts/_gcp_postgres_probe.py`; `scripts/deploy_environment.py` → `scripts/_deploy_registry.py` + `scripts/_deploy_render.py`) with facade symbol-identity guards in `tests/test_scripts_shared_helpers.py`.
- Added reusable skills `.claude/skills/mango-soft-deploy/SKILL.md` and `.claude/skills/mango-supply-chain/SKILL.md` (owned by `mango-ci-dev`), enriched `.claude/skills/mango-workflow-generator/SKILL.md` with concrete workflow schema/CLI/HTTP/env references, wired the corpus into `CLAUDE.md`, `.claude/agents/mango-ci-dev.md`, `docs/tooling/claude-code-ecosystem.md`, and `tests/constants/corpus.py`, and strengthened `tests/tooling/test_corpus_contract.py` with `CROSS_CUTTING_SKILL_SLUGS` partition coverage, substantive body checks, and corpus relative-link verification.
- Updated `.dockerignore` (`.gitleaksignore` + extracted/dev `scripts/*.py` helpers), `.gitleaks.toml` (`.mypy_cache/`, `trivy`, `trivy.exe`, `sbom.cdx.json` allowlist paired with `tests/deploy/test_gitleaks_config.py`), `.github/workflows/{deploy,eval-gate}.yml` (`/ready`), C1/C4/`cloud-providers` architecture docs, `README.md`, `AGENTS.md`, `docs/testing/regression.md`, `NEXT_STEPS.md`, `scripts/guard_probe_manifest.json` (`MUT-SBX-07` + `MUT-AQA-20261120-01..05`), `tests/harness/test_guard_probe.py` (`76` -> `81`), and `docs/testing/rca-20261120.md`.

### Fixed — Cloud Run probe paths prefer non-`z` routes (known-issues)

- `deploy/service.yaml` liveness/readiness and Dockerfile `HEALTHCHECK` now
  use `/health` + `/ready`; CI smoke matches. `/healthz` + `/readyz` remain
  FastAPI aliases. Canonical order in `api/health.py` is non-`z` first.
  Smoke contract also pins WIF SA impersonation + `--audiences`. `.gitleaks.toml`
  allowlists local `uv.lock` / `.uv/` (D-6 parity). Regression:
  `tests/regression/test_aqa_20261120_soft_deploy.py`.
  References: [Cloud Run known-issues — reserved URL paths](https://cloud.google.com/run/docs/known-issues).

## [0.5.0] — 2026-11-20

### Fixed — Soft-deploy smoke path on public Cloud Run edge

- External CI smoke probes `/health` (not `/healthz`): Google's public
  `*.run.app` front end returns a generic HTML 404 for the exact path
  `/healthz` while `/health` (same FastAPI handler) succeeds
  (`.github/workflows/deploy.yml`).

### Fixed — Post-cutover origin-delta AQA, main-parity hardening & documentation sync (`spec-0051`)

- Container image smoke alignment (`D-1`, `Makefile`, `tests/constants/deploy.py`, `deploy/README.md`): updated `IMAGE_SMOKE_IMPORTS`, `PROVIDER_REQUIREMENTS["vertex"].smoke_module`, and the provider contract table from retired `vertexai` to `google.genai` to match the `PR #135` runtime SDK migration, and extended `Makefile clean` to cover `gitleaks.exe`, `gitleaks.zip`, `trivy.exe`, `trivy.zip`, and `rendered-service.yaml`.
- Bounded readiness probe & finite/NumPy scalar hardening (`D-2`, `D-5`, `src/mangomas/config/api.py`, `src/mangomas/api/{health.py,app.py,routes/system.py}`): constrained `APISettings.ready_timeout_seconds` (`Field(..., gt=0.0, allow_inf_nan=False)`), added reusable `_normalize_ready_timeout` (`finite_number`, rejecting `bool`, strings, `<= 0`, `NaN`, `inf`, while accepting NumPy/`numbers.Real` scalars) + `_run_bounded_probe` with structured `readiness_probe_*` / `readiness_report` logging so hung LLM `ping()` or DB `list_turns(limit=1)` checks fail closed (`503`) within `MANGOMAS_API__READY_TIMEOUT_SECONDS` while keeping direct `check_ready(orch)` unbounded by default.
- Eval artifact directory defaults & finite gating bounds (`D-3`, `D-5`, `src/mangomas/eval/{sink.py,__init__.py,sinks/{json_file,sqlite_results}.py}`, `src/mangomas/cli/commands/{_eval_config.py,eval.py}`): introduced shared immutable `DEFAULT_SINK_ARTIFACTS` and sink name/option constants in `mangomas.eval.sink`, wired `EvalSettings.output_dir` into `_build_sinks` as the CLI default directory (`report.json` / `results.db`) preserving `--output-json > sink_options > output_dir` precedence and strict `ConfigError`, and unified `_resolve_gating` unit-range checks through `finite_number` (rejecting `bool`/`NaN`/`inf` while accepting `numbers.Real` / NumPy scalars).
- Ignore/secret/build-context parity & shared repo-walk filter (`D-6`, `.gitignore`, `.dockerignore`, `.gitleaks.toml`, `tests/tooling/_corpus.py`): ignored secondary virtualenvs (`venv/`, `.venv-*/`, `.venv-[^/]+/`) and local `uv` artifacts (`uv.lock`, `.uv/`) across git, Docker build context, and gitleaks dir scans; extracted reusable `is_ignored_repo_walk_path` across `tests/tooling/{test_directory_claude_md,test_corpus_contract}.py` and `tests/test_agents_md_contract.py`.
- Architecture, README, agent/skill corpus & deterministic contract tests (`D-4`, `D-7`): synced `README.md`, `AGENTS.md`, `CLAUDE.md`, `.claude/agents/mango-{api-impl,llm-adapter,storage-adapter,rag}-dev.md`, `.claude/skills/mango-{eval,rag}/SKILL.md`, `docs/adapters/vertex.md`, `docs/architecture/{c1-context,c2-container,c3-component,c4-code,cloud-providers,observability}.md`, `docs/eval/harness.md`, and `NEXT_STEPS.md`; added deterministic regression/contract guards (`tests/regression/test_aqa_20261115_defects.py`), `MUT-AQA-1115-01..04` in `scripts/guard_probe_manifest.json`, and full evidence in `docs/testing/rca-20261115.md`.

### Changed — ADR-0036 production branch cutover (`dev` → `qa` → `main`) & `eval_harness_bridge` hardening

- Branch reconciliation (`ADR-0036` / `spec-0035`): tagged legacy `origin/main` (`beb01bf`) as `archive/main-legacy`, atomically renamed `feat/initial-release` → `dev`, aligned `qa` and `main` to `490bc23`, and removed `_LEGACY_TRUNK` (`feat/initial-release`) transition shims across `ci.yml`, `codeql.yml`, `scorecard.yml`, `Makefile` (`BASE_REF ?= origin/dev`), `scripts/guard_probe_manifest.json` (`MUT-CI-03`), `tests/deploy/test_ci_make_parity.py`, `scripts/check_protected_paths.py`, `CONTRIBUTING.md`, `SECURITY.md`, `specs/0035-environment-branching-and-deploy.md`, and `NEXT_STEPS.md`.
- Repository hygiene & workflow hardening: updated `README.md` (`visibility: public` note aligned with `codeql.yml`), removed stale root draft `PR_BODY.md`, tightened `scorecard.yml` workflow-level permissions to `contents: read`, and gated `codeql.yml` SARIF upload to skip read-only external fork PRs.
- Bridge validation parity (PR #20 `e85dd1d` gap): hardened `eval_harness_bridge/src/mango_bridge.py` (`_require_mapping`, `_validated_turn`, `_validated_optional_str`) to reject non-`Mapping` inputs cleanly, treat explicit `None` as absent (preventing `"None"` stringification), validate `agent`, `system`, `metadata`, and all `question`/`prompt`/`input` fields loudly without coercion (including `bool`/`int` slugs), and emit structured debug logging with unit tests.

### Changed & Fixed — PR #135 follow-up: `google.genai` multi-region migration, `pip-audit`, and security hardening

- Dependency vulnerability audit (`requirements.lock`): regenerated linux lockfile upgrading `opentelemetry-*` (`1.45.1->1.45.2` / `0.66b1->0.66b2`) to resolve `PYSEC`/`GHSA` audit findings while keeping wheel constraints and fixed-point reproducibility green.
- Vertex AI SDK migration (`src/mangomas/adapters/_genai.py`, `_vertex_errors.py`, `llm/vertex/{_sdk,_client}.py`, `embeddings/vertex.py`): replaced process-global `vertexai.init(...)` singletons with isolated per-instance `google.genai.Client(vertexai=True, ...)` handles, preserved lazy-import test seams and `HTTP` timeout budgets (`HttpOptions.timeout` in ms), translated `google.genai.errors.{APIError,ClientError,ServerError}` HTTP status codes, and wired owned async/sync `aclose()` lifecycle cleanup so `global` chat and regional embeddings (e.g. `us-central1`) coexist in-process.
- Security & PR #135 review fixes: hardened `mango_contracts.authority` computed-field / custom-serializer scanning (`#1`), `_destructive_bash` attached-argument `-X`/`-W` Python flag parsing (`#2`), `postgres` `__cause__` scrubbing via `raise ... from None` (`#3`, `D-17`), `cost_budget` / `json_field` / `workflow.predicate` / `EmbeddingScorer` finite/overflow fail-closed handling and `normalized` JSON coercion (`#4`–`#6`, `#12`, `#14`), `isolation` startup-hook rejection (`sitecustomize.py`/`usercustomize.py`/`*.pth`) + live `-s` overlay wrapper with HMAC sentinel across `os._exit` (`#7`, `#8`), `_frontmatter_hooks` POSIX shell quoting (`#9`), `guard_probe` module-mode `sys.path` fallback (`#10`), non-dict `llm_judge` CLI rejection (`#11`), `_StderrConsole*Exporter` live-stderr property (`#13`), and `Makefile` `gcp-secrets` `RUN_INTEGRATION=1` gate forwarding.

### Changed — Repository hygiene, helper decomposition & NumPy/logging hardening (spec-0050 follow-up)

- Shared utilities & NumPy scalar safety: extracted `src/mangomas/utils/json_path.py` (`is_bool_scalar`, `finite_number`, `coerce_finite_float`, `strict_json_equals`, `resolve_dotted_path`) and unified finite numeric coercion across `eval/scorers/json_field.py`, `workflow/predicate/_json_field.py`, `eval/_options.py`, `eval/baseline.py`, and `eval/scorers/cost_budget.py` with `numbers.Real` and `OverflowError` handling.
- Decomposition & `Makefile` parity: declared `eval-selfcheck`, `eval-selfcheck-baseline`, `eval-lanes`, and `eval-lanes-baseline` in `Makefile` `.PHONY` with regression assertion in `tests/deploy/test_ci_make_parity.py`; extracted `scripts/_logging.py`, `scripts/_frontmatter_hooks.py`, `scripts/_gcp_postgres_probe.py`, `adapters/storage/postgres.py::_insert_turn_row`, and `eval/runner.py` report/context helpers while retaining backwards-compatible module facades; synced `scripts/guard_probe_manifest.json` (`MUT-SBX-03`, `MUT-AQA-1112-04B`).
- Runtime validation & observability: hardened `SentenceTransformersEmbeddingClient._encode` (empty batch, `.tolist()`, vector count mismatch, malformed/non-finite vector errors), added `mango_bridge` positive-integer validation for `MANGO_MAX_STEPS` and `inputs["max_steps"]`, added structured debug/warning logging across `harness/tool_policy.py`, `eval/provenance.py`, `eval/judge_calibration.py`, and `cli/commands/eval.py`, and added regression suites (`tests/test_utils_json_path.py` plus extended script-logging, tool-policy, ST-embedding, and bridge tests).

### Fixed — Origin-delta AQA & harness/eval/contracts hardening (spec-0050)

- Config & RAG: reject `MANGOMAS_EVAL__PARALLELISM < 1` at `Settings` validation and in CLI `--parallel` with resource cleanup on init failure (`D-1`); forward `cfg.vector.max_top_k` to `Retriever` in `mangomas rag query` (`D-2`).
- Eval scoring, baseline & CLI: guard non-finite norms/components in `EmbeddingScorer` and finite numeric fields in `json_field` / `workflow.predicate` / `tool_policy` (`D-3`, `D-4`); replace `or {}` truthiness fallbacks with explicit `None` checks across composite/dataset/CLI eval config and `eval_harness_bridge` plus validate `MANGO_AGENT` / `MANGO_TIMEOUT` (`D-5`); fix `merge_gate_results` `judge_note` propagation and finite/mapping validation in `load_baseline` (`D-6`).
- Contracts & isolation sandbox: extend `mango_contracts.authority` nested cognitive-key checks across Pydantic `BaseModel`, `model_extra`, dataclasses, and collections (`D-7`); reject empty oracle `argv` and isolate `none` backend `PYTHONPATH` to the staging workspace (`D-8`); parse `parsed.port` safely and compare protected promotion targets case-insensitively (`D-9`); validate Docker host mount paths / `--` delimiter, WSL drive paths, and `RepairSettings` option tokens (`D-10`).
- Governance scripts, telemetry & config facade: normalize paths across Windows separators, case, and traversal in `lint_agent_frontmatter.py` and detect `python -m [scripts.]guard_probe --manifest` in `_destructive_bash.py` (`D-11`); check `(repo_root, cwd)` without premature short-circuiting in `_canonical_protected_path` so nested or parent working directories cannot bypass canonical protected-path matching (`D-16`); update `DEFAULT_VERTEX_TEST_MODEL` and `docs/testing/vertex-e2e.md` to `gemini-2.5-flash` (`D-12`); fix `GCPSecretManagerProvider` client import to `google.cloud.secretmanager.SecretManagerServiceClient` (`D-13`); replace bare `logging.StreamHandler()` in `telemetry/tracing.py` with `_LiveStderrHandler` so console OTel handlers track live `sys.stderr` across closed CLI capture redirects (`D-14`); re-export `validate_cli_token` on the `mangomas.config` facade and `__all__` (`D-15`).
- Compatibility note (`D-17`): `PostgresRepository` now populates `PersistenceError.detail` with `type(exc).__name__` instead of truncated raw driver text (`truncated_exc_detail(exc)`) and suppresses `__cause__` (`raise ... from None`) so `asyncpg` driver messages never leak into HTTP error envelopes, CLI stderr, or OTel span exceptions.

### Added — GCP local-CLI demonstration and read-only pre-flight (spec-0049)

- `scripts/verify_gcp_prerequisites.py` + `make gcp-preflight`: five read-only
  checks (ADC refresh, project resolution, **billing enabled and billing
  account open**, required APIs derived from the configured providers,
  Postgres endpoint from `MANGOMAS_DB__URL`). Defaults come from `Settings`;
  `google-auth` is optional and injected, so the suite runs under `[dev]` only
  (`tests/test_preflight_verification.py`, 100% statement and branch coverage).
  Operator-only: not in `gate` or CI.
- `.env.gcp-demo`: tracked template (`!.env.gcp-demo` in `.gitignore`)
  switching every backend to its GCP provider, with eval cost guards
  (`PARALLELISM=1`, `MAX_MEAN_COST_USD`). Its names *and values* are validated
  against `Settings` (`tests/deploy/test_env_example_contract.py`).
- `docs/runbooks/gcp-local-demo.md`: five-minute quickstart, five journeys
  (PowerShell + Bash), troubleshooting matrix including the closed-billing
  `PERMISSION_DENIED` case.
- Offline contract suites: `tests/test_telemetry_gcp_contract.py` (Cloud
  Logging JSON schema, W3C propagation; exporter cases gated by `gcp_trace`),
  `tests/deploy/test_manifest_render_contract.py`,
  `tests/agents/test_vertex_tool_agent.py`,
  `tests/eval/test_eval_gate_falsifiability.py`,
  `tests/postgres/test_postgres_history_contract.py` (`RUN_POSTGRES`),
  `tests/rag/test_vertex_dimension_isolation.py` (nightly
  `embeddings-local` lane).
- `mango-gcp-demo` skill (owned by `mango-ci-dev`); `make gcp-trace` now also
  collects the GCP telemetry contract.
- Review follow-ups (Copilot + CodeQL on #130, plus two SDLC / narrow-critic audit passes):
  - **CodeQL `py/clear-text-logging-sensitive-data` (alert 66) & exception hygiene:** DEBUG
    logging records only static probe labels (`probe=cb_project status=200`), never request
    URLs or derived API names, and every exception message / JSON detail is sanitized to
    `type(exc).__name__` so raw transport errors (proxy URLs, credential paths, DSNs) never leak.
  - **`MANGOMAS_DB__URL` parsing follows RFC 3986 *and* asyncpg.** The authority ends at the first `/`, `?` or
    `#`. Ambiguous shapes fail with percent-encoding guidance without echoing the URL or sending
    mistyped passwords to DNS:
    - an authority with more than one `@` (asyncpg splits at the first);
    - an `@` after the host part;
    - an unbracketed multi-colon authority without `@host` (`postgresql://user:pass:5432/db`);
    - an all-digit host.

    An `@` in the query no longer redirects the probe. Shapes asyncpg resolves differently
    from one TCP probe are refused as "not probed": multi-host lists, percent-encoded hosts,
    and `?host=`/`?port=`/`?service=` overrides. Bracketed IPv6 literals (`[::1]:5432`) are
    validated via `ipaddress.IPv6Address`; unbracketed IPv6, stray brackets, and non-ASCII-digit
    ports fail closed. Only `postgresql://` and `postgres://` are accepted, and a URL with no
    `user@` part withholds its host and port from the report (`postgresql://user:12345/db`).
  - **Session & timeout lifecycle.** `--timeout` flows into `auth.default(request=...)`,
    `creds.refresh(...)`, `AuthorizedSession(refresh_timeout=...)`, and per-GET `timeout=`, and
    `run_checks` closes `AuthorizedSession` in a `finally:` block. Regex validators anchor with
    `\A...\Z` (rejecting trailing newlines), and `check_billing` validates project IDs directly.
  - **APIs follow the runtime's projects.**
    - `required_apis` includes Vertex `MANGOMAS_LLM_PROFILES__*` profiles, cross-project
      `projects/<id>/secrets/...` references (`llm.secret_ref`, `llm_profiles[*].secret_ref`,
      and `auth.secret_ref` when `auth.enabled`), `cloudtrace.googleapis.com` when
      `MANGOMAS_HARNESS__ENABLED=true` (`METRICS_EXPORTER=gcp`), and `monitoring.googleapis.com`
      when `MANGOMAS_TELEMETRY__METRICS_ENABLED=true` (`EXPORTER=gcp`).
    - Every provider is probed in the project its client targets: its own `*_PROJECT_ID`,
      else the profile's inherited LLM project, else `google.auth.default()`'s project
      (`GOOGLE_CLOUD_PROJECT`, `GCLOUD_PROJECT`, then ADC). `--project` isn't read at runtime,
      so it doesn't move project-less clients.
    - `billing` checks each targeted project; `gcp_project` fails on GCP secrets without
      `MANGOMAS_SECRETS__PROJECT_ID`, as the app does.
    - New: `api_requirements`, `api_plan`, `check_required_apis_by_project`,
      `check_billing_projects` and `configuration_problems`.
  - **Docs & contract suites.**
    - All six JSON / JSONL blocks in `docs/runbooks/gcp-local-demo.md` (`ExecutionPlan`,
      `ReviewResult`, `WorkflowGraph`, `RetrievalTool` call, persisted `turns` row, and Cloud
      Logging JSONL stream) plus all repo-relative file paths across the runbook, plan, skill,
      and `specs/0049-gcp-integration-demonstration.md` are validated by
      `tests/tooling/test_gcp_demo_docs_contract.py`.
    - §6 clarifies `_vertex_factory`'s service-account JSON contract on `MANGOMAS_LLM__SECRET_REF`
      versus `lmstudio` / `MANGOMAS_AUTH__SECRET_REF`, `NotFound -> None` under strict mode, and
      the exact `Configuration error:` CLI stderr prefix.
    - No doc prints any part of an OAuth token or Secret Manager payload, and `.env.gcp-demo`
      documents `MAX_MEAN_COST_USD`'s post-run semantics.

### Changed — dev toolchain bumped in lockstep; Dependabot stops raising mirrored hook floors

- `ruff` 0.16.6 → 0.17.3 and `mypy` 2.3.0 → 2.4.1 in `pyproject.toml`'s dev
  extra **and** `.pre-commit-config.yaml` in one commit, which is what
  `tests/tooling/test_toolchain_pin_parity.py` requires and what Dependabot
  PRs #113 / #116 could not do from one ecosystem each. `coverage` 7.16.0 →
  7.17.1 (#117) rides along: its only failure was the protected-path gate,
  which a Dependabot commit cannot satisfy because it carries no
  `BREAKING-CHANGE` trailer. ruff 0.17.3 reports nothing new over the full lint
  surface; mypy 2.4.1 is clean at the repo's `python_version = "3.11"` — and,
  unlike 2.3.0, no longer aborts on numpy ≥ 2.3 stubs (PEP 695 `type`
  statements) when an extra such as `[rag]` installs numpy, so `make typecheck`
  works in a full dev environment again.
- `.github/dependabot.yml`: the pre-commit ecosystem ignores the mypy hook's
  `additional_dependencies` (hook-scoped wildcard plus each package name). They
  mirror pyproject's runtime ranges by contract, so a Dependabot PR raising them
  alone (#112) can only fail the parity test. The hook revs still update
  (`tests/deploy/test_workflow_hardening.py::test_dependabot_never_bumps_hook_dependencies_that_mirror_pyproject`,
  `::test_dependabot_still_updates_the_hook_revs_themselves`).

### Added — judge calibration record: `llm_judge` reported, not gated, until calibrated (spec-0047 / reliability plan C2)

- `MANGOMAS_EVAL__JUDGE_CALIBRATION_PATH` + `JUDGE_CALIBRATION_MAX_AGE_DAYS` /
  `JUDGE_MIN_KAPPA` / `JUDGE_MIN_RHO` / `JUDGE_MIN_SAMPLE_SIZE`: a JSON record
  (judge model, date, n, Cohen's κ, Spearman ρ, self-preference) is loaded and
  assessed by `eval/judge_calibration.py`; the first failing rule is the reason.
  `LLMJudgeScorer.judge_status` is never None (a bare judge is uncalibrated),
  `CompositeScorer` forwards a judge child's status, and the runner stamps it
  on `EvalReport.judge` (`tests/eval/test_judge_calibration.py`,
  `test_llm_judge.py`, `test_composite.py`).
- Gate: an uncalibrated judge's score thresholds (`min_mean_score`,
  `min_pass_rate`, `min_pass_pow_k`) and judge-derived regression deltas are
  replaced by one informational note; `GateResult.judge_excluded` /
  `judge_note` are additive and the note keeps the self-preference claim
  (`tests/eval/test_gate.py::test_uncalibrated_judge_scores_are_reported_but_not_gated`).
  `fail_on_error` and the cost threshold still apply.
- Console prints `judge=…` for judge runs and now prints informational notes on
  a **passing** verdict (`gate=PASS (note: …)`) — the cost-unavailable note was
  silent before; `sqlite_results` gains `judge_json`; the CLI seeds the judge's
  options from settings (`_seed_judge_options`; `tests/eval/test_cli_eval.py`).
- Judge prompt controls (spec-0048): `llm_judge` options `rubric`,
  `include_input` (row input incl. system prompt) and `judge_profile` /
  `MANGOMAS_EVAL__JUDGE_PROFILE` (grade through a named LLM profile, logged at
  INFO instead of the self-grading WARNING); a reply wrapped in prose or a fence
  is recovered and the row records `parse`. The calibration record pins the
  judge prompt by `prompt_sha256` and the judging model follows the profile, so
  a record never vouches for a prompt or model it did not measure
  (`tests/eval/test_judge_calibration.py::test_a_record_for_another_prompt_does_not_calibrate`).
  `LLM_PROFILES_EXTRAS_KEY` now lives in `config/llm.py` (re-exported where it was).
- Review follow-ups (Copilot on #126): the judge is stamped on a report only
  when it graded a row, and refusal (`expected_error`) rows keep their score
  thresholds under an uncalibrated judge; regression exclusion follows the
  configured criteria rather than whether deltas failed, while a regressed
  refusal row still fails; an explicit `-s composite` judge child is seeded
  with the calibration settings; a status names the active judge model, not the
  record's (`tests/eval/test_gate.py::test_refusal_rows_keep_their_thresholds_under_an_uncalibrated_judge`).

### Added — pass^k trials as the reliability metric of record (spec-0046 / reliability plan C1)

- `MANGOMAS_EVAL__TRIALS` / `--trials` (`-k`): every row runs `k` times and
  `collapse_trials` folds the attempts into one row that passes only when all
  `k` passed (mean score, summed duration, first error, mean cost, attempt
  details under `metadata.trials`); `EvalReport` gains `trials`, `pass_pow_k`
  (= pass rate under trials) and `trial_pass_rate` (the pass@1 estimate).
  `k=1` is byte-identical to before
  (`tests/eval/test_runner_trials.py::test_pass_pow_k_falls_when_one_trial_of_k_fails`,
  `::test_single_trial_is_the_attempt_itself`).
- `MANGOMAS_EVAL__MIN_PASS_POW_K` / `--min-pass-pow-k`: reliability threshold
  on the quality gate, composed through `merge_gate_results`; **fails closed**
  when the run used `trials < 2` instead of skipping
  (`tests/eval/test_gate.py::test_gate_min_pass_pow_k_fails_closed_on_a_single_trial`).
  Console prints `trials=… pass_pow_k=…` for `k > 1`; `sqlite_results` adds
  `trials` / `pass_pow_k` columns in place; baselines load the new fields with
  defaults.

### Added — Measured evaluation: structured scoring, provenance, agent lanes (spec-0045 PR-B / ADR-0041)

- `Target.run -> TargetOutcome` (`eval/target.py`): response metadata reaches
  the scorer (`ScorerContext.response_metadata`, `messages`) and the row
  (`EvalRowResult.response_metadata`, `correlation_id`); `str`-returning
  third-party targets are shimmed with a WARNING; `MANGOMAS_EVAL__SCHEMA_VERSION`
  default 1 → 2 (`tests/eval/test_target_outcome.py`).
- Measured token usage (`utils/llm_usage.py`): the LM Studio adapter reports
  every completion into the caller's `usage_scope`; eval targets open one
  around the dispatch and close it before scoring; `cost_budget` gains a
  `measured_tokens` tier that requires a counted call *and* a positive token
  count, so a silent provider never reads as free
  (`tests/eval/test_cost_measurement_basis.py`, `test_usage_capture.py`,
  `tests/lmstudio/test_usage_emitted.py` under `RUN_LMSTUDIO=1`).
- `ToolAgent` records `metadata.tool_calls` under
  `MANGOMAS_AGENTS__<NAME>__TOOL_TRACE_ARGUMENTS` (`none` \| `keys` \| `full`,
  default `keys` = names + `sha256:` digests); `MUT-SEC-01` proves a tool
  argument never persists verbatim
  (`tests/test_tool_agent.py::test_secret_argument_never_persisted_or_returned`).
- `DatasetRow.expected_error`: a must-refuse row passes on the named error,
  fails on an answer without consulting the scorer
  (`tests/eval/test_expected_error.py`).
- Scorers `tool_trajectory` (recall / missing / extra / step budget, reported
  apart), `json_field` (ADR-0034 semantics; mappings-only path; additive
  `min_length`), `composite` (min / all, children under `metadata.scores`);
  `-s` repeatable on the CLI; `llm_judge` logs one self-grading WARNING per
  instance (`tests/eval/test_tool_trajectory.py`, `test_json_field_scorer.py`,
  `test_composite.py`, `test_cli_eval.py`).
- `EvalReport.run: RunProvenance` (run id, start, dataset digest, git SHA read
  from `.git` files, package/schema versions, CLI labels) and `slices`
  (`MANGOMAS_EVAL__SLICE_KEY`, default `category`); console sink prints an
  informational Wilson 95 % interval; sqlite sink gains `mean_cost_usd` and
  `run_json` with in-place migration; `target_options.agent.llm_profile`
  (NEXT_STEPS A5) (`tests/eval/test_provenance_slices.py`, `test_stats.py`).
- `evals/`: `selfcheck_echo_v1`, `planner_v1`, `reviewer_v1`,
  `safety_toolagent_v1` datasets with committed baselines; `make eval-selfcheck`
  (CLI, echo target) and `make eval-lanes` (`tests/evals/test_dataset_lanes.py`,
  scripted agents, outgoing-prompt assertions) in `gate` and CI; `MUT-EVAL-01`
  and `MUT-EVAL-03` in the guard-probe manifest (now 57 entries);
  `tests/cognitive/test_adversarial_emit.py` pins INV-16 under a planner reply
  that smuggles every forbidden authority key.
- Review follow-ups (Copilot on PR #124): `composite` lifts its `cost_budget`
  child's `cost_usd` / `source` to the row's top level, so `mean_cost_usd` and
  the `max_mean_cost_usd` gate judge a composite run instead of skipping it as
  cost-unavailable (`tests/eval/test_composite.py::test_the_cost_gate_judges_a_composite_run`);
  the CLI's provenance labels follow the client the `agent` target dispatches
  through — profile, then per-agent `MODEL_OVERRIDE`, then the shared client
  (`tests/eval/test_cli_eval.py::test_provenance_labels_follow_the_selected_profile`);
  the planner / reviewer lanes run with `validate_output=True` and each carries
  a schema-invalid refusal row (`*-07-*`, `expected_error: LLMBadResponse`)
  that turns the lane red if validation is switched off; the merged lane
  report rebuilds `run` over the whole dataset and recomputes `slices`.

### Changed — `ToolEffects` docstring states the enforcement that exists (ADR-0039)

- `src/mangomas/core/tools.py`: the enum's docstring said "advisory metadata,
  not enforcement"; `harness.tool_policy` has refused undeclared and mutating
  tools since ADR-0039 and `MUT-SBX-02` proves it. Protected path; the commit
  carries the scoped `BREAKING-CHANGE` trailer.

### Added — Governance mechanisation and supply-chain scanning (spec-0045 PR-A / ADR-0041)

- `scripts/guard_probe_manifest.json`: `MUT-GOV-01..03` mutation-prove the
  protected-path gate itself at ADR-0030's three named weaknesses — deleting
  the `protected-paths` CI job, silencing the base-ref fallback warning, and
  treating a non-path marker token as scoped
  (`tests/harness/test_guard_probe.py::test_shipped_manifest_snippets_each_occur_once`
  pins the count at 54; `make guard-probe` proves red → green).
- `.github/workflows/scorecard.yml`, `.github/workflows/codeql.yml`,
  `SECURITY.md`; `nightly.yml` uploads the CycloneDX SBOM as an artifact.
  Both new workflows grant `security-events: write` at job level only
  (`tests/deploy/test_workflow_hardening.py::test_security_scanning_workflows_declare_minimal_write_permissions`);
  every third-party action is SHA-pinned and listed in the reviewed set.
- `deploy.yml` `verify` runs the offline half of CI's `lint` job
  (`validate-config`, `lint`, `format-check`, `frontmatter`, `typecheck`,
  `lint-imports`) before the test gate, so a tag or manual dispatch cannot ship
  a tree CI never linted (`tests/deploy/test_deploy_contract.py::test_deploy_job_is_gated_by_the_verify_job`).
- `deploy/service.yaml` + `deploy/environments.yaml`: hardened posture as a
  manifest contract — `MANGOMAS_WORKFLOW__ALLOW_INLINE_DEFINITION=false`
  (`dev` alone keeps `true`), `MANGOMAS_REPAIR__ORACLE_ISOLATION=required`,
  non-empty `MANGOMAS_LLM__ALLOWED_MODELS` / `PROVIDER_ALLOWLIST`
  (`tests/deploy/test_env_profiles_hardened.py`). Library defaults are
  unchanged (ADR-0033).
- `.github/PULL_REQUEST_TEMPLATE.md` gains a "Protected paths" section: the
  scoped trailer form, merge-commit rule, and why a bare `BREAKING-CHANGE:
  none` is an *unscoped* blanket approval (`tests/tooling/test_pr_template.py`).

### Changed — Stale "Enforced by" prose made true (ADR-0033)

- `AGENTS.md` File Ownership footnote now names the CI gate
  (`scripts/check_protected_paths.py`) as the enforcement and the PreToolUse
  hook as advisory; `ci.yml` comments say the 98 % floor and no longer count
  probe entries; `docs/eval/harness.md` describes `EmbeddingScorer`'s real
  provider resolution; `docs/tooling/claude-code-ecosystem.md` lists
  `claude-mem` as per-contributor only.

### Added — Pluggable repair-loop oracle isolation backends and `MANGOMAS_REPAIR__*` settings (spec-0044 / ADR-0040)

- `src/mangomas/config/repair.py` (`Settings.repair`, `MANGOMAS_REPAIR__*`):
  `oracle_isolation` (`none` \| `required`), `oracle_backend` (`auto` \|
  `docker` \| `wsl`), `oracle_image` (`mangomas:oracle`),
  `oracle_timeout_seconds` (`60.0`), `oracle_memory_limit` (`512m`),
  `oracle_pids_limit` (`128`), `oracle_probe_timeout_seconds` (`5.0`),
  `wsl_distro` (`Ubuntu`), and `wsl_python` (`/usr/bin/python3`).
- `src/mangomas/harness/isolation/` + `src/mangomas/composition/repair.py`:
  `@runtime_checkable OracleIsolationBackend` protocol, `isolation_registry`,
  `NoIsolationBackend` (default, logs `repair_oracle_unisolated` at `WARNING`),
  `DockerIsolationBackend` (`--network none`, `--read-only`, read-only `/work`
  staging bind, `--tmpfs /tmp:rw,noexec,nosuid,size=64m`, `--cap-drop ALL`,
  `--security-opt no-new-privileges`, `--pids-limit`, `--memory`, and
  container kill-on-timeout), `WslBwrapIsolationBackend` (`wsl -d <distro> --
  bwrap --unshare-all --die-with-parent`, read-only system binds, `--tmpfs /tmp`,
  read-only `/work` staging bind, `--clearenv`), and `build_oracle_isolation`,
  which fails closed with `ConfigError` when `oracle_isolation="required"` and
  no isolating backend is available.
- `Makefile`: `ORACLE_IMAGE ?= mangomas:oracle`, `make oracle-image`
  (`docker build --build-arg MANGOMAS_EXTRAS=dev`),
  `make oracle-isolation-docker` (`RUN_DOCKER_ISOLATION=1`), and
  `make oracle-isolation-wsl` (`RUN_WSL_ISOLATION=1`).
- `scripts/guard_probe_manifest.json`: adds `MUT-ISO-01..05` (51 manifest
  entries total).
- PR #121 review follow-ups: `build_oracle_isolation()` with no argument reads
  `get_settings().repair` (it previously ignored `MANGOMAS_REPAIR__*`); new
  `run_repair_oracle` applies `ORACLE_TIMEOUT_SECONDS` together with the backend
  (the setting was previously never consumed); both timeout fields reject
  `inf`/`NaN`; isolating backends set a sandbox-local `PYTHONPATH`
  (`/work/src:/work`) instead of dropping it; and a timed-out container is
  reported killed only after `docker ps` confirms it is gone (bounded retries,
  `repair_oracle_timeout_kill_failed` otherwise).

### Added — Reproducible `.venv-gpu` bootstrap and Windows TLS inspection runbook (ENV-1)

- `scripts/bootstrap_gpu_env.py` (`make venv-gpu`, `PYTHON_GPU ?= .venv-gpu/Scripts/python.exe`):
  exports Windows `ROOT` and `CA` X.509 certificates to a deduplicated PEM
  bundle (`%LOCALAPPDATA%\mangomas\ca-bundle.pem`), wires `SSL_CERT_FILE`,
  `REQUESTS_CA_BUNDLE`, `PIP_CERT`, and `--use-feature=truststore` into every
  bootstrap `pip` step, installs `-e ".[dev,embeddings-local,rag]"` and
  `-e ./mango-integration-contracts`, and installs `torch==2.14.1+cu130` last
  followed by `pip check` and a CUDA device-count check. Tested at 100 %
  coverage by `tests/test_bootstrap_gpu_env.py` (added to `SCRIPTS_TESTS`).
- `docs/tooling/env1-tls-inspection-runbook.md`: documents diagnosis and
  machine-wide remediation (`SSL_CERT_FILE`, `REQUESTS_CA_BUNDLE`,
  `NODE_EXTRA_CA_CERTS` for Context7/MCP, `CLOUDSDK_CORE_CUSTOM_CA_CERTS_FILE`
  for `gcloud`) and closes `ENV-1` in `docs/testing/rca-20261106.md`.
- The exporter keeps only roots Windows trusts for TLS server authentication
  (PEM cannot carry purpose restrictions), writes no empty bundle, and
  `--export-ca-only` exits `1` when nothing was exported (PR #120 review).

### Fixed — PR #119 review and CI follow-ups to the harness sandbox (spec-0043)

- `mangomas.harness.repair_sandbox`:
  - Windows drive paths (`C:\…`, `C:/…`, drive-relative `C:file`) are refused
    as absolute on every host OS (`PureWindowsPath`), fixing the Linux CI
    failure where they fell through to the traversal branch.
  - Reserved DOS device names are refused in every path component
    (`drafts/NUL`, `src/CON.txt`, `com1 .py`), not only the first.
  - Promotion refuses any `.git` / `.claude` / `.venv` / `venv` component,
    including a bare `.git` gitdir-pointer file and nested submodule `.git`.
  - After the oracle exits 0 the staged path and the promotion target are
    re-validated (links planted by the oracle are refused), the exact hashed
    bytes are promoted, and the target is opened with `O_NOFOLLOW` where the
    OS provides it. Windows junctions are refused on Python 3.12+.
- `mangomas.harness.tool_policy.validate_tool_arguments`: a schema with
  `additionalProperties: false` and no `properties` now rejects every argument
  instead of skipping validation.
- `PreToolUse` destructive-`Bash` gate: matching moved to the stdlib-only
  `scripts/_destructive_bash.py`, which tokenizes the command and inspects
  options position-independently, so reordered flags (`rm build -rf`,
  `git push origin main --force`, `git reset HEAD --hard`), Git global options
  (`git -C repo reset --hard`), `+refspec` force-pushes, wrappers, and nested
  `bash -c` / `pwsh -Command` / `cmd /c` payloads are denied.
- `tests/test_execution_bypass_inventory.py`: detects `Path.open("a")`
  (mode-first) and directly imported `rmtree`/`remove`/`system` aliases;
  allowlists the cognitive JSONL sink append; the mutation test now scans an
  injected temporary tree instead of asserting an absent site stays absent.

### Added — Enterprise documentation and architecture updates for the harness sandbox (spec-0043)

- `docs/architecture/c3-component.md`: added `tool_policy.py` (Ring 1) and
  `repair_sandbox.py` (Ring 2) components to the C4 diagram, and updated
  `lint_agent_frontmatter.py` to note the destructive-`Bash` hard-`deny` branch.
- `docs/architecture/c4-code.md`: added §6.3 documenting the runtime
  `ToolEffects` fail-closed policy and repair-loop staging/promotion
  containment contract.
- `README.md`: added a "Runtime tool-execution and repair-loop policy"
  paragraph describing Ring 1 and Ring 2.
- `NEXT_STEPS.md`: added an "Origin-delta AQA and harness sandbox hardening
  (2026-11-06)" overlay summarising spec-0042, spec-0043 / ADR-0039, and the
  peer-review hardening follow-ups.

### Fixed — Peer-review hardening follow-ups to the harness sandbox (spec-0043)

- `mangomas.harness.repair_sandbox`:
  - Oracle env scrub now strips all `MANGOMAS_` keys except an explicit
    allowlist, plus any key ending in `_API_KEY` / `_TOKEN` / `_SECRET` /
    `_PASSWORD` / `_PRIVATE_KEY` (case-insensitive on Windows).
  - `timeout_seconds` must be positive *and* finite (`math.isfinite`), blocking
    `NaN` and `inf` from bypassing the timeout bound.
  - Rejects NTFS alternate data streams (`file.py:stream`), DOS device names
    (`NUL`, `CON`, `COM1`, `LPT1`), case-insensitive forbidden filenames
    (`.ENV.production`), and null bytes in staging/promotion paths.
  - Detects a staged candidate file modified by the oracle subprocess before
    promotion via SHA-256 pre/post hash.
  - Adds audit `logger.info` on promotion and `logger.debug` on env scrub.
  - Renames `validate_promotion_target(allowed_Paths=...)` to
    `allowed_paths` (PEP 8 `N803`).
- `mangomas.harness.tool_policy`: argument string-length validation now
  recurses into nested mappings and lists, and `null` is an explicit
  JSON-Schema type.
- `tests/test_execution_bypass_inventory.py`: removed the vacuous duplicate
  `test_agents_and_core_have_no_unallowlisted_writes`; added a mutation-proof
  `test_scan_detects_unallowlisted_write_and_spawn`.
- `.claude/skills/mango-harness/SKILL.md`: scoped the "never `deny`" rule to
  protected-path advisories (destructive-`Bash` hard-deny is owned by
  `mango-sandbox` Ring 3).
- `make guard-probe` replays all 44 entries (39 → 44) with
  `MUT-SBX-06..10`.

### Added — Harness tool-execution policy, repair-loop sandbox, and destructive-Bash gate (spec-0043 / ADR-0039)

- **Ring 1 — In-product LLM tool policy (`src/mangomas/harness/tool_policy.py`)**:
  `ToolAgent._dispatch_tool` now enforces `enforce_tool_invocation_policy`,
  refusing any tool whose `ToolSpec.effects` is not `ToolEffects.READ_ONLY`
  unless explicitly granted in `ToolAgent(allowed_mutating_tools=...)`, and
  validating `tool_call.arguments` against `ToolSpec.parameters_schema`
  (argument count, string length, required keys, `additionalProperties: False`,
  and JSON-Schema primitive types) before `tool.execute` runs.
  `tests/test_execution_bypass_inventory.py` now scans `agents`, `core`,
  `cognitive`, `rag`, `workflow`, and `eval` for `subprocess`, `asyncio`
  subprocesses, `os.startfile`, `shutil.rmtree`, `Path.unlink`, `ctypes`, and
  `winreg`.
- **Ring 2 — Automated LLM coding sandbox (`src/mangomas/harness/repair_sandbox.py`)**:
  `validate_loopback_llm_url`, `stage_candidate_file`,
  `validate_promotion_target`, `build_scrubbed_oracle_env`, and
  `run_oracle_and_promote` enforce loopback-only LLM endpoints, canonical
  relative staging paths without `..` or symlinks, allowlisted non-protected
  promotion targets, and timeout-bounded scrubbed oracle execution before a
  candidate file is promoted.
- **Ring 3 — Coding-agent & hook harness (`.claude/settings.json`, `scripts/lint_agent_frontmatter.py`)**:
  `PreToolUse` now emits `permissionDecision: "deny"` on host-destructive
  `Bash` commands (`rm -rf`/`-fr`, `Remove-Item -Recurse`, `del /s`,
  `git reset --hard`, `git clean -f`, `git push --force`,
  `git diff/log/show --output=`, `guard_probe.py --manifest=`) while keeping
  protected-path mentions on `"ask"`. `EXPECTED_ALLOW_RULES` and
  `BASH_CAPABLE_AGENT_SLUGS` are pinned by set equality, corpus markdown is
  scanned against rogue bypass instructions, and `.claude/skills/mango-sandbox/SKILL.md`
  documents the three rings. `make guard-probe` replays all five guards as
  `MUT-SBX-01..05` (39 manifest entries).

### Fixed — Origin-delta AQA for #111 + #115 (spec-0042)

- `SQLiteRepository.__init__` (`src/mangomas/adapters/storage/sqlite.py`) and
  `SqliteResultsSink.__init__` (`src/mangomas/eval/sinks/sqlite_results.py`)
  now translate `ValueError` from `path_from_sqlite_url` (including #115's
  `sqlite:///` empty-path rejection and malformed IPv6 netlocs) into
  `ConfigError` with a truncated detail (`D-1`, `D-2` in
  `docs/testing/rca-20261106.md`). Previously, setting
  `MANGOMAS_DB__URL=sqlite:///` or
  `MANGOMAS_EVAL__SINK_OPTIONS='{"sqlite_results":{"db_path":"sqlite:///"}}'`
  escaped `build_or_exit` / `_build_sinks` as an unhandled `ValueError`
  traceback (exit 1) instead of `EXIT_CONFIG_ERROR` (exit 2).
- `tests/regression/test_aqa_20261106_defects.py` adds 17 hermetic regression
  guards (16 red on the pre-fix tree, 17 green after fix); `make guard-probe`
  replays both fixes as `MUT-AQA-1106-01` and `MUT-AQA-1106-02` (46 manifest
  entries total, with the 10 `MUT-SBX-*` entries from spec-0043).

### Fixed — review follow-ups to the reflection PRs (#111)

- `path_from_sqlite_url("sqlite:///")` now raises the documented
  `ValueError` (`Empty sqlite URL path`) instead of returning `""`.
  `sqlite3.connect("")` does not fail — it opens a private temporary
  database discarded on close — so a misconfigured `MANGOMAS_DB__URL`
  silently lost every turn. The check moved to after the leading slash is
  stripped, where the emptiness actually appears.
- `ci.yml` cancels superseded runs for `pull_request` events only
  (`cancel-in-progress: ${{ github.event_name == 'pull_request' }}`); two
  quick trunk merges no longer cancel the first merge commit's run and the
  Codecov base report with it.
  `test_a_push_triggered_workflow_never_cancels_a_push_run` pins it;
  `make guard-probe` replays it as `MUT-CI-04`.
- `dependabot.yml` excludes `ruff`/`mypy` (pip) and their pre-commit hook
  revs from the minor/patch groups: their other half lives in another
  ecosystem, so a grouped bump always failed pin parity and blocked every
  other package in the group.
- `deploy.yml`'s concurrency comment no longer claims every push queues: a
  running deploy is never cancelled, but a newer push replaces a waiting one.

### Changed — CI/CD hygiene (engineering-health reflection, PR 1)

- `ci.yml`'s `push` trigger names the trunk branches only, the same
  registry-derived list as its `pull_request` trigger, so a commit on a PR
  branch runs the pipeline once instead of twice (push + pull_request).
  `tests/deploy/test_ci_make_parity.py::test_push_trigger_targets_the_same_environment_branches`
  pins the two lists equal.
- Every workflow declares a `concurrency` group keyed on `github.ref` with
  `cancel-in-progress: true`, except `deploy.yml`, which queues rather than
  cancels (a half-applied deploy must finish). Every job declares a bounded
  `timeout-minutes` (18 of 20 inherited GitHub's 360-minute default).
  `tests/deploy/test_workflow_hardening.py` asserts presence, the 60-minute
  ceiling, and that `deploy.yml` is the one exception; `make guard-probe`
  replays all three as `MUT-CI-01..03`.
- `.github/dependabot.yml` groups minor/patch bumps per ecosystem (one PR a
  month each instead of one per package); majors stay ungrouped. The
  lock-stepped pairs (`ruff`/`mypy` ↔ pre-commit revs, `coverage` ↔
  `pytest-cov`) are recorded beside the config. First-party pins bumped in
  the same PR: `actions/cache@v6`, `actions/upload-artifact@v7`.
- `CONTRIBUTING.md` records the action-pin policy (third-party by SHA,
  first-party `actions/*` by tag) that `test_workflow_hardening.py` was
  already enforcing.

### Changed — Coverage honesty: close the gap, ratchet the floors (engineering-health reflection, PR 2)

- A full `--cov-branch` run measured 99.66 % against a 95 % global floor and
  `adapters` at 98.28 % against 85 %. The 9 missed statements and 16 partial
  branches are now covered by tests (`tests/test_vertex_unit.py`,
  `tests/test_memory.py`, `tests/adapters/vector/test_chroma.py`,
  `tests/agents/test_discovery.py`, `tests/test_summarize.py`,
  `tests/test_middleware.py`, `tests/cognitive/test_producer_edges.py`,
  `tests/test_storage_url_properties.py`); the one provably unreachable
  branch (`rag/chunker.py`'s `while start < n` guard, always exited by the
  `break`) is removed rather than excused, as is the unreachable
  `Empty sqlite URL path` guard in `adapters/storage/_url.py` (`urlparse`
  always yields at least `/`; `sqlite:///` resolves to `""`, documented).
- The eight `# pragma: no cover` sites marked "defensive"/"race" were all
  reachable and now have tests: the Postgres double-checked pool publish and
  raising `terminate()`, `_short_name` on a truncated path, a non-object
  JSONL row, an unparseable DSN host, the Vertex sync-iterable fallback, and
  `_error_status`'s foreign-exception fallback. New rule, enforced by
  `tests/test_check_coverage.py::test_every_non_type_checking_pragma_states_its_reason`:
  a pragma outside a `TYPE_CHECKING` guard must state its reason on the
  same line (`- requires <extra>`, `— platform-gated`).
- Floors ratcheted to the measured value in `scripts/check_coverage.py` and
  `pyproject.toml` addopts: global 95 → 98; `adapters` 85 → 98; `agents`,
  `api`, `rag`, `cognitive` 95 → 98; `composition`, `cli`, `config`,
  `telemetry`, `metrics`, `eval`, `workflow`, `harness` 95 → 100.
  `docs/testing/regression.md` mirrors the table
  (`test_regression_doc_floor_table_matches_the_script`); `make guard-probe`
  replays the global-floor ↔ addopts parity, the doc ↔ script parity and the
  pragma rule as `MUT-COV-01..03`.

### Added — Studio-contract AQA lane (spec-0041)

- `scripts/studio_consumer_probe.py` drives the HTTP contract MangoMas Studio
  consumes (ADR-0038) through the real app. Journeys: profile picker, invoke
  stamp, routing oracle, stream timeline plus `GET /history`, unknown-profile
  400 before any SSE header, workflow validate/run through a `concat`
  fan_out, the eval report viewer, CORS preflight and an allowed-hosts network
  guard. `make studio-probe-mock` runs it against the in-process
  `scripts/_openai_compat_stub.py` (no port, no network) and is a step of
  CI's `test` job. `make studio-probe` is the opt-in run against LM Studio.
- Live Scenario 13 (`tests/lmstudio/test_llm_profiles.py`) runs `draft`,
  `review` and `broken` profiles on one LM Studio server. The routing oracle
  is an unserved API version, because LM Studio answers an unknown model id
  from the loaded model.
- `make guard-probe` adds three probe mutations (`MUT-STUDIO-01..03`) to the
  spec-0040 replays (`MUT-0040-M01..M14`). The stream-path entry closes a gap
  the live suite cannot see. This branch had its own `MUT-PROF-*` copy of
  those fourteen, with different ids and snippet wording; it was dropped at
  merge. `test_shipped_manifest_snippets_each_occur_once` now rejects two
  entries that prove the same guard: same file, same selected test.
- The probe reports `SKIP` for a check live mode cannot observe (no live
  reply names its model) rather than a pass that could not fail; skips exit 0.
  It is split into `_studio_probe_model` / `_seams` / `_journeys` behind the
  entry point, validates `--timeout-seconds` and a live `--base-url` as config
  errors (exit 2), adds `--log-level`, and returns exit 1 on an unwritable
  report instead of a traceback. The stub answers a non-object JSON body with
  400.
- C4 C1/C2 name MangoMas Studio as the API's external consumer. C3 gains
  the `GET /llm/profiles` route and `_LLMProfileDispatchMixin` (spec-0040),
  and spells out `POST /workflows/validate`.
  `tests/tooling/test_architecture_docs.py` now requires every route in the
  OpenAPI snapshot to appear in a C3 diagram, with a non-vacuity twin test.
- `.gitleaks.toml` exempts the gitignored in-repo `.venv/`. Third-party test
  keys (testcontainers, pywin32) made the local `dir` pass red on every
  machine. The exact-set pin in `test_gitleaks_config.py` moves with it, and
  the real-binary planted-secret test still passes.
- `docs/testing/regression.md` lists all 14 LM Studio suites with the
  env vars each needs. The old table stopped at v0.3.1's seven.
- PR #107 review fixes, each with a test that failed against the previous code:
  - The CORS journey requires a 200 preflight as well as the echoed origin.
    Starlette echoes an allowed origin on a preflight it refuses for the
    method.
  - Live mode sets `NO_PROXY=*` for the run, so an `HTTP(S)_PROXY` or
    Windows-registry proxy cannot reach a peer the host audit never records.
  - A malformed `--base-url` authority or port is a config error (exit 2), not
    a traceback.
  - C3 route coverage matches whole route tokens, so `/healthz` no longer
    masks a missing `/health` (nor `/readyz` `/ready`, nor the invoke and
    stream paths `/agents`).
  - `MUT-STUDIO-01`/`02` gate on per-journey mock tests
    (`test_each_journey_passes_alone_in_mock_mode[invoke_stamp|run_timeline]`)
    rather than one whole-run test.
- Recorded, not built: D-11 (profile readiness), D-12 (streamed turns are
  stored without `llm_profile`; the probe pins it), D-13 (the stamp means
  "requested", not "served"), A5 (eval targets cannot select a profile).
  No runtime code changed.

### Added — LLM provider profiles (spec-0040 / ADR-0038)

- Named LLM provider profiles, built once at startup in the composition root
  and selected per run. `MANGOMAS_LLM_PROFILES__<NAME>__PROVIDER` / `MODEL`
  declare a profile (`LLMProfileSettings`; `Settings.llm_profiles`); the
  other fields inherit `MANGOMAS_LLM__*` when unset, except credentials,
  which inherit only for a same-provider profile.
  `composition/llm.py::build_llm_profiles` merges, resolves the profile's own
  `secret_ref`, and builds each client through `llm_registry` — so a profile
  may name a different provider than the base — into
  `ctx.extras["llm_profiles"]`, with a secret-free summary in
  `ctx.extras["llm_profile_info"]`. Profile clients close on `aclose()` with
  the override clients.
- Selection rides `AgentRequest.metadata["llm_profile"]` (no DTO change, no
  protected-path edit): `agents/_prompt.py::select_llm_profile` is the pure
  validator and `resolve_llm(ctx, agent_name, request=None)` applies the
  precedence profile > `MODEL_OVERRIDE` > `ctx.llm`, logging
  `llm_profile_shadows_override` when a profile shadows an override. The
  invoke, stream and `workflows/run` routes validate before dispatch, so an
  unknown name is a JSON 400 before any SSE header; `mangomas chat` and
  `mangomas workflow run` gain `--profile`.
- `MANGOMAS_LLM__PROVIDER_ALLOWLIST` (default `[]`): the first root-level
  `Settings` validator refuses, at parse, any profile or base provider not on
  the list, and any profile model outside `ALLOWED_MODELS`, naming the
  offender. `["lmstudio"]` is the local-only configuration.
- `_LLMProfileDispatchMixin` (first in both composition orchestrators'
  bases) pre-validates in `dispatch` and stamps
  `response.metadata["llm_profile"]` in its `_handle_step` override — before
  `_dispatch_once` persists the turn, so the stored row and the returned
  response agree. `_pipeline_pass` already forwards that metadata, so a
  profile carries across pipeline stages, and the workflow `fan_out`
  `concat` join now carries the run-scoped selector onto its synthesised
  response so a `sequence` step after the join stays on the profile. Streams
  carry it in the SSE `metadata` frame instead (the stored streamed turn is
  not stamped); the `harness.agent_invoke` span gains `llm.profile`. All
  only when a profile is selected — the default frames, rows and spans are
  byte-identical. `LLM_PROFILE_METADATA_KEY` is defined in `config/llm.py`
  and re-exported from `agents/_prompt.py`.
- New `GET /llm/profiles` (under `require_auth`; `LLMProfilesResponse` /
  `LLMProfileSummary` in `api/models.py`): names, providers and models only.
  The OpenAPI snapshot grows by exactly that path and its two schemas.
- `tests/deploy/_settings_names.py` now derives the dict-valued settings
  groups (`AGENTS`, `LLM_PROFILES`) from the annotations instead of naming
  `AGENTS` by hand, so the per-profile rows pass the env-contract in both
  directions; `_(required)_` is accepted as a Default cell.
- Docs: `specs/0040-llm-provider-profiles.md`,
  `docs/adr/0038-studio-two-plane-consumer.md` (Studio is a two-plane
  consumer: no execution through MangoMAS, no approval inbox in v1, profiles
  not headers), and
  `docs/plans/20261031T000000Z-studio-two-plane-delivery-plan.md` with the
  corrected branch finding (a legacy `main` exists; `dev`/`qa` do not).

### Added

- `make guard-probe` / `scripts/guard_probe.py` (spec-0033): a manifest-driven
  falsifiability probe. Each entry mutates one guard, requires that guard to
  fail, restores the original bytes, and requires the guard to pass. It
  refuses a dirty tree unless `--allow-dirty` is passed, and it is not part
  of `make gate`. The manifest also carries the fourteen spec-0040 LLM-profile
  proofs (`MUT-0040-M01` … `M14`, numbered as in PR #104), so those guards are
  re-proven on every PR rather than once in a PR body.
- `mangomas.utils.regex_flags`: the shared `ignorecase` / `multiline` /
  `dotall` resolver used by the eval `regex_match` scorer and workflow
  predicates.
- `adapters/llm/vertex/` is split into `_sdk.py`, `_messages.py`, and
  `_client.py`. `workflow/predicate/` is split into `_spec.py`,
  `_json_field.py`, and `_client.py`. Both stay behind their package facades.
- Skills `mango-aqa` and `mango-repair-loop`. The skill corpus is 23; the
  agent corpus stays 27.

### Fixed — CLI errors print one line instead of a traceback

- `mangomas chat`, `history`, `rag ingest` and `rag query` let a typed runtime
  error escape as a traceback; an unreachable LM Studio printed a full
  `LLMUnavailable` stack. They now share `cli/_runtime.py::run_or_exit` with
  `workflow run` and `eval`: one line, `<Command> failed: <message> (<detail>)`,
  and exit 1.
- A missing optional extra (`vertex`, `rag`, `embeddings-local`) raised
  `ImportError` inside the orchestrator build and crashed with exit 1.
  `build_or_exit` now prints `Missing optional dependency: <install hint>` and
  exits 2, the config exit code.
- Locked in by `tests/test_cli_runtime.py` (the `run_or_exit` and
  missing-extra tests), `tests/test_cli.py::test_chat_maps_an_unreachable_llm_to_a_one_line_runtime_error`
  and `tests/test_cli_rag.py::test_rag_ingest_maps_an_embedding_failure_to_a_runtime_error`.
  `FakeLLM` gains `raise_on_complete`.

### Changed — README accuracy and onboarding

- `README.md` adds Prerequisites, Built-in agents, Troubleshooting and a
  sample session, and corrects statements the code contradicted. The Vertex
  `MODEL`/`PROJECT_ID` table now matches the code. Workflow "default-OFF" now
  says that `POST /workflows/run` runs inline graphs unless
  `MANGOMAS_WORKFLOW__ALLOW_INLINE_DEFINITION=false`. The SSE envelope now
  shows the `metadata` frame. The tool agent is named `tool`. Runtime harness
  tracing is split from the contributor tooling. AGENTS.md and CONTRIBUTING.md
  get matching one-line fixes. The adjudication is recorded in
  `docs/analysis/20261031-readme-peer-review-adjudication.md`. The edits stay
  within `tests/tooling/test_doc_links.py` and
  `tests/tooling/test_corpus_contract.py`.

### Fixed — origin-delta AQA on a CUDA + LM Studio workstation (spec-0039)

- `ToolAgent` with no tool registry (the shipped default) rejected any fenced
  JSON reply as a botched tool call, so the shipped `plan-execute-review`
  graph failed whenever the tool hop echoed the planner's plan. Without a
  registry no tool contract is sent, so such a block is now content. A
  configured registry still rejects it, and a valid tool call with no
  registry still raises `ToolNotFound`.
- The LM Studio chat and embedding adapters map a `RecursionError` from a
  pathologically nested 2xx body to their typed malformed-response error
  (502) instead of an untyped 500. One malformed SSE chunk (`"delta": null`,
  a string `delta`, or a nested chunk) is now skipped instead of aborting the
  stream.
- An invalid `MANGOMAS_*` value now fails every CLI command with
  `EXIT_CONFIG_ERROR` (2) and names the variable, instead of printing a
  pydantic traceback that echoed the offending value (`SettingsErrorGroup`).
- Live LM Studio suite: the default per-step budget is now the adapter budget
  (240 s) rather than the 30 s production default it wrapped, so scenarios no
  longer time out on the step for any model slower than 30 s (spec-0029 R2.5).
- `tests/test_auth.py` passes all-bytes header mappings, so `mypy --strict`
  stays clean when `httpx2` arrives through the `embeddings-local` extra.

### Added — CUDA placement gate (spec-0039)

- `make gpu` / `RUN_GPU=1` / `@pytest.mark.gpu`:
  `tests/rag/test_device_resolution_gpu.py` asserts that auto-detect lands on
  CUDA, and that every visible device index loads there with CPU ranking
  parity. With the gate set and no CUDA device, it fails rather than skips.
  The suite is listed in `HOSTED_RUNNER_INFEASIBLE`.
- `tests/regression/test_aqa_20261029_defects.py`: mutation-proven guards for
  the six defects above (register: `docs/testing/rca-20261029.md`).

### Fixed — the reference manifest carries what its providers need (spec-0038, P0-B)

- `deploy/service.yaml` selected Vertex, Cloud SQL Postgres and Secret
  Manager without their settings: no `MANGOMAS_DB__URL` (so `DBSettings.url`
  kept the SQLite default inside a Cloud Run container), no
  `MANGOMAS_LLM__PROJECT_ID` / `MANGOMAS_LLM__MODEL` (Vertex would be asked
  for `local-model`), and no `MANGOMAS_SECRETS__PROJECT_ID` (the gcp secrets
  provider raises `ConfigError` at build time). The DSN is a `secretKeyRef`
  (`mangomas-db-url`, re-pointed per environment); the project id and model
  are `${PROJECT_ID}` / `${LLM_MODEL}` render placeholders that every overlay
  restates and `deploy.yml` fills (`LLM_MODEL` from the new `VERTEX_MODEL`
  repository variable; `DEPLOY_RENDER_ENV_VARS` names both).
- New `tests/deploy/test_manifest_provider_contract.py` over every rendered
  environment: each env name resolves to a `Settings` field, each selected
  provider's extra is in the image (Dockerfile `ARG` expanded through
  pyproject's meta-extras) and its required settings are present, secret-shaped
  settings are never literals, no `${` survives a render, auth and
  backpressure are on, non-production environments use their own API-token
  secret ref, and `IMAGE_SMOKE_IMPORTS` covers every selected provider's SDK.
  The rows live in `tests/constants/deploy.py::PROVIDER_REQUIREMENTS`; the
  settings-name walk moved to `tests/deploy/_settings_names.py` (shared with
  the `.env.example` contract) and the extras closure to
  `tests/deploy/_pyproject.py`. Eight mutation proofs recorded in the PR.
- Two defects the safe defaults would have exposed (Copilot review on PR
  #101): `ConcurrencyLimitMiddleware` now takes `exempt_paths` and `create_app`
  passes `mangomas.api.health.PROBE_PATHS` (`/healthz`, `/health`, `/readyz`,
  `/ready`, the one constant the system router also mounts), so a saturated
  Cloud Run instance still answers its liveness probe instead of being
  restarted mid-request (the platform does not route probes through
  `containerConcurrency`); and `composition/storage.py` logs the Postgres
  DSN's **host only** (`dsn_host`, moved to `adapters/storage/_url.py` and
  shared with the adapter) — the previous `{"url": cfg.url}` DEBUG record
  would have forwarded the password-bearing Secret Manager DSN to Cloud
  Logging on every dev startup. Both regression tests mutation-proved.
- CI builds the production image: new `docker-smoke` job (`make docker-smoke`
  = `docker-build` + an in-image `python -c "import <every selected SDK>;
  from mangomas.api.app import create_app"`, `timeout-minutes: 20`). Until now
  the one artefact that reaches production was never built by CI.

### Changed — reference manifest safe defaults (spec-0038, P0-B)

- `deploy/service.yaml` now ships `MANGOMAS_AUTH__ENABLED=true` with
  `MANGOMAS_AUTH__SECRET_REF=mangomas-api-token` (`-dev` / `-qa` per
  environment; the gcp secrets provider resolves it),
  `MANGOMAS_API__MAX_BODY_BYTES=1048576` and
  `MANGOMAS_API__MAX_CONCURRENT_REQUESTS=80` (equal to `containerConcurrency`
  so the app never refuses what Cloud Run routes). A copied manifest no
  longer yields an open, unbounded service. **Admin before the next deploy:**
  the `VERTEX_MODEL` repository variable and the `mangomas-db-url[-dev|-qa]`
  / `mangomas-api-token[-dev|-qa]` Secret Manager secrets.
- `test_production_render_is_the_base_manifest` now expects the base plus the
  image *and the filled placeholders* (derived from the manifest, not listed).

### Fixed — production image installs the cloud extras it needs (spec-0038, P0-A)

- `Dockerfile` installs `mangomas[cloud]` by default (`ARG MANGOMAS_EXTRAS=cloud`;
  `--build-arg MANGOMAS_EXTRAS=` for the former slim image). The reference
  manifest selects Vertex, Cloud SQL Postgres, Secret Manager and Cloud Trace,
  every one of which lazy-imports its SDK — so the image built, booted, and
  failed on the first request. Dependabot now also watches the base image
  (`docker` ecosystem).
- `requirements.lock` pins the `cloud` closure too (32 → 68 pins, no existing
  pin moved): the image's `-c` install, `make pip-audit -r` and the freshness
  contract now cover the cloud SDKs with no new plumbing.
- `make lock` (additive: compiles with the current lock as `-c`, so base pins
  never move as a side effect) and `make lock-upgrade` (every pin may move)
  replace the hand-typed `pip-compile` command in the lock's header, which
  silently dropped the header itself (`--no-header`) and wrongly claimed
  Dependabot refreshes the file. Both refuse to run off Python 3.11 (the
  image's interpreter), prepend the tracked `requirements.lock.header`, strip
  the self-referential `mangomas @ file://…` line the `cloud` meta-extra makes
  pip-compile emit, and produce a fixed point — `make lock && git diff --exit-code`
  proves freshness in one run.
- New extra `gcp-monitoring` for `opentelemetry-exporter-gcp-monitoring`,
  which has only ever shipped alpha releases on PyPI (a `>=1.6` floor cannot
  resolve); it is deliberately **not** part of `cloud`, and the runtime
  install hint names it. Previously the package was in no extra at all.
- Contracts (`tests/deploy/`): every distribution `mangomas[cloud]` installs is
  pinned (meta-extra expanded through pyproject's own self-references); the
  lock begins with the tracked header and never names the project; the
  Dockerfile's extras default is `cloud` and the install line expands it;
  `LOCK_EXTRAS` covers the image's extras; `lock` keeps `-c`, `lock-upgrade`
  omits it, both pin pip-tools and guard the Python minor against the
  Dockerfile base tag. Each guard was mutation-proved. New shared reader
  `tests/deploy/_dockerfile.py`.

### Fixed — branch audit, Tier A: eval harness and adapter boundaries

- `llm_judge` rejects a non-finite judge score (`NaN`/`Infinity` parse as
  valid JSON and clamped to `1.0` → `passed=True`); the threshold and
  regression gates now **fail** on a non-finite `mean_score` / drop instead of
  silently passing (every comparison against `NaN` is `False`).
- `report_payload` serialises non-finite floats as `null`, so `json_file` /
  `webhook` artefacts stay RFC 8259 JSON when a plugin scorer returns `NaN`.
- `sqlite_results` wraps directory creation, connect and metadata
  serialisation in the same typed `PersistenceError` boundary (connection
  released on every path); `webhook` logs scheme + host only and raises a
  typed `PersistenceError` without echoing the URL (Slack/Teams URLs carry
  the secret in the path); the Langfuse sink's `flush()` failure no longer
  masks the publish error.
- Scorer/sink boolean options go through `require_bool`: the string `"false"`
  now means false (`bool("false")` was `True`); `regex_match` rejects a
  non-list `flags` option at factory time; `timeout_seconds` and `threshold`
  options are validated as numbers.
- `load_baseline` / `load_jsonl` raise typed `ConfigError` / `DatasetError`
  on non-dict rows and undecodable files; `mangomas eval` parses `--baseline`
  **before** the paid run (malformed → exit 2, zero LLM calls) and validates
  `--max-mean-score-drop` / `--max-pass-rate-drop` as unit floats.
- Typed errors at every adapter boundary (the `adapters/CLAUDE.md`
  invariant): LM Studio chat/embeddings decode the body inside the typed
  boundary (a proxy's HTML 200 is a `LMStudioError`, not an untyped 500) and
  refuse `null` content (previously returned the literal string `"None"`);
  LM Studio embeddings place rows by their OpenAI `index` and require exactly
  one vector per input; Vertex embeddings and the RAG pipeline refuse a short
  vector batch before any store write; the Vertex chat client maps a
  `.text` that raises (safety-blocked / no candidate) to `VertexError` and
  translates failures raised while draining a stream; Chroma failures become
  `PersistenceError`. New `mangomas.utils.exc.truncated_exc_detail` replaces
  eight hand-copied `f"{type(exc).__name__}: {exc}"[:limit]` spellings.
- `MANGOMAS_API__MAX_CONCURRENT_REQUESTS` now covers streaming responses:
  `ConcurrencyLimitMiddleware` is pure ASGI, so the slot is held until the
  last body chunk, an exception or the client's disconnect. Under
  `BaseHTTPMiddleware` the slot was released at `http.response.start`, i.e.
  once the headers were out, so `/agents/{name}/stream` bodies — the
  requests the limit exists for — never counted. Constructor, envelope and
  log fields are unchanged.
- API auth strips the **expected** token like the presented one: a secret
  stored with a trailing newline (the shape Secret Manager payloads and
  `echo`-written files routinely have) used to reject every request with 401.
  An all-whitespace secret still fails closed and logs.
- CLI: every command builds the orchestrator through `_runtime.build_or_exit`,
  so a bad `MANGOMAS_*` value, an unknown provider or an unresolved secret
  exits with the documented config code (2) and a one-line message instead of
  a traceback (`chat`, `agents`, `history`, `rag` were unguarded);
  `history --limit` is bounded to `[1, MANGOMAS_API__HISTORY_MAX_LIMIT]` like
  the API's `?limit=` (`-1` reached SQLite as `LIMIT -1` and dumped every
  turn); `agents` runs the logging bootstrap like its siblings.
- `scripts/harness_config_audit.py` defers its `mangomas.harness` import as
  its docstring promised, so the `ConfigChange` hook degrades to "allow" in
  an interpreter where `mangomas` is absent instead of crashing the session.
- `configure_telemetry` builds the span exporter **before** re-forcing root
  logging: a failed exporter (`gcp` without the extra, an unknown token) left
  logging re-forced with `configured` still `False`, so the next lazy
  `get_tracer()` re-ran the bootstrap with defaults and silently undid
  `--verbose` / `MANGOMAS_LOG__FORMAT=json`. Failing first leaves logging
  exactly as it was.

### Added — A2A interoperability decision record (ADR-0037)

- `specs/0037-a2a-interop.md` and `docs/adr/0037-a2a-boundary-adapter.md`
  record where and how the Agent2Agent protocol (A2A v1.0.1, `a2a-sdk` 1.2.x)
  fits: an **opt-in, default-off boundary adapter** — an SDK-backed server
  façade over the existing `Orchestrator` plus a `RemoteA2AAgent` registered
  under an operator-chosen name — with no change to any `core/` contract.
  v1 scope excludes push notifications and `input-required`; task ownership
  is stated honestly as `(tenant, "shared")` until per-principal auth exists.
- Research basis: the A2A spec and Python SDK (via Context7), twelve arXiv
  papers (incl. A2ABreak 2609.10871, agent-name-collision 2609.27624, the
  York MCP-vs-A2A study 2607.23884) and an independent code-level review.
- **No runtime change.** Implementation is gated by the spec's go / no-go
  gate; the reliability plan's "revisit after C4" deferral stands. ADR-0001's
  swap matrix gains an `Interop` row pointing at ADR-0037.

### Changed — instruction corpus (branch audit, Tier A)

- `CLAUDE.md`'s skills table now lists `mango-composition-builder`,
  `mango-eval-runner` and `mango-workflow-generator`, and a corpus-contract
  test asserts every expected skill slug is mentioned there. Stale paths
  corrected: `workflow/predicate/` and `core/orchestrator/` are packages; the
  Hypothesis note no longer claims six import-guarded files or an optional
  dependency. `specs/0037-a2a-interop.md` R4 names the auth mechanism
  (router-forwarded `Depends(require_auth)` + `ServerCallContextBuilder`;
  `add_a2a_routes_to_fastapi` not used).

### Added — Hypothesis profiles and three property suites (branch audit, Tier A)

- `tests/conftest.py` registers `dev` (`deadline=None`) and `ci`
  (`deadline=None`, `derandomize=True`, `print_blob=True`) profiles, selected
  by `HYPOTHESIS_PROFILE` or the `CI` env var; `--hypothesis-profile` still
  wins. New suites state the invariants over arbitrary input for
  `compile_predicate` totality (with the `10**400` breaker as an `@example`),
  `adapters.storage._url.path_from_sqlite_url`, and the `sanitize_tenant` /
  `sanitize_inbound_correlation_id` wrappers.

### Added — `MANGOMAS_VECTOR__MAX_TOP_K` (branch audit, Tier A)

- New tunable (default `50`): a ceiling on any **per-call** retrieval depth.
  The `retrieve` tool lets the model choose `top_k` per call, so an
  LLM-chosen or prompt-injected depth of a million pulled the whole
  collection into the prompt; `true` passed `isinstance(int)` as depth 1.
  `Retriever.search` clamps every caller to `[1, max_top_k]` (debug-logged
  as `rag_top_k_clamped`), the tool treats a boolean `top_k` as absent, and
  `VectorSettings` rejects `max_top_k < 1` or `top_k > max_top_k` at parse.
  `Retriever(..., max_top_k=)` and `_build_rag_tools(..., max_top_k=)` are
  additive keywords with the config default.

### Changed — branch audit, Tier A: caller-supplied workflow definitions are inline-only

- `POST /workflows/run` and `/workflows/validate` no longer treat a
  per-request `definition` that is not inline JSON as a **server-side file
  path**: a remote client could make the server read any readable file and
  get the OS error (`[Errno 2] …`) or pydantic's `input_value=` fragment of
  its contents reflected in the 400 body. The response is now a static
  `workflow definition must be inline JSON` (400). Path loading is unchanged
  for the server-configured `MANGOMAS_WORKFLOW__DEFINITION` and for the CLI;
  `load_workflow` gains an additive `allow_path=True` keyword.
- `compile_predicate` closures are total against hostile JSON: an integer
  wider than a double, an integer literal past `sys.get_int_max_str_digits()`
  and a document nested past the recursion limit are "not accepted" rather
  than an exception out of the acceptance loop.

### Changed — console telemetry exporters write to stderr

- The `console` span and metric exporters now target `sys.stderr` instead of
  the SDK's `sys.stdout` default. Every CLI command shares the telemetry
  bootstrap, so span JSON used to interleave with `chat` replies and
  `history` JSON lines on stdout; diagnostics belong on stderr and stdout
  stays the command's result. Pipelines that scraped span JSON from stdout
  must read stderr instead.

### Changed — `scripts/run_workflow_e2e.py` exit code on a non-converging loop

- `MaxStepsExceeded` (the loop sentinel never emitted) now returns the
  runtime exit code (`1`) instead of `0`, so a CI step calling the script no
  longer passes on a failed run. The orchestrator is still released on every
  path.

### Changed — runtime lockfile security bump

- `requirements.lock`: `certifi` 2026.7.22 → 2026.10.23 (PYSEC-2026-4320) and
  `opentelemetry-api`/`-sdk` 1.44.0 → 1.45.1 with the matching
  `opentelemetry-semantic-conventions` 0.65b0 → 0.66b1 (CVE-2026-114603).
  Regenerated with the documented `pip-compile` command on Python 3.11 using
  targeted `--upgrade-package` flags; no other pin moves. Clears the
  `Dependency vulnerability audit` CI job. The `gcp` extra's
  `opentelemetry-exporter-gcp-trace` sits outside the lock and is unverified
  against 1.45.1 (gated by `RUN_GCP_TRACE=1`).

### Added — nightly security scans reach production (ADR-0036)

- `scripts/deploy_environment.py scan-refs` and the `make nightly-scan-refs`
  target:
  - Derive the environment branches from `deploy/environments.yaml` (branch
    triggers, then production's `ancestor_branch`).
  - Keep the ones that exist on the remote, logging each one skipped.
  - Emit them as a JSON list.
  - Off unless `NIGHTLY_SCAN_ENVIRONMENT_BRANCHES=true`: until then it emits
    `[""]`, the default branch only, so the nightly behaves exactly as before.
  - Fail loudly: a malformed flag, or "on" with no branch found, exits `2`.
- `nightly.yml`: a new `scan-refs` job feeds a matrix on `secret-scan` and
  `sbom-scan`, each checking out its branch with `fail-fast: false`. `notify`
  now also waits on `scan-refs`, so a resolution failure files the tracking
  issue. The functional suites stay single-branch.
- Tests:
  - Unit tests for `scan-refs`, including a real temporary git repo.
  - Nightly contract tests.
  - A push-only scoping assertion for the `MULTI_ENV_DEPLOY_ENABLED` guard
    (Copilot review on #88).
  - Regression D10.

### Changed — ADR-0036 hygiene and wiring pass

- **Deploy script hardening** (`scripts/deploy_environment.py`):
  - The overlay schema is fully closed. Env and secret keys must be valid
    variable names, Cloud Run's reserved names (`PORT`, `K_*`) are refused,
    and only `autoscaling.knative.dev/*` annotations may be overridden.
  - A release name that cannot be an image tag is refused at plan time instead
    of after the push.
  - The ambiguity check now runs before a requested environment is honoured.
  - The ancestry check uses the fully qualified `refs/remotes/<remote>/<branch>`.
  - Malformed manifests (null or duplicate env entries, null annotations) and
    unwritable outputs exit `2` instead of tracebacking.
  - YAML-coerced values get a "quote it" hint.
- **New `validate` subcommand.** `make deploy-validate` renders every
  environment offline and now runs inside `make validate-config` (CI lint job
  and `make gate`).
- **Deploy workflow:** prereleases never deploy; production matches
  `v<digit>…` tags only.
- **Ownership:** `mango-ci-dev` owns `scripts/deploy_environment.py` and the
  registry. New corpus guards check that every `scripts/` entry point has an
  owner (or a recorded reason) and that every `make` target and
  `scripts/`/`tests/` path a skill or agent cites exists.
- **New `mango-promote` skill:** dev → qa → main promotion, release tags,
  hotfix, back-merge, and a `/loop` recipe. `mango-deploy` gains an "add an
  environment" procedure; `mango-release` and `mango-harness` are updated for
  the branch model.
- **Tests:**
  - Shared `tests/deploy/_manifest.py`.
  - CI's PR branch list is derived from the registry.
  - New regression module `tests/regression/test_adr0036_deploy_defects.py` (D1–D9).
  - Spec-0035 added.
- **Docs and config:** C1 context and cloud-providers updated for
  per-environment deploy; CONTRIBUTING (branch rulesets and promotion),
  README, NEXT_STEPS (admin follow-ups), `tests/CLAUDE.md`; `.dockerignore`
  excludes the deploy tooling and `rendered-service.yaml`.

### Added — per-environment Cloud Run deploy (ADR-0036)

- `deploy/environments.yaml`: the environment registry — `dev` (push to `dev`
  → `mangomas-dev`), `qa` (push to `qa` → `mangomas-qa`) and `prod` (release
  tag `v*` reachable from `main` → `mangomas`), each an overlay on the
  unchanged `deploy/service.yaml`.
- `scripts/deploy_environment.py` (`plan` / `render`) and the
  `install-deploy-tools` / `deploy-plan` / `deploy-render` / `deploy-apply`
  Make targets. The closed overlay schema refuses unknown keys and plain values
  aimed at secrets; `plan` refuses a dispatch whose environment does not own
  the ref, and a release tag not on `main`. These catch mistakes — the GitHub
  Environment rules and WIF conditions are the security boundary
  (deploy/README.md, "Trust model"). Logs every step at `DEBUG` (or under
  `RUNNER_DEBUG=1`) and annotates failures on the run.
- `deploy.yml`: a `plan` job, a per-environment GitHub `environment:` and
  `concurrency` group, per-environment image repositories, content-addressed
  (git tree hash) tags reused only within an environment, and a manifest
  pinned to the image **digest**. Branch-push deploys stay off until the
  `MULTI_ENV_DEPLOY_ENABLED` repository variable is set.
- Non-production environments get their own runtime service account
  (`${PROJECT_ID}` placeholders filled at render time — no project is
  hard-coded) and their own secrets; `make deploy-apply` owns the apply step.
- `MANGOMAS_ENV` accepts `qa`.
- `tests/deploy/test_deploy_environments.py` covers registry↔workflow drift,
  the overlay allow-list, secret isolation and the production render.
  `tests/test_deploy_environment.py` covers the script at 100 %.
  `tests/deploy/_makefile.py` shares the Makefile reader.

**Backwards compatibility:** a published release still deploys `mangomas` from
`deploy/service.yaml` into the `mangomas` image repository with the default
runtime identity; the rendered production manifest differs from the base only
in the image (test-pinned). The manifest now references the image by digest
rather than by the release-name tag; the release name is still added as an
alias tag.

### Changed — environment branching, step 1 (ADR-0036)

- `ci.yml`'s `pull_request` trigger now covers `dev`, `qa` and `main` as well
  as `feat/initial-release` (kept for the rename window). The protected-path
  job's `BASE_BRANCH` resolves to the PR's target branch, else the default
  branch, instead of a hard-coded trunk name, so the gate survives the
  `feat/initial-release` → `dev` rename and judges promotions against their
  own base. Its steps read the value as a quoted shell variable rather than a
  `${{ }}` expression, so no branch name is spliced into script text.
  `tests/deploy/test_ci_make_parity.py` pins all three.

### Fixed — SDLC defect triage AQA (2026-10-01)

Six defects found and fixed during the `sdlc/defect-triage-aqa-20261001`
audit cycle:

- **D1** `tests/test_auth.py`: Six mypy `arg-type` errors from `httpx2`
  (Pydantic's fork) co-installed on system Python.  Resolved by extracting
  `_cast_response()` — a typed private helper that centralises the `cast()`
  declaration and its documenting docstring — while retaining intentional
  raw-byte headers that exercise ASGI wire-byte handling.
- **D2** `tests/test_agents_md_contract.py`: The governance gate incorrectly
  flagged `AGENTS.md` files inside nested git repos (e.g.
  `product-sdlc-antigravity/`).  Fixed by the `_nested_git_roots()` helper,
  which dynamically discovers sub-directories with their own `.git` and
  excludes them from the scan.  Zero hardcoded paths.
- **D3** `tests/regression/__init__.py`: Missing package marker added;
  consistent with all other test sub-packages.
- **D4** `tests/lmstudio/test_step_timeout.py`: Stale `list_turns == []`
  assertion updated to the ADR-0031 contract: `_FailureRecordingMixin`
  intentionally persists all dispatch failures — including `StepTimeout` — as
  error-status rows; the zero-row assertion was a pre-ADR-0031 false negative.
- **D5** `tests/lmstudio/conftest.py`: `make_lmstudio_settings` always built
  `LoopSettings()` with the 30 s hardcoded default when `loop=None`, making
  the E2E suite non-portable to slower models.  Fixed to honour
  `MANGOMAS_LOOP__STEP_TIMEOUT_SECONDS` when `loop=None`; an explicit `loop=`
  takes precedence; a malformed value raises a named `ValueError` (mirrors
  `resolve_live_timeout`).
- **D6** `tests/lmstudio/conftest.py`: The `lmstudio_model` fixture hardcoded
  fallback to `DEFAULT_LLM_MODEL` if `LMSTUDIO_MODEL` was unset, bypassing
  `MANGOMAS_LLM__MODEL`. This caused the CI/CD E2E suite to send requests
  with `"model": "local-model"`, triggering a `400 Bad Request` (and
  subsequent `502 Bad Gateway` test failure) from live LM Studio instances.
  Fixed by cascading `LMSTUDIO_MODEL_ENV` -> `LLM_MODEL_ENV` ->
  `DEFAULT_LLM_MODEL`.

### Added — AQA regression suite (2026-10-01)

- `tests/regression/test_aqa_20261001_defects.py`: 12 regression tests for
  D1–D6, including pytest collection guards and direct SQLite persistence
  checks; no live LLM is required.
- `tests/test_live_timeout_budgets.py`: Extended with four unit tests for the
  `make_lmstudio_settings` step-timeout env-read path (D5); pinned all three
  branches: env honoured, default fallback, explicit `loop=` takes precedence,
  malformed value raises named error.

### Added — per-directory instruction documents, each with a checkable claim

Three new `CLAUDE.md` files (`composition/`, `api/`, `adapters/`), joining the
two that already existed, each carrying a Mermaid map of its own directory, an
Owners table naming the `mango-*` agent and skill that own the surface, and the
boundaries an agent must not cross.

The entry bar is **one mechanically-checkable semantic claim per file**, not
"a directory exists". Five `agent.md` files were deleted from this tree once
for the recorded reason that "a file nothing loads cannot be kept honest", and
they died of claims that were *false rather than stale* — a fictional
`TurnRepository.save()`, an SSE format a client could not parse. Neither is a
path, so path checking would have caught neither.

- `composition/CLAUDE.md` tabulates provider registrations; the test imports
  `mangomas.composition` and asserts every documented name is really in that
  registry's `available()`.
- `api/CLAUDE.md` tabulates middleware **install order**; the test reads
  `create_app`'s `add_middleware` calls by AST and compares. Starlette wraps in
  reverse, so the order is load-bearing — backpressure installs first precisely
  so a 413 or 503 is still logged.
- `adapters/CLAUDE.md` tabulates each seam's Protocols; the test AST-parses
  each base module and requires the `@runtime_checkable` decorator.

`tests/tooling/test_directory_claude_md.py` adds the checks the predecessor
needed: **symbol resolution** (`Class.method` must exist — the
`TurnRepository.save()` case, where `save_turn` is the real name),
`## Verify` command resolution (every `make` target and pytest path must
exist), Mermaid nodes resolving to real modules, agent/skill slugs resolving,
and a prohibition on restating rules that a gate already enforces. All six
claims are mutation-proved in both directions.

`DIRECTORY_DOC_SECTION_HEADINGS` is a **second** vocabulary, deliberately:
widening the nine-member `AGENT_SECTION_HEADINGS` would have let an agent file
carry `## Map` or `## Verify` and defeated the guard whose own comment pins it
at "Nine, not seven". The two pre-existing files are inventoried and
path-checked but not reformatted to a contract written after them.

### Changed — root instruction pair: `AGENTS.md` + `CLAUDE.md` (ADR-0035)

Implements **PR F** of `docs/plans/20260916T214636Z-reliability-evidence-plan.md`.
The 720-line `CLAUDE.md` is split by a rule rather than by hand: a section whose
title names Claude Code itself stays, everything else is vendor-neutral.

- **`AGENTS.md` (503 lines)** — essential commands, architecture, key design
  rules, the `MANGOMAS_*` configuration tables, RAG, the eval harness, error
  types, testing conventions, the agent extension pattern, spec-driven
  development, multi-agent topologies, declarative workflow graphs and file
  ownership. In the format the Agentic AI Foundation stewards, so Codex, Cursor
  and Copilot read it directly.
- **`CLAUDE.md` (243 lines)** — Claude Code's own surfaces only (agent corpus,
  harness, skills, MCP servers), with `@AGENTS.md` as its literal first line.
- **The import is asserted to resolve** (`tests/test_agents_md_contract.py`),
  which PR F's named test did not do. A first line that merely *mentions*
  `AGENTS.md` while the file is missing or empty leaves every session reading a
  third of its instructions, silently. Five guards: first line exact, import
  resolves and is non-empty, each section on the correct side (by rule, not by
  heading list), no heading duplicated across the pair, and no nested
  `AGENTS.md` anywhere.
- **The env contract now reads the union** of the pair
  (`ROOT_INSTRUCTION_RELPATHS`), because `@AGENTS.md` means a session is told
  both. Reading either half alone would let a configuration row move across the
  split and vanish from a ~110-row contract while both files still looked
  healthy — which is exactly what happened on the first run, caught by the
  reverse-defaults guard added the commit before.
- **Per-directory instruction files stay named `CLAUDE.md`.** Measured: while a
  root `CLAUDE.md` exists — *including a one-line `@AGENTS.md` pointer* —
  Claude Code ignores every nested `AGENTS.md`. ADR-0035 carries the ten-probe
  matrix, its binary version and its expiry. `test_no_nested_agents_md_files`
  keeps it from being re-learned the hard way. The `agent.md` retirement is
  **not** reversed; `RETIRED_STRAY_AGENT_FILENAME` is untouched.

### Fixed — live doc defects and the guards that missed them (plan 2026-09-19)

Three stale claims in docs that agents read as current truth, all green under
the full suite until now, plus the guard repairs that make the class
mechanically catchable. Source:
`docs/analysis/20260919-agents-md-corpus-peer-review.md`; plan:
`docs/plans/20260919T213539Z-agents-md-corpus-plan.md`.

- **Vanished-module citations, by basename** (`tests/tooling/_corpus.py`,
  `tests/tooling/test_live_path_ledger.py`). The ledger substring-matched the
  full path (`src/mangomas/composition.py`), but live docs write the bare
  basename (`composition.py`), so both recorded ADR-0019 decompositions went
  unpoliced. `.github/copilot-instructions.md` named `config.py` as the home of
  `Settings` (it is `config/`, since `e2c177b`) and `docs/workflow/graphs.md`
  listed `composition.py` among unchanged current files. Basename *existence*
  is not the test — `tests/constants/config.py` exists, so that check passes on
  the wrong citation; vanished-ness is the signal. Legitimate decomposition
  narrative is carried as (doc, module)-scoped `narrative_exemptions`, and
  `test_narrative_exemptions_are_still_earned` fails any entry that stops being
  used, so the list cannot rot into a standing licence.
- **Live-doc denominator derived, not hand-typed.** `LIVE_DOC_GLOBS` +
  `DATED_RECORD_DIRS` replace a nine-entry list that omitted `docs/workflow/` —
  precisely where the second defect survived. Dated records (CHANGELOG, ADRs,
  plans, analyses, specs) stay excluded: they are correct as of their date.
- **Every `Settings` default must have a CLAUDE.md table row**
  (`tests/deploy/test_env_example_contract.py`). The existing defaults check
  runs *documented → model* with a non-vacuity floor of one row, so a trim
  could have deleted 95 of 96 default cells and stayed green. The reverse
  direction asserts *model → documented* on **row presence**, which a
  whole-file name regex cannot fake.
- **`ruff` family list no longer restated** in
  `.github/copilot-instructions.md`; it claimed 11 families against a real 20
  and now points at `[tool.ruff.lint]`. A hand-copied mirror of a
  machine-readable table drifts the moment the table moves.
- **`mango-harness-dev` added to `PROTECTED_PATH_OWNER_SLUGS`** — it owns four
  protected paths and was missing, so the roster the trailer test walks was a
  strict subset of the agents that need one. `CLAUDE.md` now also records the
  trailer spelling rule: path bare and unbackticked as the first token, one
  trailer per path, because a backticked path degrades a scoped marker into a
  blanket approval.
- **`CLAUDE.md`'s `make gate` ordering claim corrected** — `gate` does not run
  in CI's order; the `lint` job runs `frontmatter` before
  `typecheck`/`lint-imports` and `gate` runs it after.

### Added — supply-chain and acceptance guards (analysis 2026-09-19)

Four unguarded surfaces closed, all additive and default-identical. Each was a
constraint the repository asserted in prose or a comment while nothing mechanised
it — the spec-0022 R15 pattern. Source:
`docs/analysis/20260919-council-rejection-and-replan.md`; plan:
`docs/plans/20260919T000000Z-toolchain-and-acceptance-parity-plan.md`.

- **Lockfile freshness gate** (`tests/deploy/test_lockfile_freshness.py`). Every
  `[project].dependencies` distribution must appear as an `==` pin in
  `requirements.lock` — the constraints file the runtime image installs through
  (`Dockerfile`'s `-c`). Constraints pin without adding, so a runtime dependency
  added without regenerating the lock used to float silently while everything
  around it stayed reproducible. PEP 503 name normalisation, names not
  specifiers, `--strip-extras` aware, with two-sided mutation proofs.
- **`make pip-audit` now scans the lockfile too**, as a second pass beside the
  installed-environment audit; `RUNTIME_LOCKFILE` names the file once. The prior
  comment justified auditing only the environment as "what the runtime wheel
  resolves against" — that premise was wrong (the Dockerfile constrains on the
  lock), so the artefact that reaches production was the one surface nothing
  scanned. Both passes are kept: the environment covers dev pins and extras.
- **mypy hook dependency parity** (`tests/tooling/test_toolchain_pin_parity.py`).
  The hook's eight `additional_dependencies` claimed to "cover exactly the
  runtime deps" and neither existing parity test read them. Direct entries must
  now match pyproject's specifier exactly; a transitive-only entry (`starlette`)
  must admit the locked version. Validated against the four open Dependabot
  `pre_commit` branches: three correctly require a paired pyproject change, one
  is genuinely safe.
- **Structured-acceptance validation** (`src/mangomas/workflow/validation.py`,
  **spec-0034**). A `loop` over a structured agent may no longer accept on a text
  predicate — the spec-0032 false positive, where `contains: approved` terminates
  on a *rejecting* review whose prose carries the word. Nor may a `json_field`
  path fail to resolve: its first segment must be a declared field, and a **dotted**
  path's first segment must be an *object*, because the predicate resolver walks
  mappings only. Both shipped models are flat, so `steps.0.action` — which reads
  plausible — is refused; it compiled to a closure that could never accept, making
  a typo indistinguishable from a non-converging model. Every problem is reported
  together, as `ConfigError` at the existing loader boundary (400 / exit 2, no
  error-table or DTO change).
- **Discovered structured agents are covered on the HTTP surface.**
  `build_orchestrator` derives the schema map from the agents it actually built —
  entry-point plugins included — and publishes it on `AgentContext.extras`; the
  routes prefer it over the import-time built-ins constant. The CLI keeps its
  fail-fast load-before-build ordering and so covers built-ins only, recorded in
  `_load_workflow_or_exit`'s docstring.

- `mangomas.workflow.graph.iter_nodes` — reusable depth-first static walk over a
  graph, needed because `fan_out` branches nest (ADR-0018) so a two-level loop
  misses nodes.
- `load_workflow(source, *, structured_agents=...)` — additive keyword-only
  parameter carrying `{agent name: schema field names}`. Defaults to `None`, so
  every existing caller and previously valid graph is unaffected; the three
  in-repo call sites opt in.
- `StructuredOutputAgent.schema` — `ClassVar` declared by `PlannerAgent` /
  `ReviewerAgent`, so "which schema does this agent emit?" is answerable from the
  class without constructing an agent.
- `composition.agents.DEFAULT_AGENTS` / `STRUCTURED_AGENT_FIELDS` — the five
  `register` calls became a table, and the structured-agent map is *derived* from
  it, so a sixth structured agent is covered by adding one line. An agent that
  subclasses `StructuredOutputAgent` without declaring `schema` now raises at
  composition import rather than silently shipping without its guard.
- `examples/workflows/plan-review-until-passed.json` — the acceptance-gated
  sibling of `plan-execute-review.json`. The latter stays an all-`agent` sequence
  because its equality with `dispatch_pipeline` is the parity proof four suites
  depend on; the new graph is where the `json_field` pattern the docs recommend is
  actually demonstrated.
- `mangomas.workflow.predicate` now exports `TEXT_MATCH_KINDS`,
  `KIND_JSON_FIELD` and `FIELD_PATH_SEPARATOR`, so a consumer cannot restate the
  predicate vocabulary and drift from the compiler.
- `mangomas.agents._prompt.AGENT_LLM_OVERRIDES_EXTRAS_KEY` — the ADR-0028 extras
  key was a bare literal in three modules, so a drift between the writer
  (`composition/builder.py`) and the reader (`resolve_llm`) would have silently
  degraded every per-agent model override to `ctx.llm` with no error anywhere.

### Documented — what `mean_cost_usd` measures

`mean_cost_usd` is **declared, not measured**: `Target.run` returns a `str`, so
`AgentResponse.metadata` is discarded and `ScorerContext.row_metadata` carries the
*dataset's* metadata. A cost gate therefore fires on verbosity and is blind to a
`MODEL_OVERRIDE` swap, a per-token price change, or extra tool steps; no adapter
emits token usage. Pinned by `tests/eval/test_cost_measurement_basis.py` and
written up in `docs/eval/harness.md` plus the `mango-eval` skill. The design is
deliberate (`cost_controlled_v1.jsonl` declares a fixed budget cohort) — the gap
was that nothing said so, so a threshold could be published over a number that
does not mean what its name says. Whether to measure cost for real is D15.

### Fixed

- **Review follow-ups on the above** (Copilot, PR #76), all verified before fixing:
  a dotted `json_field` path through a non-object field was accepted by a test
  rather than refused; the model-override cost test set `AgentSettings` without
  wiring `agent_llm_overrides`, so no swap occurred and its blindness assertion
  held vacuously; the metadata-side-channel test wrote nothing to
  `response.metadata`, so it could not discriminate; discovered plugins were
  documented as unguarded rather than covered; `spec-0034` was owed before the
  code and is now written; and five plan milestones cited test paths this work
  does not use.

- **RAG pipeline POSIX path mismatch on Windows** (`test_pipeline.py:168`).
- **ADR-0031 numbering collision** (renumbered structured-acceptance-predicates to ADR-0034).
- **Ruff pre-commit rev desync** (`0.16.0` -> `0.16.6` lockstep with pyproject.toml).
- **God file decomposition**: `orchestrator.py`, `predicate.py`, and `vertex.py`
  safely decomposed into packages using the Facade pattern for API compatibility.

### Added

- **7 regression tests** in `tests/regression/test_sdlc_gate_defects.py` with
  discrimination guards (POSIX path mismatch, numbering uniqueness, toolchain lockstep).
- **Facade identity contract** for `core.orchestrator`, `workflow.predicate`, and
  `adapters.llm.vertex` registered in `tests/test_import_compat.py`.
- **Clock seam** (`mangomas.utils.clock.now`) for deterministic time in tests.
- **3 AI skills**: `mango-composition-builder`, `mango-workflow-generator`,
  `mango-eval-runner` in `.claude/skills/`.

### Added — Claude Code harness hook hardening

Coverage-floor single source of truth, shared `BREAKING-CHANGE` governance,
and two new opt-in hooks (ADR-0011). Additive and default-identical to prior
behavior (`MANGOMAS_HARNESS__STOP_GATE_MODE=advisory`,
`MANGOMAS_HARNESS__CONFIG_AUDIT_MODE=off`).

- **`src/mangomas/harness/`**: a pure-domain package (sibling of `rag`/`eval`/
  `workflow`) — `read_coverage_floor` (parses `pyproject.toml`'s
  `[tool.pytest.ini_options].addopts` via `tomllib`, fixing a historical
  85/90/95 drift across the `Stop` hook, `pyproject.toml`, and `ci.yml`), the
  relocated `PROTECTED_PATHS`/`BREAKING-CHANGE` marker governance (now shared
  with `scripts/lint_agent_frontmatter.py` instead of duplicated), and the
  `Stop`/`ConfigChange` hook decision functions.
- **`scripts/harness_stop_gate.py`**: replaces the inline `Stop` hook command;
  reads the real coverage floor at runtime and respects `stop_hook_active` to
  avoid Claude Code's 8-consecutive-block override.
- **`scripts/harness_config_audit.py`**: new `ConfigChange` hook, matcher-scoped
  to `project_settings|local_settings` — off by default; opt-in `audit`/`block`
  on ungoverned edits to `.claude/settings.json` / `.claude/settings.local.json`.
- **`HarnessSettings`**: `stop_gate_mode` (`advisory` default) and
  `config_audit_mode` (`off` default).
- **`permissions.deny`**: `.env`/`.env.*`/`secrets/**` reads and `curl` denied
  in `.claude/settings.json`.
- **Tests**: `tests/harness/` (unit coverage for the new package, including a
  `test_coverage_consistency.py` drift guard) plus flat script tests for both
  new hooks; new `harness` 95% per-package coverage floor in
  `scripts/check_coverage.py`.

<!-- next release goes above this line -->

## [0.4.0] — 2026-07-20

### Added — Declarative multi-agent workflow graph

Compose planner → tool → reviewer graphs from config/JSON instead of imperative
`dispatch_*` calls (spec 0005, ADR-0007). Additive and default-OFF — the
orchestrator is unchanged and no graph is loaded unless
`MANGOMAS_WORKFLOW__ENABLED=true`.

- **`mangomas.workflow` package** (new top-level, like `eval`/`rag` — no core or
  protocol changes). `WorkflowGraph` / `WorkflowNode` are pure, frozen pydantic
  models validated at construction (unique ids, dangling/self edges, cycles via
  Kahn's algorithm). `WorkflowRunner` is a thin planner-of-topologies that
  compiles the graph's topological **levels** onto the existing primitives: a
  single-node level → `dispatch` (with an optional `until`/`max_steps` acceptance
  loop), a multi-node level → `dispatch_fan_out` joined by `first`/`concat`, and
  levels thread output→input exactly as `dispatch_pipeline`. A linear graph
  therefore reproduces `dispatch_pipeline` byte-for-byte (asserted by test).
- **Fail-fast validation**: an unknown agent raises `AgentNotFound` *before* any
  dispatch (no new error type); malformed definitions surface as `ConfigError`
  (HTTP 400) via `parse_graph` / `load_graph_json` / `load_graph_file`, never a
  raw pydantic error.
- **`WorkflowSettings`** (`MANGOMAS_WORKFLOW__ENABLED` / `__DEFINITION`) on
  `Settings`; `graph_from_settings` treats `definition` as inline JSON when it
  starts with `{`, else as a `.json` file path. Documented in the deploy
  env-var contract (`deploy/README.md`).
- **CLI**: `mangomas workflow "<message>" [--definition <json|path>]` runs a
  graph and prints the final output (exit 2 on config error, 1 on runtime).
- **Observability**: a `workflow.run` span (name / node / level / join / final
  agent attributes) plus structured `workflow_start` / `workflow_node` /
  `workflow_fan_out` / `workflow_complete` / `workflow_unknown_agent` log events.
- **Tests**: `tests/test_workflow_models.py`, `test_workflow_runner.py`,
  `test_workflow_loader.py`, `test_cli_workflow.py` (46 cases); new `workflow`
  95% per-package coverage floor in `scripts/check_coverage.py` (module at 100%).

### Added — Cloud Run deploy pipeline (Milestone E)

Author-only deploy artifacts (ADR-0001, spec 0004). No GCP resources are
provisioned by this repo and no live deploy is validated by tests.

- **`deploy/service.yaml`**: Cloud Run (Knative serving v1) manifest — non-root,
  `$PORT`, liveness `/healthz` + readiness `/readyz`, secrets via
  `secretKeyRef` (never literals).
- **`.github/workflows/deploy.yml`**: on published release, build → Artifact
  Registry push → `gcloud run deploy`, authenticated via Workload Identity
  Federation (`id-token: write`; no service-account JSON keys).
- **`deploy/README.md`**: the full `MANGOMAS_*` runtime env-var contract.
- **`tests/deploy/`**: contract tests — manifest/workflow YAML validity, probe
  presence, WIF usage, and README doc-sync against `Settings.model_fields`.

### Added — Secrets strict mode (Milestone D)

Opt-in "fail loud" secret resolution (ADR-0010, amends ADR-002; spec 0003).
Additive and default-OFF.

- **`MANGOMAS_SECRETS__STRICT`** (default `false`): when `true`, cloud secrets
  backends raise the new **`SecretsResolutionError`** (HTTP 503) on
  auth/permission/timeout/API failures instead of returning `None`. `NotFound`
  still returns `None` — an absent secret is not a failure.
- `errors.py` gains `SecretsResolutionError` (`code="secrets_resolution_error"`,
  `.ref`/`.provider`); mapped to 503 in `api/app.py::_ERROR_STATUS`. The error
  carries only the short id + provider — never the value, path, or version.
- `secrets/gcp.py` honours `strict` via a single `_raise_if_strict` helper;
  `SecretsSettings.strict` wired through `composition.py`.

### Added — Telemetry exporter selection + harness routing (Milestone C)

Cloud Trace export and separate harness-span routing, both additive and
default-OFF (see ADR-0009, specs 0001/0002).

- **`MANGOMAS_TELEMETRY__EXPORTER`** (`console` default | `gcp`): new
  `TelemetrySettings` group selects the application span exporter behind the
  existing `configure_telemetry()`. `gcp` lazily imports the Cloud Trace
  exporter from the new `opentelemetry-exporter-gcp-trace` dependency under the
  `gcp` extra.
- **`MANGOMAS_HARNESS__METRICS_EXPORTER`** (`inherit` default | `console` |
  `gcp`): routes `harness.agent_invoke` spans to a dedicated `TracerProvider`
  when non-`inherit`; `inherit` reuses the global exporter (no change).
- `telemetry.py` gains `_build_span_exporter` (shared selector) and
  `build_scoped_tracer`; `_HarnessOrchestrator` uses the latter.
- New gated test marker `gcp_trace` (`RUN_GCP_TRACE=1`).

### Added — Dynamic agent loading via entry points (Milestone B)

Third-party packages can register agents into `agent_registry` without editing
`composition.py`. Additive and default-OFF (see ADR-0008, spec 0006).

- **`agents/discovery.py`**: `discover_agents` / `ensure_agent_plugins`,
  mirroring `eval/discovery.py` — entry-point group `mangomas.agents`, factory
  `Callable[[AgentSettings | None], Agent]`, once-per-process latch, log-and-skip
  on plugin failure. Gated by the existing `MANGOMAS_DISCOVERY_ENABLED` (no new
  env var).
- **`composition.py`**: `build_orchestrator` calls `ensure_agent_plugins` before
  the registration loop, so discovered agents are dispatchable with no wiring
  change.
- **Collision policy**: a discovered agent whose name collides with a **built-in**
  is skipped with a WARNING (never silently overrides `chat`/`planner`/etc.);
  third-party↔third-party keeps last-call-wins.
- `pyproject.toml` documents the `mangomas.agents` entry-point group.

### Added — Spec-driven workflow + Claude Code ecosystem refresh

Groundwork for the next-steps roadmap (see `specs/README.md`). Additive; no
runtime behaviour change.

- **`specs/` directory**: thin, non-CI-enforced spec-before-code convention with
  `specs/TEMPLATE.md`, `specs/README.md`, and long-term stubs
  `0005-declarative-agent-workflows`, `0006-dynamic-agent-loading`,
  `0007-multi-tenancy`.
- **New skills**: `mango-eval` (evaluation harness workflow) and `mango-deploy`
  (Cloud Run + telemetry-exporter workflow) under `.github/skills/`.
- **New sub-agent**: `telemetry-exporter-dev` under `backend`
  (`.github/agents/backend/`), owning the OTel exporter seam.

### Fixed — protected-path hook Windows bypass

- **`scripts/lint_agent_frontmatter.py`**: `_check_protected_path` now normalises
  the candidate path via the existing `_normalize_path` helper instead of
  `str.lstrip("./")`. Backslash paths (e.g. `src\mangomas\core\agent.py`)
  previously failed to match `PROTECTED_PATHS` and silently bypassed the hook on
  Windows; `lstrip` also stripped individual leading characters rather than a
  fixed prefix. The approval log now reports the marker actually matched (primary
  vs. legacy alias). Regression tests cover the backslash-normalisation path.

### Changed — protected-path hook + doc reconciliation

- **`scripts/lint_agent_frontmatter.py`**: `PROTECTED_PATHS` now covers all five
  documented core contracts — adds `core/orchestrator.py` and `core/tools.py`
  (alongside `core/agent.py`, `errors.py`, `registry.py`). The documented
  `BREAKING-CHANGE` marker is now the primary marker; the legacy
  `# approved-breaking-change` form is kept as an accepted alias. **This widens
  hook enforcement.**
- **Truncation constants**: the eval layer now reuses
  `config.DEFAULT_ERROR_DETAIL_TRUNCATE` for error-detail truncation instead of
  inline `[:200]` literals (`eval/dataset.py`, `eval/scorers/llm_judge.py`), and
  the two distinct-length truncations are named
  (`_MALFORMED_PREVIEW_TRUNCATE`, `_ROW_ERROR_TRUNCATE`). No behaviour change.
- **Docs**: `CLAUDE.md` protected-path list + File-Ownership table reconciled to
  the linter; `test-engineer` agent coverage-gate text corrected 85% → 95%;
  `NEXT_STEPS.md` sub-agent count corrected 12 → 13.
- **`EmbeddingScorer`** module docstring corrected — the scorer is operational
  against any `EmbeddingClient` via `ScorerContext.embeddings`; the
  `NotImplementedError` guard applies only when no embedder is configured.

### Added — Evaluation harness: gating, sinks, scorers, plugins

Adopts eval-harness patterns natively (see ADR-0003). All additions are
opt-in and default-OFF, so existing `mangomas eval` runs are unchanged.

- **Quality gate** (`eval/gate.py`): `evaluate_gate(report, ...) -> GateResult`.
  New `EvalSettings` fields `gate_enabled` / `min_mean_score` / `min_pass_rate` /
  `fail_on_error`. The CLI exits **3** when the gate fails (after sinks emit),
  distinct from 1 (runtime) and 2 (config).
- **Result sinks** (`eval/sink.py`, `eval/sink_registry.py`, `eval/sinks/`):
  `Sink` protocol + `sink_registry`. Built-ins `console` and `json_file` refactor
  the former inline CLI output; optional `langfuse` sink behind the new
  `mangomas[langfuse]` extra (lazy import, `LANGFUSE_*` env/ADC, mandatory
  `flush()`). Multiple sinks compose under per-sink fault isolation. `--output-json`
  is preserved by injecting `json_file`. New `sinks` / `sink_options` settings.
- **Scorers** (`eval/scorers/`): `regex_match`, `contains`, and `json_keys`
  (schema-conformance grading for structured agent output).
- **Plugin discovery** (`eval/discovery.py`): entry-point groups
  `mangomas.eval.scorers` / `mangomas.eval.sinks`, gated by
  `MANGOMAS_DISCOVERY_ENABLED`; failing plugins are logged and skipped.
- **Config version marker**: `EvalSettings.schema_version` (forward-compatible;
  a future version warns instead of crashing).

### Added — Evaluation harness: target indirection

Lets a run evaluate something other than a single registered agent (see
ADR-0004). Additive and default-OFF — `target` defaults to `agent`, so existing
`mangomas eval` / `EvalRunner.run(dataset, agent_name=...)` behaviour is
unchanged.

- **`Target` protocol + `target_registry`** (`eval/target.py`,
  `eval/target_registry.py`, `eval/targets/`): `async run(request, *, orch) -> str`.
  Built-ins `agent` (default, dispatches one agent), `pipeline`, `fan_out`
  (`join=first|concat`), and `echo` (deterministic baseline / test fixture).
- **`EvalRunner.run`** gains an optional keyword `target`; `agent_name` stays a
  positional and is wrapped in the default `agent` target. New additive
  `EvalReport.target_name` field (defaults to `""` for old artifacts).
- **CLI**: `mangomas eval --target <name>`; `--agent` folds into the `agent`
  target. New `EvalSettings.target` / `target_options`.
- **Plugin discovery**: new entry-point group `mangomas.eval.targets`
  (gated by `MANGOMAS_DISCOVERY_ENABLED`).

### Added — Evaluation harness: dataset source abstraction

Lets a dataset come from more than a local JSONL file (see ADR-0004). Additive
and default-OFF — `dataset_source` defaults to `jsonl`, so existing `--dataset`
runs are byte-for-byte unchanged.

- **`DatasetSource` protocol + `dataset_source_registry`**
  (`eval/dataset_source.py`, `eval/sources/`): `async load() -> list[DatasetRow]`.
  Built-ins `jsonl` (wraps `load_jsonl`), `inline` (rows via options, validated
  through the shared `_parse_row`), and optional `langfuse` (fetch a named
  dataset; `mangomas[langfuse]` extra, lazy import).
- **CLI**: `mangomas eval --dataset-source <name>`; `--dataset` feeds the
  `jsonl` source's `path`. New `EvalSettings.dataset_source` /
  `dataset_source_options`.
- **Plugin discovery**: new entry-point group `mangomas.eval.dataset_sources`.

### Added — Evaluation harness: SQLite + webhook sinks, per-row Langfuse

More result destinations, all additive and default-OFF (sinks default to
`["console"]`).

- **`SqliteResultsSink`** (`sqlite_results`): append the report + per-row
  results to `eval_reports` / `eval_rows` tables at `db_path` (queryable
  history; gate verdict stored as `gate_json`).
- **`WebhookSink`** (`webhook`): POST the `json_file`-shaped payload to `url`
  via httpx (core dep — no extra). Option `timeout_seconds`
  (`MANGOMAS_EVAL__WEBHOOK...` default 10s); non-2xx fails the sink.
- **Per-row Langfuse**: `LangfuseSink` gains a `per_row` option (default
  `false`) — when `true` it also emits one trace + `row_score` per row in
  addition to the aggregate trace + `mean_score`.

### Added — Evaluation harness: regression / baseline gating

Fail CI when a run regresses against a saved baseline (see ADR-0005). Additive
and default-OFF — engaged only when `--baseline` / `MANGOMAS_EVAL__BASELINE_PATH`
is set.

- **`eval/baseline.py`**: `load_baseline` (reconstructs an `EvalReport` from a
  `json_file` artifact, ignoring the `"gate"` key and tolerating a missing
  `target_name`); pure `diff_reports(baseline, current) -> ReportDiff`
  (per-metric deltas + regressed/new/dropped row partition).
- **`eval/gate.py`**: `evaluate_regression_gate(diff, *, max_mean_score_drop,
  max_pass_rate_drop, allow_new_failures) -> GateResult` (reuses `GateResult`);
  `merge_gate_results` combines threshold + regression verdicts (AND).
- **CLI**: `--baseline`, `--max-mean-score-drop`, `--max-pass-rate-drop`,
  `--allow-new-failures/--no-allow-new-failures`; a missing baseline is exit 2.
  New `EvalSettings.baseline_path` / `max_mean_score_drop` / `max_pass_rate_drop`
  / `allow_new_failures`.

### Added — Retrieval-augmented generation (RAG)

The full RAG port lands as a non-breaking, opt-in layer. Embeddings and the
vector store are both gated `enabled=False` by default, so existing
deployments and the test suite see no behaviour change. This completes the
shipped-but-stubbed `EmbeddingScorer` (it raised `NotImplementedError` because
no provider exposed `.embed()`) and gives agents retrieval context via a
`RetrievalTool` auto-discovered through the existing `ToolAgent`.

- **`EmbeddingClient` seam** (`adapters/embeddings/base.py`,
  `@runtime_checkable`): `embed` / `embed_batch` / `aclose`. Three backends —
  `LMStudioEmbeddingClient` (httpx POST `{base_url}/embeddings`),
  `SentenceTransformersEmbeddingClient` (in-process, lazy SDK, off-thread
  `encode`), and `VertexEmbeddingClient` (`text-embedding-004`, **ADC only —
  no service-account-JSON path**). All three delegate `embed` to
  `embed_batch([text])[0]`; `list[float]` everywhere (no numpy).
- **`VectorStoreRepository` seam** (`adapters/vector/base.py`): primitives only
  (`upsert` / `query` / `delete_by_source` / `aclose` + `VectorMatch`), so the
  vector layer never imports `rag/`. `ChromaVectorStore` forces
  `metadata={"hnsw:space": "cosine"}` and maps cosine distance → similarity as
  `1 - distance / 2` (`_MAX_COSINE_DISTANCE`), keeping scores in `[0, 1]` — a
  plain `1 - distance` would go negative in Chroma's default L2 space.
- **`rag/` domain package**: `chunk_text` word-window chunker (pure fn),
  `load_documents` (`*.md`/`*.txt`, off-thread), `IngestionPipeline`
  (`delete_by_source` → chunk → `embed_batch` in `batch_size` slices →
  `upsert`, with stable `{source}#{index}` ids so re-ingest leaves no orphan
  chunks), and `Retriever` + `RetrievalTool` (satisfies the `Tool` protocol).
- **Shared adapter error helpers** (`adapters/_http_errors.py`,
  `adapters/_vertex_errors.py`): the httpx → typed-error translation and the
  Vertex qualname error matrix are now single reusable modules consumed by both
  the chat and embedding adapters, removing cross-adapter private imports and a
  duplicated `[:200]` literal (now `DEFAULT_ERROR_DETAIL_TRUNCATE`).
- **Config**: `EmbeddingSettings` (`MANGOMAS_EMBEDDINGS__*`), `VectorSettings`
  (`MANGOMAS_VECTOR__*`), `RagSettings` (`MANGOMAS_RAG__*`) with `DEFAULT_*`
  constants. `RagSettings` validates `1 <= chunk_words`,
  `0 <= chunk_overlap < chunk_words`, `0 <= min_chunk_words` at construction so
  a bad env value fails fast rather than deep in the pipeline.
- **Wiring**: `AgentContext.embeddings` / `AgentContext.vector_store` fields
  (default `None`, TYPE_CHECKING imports); `embedding_registry` +
  `_vector_registry` in `composition.py`; `Orchestrator.aclose()` closes both
  new components (fault-tolerant, idempotent) so the LM Studio httpx client and
  Chroma client never leak per CLI run. When both are present, a `Retriever` +
  `RetrievalTool` is registered into `ctx.tools` for `ToolAgent` auto-discovery.
- **CLI**: `mangomas rag ingest <path>` and `mangomas rag query <text>` (both
  exit `2` with a clear message when RAG is disabled).
- **Eval**: `ScorerContext.embeddings`; `EmbeddingScorer` now resolves a real
  provider (falls back to `context.llm` when it exposes `.embed()`), only
  raising `NotImplementedError` when neither is available.
- **Packaging / tests**: `embeddings-local` (sentence-transformers) and `rag`
  (chromadb) optional extras; Vertex embeddings reuse the `vertex` extra.
  `embeddings_local` / `rag` pytest markers + `RUN_EMBEDDINGS_LOCAL` / `RUN_RAG`
  gates. New unit suites under `tests/adapters/` and `tests/rag/`, CLI tests in
  `tests/test_cli_rag.py`, and a new **95 %** `rag` per-package coverage floor in
  `scripts/check_coverage.py` (adapters caught by the existing 85 % floor).
- **Docs**: `mango-rag` skill (`.github/skills/mango-rag/SKILL.md`); CLAUDE.md,
  README, and C4 component/container diagrams document the embeddings/vector/rag
  seams; NEXT_STEPS graduates the "embedding-capable provider" long-term item.

### Added — Claude Code enterprise harness

The first end-to-end Claude Code harness lands as a non-breaking,
opt-in layer on top of v0.3.0. Production callers behave identically
unless `MANGOMAS_HARNESS__ENABLED=true` is set; every artifact obeys
the project's no-hard-coded-values and protocol-first rules.

- **Skill files** (`.github/skills/<name>/SKILL.md`): seven workflow
  skills — `mango-adapter`, `mango-agent-add`, `mango-config`,
  `mango-error`, `mango-observability`, `mango-release`,
  `mango-topology`, plus the pre-existing `mango-testing`. Each ships
  the canonical step-by-step workflow for the area it covers.
- **Sub-agents** (`.github/agents/<parent>/<slug>.agent.md`): twelve
  specialised sub-agents grouped under the four parent agents
  (`architect`, `backend`, `test-engineer`, `api-dev`). The parent
  agents now declare an optional `sub_agents:` frontmatter list. The
  key is backwards-compatible — parents without it remain valid.
- **`HarnessSettings`** in `src/mangomas/config.py` (env prefix
  `MANGOMAS_HARNESS__`): `enabled` (bool, default `False`),
  `metrics_namespace` (str, default `"mangomas.harness"`),
  `hook_log_level` (Literal `DEBUG|INFO|WARNING`, default `"INFO"`).
  Defaults are inert so existing wiring is unchanged.
- **`_HarnessOrchestrator`** in `composition.py`: `Orchestrator`
  subclass engaged only when `harness.enabled=True`. Wraps `dispatch`
  *and* `stream_dispatch` in a single `harness.agent_invoke` parent
  span tagged with `agent.name`, `harness.topology`
  (`dispatch`/`stream`), and `messages.count`. `dispatch_pipeline` and
  `dispatch_fan_out` inherit the wrap automatically because they
  delegate through `dispatch`.
- **`scripts/lint_agent_frontmatter.py`**: Pydantic-driven validator
  for `*.agent.md` / `SKILL.md` frontmatter. Validates required keys,
  description length, allowed `tools` values, and resolves the new
  `sub_agents:` slugs against `<parent>/<slug>.agent.md`. Also
  enforces a "BREAKING-CHANGE" marker on staged diffs that touch a
  protected core path (`src/mangomas/core/agent.py`,
  `src/mangomas/registry.py`, `src/mangomas/core/orchestrator.py`,
  `src/mangomas/core/tools.py`). Exits `0/1/2` for ok/schema/protected.
  Wired into CI via a new `frontmatter-lint` job in
  `.github/workflows/ci.yml`.
- **`scripts/harness_session_start.py`**: `SessionStart` hook for
  Claude Code on the web. Emits a single-line JSON probe report
  covering venv presence and LM Studio reachability so a fresh session
  knows immediately what's available. Honours
  `MANGOMAS_HARNESS__HOOK_LOG_LEVEL`. Always returns `EXIT_OK` so a
  failed probe never blocks a session.
- **`tests/_script_loader.py`**: shared helper for importing
  `scripts/*.py` modules in tests via `load_script_module(name)`.
  Centralises the `importlib.util.spec_from_file_location`
  boilerplate that the two script-under-test files previously
  duplicated.
- **`.claude/settings.json`**: project-scoped harness configuration —
  pinned `allow`/`deny` permissions, `MANGOMAS_LOG__FORMAT=json` env,
  and three hooks: `SessionStart`, `PreToolUse` (Bash gating),
  `PostToolUse` (`ruff --fix` on Edit/Write), `Stop` (silent coverage
  re-run).
- **PR automation**: `.github/PULL_REQUEST_TEMPLATE.md` enforces
  CHANGELOG entry, ADR linkage, and the breaking-change marker;
  `docs/adr/_template.md` for new ADRs; `secret-scan` Gitleaks job
  added to `.github/workflows/ci.yml`.
- **C4 diagrams**: `docs/architecture/c2-container.md` and
  `c3-component.md` now describe the harness layer (skills,
  sub-agents, `_HarnessOrchestrator`, frontmatter linter,
  SessionStart hook) and indicate which boxes are dormant when
  `harness.enabled=False`.
- **Regression suite**: composition coverage rises 90 % → 100 % via
  six new cases (`_HarnessOrchestrator.dispatch` /
  `stream_dispatch`, `_file_memory_factory`,
  `memory.enabled=True` branch, frontmatter linter
  `EXIT_SCHEMA` branch, `_staged_diff` git-failure branch). Total
  global coverage 96.95 %, 505 unit tests pass after the v0.3.0
  reconciliation (up from 354 pre-merge).
- **`.gitignore` / `.dockerignore`** now exclude harness scratch
  state (`.claude/settings.local.json`, `.claude/cache/`,
  `.claude/state/`, `.claude/logs/`) and the harness scripts from
  the runtime container image (they are development tooling).

### Changed

- `CLAUDE.md` documents the harness model: skills table, sub-agents
  table, the `sub_agents:` key, and how `HarnessSettings` engages
  `_HarnessOrchestrator`.
- `NEXT_STEPS.md` graduates the harness milestone and frames the
  next iteration (entry-point agent discovery, harness-level metrics
  exporter selection).
- `README.md` adds a short "Claude Code harness" section pointing at
  `.github/agents/` + `.github/skills/` and explaining the opt-in
  switch.

### Backwards-compatibility

- `HarnessSettings.enabled` defaults to `False`. With the default,
  `build_orchestrator` returns a vanilla `Orchestrator`, the
  composition tests for the old shape still pass, and the unmodified
  CLI/API surface is unchanged.
- The optional `sub_agents:` frontmatter key is rejected on child
  files (hierarchy is two-deep only) but absent-or-empty on parent
  files is valid.

## [0.3.1] — 2026-05-23

### Added

- **GCP swap-in implementation plan** (`docs/plans/20260523T133844Z-gcp-swapin-and-evals-plan.md`):
  Cherry-picked from PR #6 — 7-milestone roadmap covering Cloud Logging/Trace
  exporter, Vertex AI provider hardening, Postgres parity, Cloud Run deployment,
  and evaluation harness enhancements. Destructive code deletions in PR #6 were
  rejected; only the plan document was merged.
- **10 new mocked asyncpg unit tests** in `tests/test_postgres.py`:
  `save_turn` / `list_turns` happy path + error translation, `aclose` / `close`
  with injected pool, empty results, null timestamp handling. Postgres module
  coverage 51 % → 80 %.

### Fixed

- **ruff PLR2004** in `scripts/lint_agent_frontmatter.py`: extracted magic
  number `3` to named constant `_MIN_SUBAGENT_PATH_DEPTH`.
- **mypy `no-any-return`** in `src/mangomas/secrets/gcp.py`: replaced raw
  `return self._client` with `cast("secretmanager.SecretManagerServiceClient",
  self._client)` so the return type annotation is satisfied without a blanket
  `type: ignore`.

### Changed

- Global test count 505 → 515; global coverage 96.95 % → 98.16 %.
- `.gitignore` now excludes `.gemini/` workspace artifacts and stale
  `docs/antigravity_reference.md`.

### Removed

- Stale `docs/antigravity_reference.md` (Antigravity workspace config that
  should never have been committed).

## [0.3.0] — 2026-05-23

The full GCP swap matrix from ADR-001 closes in v0.3.0: Vertex AI LLM,
Cloud SQL Postgres storage, and GCP Secret Manager all ship behind the
existing registry + protocol seams alongside the long-term offline
evaluation harness. No core changes; every provider is selectable via
`Settings`. Identity throughout is Application Default Credentials /
Workload Identity Federation only — service-account JSON keys are never
accepted by code or configuration.

### Added

- **Vertex AI LLM provider** (`vertex` extra,
  `src/mangomas/adapters/llm/vertex.py`). `VertexClient` satisfies
  `LLMClient`, `PingableLLMClient`, and `StreamingLLMClient` via
  `vertexai.generative_models.GenerativeModel`. SDK imports are
  deferred to `VertexClient.__init__` so the module is always importable
  even without the extra installed; the class then raises a clear
  `ImportError` pointing at `pip install 'mangomas[vertex]'`.
  Registered by `_vertex_factory` in `composition.py` and selected via
  `MANGOMAS_LLM__PROVIDER=vertex`. Qualname-based error translation maps
  `google.api_core.exceptions.*` and `google.auth.exceptions.*` to typed
  `LLMTimeout` / `LLMUnavailable` / `VertexError(LLMBadResponse)`. New
  `LLMSettings` fields: `project_id`, `location`, `credentials_path`.
  The existing `secret_ref` flow is reused — the resolved value is
  forwarded to the factory as `credentials_json` (service-account JSON
  body). `vertex` pytest marker + `RUN_VERTEX=1` gating in
  `tests/vertex/` (smoke / chat invoke / chat stream / unknown model).
  See `docs/adapters/vertex.md`.
- **Cloud SQL / Postgres storage provider** (`postgres` extra,
  `src/mangomas/adapters/storage/postgres.py`). `PostgresRepository`
  satisfies `TurnRepository` and the new `AsyncCloseableRepository`
  extension. Backed by `asyncpg` with a connection pool — no
  `threading.Lock` (native async). Lazy pool creation preserves the
  existing `_sqlite_factory(cfg: DBSettings) -> SQLiteRepository`
  factory shape. A JSONB codec is registered on every connection so
  `list_turns` returns dicts (matching SQLite's row shape). Activate
  via `MANGOMAS_DB__PROVIDER=postgres` +
  `MANGOMAS_DB__URL=postgresql://...`. testcontainers-driven
  integration suite under `tests/postgres/` gated on `RUN_POSTGRES=1`
  (`smoke`, `persistence`, 50-way fan-out `concurrency`). See
  `docs/testing/postgres-integration.md`.
- **GCP Secret Manager provider** (`gcp` extra,
  `src/mangomas/secrets/gcp.py`). `GCPSecretManagerProvider` satisfies
  `SecretsProvider`. Supports both short ids (resolved against
  `MANGOMAS_SECRETS__PROJECT_ID` + `MANGOMAS_SECRETS__DEFAULT_VERSION`)
  and full `projects/.../secrets/.../versions/...` resource paths. All
  failure modes collapse to `None` per ADR-002 so
  `_resolve_llm_secrets` continues to fall back to the inline `api_key`
  in local dev. Activate via `MANGOMAS_SECRETS__PROVIDER=gcp` +
  `MANGOMAS_SECRETS__PROJECT_ID=...`. Lazily registered inside
  `build_orchestrator` (the secrets registry stores instances, not
  factories, so config-bound construction has to happen there).
- **Offline evaluation harness** (`src/mangomas/eval/`). New
  `Scorer` protocol, `scorer_registry`, JSONL `load_jsonl`, `EvalRunner`
  that reuses the existing `Orchestrator`, `EvalReport` aggregator, and
  three built-in scorers: `ExactMatchScorer`, `LLMJudgeScorer`,
  `EmbeddingScorer` (latter raises `NotImplementedError` until a
  provider exposes `.embed()`). `EvalSettings` block (env prefix
  `MANGOMAS_EVAL__`). `mangomas eval` CLI subcommand reads defaults
  from `EvalSettings`; `--output-json` writes a structured report. See
  `docs/eval/harness.md`.
- **`AsyncCloseableRepository` extension protocol**
  (`src/mangomas/adapters/storage/base.py`): adapters with async-pool
  teardown expose `aclose()`; the FastAPI lifespan and CLI close path
  dispatch on its presence. SQLite continues to satisfy the bare
  `TurnRepository` protocol unchanged.
- **CLI close path**: `agents`, `chat`, and `history` commands now
  wrap their work in `try/finally: asyncio.run(_close_orchestrator(orch))`
  so asyncpg pools don't leak at CLI process exit.
- **`tests/test_sqlite_concurrency.py`**: 50-way `asyncio.gather`
  fan-out of `save_turn` against in-memory SQLite. Closes the gap
  from the v0.1.0 `threading.Lock` fix that previously had no direct
  regression test. Runs in the default suite.
- **`tests/postgres/test_concurrency.py`**: symmetric 50-way fan-out
  test against `PostgresRepository` — pins the asyncpg pool's
  concurrent-write contract. Gated on `RUN_POSTGRES=1`.
- **ADR-002** (`docs/adr/0002-secrets-provider-error-semantics.md`):
  records the choice to collapse cloud-secrets backend failures into
  `None` rather than raise, with a v0.4.0 follow-up for a
  `SecretsSettings.strict` opt-in.
- **`docs/architecture/cloud-providers.md`**: single combined page
  covering Vertex / Postgres / GCP Secret Manager — env-var contracts,
  registration cites, ambient-identity guidance, and the rule-of-three
  rationale for not extracting a shared lazy-SDK base class yet.
- **`docs/adapters/vertex.md`** and **`docs/eval/harness.md`**: dedicated
  per-feature usage docs for the Vertex adapter and the evaluation
  harness.
- **New optional extras** in `pyproject.toml`: `vertex`, `postgres`,
  `gcp`, and meta-extra `cloud`. `dev` adds `asyncpg` and
  `testcontainers` so Postgres unit tests and the testcontainer suite
  collect cleanly; the Vertex and GCP SDKs stay out of `dev` because
  unit tests mock at the constructor boundary.
- **New pytest markers**: `postgres`, `vertex`, `gcp_secrets` and
  corresponding `RUN_*` env-var gates in
  `tests/conftest.py::pytest_collection_modifyitems`.
- **Postgres compose profile** in `docker-compose.yml`: opt-in via
  `docker compose --profile postgres up -d postgres`; credentials
  local-only.
- **`DEFAULT_ERROR_DETAIL_TRUNCATE`** constant in `mangomas.config`
  replaces inline `[:200]` literals across the cloud adapters.

### Changed

- `LLMSettings` gains optional `project_id`, `location`,
  `credentials_path` for Vertex (defaults preserve LM Studio behaviour).
- `DBSettings` gains optional `pool_min`, `pool_max`,
  `connect_timeout_seconds`, `statement_timeout_seconds` for Postgres
  (defaults preserve SQLite behaviour).
- `SecretsSettings` gains optional `project_id`, `timeout_seconds`,
  `default_version` for GCP (defaults preserve env-backend behaviour).
- FastAPI lifespan and CLI close path dispatch on
  `hasattr(repo, "aclose")` — backwards-compatible with
  `SQLiteRepository`'s sync `close()`.
- `build_orchestrator` log line gains a `secrets_provider` field.
- **Per-package coverage floors raised** in `scripts/check_coverage.py`
  to match the post-v0.3.0 actuals: `composition` 90 → 95, `api`
  90 → 95, `cli` 90 → 95, global 90 → 95. New `eval` floor at 95 %.
  `agents` (95 %) and `adapters` (85 %) unchanged. `pyproject.toml`
  global `--cov-fail-under=90` → `95`.
- **Magic-number cleanup in LLM adapters**: `LMStudioClient` and
  `VertexClient` constructors now reference `DEFAULT_LLM_TIMEOUT_SECONDS`
  and `DEFAULT_LLM_TEMPERATURE` from `mangomas.config` instead of inline
  literals. The SSE `[DONE]` sentinel and the Vertex ping prompt are
  named module-level `Final` constants.
- **Test-side magic literal cleanup**: `tests/test_lmstudio.py` consumes
  new `TEST_LMSTUDIO_MOCK_BASE_URL` / `TEST_LMSTUDIO_MOCK_MODEL`
  constants; `tests/test_correlation.py`, `tests/integration/test_api_flow.py`
  consume `ASGI_TEST_BASE_URL`; `tests/test_api.py`, `tests/test_cli.py`,
  `tests/eval/test_dataset.py` consume `STUB_REPLY`; `tests/test_sqlite.py`
  consumes `DEFAULT_AGENT_NAME`.
- **`tests/conftest.py`** no longer re-exports `Fake*` from
  `tests.fakes`. The remaining importer (`tests/test_agent.py`) now
  imports from the canonical `tests.fakes` path. Mirrors the
  `mangomas.api.correlation` shim removal.
- **Stale docstring** in `secrets/provider.py` referring to v0.2.0
  updated to a version-agnostic statement.
- `pyproject.toml`: version bumped to `0.3.0`; mypy
  `ignore_missing_imports` extended to cover `google.*`, `vertexai.*`,
  `asyncpg.*`, `testcontainers.*`. `tests/*` per-file ruff ignore
  extends to `SLF001` so tests can introspect adapter internals.

### Removed

- **`mangomas.api.correlation` shim** deleted. The canonical home is
  and has always been `mangomas.correlation`. The shim shipped in v0.2.0
  as a short-term migration aid; with no external consumers (project is
  pre-1.0) the duplicate import path is now retired. Update imports to
  `from mangomas.correlation import ...`.
- **`Settings.discovery_enabled`** field removed. Defined in v0.1.0 as
  a placeholder for entry-point-based agent discovery; no factory ever
  read it. The feature itself remains tracked under `NEXT_STEPS.md`
  "Long term" and will re-introduce a field alongside the real
  implementation if and when it lands.

### Security / Operations

- All cloud adapters consume **ambient identity only** (ADC / Workload
  Identity Federation). Service-account JSON keys are not accepted by
  configuration, env, or code (the Vertex provider's `credentials_json`
  is sourced exclusively from the `SecretsProvider` seam — never from a
  direct env variable).
- Secret values are **never** logged. Cloud secret resource paths are
  truncated to the short id in `extra={}` log fields. Postgres DSNs
  are **never** logged in full; only the parsed host appears.
- ADR-002 documents that rotated GCP secrets can silently degrade to
  an inline `api_key`; operators MUST alert on
  `logger=mangomas.secrets.gcp severity=ERROR`.

## [0.2.0] — 2026-05-13

### Added

- **Harness gap-analysis sweep**:
  - `_HarnessOrchestrator` now also wraps `stream_dispatch` so streaming
    invocations get the same `harness.agent_invoke` parent span as
    non-streaming dispatch. Adds `messages.count` and `harness.topology`
    span attributes on both wraps. New `_HARNESS_SPAN_NAME`,
    `_HARNESS_TOPOLOGY_DISPATCH`, `_HARNESS_TOPOLOGY_STREAM` module
    constants — no inline literals.
  - `_HarnessOrchestrator.__init__` and both dispatch wraps emit
    `logger.debug` lines so the wrap is observable without enabling DEBUG
    everywhere.
  - Removed the unused `ALLOWED_TOOLS` constant from
    `scripts/lint_agent_frontmatter.py` — the `Literal` annotation on
    `AgentFrontmatter.tools` is the live source of truth, no parallel
    constant needed.
  - New `tests/_script_loader.py` shared helper centralises the
    `importlib.util.spec_from_file_location` boilerplate that the two
    script-under-test files previously duplicated. Both test files now
    import from it.
  - `tests/test_lint_agent_frontmatter.py` and
    `tests/test_harness_session_start.py` now reference symbolic constants
    (`linter.PROTECTED_PATHS`, `constants.DEFAULT_LLM_BASE_URL`) instead
    of inline strings — easier to refactor.
  - Coverage backfill: `_HarnessOrchestrator.dispatch` /
    `stream_dispatch`, `_file_memory_factory`, the
    `memory.enabled=True` branch in `build_orchestrator`, and the git-
    failure branch in `_staged_diff` are now covered. Composition
    coverage 90 % → 100 %; global 98.55 % → 99.11 %. Total tests
    354 → 360.
- **Claude Code PR automation** (Phase 4):
  - `.github/PULL_REQUEST_TEMPLATE.md` with Summary, Changes, Test-plan
    checklist (ruff/mypy/pytest/coverage/frontmatter-lint/manual-smoke),
    ADR link, CHANGELOG link, and per-parent sub-agent review boxes.
  - `docs/adr/_template.md` — copyable ADR skeleton (Status / Context /
    Decision / Consequences / Alternatives / References). The previous
    inline copy in `.github/agents/architect.agent.md` is trimmed to a
    one-line pointer at the template.
  - `pr-watcher` sub-agent under architect — documents the canonical
    `subscribe_pr_activity` lifecycle (subscribe on open, triage events
    by type, push only when confident, escalate via `AskUserQuestion`
    when ambiguous, unsubscribe on close/merge). Declared in the
    `architect.agent.md` `sub_agents:` list, bringing the total to
    13 sub-agents.
  - `CLAUDE.md` sub-agent table updated to include `pr-watcher`;
    `.github/copilot-instructions.md` gains a "PR Workflow" subsection.
- **CI secret-scan fix**: switched the `secret-scan` job from
  `gitleaks/gitleaks-action@v2` (which requires a paid license for org
  accounts) to a direct `curl`+`tar` install of the open-source
  `gitleaks` v8.21.2 binary. Same scan, no license requirement.
- **Claude Code harness enforcement layer** (Phase 3):
  - `.claude/settings.json` with a permissions allowlist for the standard
    test / lint / type-check / coverage / git read-only / gh read-only
    commands; explicit deny for `rm -rf` and `git push --force`. Hooks:
    SessionStart runs `scripts/harness_session_start.py` (warns on missing
    `.venv` and unreachable LM Studio, never fails); PreToolUse on
    Edit/Write runs `scripts/lint_agent_frontmatter.py
    --check-protected-paths` against `src/mangomas/core/agent.py`,
    `errors.py`, and `registry.py`, blocking edits that lack the
    `# approved-breaking-change` marker; PostToolUse runs `ruff
    check --fix` on the touched file; Stop runs `pytest --cov-fail-under=85
    -q` before declaring done. All hook commands are best-effort
    (`|| true`) so a failure never strands a session.
  - `scripts/lint_agent_frontmatter.py` — Pydantic v2-validated linter for
    every `.github/agents/**/*.agent.md` and `.github/skills/**/SKILL.md`.
    Resolves `sub_agents:` slugs against on-disk child files; supports
    `--check-protected-paths` mode for the PreToolUse hook. Module
    constants (`AGENTS_GLOB`, `SKILLS_GLOB`, `PROTECTED_PATHS`,
    `BREAKING_CHANGE_MARKER`, `EXIT_OK`/`EXIT_SCHEMA`/`EXIT_PROTECTED`)
    keep magic literals out of the body.
  - `scripts/harness_session_start.py` — SessionStart hook. Reuses
    `mangomas.telemetry.configure_telemetry` and the existing httpx
    dependency; emits structured logs in the
    `MANGOMAS_HARNESS__METRICS_NAMESPACE` namespace.
  - `HarnessSettings` group in `mangomas.config` (Pydantic v2 `BaseModel`
    - module-level `DEFAULT_HARNESS_*` constants) with `enabled`,
    `metrics_namespace`, `hook_log_level` fields. Defaults are
    backward-compatible (`enabled=False`); env overrides via
    `MANGOMAS_HARNESS__*`.
  - `_HarnessOrchestrator` in `mangomas.composition` — additive
    `Orchestrator` subclass that wraps `dispatch` in a
    `harness.agent_invoke` parent span. Engaged only when
    `cfg.harness.enabled` is `True`; zero overhead and zero behaviour
    change otherwise (existing `orchestrator.dispatch` spans nest
    underneath).
  - CI: new `Frontmatter lint` step in the `lint` job and a new
    `secret-scan` job using `gitleaks/gitleaks-action@v2`.
  - Dev deps: `pyyaml>=6.0`, `types-PyYAML>=6.0` (consumed by the
    frontmatter linter).
  - Tests: `tests/test_lint_agent_frontmatter.py` (15 cases covering
    schema, `sub_agents` resolution, and the protected-path hook),
    `tests/test_harness_settings.py` (defaults + env overrides),
    `tests/test_harness_session_start.py` (venv detection + LM Studio
    probe success/failure paths), and 2 new `test_composition.py` cases
    that confirm the wrapper engages only under `harness.enabled=True`.
    Total +30 cases; per-package coverage floors all hold.
- **Claude Code sub-agents (12 new files)** under `.github/agents/<parent>/`:
  architect → `protocol-auditor`, `layering-auditor`, `adr-author`; backend →
  `llm-adapter-dev`, `storage-adapter-dev`, `orchestrator-dev`,
  `error-taxonomy-dev`; test-engineer → `fake-builder`, `hypothesis-fuzz`,
  `integration-runner`; api-dev → `sse-streamer`, `schema-evolution`. Parent
  agents declare children via a new optional `sub_agents:` frontmatter list;
  the four existing parents (`api-dev`, `architect`, `backend`,
  `test-engineer`) gained this list and remain backward-compatible. `CLAUDE.md`
  and `.github/copilot-instructions.md` document the convention.
- **Claude Code skill library (7 new skills)** under `.github/skills/`:
  `mango-adapter`, `mango-agent-add`, `mango-error`, `mango-observability`,
  `mango-config`, `mango-topology`, `mango-release`. Each codifies an
  existing convention in `CLAUDE.md` (Protocol-first adapters, the 4-step
  agent extension pattern, the `errors.py`/`_ERROR_STATUS`/`test_errors.py`
  lock-step, the `get_tracer` + structured-logging contract, the
  `MANGOMAS_*` env prefix + `DEFAULT_*` constants pattern, the
  `dispatch_pipeline`/`dispatch_fan_out`/`stream_dispatch` topology
  surface, and the conventional-commit + CHANGELOG release flow).
  Modelled exactly on the existing `mango-testing/SKILL.md` frontmatter
  schema (`name`, multiline `description`, `argument-hint`). No source
  changes; documentation only.
- **LM Studio E2E scenarios 2–6** under `tests/lmstudio/`: chat invoke happy path,
  chat stream SSE (token + done frames), buffered-fallback warning via
  `Registry.scoped()`, summarize agent through the public API, and the
  unknown-model 502 error envelope. All are `@pytest.mark.lmstudio` and gated
  on `RUN_LMSTUDIO=1`.
- **Streaming support on `PlannerAgent` and `ReviewerAgent`** via an async
  `stream()` method that mirrors `ChatAgent._do_stream`'s buffered-fallback
  pattern. Both now satisfy the `StreamingAgent` protocol so
  `/agents/{name}/stream` delivers tokens incrementally with no orchestrator
  changes.
- **Per-request correlation IDs** end-to-end. New
  `src/mangomas/api/correlation.py` exposes a `ContextVar` and a
  `CorrelationFilter` for log records. `AccessLogMiddleware` reads
  `X-Request-ID` from inbound headers (falling back to a fresh 8-hex-char
  token), pushes the value into OpenTelemetry baggage as
  `mangomas.correlation_id`, and echoes it on the outgoing response.
- **SecretsProvider seam** (`src/mangomas/secrets/`): `SecretsProvider`
  protocol, `EnvSecretsProvider` env-var backend, and module-level
  `secrets_registry`. `LLMSettings.secret_ref` (new optional field) is
  resolved at orchestrator-build time and used to replace `api_key` when
  set. Cloud backends are deferred to Phase 3.
- **`Registry.scoped()`** context manager for test-scoped provider
  substitution. Restores the prior binding (or removes the entry if absent)
  on block exit, even when the wrapped block raises.
- **Shared LM Studio E2E fixtures** in `tests/lmstudio/conftest.py`:
  `lmstudio_base_url`, `lmstudio_model`, `lmstudio_orchestrator`,
  `lmstudio_app` (ASGITransport over the real `create_app`).

### Changed

- `_llm_registry` renamed to `llm_registry` (public) so tests can swap LLM
  factories via `Registry.scoped()` without poking module internals.
- `AccessLogMiddleware` now emits both `request_id` and `correlation_id`
  fields on every access-log line (today they always carry the same value).
- `scripts/check_coverage.py` adds 100 % floors for `src/mangomas/secrets/*.py`
  and `src/mangomas/correlation.py`.
- **Correlation primitives moved to `src/mangomas/correlation.py`** (top-level)
  to break the `mangomas.api → mangomas.telemetry` import cycle without a
  lazy import. `mangomas.api.correlation` remains as a backwards-compatible
  re-export shim — existing imports continue to work. (Shim removed in v0.3.0.)
- **Streaming buffered-fallback extracted** into
  `mangomas.agents._streaming.stream_with_buffered_fallback`. The three
  agents (`ChatAgent`, `PlannerAgent`, `ReviewerAgent`) now delegate to a
  single helper after building their respective message lists, replacing
  three near-identical 18-line `_do_stream` bodies. The fallback warning
  text is a module-level constant so log-grep filters survive future edits.
- `ruff` pinned to `>=0.11,<1.0` in dev deps; `respx`/`tests.*` mypy
  overrides added so the CI scope (`src tests scripts`) passes `--strict`.

### Fixed

- **CI lint job (PLC0415)**: Local ruff 0.8.0 and CI's newer ruff disagreed on
  whether `PLC0415` (lazy import) was enabled, causing CI to fail with errors
  local couldn't reproduce. Root cause addressed structurally: the lazy import
  in `telemetry.py` was removed (the cycle is gone now that correlation lives
  at top level) and `cli/main.py`'s lazy `build_orchestrator` import was
  promoted to module-level.
- **Inbound `X-Request-ID` sanitisation**: Inbound values are now passed
  through `mangomas.correlation.sanitize_inbound_correlation_id`, which strips
  characters outside `[A-Za-z0-9_\-./:]` (blocking CR/LF log-injection) and
  truncates at `MAX_CORRELATION_ID_LENGTH = 64` characters. Falls back to a
  fresh generated id when the inbound value is empty, whitespace-only, or
  entirely composed of disallowed characters.
- **`X-Request-ID` echoed on error responses**: The middleware now sets the
  header in its `finally` block (so handled `MangomasError` JSONResponses and
  any 4xx/5xx produced by FastAPI exception handlers carry it) and
  synthesises its own `PlainTextResponse` with the header attached when an
  unhandled exception escapes `call_next`, instead of re-raising and losing
  the correlation handle inside Starlette's default `ServerErrorMiddleware`.
- **`Registry` thread-safety**: All mutations and reads now acquire an
  internal `threading.RLock`, matching the thread-safety guarantee documented
  in `docs/architecture/c3-component.md`. `RLock` (not `Lock`) so `scoped()`
  can call `get`/`register` under the same lock without deadlocking.

## [0.1.0] — 2026-05-13

### Fixed

- `LMStudioClient`: wrap raw `httpx` exceptions into typed `LLMTimeout` /
  `LLMUnavailable` / `LLMBadResponse` subclasses across `complete()`, `ping()`,
  and `_stream_impl()` so API responses always carry the structured error
  envelope and correct HTTP status mapping.
- `SQLiteRepository`: serialise all access to the shared connection with a
  `threading.Lock` to make concurrent writes from `dispatch_fan_out` safe.
- `ToolCallParser`: bare `{...}` objects that fail JSON validation now return
  `None` (treated as prose) instead of raising; only fenced ```json``` blocks
  raise `LLMBadResponse` on malformed JSON.
- `FileMemoryRepository`: use UTC for episodic file naming so filenames are
  stable across timezones and cloud regions.
- `SummarizeAgent`: include every message in each historical turn (not only
  the first user message) so multi-message turns retain full context.
- `AccessLogMiddleware`: wrap `call_next` in `try/except/finally` so failed
  requests still emit an INFO access log with status `500` and latency.
- `telemetry.configure_telemetry`: attach `TraceContextFilter` to the
  configured handler (not the root logger) so `trace_id` / `span_id` are
  injected into every log record from child loggers.
- `api/app.py` lifespan: simplify shutdown checks; `ctx.repo.close()` is
  protected by a `None` check rather than `hasattr`.
- `Dockerfile`: create `/app/data` and `/data` and `chown` to the `mangomas`
  user so the default SQLite path and compose volume are writable from the
  non-root runtime user.

### Added

**Core platform**

- `Agent` protocol with `handle(request, ctx)` contract; `StreamingAgent` extension protocol for token-level streaming.
- `Orchestrator` with `dispatch` (buffered) and `stream_dispatch` (async-generator streaming) methods; lazy OpenTelemetry tracer (no module-level tracer capture).
- `Registry[T]` — generic, reusable lookup store; drives both provider and agent wiring.
- `AgentContext` — immutable context injected into every agent invocation (LLM client, turn repository, optional memory repository).

**Agents**

- `ChatAgent` — single-turn conversational agent with streaming fallback and warning log when the active LLM does not implement `StreamingLLMClient`.
- `SummarizeAgent` — fetches recent conversation history and requests an LLM summary.
- `ToolAgent` — multi-step control loop with tool-call parsing and execution.
- `PlannerAgent` / `ReviewerAgent` — plan-then-review composition pattern.

**Adapters**

- `LMStudioClient` — OpenAI-compatible HTTP adapter targeting `/v1/chat/completions` and `/v1/models`; supports buffered completion, streaming, ping, and graceful close via `aclose()`.
- `SQLiteRepository` — lightweight `TurnRepository` implementation backed by SQLite.
- File-based memory provider.

**API**

- FastAPI application factory `create_app(orchestrator=None)` — lifespan manages startup/shutdown.
- Routes: `GET /healthz`, `GET /health` (alias), `GET /readyz`, `GET /ready` (alias), `GET /agents`, `POST /agents/{name}/invoke`, `POST /agents/{name}/stream`.
- JSON SSE envelope: `{"event": "token", "data": {"content": "..."}, "content": "..."}` with `{"event": "done"}` sentinel; top-level `content` field kept for backwards compatibility.
- `AccessLogMiddleware` — per-request structured access log.
- `TraceMiddleware` — OpenTelemetry span per request.
- Structured error envelope `{"error": "...", "message": "...", "detail": "..."}` mapped from domain error classes via MRO-based `_error_status`.

**CLI**

- `mangomas chat` — interactive single-turn CLI backed by the full agent stack.

**Composition**

- `agent_registry: Registry[AgentFactory]` — seeded with `chat` and `summarize`; extensible without core changes.
- `_llm_registry` and `_storage_registry` — provider registries for LLM and storage adapters.
- `build_orchestrator(settings)` — assembles the full runtime from settings alone; no hardcoded class names outside `composition.py`.

**Observability**

- Structured logging throughout; `extra={}` fields on all error and warning paths.
- OpenTelemetry tracing via `opentelemetry-sdk`; console exporter for local development.
- `/readyz` aggregates LLM ping and DB connectivity into a `ReadinessReport`.

**Infrastructure**

- Multi-stage Dockerfile; runtime stage runs as non-root user `mangomas`, honours `$PORT`, and includes a `HEALTHCHECK` against `/healthz`.
- `.github/workflows/ci.yml` — ruff check, ruff format --check, mypy --strict over `src tests scripts`, pytest with coverage, per-package coverage floors, codecov upload.
- `pyproject.toml` — hatchling build, all dev tooling configured, `asyncio_mode = "auto"`, `lmstudio` and `integration` pytest markers registered.
- `pyrightconfig.json` and minimal `typings/hypothesis` stubs for VS Code editor parity with CLI mypy.

**Documentation**

- `docs/adr/0001-cloud-targets.md` — cloud target swap matrix (ADR-001).

### Changed

- mypy strict gate widened from `src` only to `src tests scripts` (60 source files).
- Provider wiring moved from ad-hoc class instantiation to registry-based composition; new providers require no changes to core or API layers.
- `Orchestrator` tracer changed from module-level capture to lazy `trace.get_tracer(__name__)` call inside method bodies.

### Security / Operations

- Docker runtime uses a non-root user; no secrets or credentials in the image.
- All configuration is env-driven via `MANGOMAS_*` prefix; no hardcoded endpoints, model ids, or credentials in source.
- `.gitignore` excludes `.venv/`, `data/`, `memory/`, `.env`, coverage artefacts, caches, and generated files.
- Request-scoped tracing without leaking spans across async contexts.

---

[Unreleased]: https://github.com/Mango-Metrics-NLM/MangoMas_V2/compare/v0.5.1...HEAD
[0.5.1]: https://github.com/Mango-Metrics-NLM/MangoMas_V2/compare/v0.5.0...v0.5.1
[0.5.0]: https://github.com/Mango-Metrics-NLM/MangoMas_V2/releases/tag/v0.5.0
[0.4.0]: https://github.com/Mango-Metrics-NLM/MangoMas_V2/releases/tag/v0.4.0
[0.3.1]: https://github.com/Mango-Metrics-NLM/MangoMas_V2/releases/tag/v0.3.1
[0.3.0]: https://github.com/Mango-Metrics-NLM/MangoMas_V2/releases/tag/v0.3.0
[0.2.0]: https://github.com/Mango-Metrics-NLM/MangoMas_V2/releases/tag/v0.2.0
[0.1.0]: https://github.com/Mango-Metrics-NLM/MangoMas_V2/releases/tag/v0.1.0
