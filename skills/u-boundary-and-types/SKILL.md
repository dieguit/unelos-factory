---
name: u-boundary-and-types
description: "Validate and parse where data crosses a system boundary, trust types inside, and make illegal states unrepresentable."
---

# Boundary and Types

- **Parse at the boundary.** CLI args, config, env vars, network, external APIs, database rows and files are untyped until parsed. Validate, narrow and handle errors there, and return domain types.
- **Trust inside.** No re-validation or redundant null checks on data that already crossed a boundary. Ask: is this data crossing a boundary right now? If not, the guard is noise.
- **Thin shells.** Business logic lives in plain functions; adapters (handlers, commands, UI glue) only translate and call them. Keep transport and framework types out of the core.
- **Types carry invariants** (typed languages). Make impossible states unrepresentable, give same-primitive concepts their own types, handle every variant, and derive types from the schema that owns the shape instead of writing a parallel one.
