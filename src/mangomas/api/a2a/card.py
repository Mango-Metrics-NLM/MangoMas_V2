"""Agent Card construction: one card per exposed Mango-Mas agent.

The card advertises only what the server enforces (ADR-0033): streaming
because the SDK serves ``SendStreamingMessage``, no push notifications, and a
security scheme only when ``require_auth`` actually guards the endpoint.
"""

from __future__ import annotations

from a2a.types import (
    AgentCapabilities,
    AgentCard,
    AgentInterface,
    AgentSkill,
    APIKeySecurityScheme,
    HTTPAuthSecurityScheme,
    SecurityRequirement,
    SecurityScheme,
    StringList,
)

from mangomas.api.auth import API_KEY_HEADER, BEARER_SCHEME

A2A_PATH_PREFIX = "/a2a"
AGENT_CARD_PATH = "/.well-known/agent-card.json"
JSONRPC_BINDING = "JSONRPC"
PROTOCOL_VERSION = "1.0"
TEXT_MEDIA_TYPE = "text/plain"

_BEARER_SCHEME_NAME = "bearer"
_API_KEY_SCHEME_NAME = "apiKey"
_API_KEY_LOCATION = "header"


def agent_path(agent: str) -> str:
    """Return the JSON-RPC path for *agent*, relative to the app root."""
    return f"{A2A_PATH_PREFIX}/{agent}"


def _security(card: AgentCard) -> None:
    """Declare the two credentials ``require_auth`` accepts; either one suffices."""
    card.security_schemes[_BEARER_SCHEME_NAME].CopyFrom(
        SecurityScheme(http_auth_security_scheme=HTTPAuthSecurityScheme(scheme=BEARER_SCHEME))
    )
    card.security_schemes[_API_KEY_SCHEME_NAME].CopyFrom(
        SecurityScheme(
            api_key_security_scheme=APIKeySecurityScheme(
                location=_API_KEY_LOCATION, name=API_KEY_HEADER
            )
        )
    )
    for name in (_BEARER_SCHEME_NAME, _API_KEY_SCHEME_NAME):
        requirement = SecurityRequirement()
        requirement.schemes[name].CopyFrom(StringList())
        card.security_requirements.append(requirement)


def build_agent_card(agent: str, *, public_url: str, version: str, auth_enabled: bool) -> AgentCard:
    """Build the card for one agent. Its single skill's ``id`` is the registry name."""
    card = AgentCard(
        name=agent,
        description=f"Mango-Mas agent {agent!r}, served over A2A.",
        version=version,
        supported_interfaces=[
            AgentInterface(
                url=f"{public_url.rstrip('/')}{agent_path(agent)}",
                protocol_binding=JSONRPC_BINDING,
                protocol_version=PROTOCOL_VERSION,
            )
        ],
        capabilities=AgentCapabilities(streaming=True, push_notifications=False),
        default_input_modes=[TEXT_MEDIA_TYPE],
        default_output_modes=[TEXT_MEDIA_TYPE],
        skills=[
            AgentSkill(
                id=agent,
                name=agent,
                description=f"Dispatches the message to the {agent!r} agent.",
                tags=[agent],
            )
        ],
    )
    if auth_enabled:
        _security(card)
    return card
