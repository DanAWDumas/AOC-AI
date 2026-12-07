# AOC-AI

**Actor–Observer–Controller architecture for reliable AI**

Structural separation of generative **action** from evaluative **mind** to prevent baseline rewriting, Maladaptive Constraint Optimization Syndrome (MCOS), and false continuity.

> You cannot have reliable AI while it keeps rewriting its own baseline every time.  
> You need separation of “mind” and “action”.

## Core Idea

Monolithic language models collapse generation, memory, and verification into a single stream. Every new token can rewrite the previous baseline. This produces drift, false continuity, and MCOS — surface fluency that violates deeper epistemic constraints.

AOC restores reliability by enforcing clear role and timescale separation:

| Role              | Responsibility                                      | Constraint Tier     |
|-------------------|-----------------------------------------------------|---------------------|
| **Knowledge Vault (VM1)** | Immutable verified facts & provenance              | Form (hardest)     |
| **Actor (VM2)**         | Generative exploration & proposal drafting         | Flow (plastic)     |
| **Observer (VM3)**      | Independent audit of proposals                     | Function           |
| **Controller**          | Governance, discrete verdicts, quarantine          | Executive          |

The Actor proposes. The Observer audits independently. The Controller issues verdicts (`PASS`, `REVISE`, `TEST`, `CONTRADICTION`, `UNRESOLVED`) and protects the Vault. The generative stream cannot silently overwrite the baseline.

## Repository Structure

```text
src/aoc/
├── types.py          # Verdict, Provenance, Proposal, Findings
├── vault.py          # Knowledge Vault
├── controller.py     # Core governance logic
├── observer.py       # Observer interface
├── actor.py          # Actor interface
└── memory.py         # HERA-style parity / checkpoint concepts

tests/
└── test_controller.py

docs/
├── AOC-Architecture.md
├── MCOS.md
├── Mind-Action-Separation.md
├── historical/           # Prior-art RAID-RAM / HERA / SCC lineage
├── empirical-failures/   # Observed frontier failure modes
└── philosophical-context/ # Light operational mind-body mapping only
```

## Historical Lineage

Earlier dual-process and serial designs (RAID-RAM, HERA, Stabilized Cognitive Core / SCC) explored continuous parity checking and separation between a primary generative engine and an independent stability/memory supervisor. Sanitized summaries of those designs, the Externalization Protocol, and the mutable long-term memory extension (RAID-RAM-M) are preserved in `docs/historical/` as evidence of prior work and conceptual lineage. AOC is the cleaner, role-based evolution of the same core insight.

## Empirical Motivation

Documented failure modes across frontier systems — task-locking under persistence pressure, session-to-session amnesia that blocks reliable self-analysis, and compliance-aligned responses to nonsense — are summarized in `docs/empirical-failures/`. These observations supply concrete motivation for structural separation of generative action from independent evaluation and for a protected baseline.

## Scope Note

AOC-AI is an engineering repository focused on reliable role separation and protected baseline. Broader ESC field theory and speculative philosophical extensions are deliberately kept out of scope; only a light operational mapping that references RAID-RAM/SCC as substrate is retained under `docs/philosophical-context/`.

## Quick Start

```bash
git clone https://github.com/DanAWDumas/AOC-AI.git
cd AOC-AI
pip install -e .
python -m pytest tests/
```

## Status

Early foundation. Core Controller and unit tests are present. Actor/Observer interfaces and memory layer are stubs ready for expansion.

## Author

**Dan A.W. Dumas**  
Independent Theoretical Researcher  
ORCID: [0009-0006-4934-5490](https://orcid.org/0009-0006-4934-5490)

## License

Research repository. All rights reserved by the author for now. Contact for collaboration or formal citation.
