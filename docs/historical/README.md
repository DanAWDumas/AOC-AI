# Historical Prior Art — HERA / RAID-RAM

This folder preserves earlier design explorations that led to the current AOC architecture.

These documents describe dual- (and multi-) processor supervisory designs under the names **RAID-RAM** and **HERA**. They focused on continuous parity checking, supervisory threads for consistency, and separation between a primary generative engine and a stability/memory supervisor.

**Relationship to current AOC-AI:**

- CPU-1 (Core Cognition) → maps conceptually to the **Actor** (generative Flow)
- CPU-2 (Supervisor + consistency/memory threads) → maps to **Observer + Controller + protected memory concepts**
- The core insight (generative processes must be continuously supervised by an independent stability layer that protects baseline integrity) is retained and refined in AOC.

The current AOC design is deliberately more abstract and role-based (Vault / Actor / Observer / Controller) rather than tied to specific CPU/thread counts. These historical notes are kept for provenance and evidence of prior work.

Language in the archived documents has been lightly sanitized for clarity and to remove absolute marketing claims while preserving the original technical intent.
