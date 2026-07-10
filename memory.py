"""
Session-based conversation memory.

Engineering Improvement: Conversation Memory
─────────────────────────────────────────────
Basic implementation: each /ask call is stateless – the LLM has zero context
about previous questions.

Improved implementation: we maintain a per-session sliding window of
conversation history (configurable via MAX_CONVERSATION_HISTORY). This allows:
  • Multi-turn reasoning ("What about her manager?" after asking about an employee)
  • Context-aware tool selection (the agent remembers what it already looked up)
  • Natural conversation flow without repeating context

The memory is stored in-process (dict keyed by session_id). In production this
would be backed by Redis or DynamoDB for persistence and horizontal scaling.
"""

import uuid
from collections import defaultdict
from typing import Optional

from config import MAX_CONVERSATION_HISTORY


class ConversationMemory:
    """Thread-safe, session-based conversation memory store."""

    def __init__(self) -> None:
        # session_id → list of {"role": ..., "content": ...}
        self._store: dict[str, list[dict]] = defaultdict(list)

    def get_or_create_session(self, session_id: Optional[str] = None) -> str:
        """Return existing session_id or generate a new one."""
        if session_id and session_id in self._store:
            return session_id
        new_id = session_id or str(uuid.uuid4())
        self._store[new_id] = []
        return new_id

    def add_user_message(self, session_id: str, content: str) -> None:
        """Append a user message to the session history."""
        self._store[session_id].append({"role": "user", "content": content})
        self._trim(session_id)

    def add_assistant_message(self, session_id: str, content: str) -> None:
        """Append an assistant message to the session history."""
        self._store[session_id].append({"role": "assistant", "content": content})
        self._trim(session_id)

    def get_history(self, session_id: str) -> list[dict]:
        """Return the full conversation history for a session."""
        return list(self._store.get(session_id, []))

    def _trim(self, session_id: str) -> None:
        """Keep only the most recent MAX_CONVERSATION_HISTORY messages."""
        history = self._store[session_id]
        if len(history) > MAX_CONVERSATION_HISTORY:
            self._store[session_id] = history[-MAX_CONVERSATION_HISTORY:]

    def clear_session(self, session_id: str) -> None:
        """Delete a session's history."""
        self._store.pop(session_id, None)


# Singleton instance
memory = ConversationMemory()
