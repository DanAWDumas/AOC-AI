from __future__ import annotations

from typing import Dict


class KnowledgeVault:
    """VM1 / Form: Read-only to the Actor. Updates only via authorized Controller path."""

    def __init__(self, initial_facts: Dict[str, str] | None = None):
        self._facts: Dict[str, str] = dict(initial_facts or {})

    def get_facts(self) -> Dict[str, str]:
        """Returns a copy to enforce read-only access from outside."""
        return dict(self._facts)

    def _authorized_update(self, key: str, value: str) -> None:
        """Internal method — only the Controller should call this."""
        self._facts[key] = value

    def has(self, key: str) -> bool:
        return key in self._facts

    def get(self, key: str, default: str | None = None) -> str | None:
        return self._facts.get(key, default)
