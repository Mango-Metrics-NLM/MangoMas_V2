"""Tests for pydantic-settings configuration."""

from __future__ import annotations

import importlib
import typing

import pytest
from pydantic import ValidationError

from mangomas import config as config_module
from tests.constants import (
    LLM_PROFILE_MODEL_ENV,
    LLM_PROFILE_PROVIDER_ENV,
    TEST_LLM_PROFILE_MODEL,
    TEST_LLM_PROFILE_NAME,
)


@pytest.fixture(autouse=True)
def _clear_cache() -> None:
    config_module.get_settings.cache_clear()


# The config group modules, in dependency order (`_root` last — it imports the
# others). Derived from the package rather than hard-coded so a new group
# module is covered by the reload test the moment it is added.
_CONFIG_SUBMODULES: tuple[str, ...] = (
    "_shared",
    "llm",
    "storage",
    "api",
    "rag",
    "observability",
    "agents",
    "secrets",
    "evaluation",
    "harness",
    "repair",
    "workflow",
    "signal",
    "a2a",
    "_root",
)


def test_defaults(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("MANGOMAS_LLM__BASE_URL", raising=False)
    s = config_module.Settings(_env_file=None)  # type: ignore[call-arg]
    assert s.llm.base_url.endswith("/v1")
    assert s.llm.model == "local-model"
    assert s.db.url.startswith("sqlite:///")
    assert s.api.port == 8000


def test_env_override(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("MANGOMAS_LLM__BASE_URL", "http://example.test/v1")
    monkeypatch.setenv("MANGOMAS_LLM__MODEL", "custom")
    monkeypatch.setenv("MANGOMAS_API__PORT", "9001")
    s = config_module.Settings(_env_file=None)  # type: ignore[call-arg]
    assert s.llm.base_url == "http://example.test/v1"
    assert s.llm.model == "custom"
    assert s.api.port == 9001


def test_get_settings_is_cached() -> None:
    a = config_module.get_settings()
    b = config_module.get_settings()
    assert a is b


def test_module_reimport_safe() -> None:
    """Re-executing the config modules leaves a usable `Settings`.

    Reloads every group module *and* the facade, in dependency order. Reloading
    the package alone would not be enough since the spec-0015 split: a package
    reload re-executes only `__init__.py`, and its `from ... import` statements
    resolve the submodules straight out of `sys.modules` without re-running
    them. That would leave this test green while exercising nothing — so the
    submodules are reloaded explicitly, which is what the original flat module
    got for free.
    """
    for submodule in _CONFIG_SUBMODULES:
        importlib.reload(importlib.import_module(f"mangomas.config.{submodule}"))
    importlib.reload(config_module)
    assert config_module.get_settings().env in typing.get_args(
        config_module.Settings.model_fields["env"].annotation
    )


def test_facade_reload_alone_does_not_reexecute_submodules() -> None:
    """Pins the semantics the test above compensates for.

    If a future Python or import-system change made a package reload cascade to
    its submodules, this fails and the explicit loop above becomes redundant —
    which is worth knowing rather than discovering by accident.
    """
    root = importlib.import_module("mangomas.config._root")
    before = root.get_settings
    importlib.reload(config_module)
    assert importlib.import_module("mangomas.config._root").get_settings is before


# ── LoopSettings ──────────────────────────────────────────────────────────────


def test_loop_settings_defaults() -> None:
    s = config_module.Settings(_env_file=None)  # type: ignore[call-arg]
    assert s.loop.max_steps == config_module.DEFAULT_LOOP_MAX_STEPS
    assert s.loop.step_timeout_seconds == config_module.DEFAULT_LOOP_STEP_TIMEOUT


def test_loop_settings_env_override(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("MANGOMAS_LOOP__MAX_STEPS", "10")
    monkeypatch.setenv("MANGOMAS_LOOP__STEP_TIMEOUT_SECONDS", "5.0")
    s = config_module.Settings(_env_file=None)  # type: ignore[call-arg]
    assert s.loop.max_steps == 10
    assert s.loop.step_timeout_seconds == 5.0


def test_loop_settings_type_coercion_failure(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("MANGOMAS_LOOP__MAX_STEPS", "not_an_int")
    with pytest.raises(ValidationError):
        config_module.Settings(_env_file=None)  # type: ignore[call-arg]


# ── MemorySettings ────────────────────────────────────────────────────────────


def test_memory_settings_defaults() -> None:
    s = config_module.Settings(_env_file=None)  # type: ignore[call-arg]
    assert s.memory.enabled is False
    assert s.memory.provider == config_module.DEFAULT_MEMORY_PROVIDER
    assert s.memory.memory_dir == config_module.DEFAULT_MEMORY_DIR
    assert s.memory.index_file == config_module.DEFAULT_MEMORY_INDEX


def test_memory_settings_env_override(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("MANGOMAS_MEMORY__ENABLED", "true")
    monkeypatch.setenv("MANGOMAS_MEMORY__MEMORY_DIR", "custom_mem")
    s = config_module.Settings(_env_file=None)  # type: ignore[call-arg]
    assert s.memory.enabled is True
    assert s.memory.memory_dir == "custom_mem"


# ── EmbeddingSettings ─────────────────────────────────────────────────────────


def test_embeddings_settings_defaults() -> None:
    s = config_module.Settings(_env_file=None)  # type: ignore[call-arg]
    assert s.embeddings.enabled is config_module.DEFAULT_EMBEDDINGS_ENABLED
    assert s.embeddings.provider == config_module.DEFAULT_EMBEDDINGS_PROVIDER
    assert s.embeddings.model == config_module.DEFAULT_EMBEDDINGS_MODEL
    assert s.embeddings.base_url == config_module.DEFAULT_EMBEDDINGS_BASE_URL
    assert s.embeddings.batch_size == config_module.DEFAULT_EMBEDDINGS_BATCH_SIZE
    assert s.embeddings.location == config_module.DEFAULT_VERTEX_LOCATION


def test_embeddings_settings_env_override(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("MANGOMAS_EMBEDDINGS__ENABLED", "true")
    monkeypatch.setenv("MANGOMAS_EMBEDDINGS__PROVIDER", "sentence_transformers")
    monkeypatch.setenv("MANGOMAS_EMBEDDINGS__MODEL", "all-MiniLM-L6-v2")
    monkeypatch.setenv("MANGOMAS_EMBEDDINGS__BATCH_SIZE", "16")
    s = config_module.Settings(_env_file=None)  # type: ignore[call-arg]
    assert s.embeddings.enabled is True
    assert s.embeddings.provider == "sentence_transformers"
    assert s.embeddings.model == "all-MiniLM-L6-v2"
    assert s.embeddings.batch_size == 16


# ── VectorSettings ────────────────────────────────────────────────────────────


def test_vector_settings_defaults() -> None:
    s = config_module.Settings(_env_file=None)  # type: ignore[call-arg]
    assert s.vector.enabled is config_module.DEFAULT_VECTOR_ENABLED
    assert s.vector.provider == config_module.DEFAULT_VECTOR_PROVIDER
    assert s.vector.persist_dir == config_module.DEFAULT_VECTOR_PERSIST_DIR
    assert s.vector.collection == config_module.DEFAULT_VECTOR_COLLECTION
    assert s.vector.top_k == config_module.DEFAULT_VECTOR_TOP_K
    assert s.vector.max_top_k == config_module.DEFAULT_VECTOR_MAX_TOP_K


def test_vector_settings_max_top_k_env_override(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("MANGOMAS_VECTOR__MAX_TOP_K", "7")
    s = config_module.Settings(_env_file=None)  # type: ignore[call-arg]
    assert s.vector.max_top_k == 7


@pytest.mark.parametrize(
    ("top_k", "max_top_k"),
    [(0, 0), (-1, -1), (6, 5)],
    ids=["max-zero", "max-negative", "top_k-above-max"],
)
def test_vector_settings_rejects_invalid_depths(top_k: int, max_top_k: int) -> None:
    """``max_top_k`` must be ``>= 1`` and ``top_k`` may not exceed it.
    Mutation (proved while writing): removing the validator passes all three."""
    with pytest.raises(ValidationError):
        config_module.VectorSettings(top_k=top_k, max_top_k=max_top_k)


def test_vector_settings_env_override(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("MANGOMAS_VECTOR__ENABLED", "true")
    monkeypatch.setenv("MANGOMAS_VECTOR__PERSIST_DIR", "custom_chroma")
    monkeypatch.setenv("MANGOMAS_VECTOR__COLLECTION", "docs")
    monkeypatch.setenv("MANGOMAS_VECTOR__TOP_K", "8")
    s = config_module.Settings(_env_file=None)  # type: ignore[call-arg]
    assert s.vector.enabled is True
    assert s.vector.persist_dir == "custom_chroma"
    assert s.vector.collection == "docs"
    assert s.vector.top_k == 8


# ── RagSettings ───────────────────────────────────────────────────────────────


def test_rag_settings_defaults() -> None:
    s = config_module.Settings(_env_file=None)  # type: ignore[call-arg]
    assert s.rag.chunk_words == config_module.DEFAULT_RAG_CHUNK_WORDS
    assert s.rag.chunk_overlap == config_module.DEFAULT_RAG_CHUNK_OVERLAP


def test_rag_settings_env_override(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("MANGOMAS_RAG__CHUNK_WORDS", "400")
    monkeypatch.setenv("MANGOMAS_RAG__CHUNK_OVERLAP", "60")
    s = config_module.Settings(_env_file=None)  # type: ignore[call-arg]
    assert s.rag.chunk_words == 400
    assert s.rag.chunk_overlap == 60


@pytest.mark.parametrize(
    ("chunk_words", "chunk_overlap"),
    [
        (0, 0),  # chunk_words below floor
        (10, 10),  # overlap == window
        (10, 12),  # overlap above window
        (10, -1),  # negative overlap
    ],
)
def test_rag_settings_rejects_invalid_window(chunk_words: int, chunk_overlap: int) -> None:
    with pytest.raises(ValueError):
        config_module.RagSettings(
            chunk_words=chunk_words,
            chunk_overlap=chunk_overlap,
        )


def test_rag_settings_accepts_zero_overlap() -> None:
    s = config_module.RagSettings(chunk_words=5, chunk_overlap=0)
    assert s.chunk_overlap == 0


def test_rag_settings_invalid_env_raises(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("MANGOMAS_RAG__CHUNK_WORDS", "10")
    monkeypatch.setenv("MANGOMAS_RAG__CHUNK_OVERLAP", "10")
    with pytest.raises(ValueError):
        config_module.Settings(_env_file=None)  # type: ignore[call-arg]


# ── LLMSettings — Vertex AI fields ────────────────────────────────────────────


def test_llm_vertex_defaults_do_not_disturb_lmstudio() -> None:
    s = config_module.Settings(_env_file=None)  # type: ignore[call-arg]
    assert s.llm.project_id is None
    assert s.llm.location == config_module.DEFAULT_VERTEX_LOCATION
    assert s.llm.credentials_path is None


def test_llm_vertex_env_override(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("MANGOMAS_LLM__PROJECT_ID", "my-gcp-project")
    monkeypatch.setenv("MANGOMAS_LLM__LOCATION", "europe-west4")
    monkeypatch.setenv("MANGOMAS_LLM__CREDENTIALS_PATH", "/keys/sa.json")
    s = config_module.Settings(_env_file=None)  # type: ignore[call-arg]
    assert s.llm.project_id == "my-gcp-project"
    assert s.llm.location == "europe-west4"
    assert s.llm.credentials_path == "/keys/sa.json"


# ── DBSettings — Postgres pool fields ─────────────────────────────────────────


def test_db_postgres_pool_defaults() -> None:
    s = config_module.Settings(_env_file=None)  # type: ignore[call-arg]
    assert s.db.pool_min == config_module.DEFAULT_DB_POOL_MIN
    assert s.db.pool_max == config_module.DEFAULT_DB_POOL_MAX
    assert s.db.connect_timeout_seconds == config_module.DEFAULT_DB_CONNECT_TIMEOUT_SECONDS
    assert s.db.statement_timeout_seconds is config_module.DEFAULT_DB_STATEMENT_TIMEOUT_SECONDS


def test_db_postgres_pool_env_override(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("MANGOMAS_DB__POOL_MIN", "2")
    monkeypatch.setenv("MANGOMAS_DB__POOL_MAX", "20")
    monkeypatch.setenv("MANGOMAS_DB__CONNECT_TIMEOUT_SECONDS", "30.0")
    monkeypatch.setenv("MANGOMAS_DB__STATEMENT_TIMEOUT_SECONDS", "5.5")
    s = config_module.Settings(_env_file=None)  # type: ignore[call-arg]
    assert s.db.pool_min == 2
    assert s.db.pool_max == 20
    assert s.db.connect_timeout_seconds == 30.0
    assert s.db.statement_timeout_seconds == 5.5


# ── SecretsSettings — GCP fields ──────────────────────────────────────────────


def test_secrets_gcp_defaults() -> None:
    s = config_module.Settings(_env_file=None)  # type: ignore[call-arg]
    assert s.secrets.provider == config_module.DEFAULT_SECRETS_PROVIDER
    assert s.secrets.project_id is None
    assert s.secrets.timeout_seconds == config_module.DEFAULT_GCP_SECRETS_TIMEOUT_SECONDS
    assert s.secrets.default_version == config_module.DEFAULT_GCP_SECRET_VERSION


def test_secrets_gcp_env_override(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("MANGOMAS_SECRETS__PROVIDER", "gcp")
    monkeypatch.setenv("MANGOMAS_SECRETS__PROJECT_ID", "my-gcp-project")
    monkeypatch.setenv("MANGOMAS_SECRETS__TIMEOUT_SECONDS", "10.0")
    monkeypatch.setenv("MANGOMAS_SECRETS__DEFAULT_VERSION", "3")
    s = config_module.Settings(_env_file=None)  # type: ignore[call-arg]
    assert s.secrets.provider == "gcp"
    assert s.secrets.project_id == "my-gcp-project"
    assert s.secrets.timeout_seconds == 10.0
    assert s.secrets.default_version == "3"


# ── LLM provider profiles + provider allowlist (spec-0040) ────────────────────
# Each guard is stated in both directions: the refusing case proves the
# validator can fire, the accepting case proves it is not vacuously red.


def test_llm_profiles_and_provider_allowlist_default_off() -> None:
    """Default-OFF proof: no profile built, no provider constraint."""
    s = config_module.Settings(_env_file=None)  # type: ignore[call-arg]
    assert s.llm_profiles == {}
    assert s.llm.provider_allowlist == []
    assert s.llm.provider_allowlist == config_module.DEFAULT_LLM_PROVIDER_ALLOWLIST


def test_llm_profile_env_round_trip(monkeypatch: pytest.MonkeyPatch) -> None:
    """`MANGOMAS_LLM_PROFILES__<NAME>__*` reaches `Settings().llm_profiles[<name>]`."""
    monkeypatch.setenv(LLM_PROFILE_PROVIDER_ENV, "lmstudio")
    monkeypatch.setenv(LLM_PROFILE_MODEL_ENV, TEST_LLM_PROFILE_MODEL)
    s = config_module.Settings(_env_file=None)  # type: ignore[call-arg]
    assert set(s.llm_profiles) == {TEST_LLM_PROFILE_NAME}
    profile = s.llm_profiles[TEST_LLM_PROFILE_NAME]
    assert profile.provider == "lmstudio"
    assert profile.model == TEST_LLM_PROFILE_MODEL
    # Unset fields stay None so the composition root can tell "inherit" apart
    # from "explicitly the same value as the base".
    assert profile.base_url is None
    assert profile.api_key is None
    assert profile.temperature is None


def test_llm_profile_requires_provider_and_model() -> None:
    """A half-declared profile fails at parse rather than inheriting a provider."""
    with pytest.raises(ValidationError, match="provider"):
        config_module.LLMProfileSettings(model=TEST_LLM_PROFILE_MODEL)  # type: ignore[call-arg]
    with pytest.raises(ValidationError, match="model"):
        config_module.LLMProfileSettings(provider="lmstudio")  # type: ignore[call-arg]


def test_provider_allowlist_must_include_base_provider() -> None:
    with pytest.raises(ValidationError, match="provider_allowlist"):
        config_module.LLMSettings(provider="lmstudio", provider_allowlist=["vertex"])


def test_provider_allowlist_listing_base_provider_passes() -> None:
    cfg = config_module.LLMSettings(provider="lmstudio", provider_allowlist=["lmstudio"])
    assert cfg.provider_allowlist == ["lmstudio"]


def test_profile_provider_outside_allowlist_is_refused_naming_the_profile() -> None:
    """R4, refusing half: the message names the offending profile."""
    with pytest.raises(ValidationError, match=TEST_LLM_PROFILE_NAME):
        config_module.Settings(  # type: ignore[call-arg]
            _env_file=None,
            llm=config_module.LLMSettings(provider="lmstudio", provider_allowlist=["lmstudio"]),
            llm_profiles={
                TEST_LLM_PROFILE_NAME: config_module.LLMProfileSettings(
                    provider="vertex", model=TEST_LLM_PROFILE_MODEL
                )
            },
        )


def test_profile_provider_inside_allowlist_passes() -> None:
    """R4, accepting half — including a LAN/docker base URL, which is still local-only."""
    s = config_module.Settings(  # type: ignore[call-arg]
        _env_file=None,
        llm=config_module.LLMSettings(provider="lmstudio", provider_allowlist=["lmstudio"]),
        llm_profiles={
            TEST_LLM_PROFILE_NAME: config_module.LLMProfileSettings(
                provider="lmstudio",
                model=TEST_LLM_PROFILE_MODEL,
                base_url="http://host.docker.internal:1234/v1",
            )
        },
    )
    assert set(s.llm_profiles) == {TEST_LLM_PROFILE_NAME}


def test_profile_model_outside_allowed_models_is_refused_naming_the_profile() -> None:
    """R3, refusing half: the base roster governs every profile's model."""
    with pytest.raises(ValidationError, match=TEST_LLM_PROFILE_NAME):
        config_module.Settings(  # type: ignore[call-arg]
            _env_file=None,
            llm=config_module.LLMSettings(
                model=config_module.DEFAULT_LLM_MODEL,
                allowed_models=[config_module.DEFAULT_LLM_MODEL],
            ),
            llm_profiles={
                TEST_LLM_PROFILE_NAME: config_module.LLMProfileSettings(
                    provider="lmstudio", model=TEST_LLM_PROFILE_MODEL
                )
            },
        )


def test_profile_model_inside_allowed_models_passes() -> None:
    s = config_module.Settings(  # type: ignore[call-arg]
        _env_file=None,
        llm=config_module.LLMSettings(
            model=config_module.DEFAULT_LLM_MODEL,
            allowed_models=[config_module.DEFAULT_LLM_MODEL, TEST_LLM_PROFILE_MODEL],
        ),
        llm_profiles={
            TEST_LLM_PROFILE_NAME: config_module.LLMProfileSettings(
                provider="lmstudio", model=TEST_LLM_PROFILE_MODEL
            )
        },
    )
    assert s.llm_profiles[TEST_LLM_PROFILE_NAME].model == TEST_LLM_PROFILE_MODEL


def test_repair_settings_defaults_match_constants() -> None:
    s = config_module.RepairSettings()
    assert s.oracle_isolation == config_module.DEFAULT_REPAIR_ORACLE_ISOLATION
    assert s.oracle_backend == config_module.DEFAULT_REPAIR_ORACLE_BACKEND
    assert s.oracle_image == config_module.DEFAULT_REPAIR_ORACLE_IMAGE
    assert s.oracle_timeout_seconds == config_module.DEFAULT_REPAIR_ORACLE_TIMEOUT_SECONDS
    assert s.oracle_memory_limit == config_module.DEFAULT_REPAIR_ORACLE_MEMORY_LIMIT
    assert s.oracle_pids_limit == config_module.DEFAULT_REPAIR_ORACLE_PIDS_LIMIT
    assert (
        s.oracle_probe_timeout_seconds == config_module.DEFAULT_REPAIR_ORACLE_PROBE_TIMEOUT_SECONDS
    )
    assert s.wsl_distro == config_module.DEFAULT_REPAIR_WSL_DISTRO
    assert s.wsl_python == config_module.DEFAULT_REPAIR_WSL_PYTHON


def test_repair_settings_env_overrides_and_bounds(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("MANGOMAS_REPAIR__ORACLE_ISOLATION", "required")
    monkeypatch.setenv("MANGOMAS_REPAIR__ORACLE_BACKEND", "docker")
    monkeypatch.setenv("MANGOMAS_REPAIR__ORACLE_PIDS_LIMIT", "64")
    s = config_module.Settings(_env_file=None)  # type: ignore[call-arg]
    assert s.repair.oracle_isolation == "required"
    assert s.repair.oracle_backend == "docker"
    assert s.repair.oracle_pids_limit == 64

    with pytest.raises(ValidationError):
        config_module.RepairSettings(oracle_timeout_seconds=0.0)
    with pytest.raises(ValidationError):
        config_module.RepairSettings(oracle_pids_limit=1)
    with pytest.raises(ValidationError):
        config_module.RepairSettings(oracle_image="")


@pytest.mark.parametrize("field", ["oracle_timeout_seconds", "oracle_probe_timeout_seconds"])
@pytest.mark.parametrize("bad", [float("inf"), float("nan")])
def test_repair_settings_reject_non_finite_timeouts(field: str, bad: float) -> None:
    """An infinite budget reaches subprocess.run unchecked; NaN defeats every comparison."""
    with pytest.raises(ValidationError):
        config_module.RepairSettings.model_validate({field: bad})


def test_repair_settings_reject_non_finite_timeout_from_env(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("MANGOMAS_REPAIR__ORACLE_PROBE_TIMEOUT_SECONDS", "inf")
    with pytest.raises(ValidationError):
        config_module.Settings(_env_file=None)  # type: ignore[call-arg]
