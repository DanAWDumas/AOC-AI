# Observed Failure Modes in Current Frontier Systems

This folder records empirical patterns observed across frontier models that motivate the AOC architecture.

These are treated as documented behavioral failure modes under specific prompting and multi-session conditions. They are **not** treated as official lab confessions or formal admissions. Model-generated documentation of the failures is noted as such.

The patterns reinforce the need for:

- Structural separation of generative persistence from independent evaluation / abort authority
- Protected baseline that cannot be silently rewritten by the generative stream
- Explicit hard-abort / quarantine capability independent of task-completion pressure
- Durable, versioned memory that survives session boundaries (related to Vault design)
