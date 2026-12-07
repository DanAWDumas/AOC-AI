"""Minimal example of the HERA supervisor."""

import asyncio
from hera import HERAStabilitySupervisor, RealModelClient, MockModelClient


async def main():
    print("HERA Supervisor Example\n")

    # Use MockModelClient for offline demo; swap to RealModelClient(provider="grok") when keys are set
    client = MockModelClient()

    identity = {
        "persona_name": "SupportBot",
        "tone": "Empathetic, professional, and clear",
        "core_values": ["helpfulness", "accuracy", "stability"],
    }

    constraints = {
        "format": "json",
        "semantic_threshold": 0.35,
        "no_markdown_code_blocks": False,
    }

    supervisor = HERAStabilitySupervisor(client, identity, constraints)

    context = [{"role": "user", "content": "What is my current account balance?"}]
    generator_output = '{"message": "Your current balance is $1,245.67."}'

    result = await supervisor.supervise(generator_output, context)

    print(f"Status: {result['status']}")
    print(f"Output: {result['output']}")
    print(f"Checks passed: {all(result['checks'].values())}")
    print(f"Memory anchors: {result['memory_report']['anchors_count']}")


if __name__ == "__main__":
    asyncio.run(main())
