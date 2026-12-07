# HERA Supervisor Prototype

Working Python implementation of a multi-layer stability supervisor.

## Role relative to AOC

This prototype is a concrete realization of the independent evaluation + memory-integrity ideas behind AOC:

- Generator output is treated as untrusted until checked.
- Independent checks: syntactic, semantic, logical, behavioral.
- On failure → repair attempt.
- Simple memory anchors + compression for continuity.

It sits alongside the more abstract AOC roles (Vault / Actor / Observer / Controller). AOC defines the clean separation; this supervisor is one executable way to enforce part of that separation today.

## Usage

```bash
pip install -e .
python -m pytest tests/test_hera_supervisor.py -q
python examples/hera_example.py
```

For real models set `GROK_API_KEY` or `OPENAI_API_KEY` and use `RealModelClient(provider="grok")` or `"openai"`.

## Design notes

- Checks run independently of the original generation pressure.
- Repair is a separate call, not an in-place rewrite of the baseline by the same stream.
- Memory layer is deliberately simple (anchors + threshold compression); it is a starting point, not a full Vault.
