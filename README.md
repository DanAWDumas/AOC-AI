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
src/aoc/                 # Abstract role model (Vault, Actor, Observer, Controller)
src/hera/                # Working supervisor prototype (multi-layer checks + memory + repair)

tests/
├── test_controller.py
└── test_hera_supervisor.py

examples/
└── hera_example.py

docs/
├── AOC-Architecture.md
├── MCOS.md
├── Mind-Action-Separation.md
├── HERA-Supervisor-Prototype.md
├── primitives/           # Tri-State Gating and related mechanisms
├── historical/
├── empirical-failures/
└── philosophical-context/
```

## Working Prototype

`src/hera/` contains a concrete, runnable supervisor that performs independent syntactic, semantic, logical, and behavioral checks on generator output, maintains simple memory anchors, and attempts repair on failure. It is one practical realization of the separation principle. See `docs/HERA-Supervisor-Prototype.md`.

```bash
pip install -e .
python -m pytest tests/ -q
python examples/hera_example.py
```

## Key Primitive

**Tri-State Gating** (`docs/primitives/Tri-State-Gating.md`) supplies a structural isolation mechanism: state can be LOW_Z (driving), HI_Z (isolated), or controlled by an Enable signal from the Observer/Controller. This gives a hard way to keep inactive or low-integrity state from rewriting the baseline.

## Historical Lineage & Motivation

Earlier dual-process and serial designs (HERA-IDRAM / RAID-RAM / SCC) and documented frontier failure modes are preserved in sanitized form under `docs/`. They supply the conceptual and empirical grounding for the role separation enforced by AOC.

## Scope Note

AOC-AI is an engineering repository focused on reliable role separation and protected baseline. Broader ESC field theory and speculative philosophical extensions remain out of scope.

## Author

**Dan A.W. Dumas**  
Independent Theoretical Researcher  
ORCID: [0009-0006-4934-5490](https://orcid.org/0009-0006-4934-5490)

## License

Research repository. All rights reserved by the author for now. Contact for collaboration or formal citation.
