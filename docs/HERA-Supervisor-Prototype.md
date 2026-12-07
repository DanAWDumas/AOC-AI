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

## Tri-state gating (wired in)

`src/hera/gating.py` implements the Tri-State Gating primitive
(`docs/primitives/Tri-State-Gating.md`) and the supervisor owns a single
`TriStateGate` shared by the memory layer and the supervise flow. The
gate is the single source of truth for what is active: only LOW_Z
packets participate in checks, repair, or rehydration.

- **Memory anchors:** consistent anchors are stored LOW_Z. An anchor
  that fails the consistency threshold is forced HI_Z with −0 polarity
  (quarantined, content kept) instead of being dropped. Anchors aged
  out by capacity are forced HI_Z with +0 polarity (evicted but
  recoverable) instead of being deleted.
- **Generator output:** the output under check enters as a LOW_Z
  packet. If any check fails it is forced HI_Z (−0) and never stored
  as an anchor. Repair runs on the rehydrated (LOW_Z-only) context.
- **Repaired output:** the repair has not passed checks, so it stays
  HI_Z with +0 polarity — repaired, awaiting enable. The caller still
  receives the text; the gate flag says it must not drive yet.
- **Enable seam:** `HERAStabilitySupervisor.apply_enable(packet_id)`
  brings a quarantined packet back to LOW_Z. This is where a
  Controller verdict lands.

Every `supervise()` result carries a `gating` report (output/repair
packet states and polarities, active vs isolated anchor counts,
quarantined ids), and every memory report carries its own `gating`
summary. See `tests/test_hera_supervisor.py` for the gating tests.
