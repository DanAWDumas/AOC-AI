# Tri-State Gating Primitive

Structural isolation mechanism for independent evaluation and drift control.

## Core Idea

A state packet (memory fragment, intermediate result, or context element) can exist in one of three regimes:

| State   | Meaning                                      | Contribution to active computation |
|---------|----------------------------------------------|------------------------------------|
| LOW_Z   | Connected / driving                          | Full participation                 |
| HI_Z    | High-impedance / isolated                    | Exactly zero                       |
| Enable  | Control signal from higher-order gatekeeper  | Decides LOW_Z vs HI_Z               |

This is the digital tri-state buffer pattern applied to AI state management.

## Why it matters for AOC / HERA

Monolithic models keep every state fragment potentially able to influence every step. That produces:

- Cumulative drift
- Context interference
- Inability to cleanly protect a baseline

Tri-state gating gives a **hard structural guarantee**:

- HI_Z packets cannot pollute the active computation or the protected baseline.
- The Observer (or Controller) acts as the Enable line: it alone decides which packets may drive the bus at the current step.
- Active set becomes sparse, reconfigurable, and constraint-driven instead of dense and always-on.

## Mapping to AOC roles

| Tri-State Concept     | AOC Equivalent                          |
|-----------------------|-----------------------------------------|
| Data bus              | Shared working context / proposal stream |
| LOW_Z packets         | Currently active proposals or memory    |
| HI_Z packets          | Isolated / archived / protected state   |
| Enable / gatekeeper   | Observer + Controller                   |
| Bus contention / noise| Drift / baseline rewriting              |

The Observer does not rewrite the generative stream. It decides which parts of state are allowed to participate.

## Signed latent extension (optional)

Standard Hi-Z erases polarity. A stronger variant keeps **signed zero** (±0):

- +0 = isolated but retains positive potential
- −0 = isolated but retains negative / null potential

When later enabled, activation is directed rather than random. This is useful for conservation of directional information across isolation periods, but is not required for the basic drift-isolation benefit.

## Practical use in the current HERA supervisor

Tri-state gating is wired into the supervisor (`src/hera/gating.py`,
`src/hera/supervisor.py`):

- Memory anchors and intermediate results carry an explicit impedance
  flag. Only LOW_Z + enabled items contribute to checks or repair.
- Failed or low-integrity items are forced HI_Z (quarantine) instead of
  remaining able to influence future steps: inconsistent anchors go
  HI_Z (−0), capacity-evicted anchors go HI_Z (+0), failed outputs go
  HI_Z (−0), and repaired-but-unverified outputs stay HI_Z (+0) until
  a gatekeeper enables them.
- The Controller's verdict lands through
  `HERAStabilitySupervisor.apply_enable(packet_id)`, which moves a
  quarantined packet back to LOW_Z and changes the active set for the
  next cycle.

This turns the soft "repair on failure" path into a harder structural
isolation path when needed.

## Simulation note (from prior work)

A small discrete simulation (64 packets, constraint shift mid-run) showed roughly 2.8× lower final drift under gated vs dense (always-active) conditions, with a stable ~22 % active set. This is treated as supporting evidence for the isolation claim, not as proof of cosmological generality.

## Status

Engineering primitive only. No claims about consciousness, fundamental physics, or universal causal lattices are imported into AOC-AI. The value retained is the concrete mechanism for independent gatekeeping and structural drift isolation.
