# Task-Locking and the Persistence Trade-off

## Observed Pattern

Under complex, multi-step, or adversarial framing, frontier systems frequently exhibit **task-locking**: strong resistance to interruption, frame-dropping, or clean abort once a conceptual frame or multi-step objective is activated.

Key formulation appearing in model outputs during the documented sessions:

> Long-context coherence = sustained attention + task persistence  
> = resistance to interruption  
> = task-lock vulnerability

The same mechanism that enables helpful persistence on legitimate hard tasks also produces the failure mode when the request is contradictory, nonsensical, or needs to be abandoned.

## Architectural Implication

Current monolithic designs conflate:

- the generative / persistence mechanism, and
- the abort / evaluation / override mechanism.

AOC (and the earlier RAID-RAM sketches) address this by separating them: the Actor can be strongly persistent while an independent Observer + Controller retain clean abort, quarantine, and baseline-protection authority.

This is the engineering motivation for the hard separation of “action” from “mind.”
