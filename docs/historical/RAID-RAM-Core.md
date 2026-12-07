# RAID-RAM Core Architecture (Sanitized Historical Summary)

**Source papers (2025):** Dual-Process Synthetic Cognitive Architecture Using Parity-Synchronized Working Memory (RAID-RAM)

## Core Proposal

A dual-process runtime architecture in which:

- Two processors (or VMs) participate.
- Both share a synchronized working-memory region called **RAID-RAM**.
- One process acts as **Actor** (reasoning, planning, generation).
- The other acts as **Observer** (validation, drift tracking, identity/constraint enforcement).
- Parity/checksum mechanisms detect and repair drift in the working state.

The design is model-agnostic and implementable with commodity hardware, VMs, shared memory (e.g., tmpfs + memory-mapped files), and software-controlled parity checking. It does **not** modify model weights or training pipelines.

**Explicit limits stated in the original work:**  
This is an engineering pattern for state management and verification. It is **not** a mechanism for consciousness or general artificial selfhood.

## Components

1. **Processor A (Actor)** — executes primary tasks.
2. **Processor B (Observer)** — monitors state, checks drift, triggers corrections.
3. **Shared Working Memory (RAID-RAM)** — mirrored regions + parity/checksum metadata.
4. **Synchronization Loop** — low-latency comparison, repair, and logging.

## Design Goals (original)

- Stabilize working state / reduce arbitrary drift.
- Support persistent identifiers, goals, or policies.
- Remain model-agnostic.
- Use commodity hardware.
- Expose diagnostics (logs of drift and corrections).

## Mechanism Sketch

Working state is treated as blocks with primary + mirrored copies and associated checksums/parity. The Observer periodically samples, compares, and flags or repairs divergence above a threshold. Legitimate Actor writes can be flagged; unflagged large changes trigger warnings or rollback.

Repair policies include mirror restore, consensus in multi-replica settings, or rollback to checkpoint.

## Prototype Path

- Two Linux VMs/containers.
- Shared RAM-backed filesystem (tmpfs) + memory-mapped files.
- Parity-checking daemon on the Observer side.
- Signaling channel for drift alerts / controlled intervention.
- Logging of representational deltas.

## Relation to AOC

RAID-RAM is the direct conceptual ancestor of the AOC separation of generative action from evaluative mind, with the protected shared state corresponding to the Knowledge Vault + parity concepts in `memory.py`. AOC abstracts the same principles into cleaner roles (Vault / Actor / Observer / Controller) without requiring specific multi-process topology.
