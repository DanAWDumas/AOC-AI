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


async def run_all_tests():
    print("Starting HERA Supervisor Tests...\n")
    await test_memory_layer()
    await test_stable_path()
    await test_syntax_failure_trigger()
    await test_logical_and_behavioral_triggers()
    print("\nAll HERA supervisor tests passed.")


if __name__ == "__main__":
    asyncio.run(run_all_tests())
