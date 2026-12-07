from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
from typing import List, Optional
import uuid


class Verdict(str, Enum):
    PASS = "PASS"
    REVISE = "REVISE"
    TEST = "TEST"
    CONTRADICTION = "CONTRADICTION"
    UNRESOLVED = "UNRESOLVED"


class Provenance(str, Enum):
    VERIFIED = "VERIFIED"
    RECOVERED = "RECOVERED"
    INFERRED = "INFERRED"
    UNKNOWN = "UNKNOWN"


@dataclass(frozen=True)
class Proposal:
    claim: str
    assumptions: List[str]
    provenance: Provenance
    actor_id: str = "vm2_actor_v1"
    equations: List[str] = field(default_factory=list)
    proposal_id: str = field(default_factory=lambda: str(uuid.uuid4())[:8])


@dataclass
class ObserverFindings:
    # Hard validation channel (takes priority)
    contradicts_vault: bool = False
    conflict_detail: Optional[str] = None
    math_valid: Optional[bool] = True
    missing_assumptions: bool = False
    has_testable_prediction: bool = False
    sufficient_information: bool = True

    # Graded assessment channel
    evidence_support: float = 0.0
    math_consistency: float = 0.0
    physical_compatibility: float = 0.0
    testability: float = 0.0
    completeness: float = 0.0
    robustness: float = 0.0
    novelty: float = 0.0

    @property
    def aggregate_score(self) -> float:
        return (
            0.25 * self.evidence_support
            + 0.20 * self.math_consistency
            + 0.20 * self.physical_compatibility
            + 0.15 * self.testability
            + 0.10 * self.completeness
            + 0.10 * self.robustness
        )


@dataclass
class RegistryRecord:
    proposal: Proposal
    findings: ObserverFindings
    verdict: Verdict
    quarantined: bool
    timestamp: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
