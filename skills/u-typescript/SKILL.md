---
name: u-typescript
description: "TypeScript conventions for frontend and Node backends: parse at the boundary, types that make illegal states unrepresentable, no unchecked casts, exhaustive handling. Adapted from Pstack's TypeScript best practices."
---

# TypeScript

Follow the project's tsconfig, schema library and lint rules first; these fill the gaps.

- **External data is `unknown`.** Request bodies, env, JSON, storage, third-party responses: parse once at the boundary with the project's schema library (zod, valibot, class-validator DTOs in NestJS) and infer the type from the schema. Trust the parsed type inside.
- **No `as`.** Find why inference fails, then narrow, validate or model it. `satisfies` instead of `as` to check a literal. Never `any`; `unknown` plus narrowing.
- **Model with unions.** A literal `kind` discriminant instead of a bag of optional fields; a `switch` on it whose `default` assigns to `never`, so a new variant fails to compile.
- **Narrowing order.** Discriminant, then `in`, `typeof`/`instanceof`, then a type guard (`isX`) that checks the whole claim.
- **Derive types.** Generated types, `Pick`, `Omit`, `ReturnType`, `Awaited`, `typeof` over duplicate declarations; one source of truth per shape.
- **Branded types** only where two primitives are easy to confuse (ids of different entities), created only by a validating function.
- **Named object arguments** when positional order is easy to get wrong.
- **Errors.** Throw `Error` subclasses or return a result type, as the project does; never throw strings. `await` every promise or handle it explicitly (no floating promises).
- **Node backends.** Validate in the framework's boundary (NestJS pipes/DTOs, middleware), keep handlers thin and logic in services, use the project's structured logger instead of `console.log`, and read config through its typed config module.
