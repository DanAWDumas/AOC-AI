"""AOC-AI: Actor–Observer–Controller architecture for reliable AI."""

from .types import Verdict, Provenance, Proposal, ObserverFindings, RegistryRecord
from .vault import KnowledgeVault
from .controller import Controller

__all__ = [
    "Verdict",
    "Provenance",
    "Proposal",
    "ObserverFindings",
    "RegistryRecord",
    "KnowledgeVault",
    "Controller",
]

__version__ = "0.1.0"
