---
name: u-rust
description: "Rust conventions: types that carry invariants, typed errors with context, no panics on recoverable paths, ownership kept simple, clippy-clean."
---

# Rust

Follow the project's workspace layout, error crates and lint config first; these fill the gaps.

- **Types carry invariants.** Enums for states and variants instead of flags and `Option` combinations; newtypes for ids and validated values, constructed only through a function that checks them (`TryFrom`, `parse`). Parse at the boundary (CLI args, config, IPC, files) with serde or the project's parser, then pass domain types.
- **Errors.** Libraries and core crates return typed errors (`thiserror` enums, as the project does) that callers can match; binaries and adapters may use `anyhow` with `.context(...)` naming what was being done. Propagate with `?`. No `unwrap`/`expect` on paths that can fail at runtime; `expect("why this cannot fail")` only for real invariants.
- **Ownership.** Borrow in parameters (`&str`, `&[T]`, `&Path`), own in struct fields. A `.clone()` to silence the borrow checker is a smell: restructure first. No `Rc<RefCell>`/`Arc<Mutex>` unless state is really shared.
- **Match exhaustively.** No `_ =>` arm over your own enums, so a new variant is a compile error.
- **Async.** Never block inside async code (use the runtime's file and process APIs, or `spawn_blocking`); do not hold a `Mutex` guard across `.await`.
- **Visibility.** Smallest that works: `pub(crate)` before `pub`; a module's public API is what its callers need.
- **Tests.** Unit tests in `#[cfg(test)] mod tests` next to the code; integration tests in `tests/` through the public API; temp dirs for filesystem tests.
- **Checks.** `cargo fmt`, `cargo clippy --all-targets` with no new warnings, and the project's test command.
