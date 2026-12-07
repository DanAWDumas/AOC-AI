from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any

from .types import Proposal


class Actor(ABC):
    """VM2 / Flow: Generative explorer and proposal drafter.

    Produces candidate claims and reasoning steps.
    Must not self-certify truth or directly mutate the Knowledge Vault.
    """

    @abstractmethod
    def propose(self, context: Any) -> Proposal:
        """Generate a new proposal from the current context."""
        ...
