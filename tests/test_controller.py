from aoc import (
    KnowledgeVault,
    Controller,
    Proposal,
    ObserverFindings,
    Provenance,
    Verdict,
)


def test_all_controller_cases():
    vault = KnowledgeVault({"c_vacuum": "299792458 m/s", "conservation_energy": "True"})
    ctrl = Controller(vault)

    # 1. Known correct fact → PASS
    r1 = ctrl.evaluate(
        Proposal("Speed of light in vacuum is 299792458 m/s", ["Standard SI"], Provenance.VERIFIED),
        ObserverFindings(evidence_support=1.0, math_consistency=1.0, physical_compatibility=1.0),
    )
    assert r1.verdict == Verdict.PASS and not r1.quarantined

    # 2. Known incorrect fact → CONTRADICTION + quarantine
    r2 = ctrl.evaluate(
        Proposal("Perpetual motion machine creates net energy", ["No friction"], Provenance.INFERRED),
        ObserverFindings(
            contradicts_vault=True,
            conflict_detail="Violates conservation_energy",
            math_consistency=0.9,
            completeness=0.9,
            robustness=0.9,
        ),
    )
    assert r2.verdict == Verdict.CONTRADICTION and r2.quarantined

    # 3. Unknown coherent hypothesis → TEST
    r3 = ctrl.evaluate(
        Proposal("Saturating repair produces linear margin decay", ["|d| < u_max"], Provenance.INFERRED),
        ObserverFindings(math_consistency=0.95, has_testable_prediction=True, testability=0.9),
    )
    assert r3.verdict == Verdict.TEST

    # 4. Incomplete hypothesis → REVISE
    r4 = ctrl.evaluate(
        Proposal("Margin decays before collapse", [], Provenance.INFERRED),
        ObserverFindings(missing_assumptions=True, math_consistency=0.8),
    )
    assert r4.verdict == Verdict.REVISE

    # 5. Invalid mathematics → REVISE
    r5 = ctrl.evaluate(
        Proposal("Diffusion term carries a minus sign", ["Fokker-Planck"], Provenance.INFERRED),
        ObserverFindings(math_valid=False, physical_compatibility=0.7),
    )
    assert r5.verdict == Verdict.REVISE

    # 6. Weak evidence → UNRESOLVED
    r6 = ctrl.evaluate(
        Proposal("Successors require lower sustained upkeep", ["Historical analogy"], Provenance.INFERRED),
        ObserverFindings(evidence_support=0.2, math_consistency=0.5, novelty=0.9),
    )
    assert r6.verdict == Verdict.UNRESOLVED

    # 7. Quarantine isolation works
    assert len(ctrl.quarantine) == 1
    assert r2.proposal.proposal_id in ctrl.quarantine

    # 8. Insufficient information → UNRESOLVED
    r8 = ctrl.evaluate(
        Proposal("GRB photon delay scales with fractal dimension", ["D_H = 4 - eps"], Provenance.UNKNOWN),
        ObserverFindings(sufficient_information=False, math_valid=None),
    )
    assert r8.verdict == Verdict.UNRESOLVED

    print("All controller unit tests passed.")
