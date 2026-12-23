"""Composition root: build the orchestrator with adapters wired via registries.

The module-level ``llm_registry`` and ``_storage_registry`` are seeded once at
import time.  ``build_orchestrator`` reads ``settings.llm.provider`` and
``settings.db.provider`` to look up the appropriate factory, constructs adapters,
and registers all agents with the orchestrator.

Adding a new LLM or storage provider requires only:
  1. Implementing the corresponding Protocol (``LLMClient`` / ``TurnRepository``).
  2. Calling ``llm_registry.register(name, factory)`` in the appropriate factory module.

This module is a public facade that re-exports all composition APIs, ensuring
backward compatibility. Internal imports should reference the specific submodules
(e.g., ``from mangomas.composition.llm import _lmstudio_factory``), but external
callers can use the unified ``mangomas.composition`` namespace.
"""

from __future__ import annotations

# Import agents to trigger default agent registration at module import time
# (must happen before builder is imported, or before registries are accessed)
import mangomas.composition.agents  # noqa: F401

# Imports needed for test monkeypatching
from mangomas.adapters.llm import VertexClient as VertexClient

# Profile-selection seam (spec-0040): the extras/metadata keys and the pure
# selector live beside the agents' resolver so reader and writer cannot drift;
# re-exported here because ``api/`` depends on ``composition`` and ``core``
# only, never on ``agents`` directly.
from mangomas.agents._prompt import (
    LLM_PROFILE_INFO_EXTRAS_KEY as LLM_PROFILE_INFO_EXTRAS_KEY,
)
from mangomas.agents._prompt import (
    LLM_PROFILE_METADATA_KEY as LLM_PROFILE_METADATA_KEY,
)
from mangomas.agents._prompt import (
    LLM_PROFILES_EXTRAS_KEY as LLM_PROFILES_EXTRAS_KEY,
)
from mangomas.agents._prompt import (
    select_llm_profile as select_llm_profile,
)
from mangomas.agents.discovery import ensure_agent_plugins as ensure_agent_plugins

# Registries (used by tests via Registry.scoped and by builder)
from mangomas.composition._registries import (
    AgentFactory as AgentFactory,
)
from mangomas.composition._registries import (
    _memory_registry as _memory_registry,
)
from mangomas.composition._registries import (
    _storage_registry as _storage_registry,
)
from mangomas.composition._registries import (
    _vector_registry as _vector_registry,
)
from mangomas.composition._registries import (
    agent_registry as agent_registry,
)
from mangomas.composition._registries import (
    embedding_registry as embedding_registry,
)
from mangomas.composition._registries import (
    llm_registry as llm_registry,
)

# The built-in agent table and the structured-agent schema map derived from it.
# Re-exported here per ADR-0019's facade contract; ``STRUCTURED_AGENT_FIELDS`` is
# what callers pass to ``load_workflow(structured_agents=...)``.
from mangomas.composition.agents import (
    DEFAULT_AGENTS as DEFAULT_AGENTS,
)
from mangomas.composition.agents import (
    STRUCTURED_AGENT_FIELDS as STRUCTURED_AGENT_FIELDS,
)
from mangomas.composition.agents import (
    STRUCTURED_AGENT_FIELDS_EXTRAS_KEY as STRUCTURED_AGENT_FIELDS_EXTRAS_KEY,
)
from mangomas.composition.agents import (
    describe_schema as describe_schema,
)
from mangomas.composition.agents import (
    structured_agent_schemas as structured_agent_schemas,
)
from mangomas.composition.agents import (
    structured_agent_schemas_for_instances as structured_agent_schemas_for_instances,
)

# Public API (main functions)
from mangomas.composition.builder import build_orchestrator as build_orchestrator
from mangomas.composition.builder import (
    warn_if_step_budget_below_llm_timeout as warn_if_step_budget_below_llm_timeout,
)

# Embedding factories (used by tests for direct testing)
from mangomas.composition.embeddings import (
    _lmstudio_embedding_factory as _lmstudio_embedding_factory,
)
from mangomas.composition.embeddings import (
    _sentence_transformers_embedding_factory as _sentence_transformers_embedding_factory,
)
from mangomas.composition.embeddings import (
    _vertex_embedding_factory as _vertex_embedding_factory,
)

