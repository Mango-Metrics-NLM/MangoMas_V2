"""Projection between A2A messages and the string-only ``AgentRequest``.

Inbound text is user content: it always becomes a ``role="user"`` message,
never ``system`` (spec-0037 R6). Anything but text is refused, because the
core contract carries strings only (R1).
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from a2a.utils.errors import ContentTypeNotSupportedError, InvalidParamsError

from mangomas.core import AgentRequest, Message
from mangomas.errors import MangomasError

if TYPE_CHECKING:  # pragma: no cover
    from a2a.types import Message as A2AMessage

_TEXT_PART = "text"
_PART_SEPARATOR = "\n"

# The only text a peer sees for a non-Mango-Mas failure: a stack trace or an
# SDK message could leak internals, and the log has the detail.
INTERNAL_FAILURE_TEXT = "internal_error: the agent failed"


def request_from_message(message: A2AMessage) -> AgentRequest:
    """Join the message's text parts into one user turn; refuse any other part."""
    texts: list[str] = []
    for part in message.parts:
        kind = part.WhichOneof("content")
        if kind != _TEXT_PART:
            raise ContentTypeNotSupportedError(
                message=f"only text parts are supported, got a {kind or 'empty'} part"
            )
        texts.append(part.text)
    if not texts:
        raise InvalidParamsError(message="the message has no text part")
    return AgentRequest(messages=[Message(role="user", content=_PART_SEPARATOR.join(texts))])


def failure_text(exc: BaseException) -> str:
    """Text for a failed task: a typed error's code and message, never its ``detail``."""
    if isinstance(exc, MangomasError):
        return f"{exc.code}: {exc}"
    return INTERNAL_FAILURE_TEXT
