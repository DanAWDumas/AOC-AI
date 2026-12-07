# Mind / Action Separation

Reliable cognition requires that the processes which *act* (generate, explore, propose) remain distinct from the processes that maintain a stable evaluative baseline (“mind”).

When these collapse into one stream, every action can rewrite the baseline. Identity, provenance, and long-horizon coherence become unstable.

AOC implements this separation explicitly:

- Action → Actor
- Mind (stable baseline + independent evaluation) → Vault + Observer
- Enforcement → Controller

This mirrors the requirement that a system must not be allowed to continuously rewrite the constraints it is supposed to obey.
