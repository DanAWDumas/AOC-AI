from __future__ import annotations

from typing import Dict, List

from .types import (
    Verdict,
    Provenance,
    Proposal,
    ObserverFindings,
    RegistryRecord,
)
from .vault import KnowledgeVault


class Controller:
    """Governance bus: issues discrete verdicts, manages quarantine, protects the Vault."""

    def __init__(self, vault: KnowledgeVault):
        self.vault = vault
        self.quarantine: Dict[str, RegistryRecord] = {}
        self.registry: List[RegistryRecord] = []

    def evaluate(self, proposal: Proposal, findings: ObserverFindings) -> RegistryRecord:
        verdict = self._decide_verdict(proposal, findings)
        is_quarantined = verdict == Verdict.CONTRADICTION

        record = RegistryRecord(
            proposal=proposal,
            findings=findings,
            verdict=verdict,
            quarantined=is_quarantined,
        )
        self.registry.append(record)

        if is_quarantined:
            self.quarantine[proposal.proposal_id] = record

        return record

    def _decide_verdict(self, proposal: Proposal, f: ObserverFindings) -> Verdict:
        # 1. Hard validation has absolute priority
        if f.contradicts_vault:
            return Verdict.CONTRADICTION

        # 2. Insufficient information for a firm decision
        if not f.sufficient_information or f.math_valid is None:
            return Verdict.UNRESOLVED

        # 3. Invalid math or missing assumptions → needs revision
        if f.math_valid is False or f.missing_assumptions:
            return Verdict.REVISE

        # 4. Strongly verified claim
        if proposal.provenance == Provenance.VERIFIED and f.evidence_support >= 0.8:
            return Verdict.PASS

        # 5. Coherent novel hypothesis with testable prediction
        if f.has_testable_prediction and f.math_consistency >= 0.7:
            return Verdict.TEST

        # 6. Default: not yet ready
        return Verdict.UNRESOLVED
