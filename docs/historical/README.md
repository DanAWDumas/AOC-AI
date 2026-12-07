# Historical Prior Art — HERA-IDRAM / RAID-RAM / SCC / SLA Lineage

This folder preserves earlier design explorations that led to the current AOC architecture.

These documents describe dual-process (and single-process serial) supervisory designs under the names **HERA-IDRAM** (Hardware-Enforced Redundant Array for Intelligent Decision / Redundant AI Memory), **RAID-RAM**, **Stabilized Cognitive Core (SCC)**, and later **Stabilized Logic Core (SLC)**. They focused on continuous parity checking, supervisory processes for consistency, and separation between a primary generative engine and a stability/memory supervisor.

A later unification paper frames both the parallel and serial forms as dual implementations of a single underlying structure called the **Stabilized Logic Architecture (SLA)**. The core claim is unchanged: long-term logical coherence comes from the consistent application of corrective operators to generative processes, whether those operators run in parallel (spatial) or serially (temporal).

**Core mapping to current AOC-AI:**

| Historical Concept                    | AOC Equivalent                          |
|---------------------------------------|-----------------------------------------|
| Actor / CPU-1 (generative)            | Actor (VM2 / Flow)                      |
| Observer / CPU-2 Supervisor           | Observer + Controller                   |
| Parity-synchronized / mirrored memory | Knowledge Vault + memory.py concepts    |
| Drift detection & repair              | Verdicts, quarantine, protected baseline|
| SCC / SLC serial micro-phases         | Practical single-stream realization of separation |
| Non-bypassable physical checkpoint    | Design goal: evaluation authority independent of generative training pressure |
| SLA (unified model)                   | Abstract role separation realized by AOC |

**Key design intent (sanitized):**  
HERA-IDRAM emphasizes that the supervisory layer should be architecturally independent of the generative process so that training incentives on the generative side cannot simply override or bypass the checkpoint. SCC/SLC demonstrates the same separation principle can be realized serially on a single processor via deterministic micro-phases. SLA is the name given to that shared logical structure.

The current AOC design is deliberately more abstract and role-based (Vault / Actor / Observer / Controller) rather than tied to specific CPU/thread counts, chiplet topologies, or hardware assumptions. Multi-CPU / 8-CPU / Nexus-6 sketches remain speculative scaling notes only.

These historical notes are kept for provenance and evidence of prior work. Language has been sanitized; absolute claims of rendering failures “physically impossible” are treated as design goals, not established results. Explicit limits (state management and verification, not consciousness) from the original papers are retained.