# Harness orchestrator (used by builder and tests)
from mangomas.composition.harness import (
    _HarnessOrchestrator as _HarnessOrchestrator,
)

# LLM factories (used by tests for direct testing)
from mangomas.composition.llm import (
    LLMProfiles as LLMProfiles,
)
from mangomas.composition.llm import (
    _AgentLLMOverrideCloseMixin as _AgentLLMOverrideCloseMixin,
)
from mangomas.composition.llm import (
    _LLMProfileDispatchMixin as _LLMProfileDispatchMixin,
)
from mangomas.composition.llm import (
    _lmstudio_factory as _lmstudio_factory,
)
from mangomas.composition.llm import (
    _vertex_factory as _vertex_factory,
)
from mangomas.composition.llm import (
    build_agent_llm_overrides as build_agent_llm_overrides,
)
from mangomas.composition.llm import (
    build_llm_profiles as build_llm_profiles,
)

# Memory factory (used by tests for direct testing)
from mangomas.composition.memory import (
    _file_memory_factory as _file_memory_factory,
)

# RAG factory (used by builder and tests)
from mangomas.composition.rag import (
    _build_rag_tools as _build_rag_tools,
)

# Repair-loop oracle isolation factory (spec-0044 / ADR-0040)
from mangomas.composition.repair import (
    AUTO_ORACLE_BACKENDS as AUTO_ORACLE_BACKENDS,
)
from mangomas.composition.repair import (
    build_oracle_isolation as build_oracle_isolation,
)
from mangomas.composition.repair import (
    run_repair_oracle as run_repair_oracle,
)

# Secrets resolution (used by builder and tests)
from mangomas.composition.secrets import (
    _build_gcp_secrets_provider as _build_gcp_secrets_provider,
)
from mangomas.composition.secrets import (
    _resolve_llm_secrets as _resolve_llm_secrets,
)
from mangomas.composition.secrets import (
    ensure_secrets_provider as ensure_secrets_provider,
)
from mangomas.composition.signal import (
    _attach_cognitive_extras as _attach_cognitive_extras,
)

# Storage factories (used by tests for direct testing)
from mangomas.composition.storage import (
    _postgres_factory as _postgres_factory,
)
from mangomas.composition.storage import (
    _sqlite_factory as _sqlite_factory,
)

# Vector factory (used by tests for direct testing)
from mangomas.composition.vector import (
    _chroma_vector_factory as _chroma_vector_factory,
)
from mangomas.secrets import secrets_registry as secrets_registry

__all__ = [
    "AUTO_ORACLE_BACKENDS",
    "DEFAULT_AGENTS",
    "LLM_PROFILES_EXTRAS_KEY",
    "LLM_PROFILE_INFO_EXTRAS_KEY",
    "LLM_PROFILE_METADATA_KEY",
    "STRUCTURED_AGENT_FIELDS",
    "STRUCTURED_AGENT_FIELDS_EXTRAS_KEY",
    "AgentFactory",
    "LLMProfiles",
    "VertexClient",
    "_AgentLLMOverrideCloseMixin",
    "_HarnessOrchestrator",
    "_LLMProfileDispatchMixin",
    "_attach_cognitive_extras",
    "_build_gcp_secrets_provider",
    "_build_rag_tools",
    "_chroma_vector_factory",
    "_file_memory_factory",
    "_lmstudio_embedding_factory",
    "_lmstudio_factory",
    "_memory_registry",
    "_postgres_factory",
    "_resolve_llm_secrets",
    "_sentence_transformers_embedding_factory",
    "_sqlite_factory",
    "_storage_registry",
    "_vector_registry",
    "_vertex_embedding_factory",
    "_vertex_factory",
    "agent_registry",
    "build_agent_llm_overrides",
    "build_llm_profiles",
    "build_oracle_isolation",
    "build_orchestrator",
    "describe_schema",
    "embedding_registry",
    "ensure_agent_plugins",
    "ensure_secrets_provider",
    "llm_registry",
    "run_repair_oracle",
    "secrets_registry",
    "select_llm_profile",
    "structured_agent_schemas",
    "structured_agent_schemas_for_instances",
    "warn_if_step_budget_below_llm_timeout",
]
