---
name: u-minimize-reader-load
description: "Judge and shape code by how much a reader must trace and hold in their head: collapse pass-through layers, shrink state scope. Adapted from Pstack."
---

# Minimize reader load

Reader load has two axes: layers to trace between a question and its answer, and hidden or mutable state to hold in mind.

- Collapse layers that only forward: wrappers with one caller, adapters with one implementation, pass-through methods.
- Shrink state scope: return values over mutation, locals over fields, fields over module state, module state over globals. Derive instead of keeping copies in sync.
- Name an invariant once at the boundary, not in every consumer.

The test: can a new reader answer "where does X come from?" and "what can change X?" in under 30 seconds? A change that makes either answer harder is a finding.
