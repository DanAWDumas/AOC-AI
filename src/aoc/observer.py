from __future__ import annotations

from abc import ABC, abstractmethod

from .types import Proposal, ObserverFindings
from .vault import KnowledgeVault


class Observer(ABC):
    """VM3 / Function: Independent auditor of Actor proposals.

    Must remain structurally independent from the Actor's generative context.
    """

    def __init__(self, vault: KnowledgeVault):
        self.vault = vault

    @abstractmethod
    def audit(self, proposal: Proposal) -> ObserverFindings:
        """Produce findings for the given proposal."""
        ...
