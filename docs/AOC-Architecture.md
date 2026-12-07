# AOC Architecture

## Purpose

Prevent a generative system from continuously rewriting its own baseline.

## Roles

- **Knowledge Vault (VM1 / Form)**  
  Protected store of verified claims and provenance. Read-only to the Actor.

- **Actor (VM2 / Flow)**  
  Generates proposals and exploratory reasoning. Plastic, high-bandwidth, non-self-certifying.

- **Observer (VM3 / Function)**  
  Independently audits proposals. Must not inherit the Actor’s generative context or coherence pressure.

- **Controller**  
  Enforces separation, issues discrete verdicts, quarantines contradictions, and protects the Vault.

## Design Invariant

Generation (action) and evaluation (mind) remain structurally independent.  
The baseline can only change through explicit, audited Controller decisions.
