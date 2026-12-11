---
name: u-model-the-domain
description: "Encode domain rules in a data structure instead of scattered conditionals: state machines, unions, registries. Adapted from Pstack."
---

# Model the domain

Put the domain in a data structure instead of spreading it across conditionals. The right structure makes invalid states unrepresentable and deletes branches.

- Several booleans or phase checks that must agree: one state machine or enum.
- Loose parameters passed together everywhere: one typed model.
- Branching on a kind spread across files: a union, map or registry in one place.
- Ad hoc mutations of the same object from many places: one reducer or owner.
- Repeated scans: the index, queue or normalized collection the access pattern needs.

Do not force it: keep boring code when the shape is clear, local and unlikely to grow, and reject an abstraction that adds indirection without removing branches or invalid states. The sign it was skipped: a feature that adds one more branch to an if/else chain, or a second flag that must stay in sync with the first.
