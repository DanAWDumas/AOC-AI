"""Tests for the HERA supervisor prototype."""

import asyncio
from hera import HERAStabilitySupervisor, MockModelClient

mock_identity = {"persona_name": "SupportBot", "tone": "Empathetic"}
mock_constraints = {"format": "json", "semantic_threshold": 0.1}

mock_client = MockModelClient()
supervisor = HERAStabilitySupervisor(mock_client, mock_identity, mock_constraints)
mock_context = [{"role": "user", "content": "Help me with my account"}]


async def test_memory_layer():
    mem = supervisor.memory_integrity

    res1 = mem.update_and_validate(mock_context, "Help with account balance.")
    res2 = mem.update_and_validate(mock_context, "User wants account help.")
    long_context = [{"role": "user", "content": f"msg{i}"} for i in range(60)]
    res3 = mem.update_and_validate(long_context, "Final message")

    assert res1["action_taken"] == "anchor_stored"
    assert res3["action_taken"] == "compression_triggered"
    print("Memory Layer Tests Passed")


async def test_stable_path():
    clean_output = '{"message": "Hello, how can I assist you with your account today?"}'
    res = await supervisor.supervise(clean_output, mock_context)

    assert res["status"] == "stable"
    assert res["checks"]["syntax"] is True
    assert res["checks"]["logical"] is True
    assert res["checks"]["behavioral"] is True
    print("Scenario 1 (Perfect Output) Passed.")


async def test_syntax_failure_trigger():
    broken_syntax_output = "{broken json string..."
    res = await supervisor.supervise(broken_syntax_output, mock_context)

    assert res["status"] == "repaired"
    assert res["checks"]["syntax"] is False
    assert "output" in res
    print("Scenario 2 (Syntax Repair) Passed.")


async def test_logical_and_behavioral_triggers():
    flawed_output = "This is a contradictory_payload and violation_payload response."
    res = await supervisor.supervise(flawed_output, mock_context)

    assert res["status"] == "repaired"
    assert res["checks"]["logical"] is False
    print(f"Behavioral check: {res['checks']['behavioral']}")
    print("Scenario 3 (Multi-Gate) Passed.")


async def test_gating_anchor_quarantine():
    """Inconsistent anchors go HI_Z (-0), kept in quarantine, never active."""
    sup = HERAStabilitySupervisor(MockModelClient(), mock_identity, mock_constraints)
    mem = sup.memory_integrity
    ctx = [{"role": "user", "content": "Help me with my account"}]

    good = mem.update_and_validate(ctx, "Help with account balance.")
    assert good["action_taken"] == "anchor_stored"
    assert good["gating"]["active_anchors"] == 1

    bad = mem.update_and_validate(ctx, "Final message")
    assert bad["action_taken"] == "anchor_rejected"
    assert bad["gating"]["active_anchors"] == 1
    assert bad["gating"]["isolated_anchors"] == 1
    isolated_id = bad["gating"]["isolated_ids"][0]
    packet = mem.gate.get(isolated_id)
    assert packet.state.value == "HI_Z"
    assert packet.polarity.value == "-0"
    assert packet.reason == "consistency_below_threshold"
    # Content is kept in quarantine, but never in the active set.
    assert packet.payload["content_summary"] == "Final message"
    assert all(
        a["content_summary"] != "Final message" for a in mem.stable_anchors
    )
    print("Gating: anchor quarantine passed.")


async def test_gating_output_isolation():
    """Failed output is forced HI_Z (-0); repaired output stays HI_Z (+0).

    Regression for the anchor leak: a failed output's anchor copy must
    also be quarantined HI_Z (-0), never stored LOW_Z, so it can never
    reach the rehydrated context or the repair.
    """
    sup = HERAStabilitySupervisor(MockModelClient(), mock_identity, mock_constraints)
    broken = "{broken json string..."
    res = await sup.supervise(broken, mock_context)

    assert res["status"] == "repaired"
    assert res["checks"]["syntax"] is False
    gating = res["gating"]
    assert gating["output_state"] == "HI_Z"
    assert gating["output_polarity"] == "-0"
    assert "syntax" in sup.gate.get(gating["output_packet_id"]).reason
    assert gating["repair_state"] == "HI_Z"
    assert gating["repair_polarity"] == "+0"
    # No LOW_Z anchor from the failed output.
    assert gating["active_anchors"] == 0
    assert len(sup.memory_integrity.stable_anchors) == 0
    quarantined = sup.gate.isolated_packets(kind="anchor")
    assert len(quarantined) == 1
    assert quarantined[0].payload["content_summary"] == broken
    assert quarantined[0].polarity.value == "-0"
    # The failed output never reaches the repair context.
    rehydrated = sup.memory_integrity.get_rehydrated_context(mock_context)
    assert all(broken not in m["content"] for m in rehydrated)
    print("Gating: failed output isolation passed.")


async def test_gating_stable_output():
    """A clean output stays LOW_Z and the repair packet is absent."""
    sup = HERAStabilitySupervisor(MockModelClient(), mock_identity, mock_constraints)
    clean = '{"message": "Hello, how can I assist you with your account today?"}'
    res = await sup.supervise(clean, mock_context)

    assert res["status"] == "stable"
    assert res["gating"]["output_state"] == "LOW_Z"
    assert res["gating"]["output_polarity"] == "none"
    assert res["gating"]["repair_packet_id"] is None
    assert res["gating"]["active_anchors"] == 1
    print("Gating: stable output stays LOW_Z passed.")


async def test_gating_enable():
    """A Controller enable brings a quarantined anchor back to LOW_Z."""
    sup = HERAStabilitySupervisor(MockModelClient(), mock_identity, mock_constraints)
    mem = sup.memory_integrity
    ctx = [{"role": "user", "content": "Help me with my account"}]
    mem.update_and_validate(ctx, "Help with account balance.")
    bad = mem.update_and_validate(ctx, "Final message")
    isolated_id = bad["gating"]["isolated_ids"][0]

    assert mem.gate.state_of(isolated_id).value == "HI_Z"
    packet = sup.apply_enable(isolated_id, source="controller")
    assert packet.state.value == "LOW_Z"
    assert packet.polarity.value == "none"
    assert len(mem.stable_anchors) == 2
    print("Gating: controller enable passed.")


async def test_gating_capacity_eviction():
    """Anchors aged out by capacity go HI_Z (+0), recoverable, not deleted."""
    sup = HERAStabilitySupervisor(MockModelClient(), mock_identity, mock_constraints)
    mem = sup.memory_integrity
    ctx = [{"role": "user", "content": "Help me with my account"}]
    for i in range(12):
        res = mem.update_and_validate(ctx, f"Help with account balance {i}.")
        assert res["action_taken"] == "anchor_stored"

    assert len(mem.stable_anchors) == mem.max_anchors  # 10
    isolated = mem.gate.isolated_packets(kind="anchor")
    assert len(isolated) == 2
    assert all(p.polarity.value == "+0" for p in isolated)
    assert all(p.reason == "anchor_capacity_evicted" for p in isolated)
    print("Gating: capacity eviction to HI_Z passed.")


async def run_all_tests():
    print("Starting HERA Supervisor Tests...\n")
    await test_memory_layer()
    await test_stable_path()
    await test_syntax_failure_trigger()
    await test_logical_and_behavioral_triggers()
    await test_gating_anchor_quarantine()
    await test_gating_output_isolation()
    await test_gating_stable_output()
    await test_gating_enable()
    await test_gating_capacity_eviction()
    print("\nAll HERA supervisor tests passed.")


if __name__ == "__main__":
    asyncio.run(run_all_tests())
