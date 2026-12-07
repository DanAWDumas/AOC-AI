# Historical Prior Art — HERA / RAID-RAM / SCC Lineage

This folder preserves earlier design explorations that led to the current AOC architecture.

These documents describe dual-process (and single-process serial) supervisory designs under the names **RAID-RAM**, **HERA**, and **Stabilized Cognitive Core (SCC)**. They focused on continuous parity checking, supervisory processes for consistency, and separation between a primary generative engine and a stability/memory supervisor.

**Core mapping to current AOC-AI:**

| Historical Concept              | AOC Equivalent                          |
|--------------------------------|-----------------------------------------|
| Actor (CPU-1 / generative)     | Actor (VM2 / Flow)                      |
| Observer / Supervisor          | Observer + Controller                   |
| Parity-synchronized memory     | Knowledge Vault + memory.py concepts    |
| Drift detection & repair       | Verdicts, quarantine, protected baseline|
| SCC serial decorators          | Practical single-stream realization of separation |

The core insight — generative processes must be continuously supervised by an independent stability layer that protects baseline integrity — is retained and refined in AOC.

The current AOC design is deliberately more abstract and role-based (Vault / Actor / Observer / Controller) rather than tied to specific CPU/thread counts or hardware assumptions. These historical notes are kept for provenance and evidence of prior work.

Language has been sanitized for clarity and to remove absolute marketing claims while preserving technical intent. Explicit limits (state management, not consciousness) from the original papers are retained.
