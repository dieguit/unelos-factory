---
name: u-tauri
description: "Tauri v2 conventions for the Rust side and the webview: thin commands over shared logic, IPC as a trust boundary, typed results, least-privilege capabilities."
---

# Tauri

Applies to both sides of a Tauri v2 app; follow the project's layout (shared logic crate, `src-tauri`, frontend) first.

- **Thin commands.** A `#[tauri::command]` parses its arguments, calls shared logic and maps the result; business logic lives in the shared crate, not in `src-tauri`. Register every command in `generate_handler!`.
- **IPC is a trust boundary.** Treat command arguments like network input: validate paths, ids and sizes in the command before using them. Never pass a frontend-provided path or shell string to the filesystem or a process without checking it against an allowed scope.
- **Results.** Commands return `Result<T, E>` where `E` serializes to a shape the frontend can branch on (a tagged enum or `{ kind, message }`), never a panic. Long work is `async` and must not block the main thread.
- **State.** App state goes in `.manage(...)` and is read with `State<T>`; it is shared across threads, so mutate through `Mutex`/`RwLock` and never hold a lock across `.await`.
- **Capabilities.** Grant each window only the permissions it uses, in `capabilities/`; scope filesystem, shell and HTTP permissions to exact paths, commands and URLs. A new plugin or command means checking its permission entry.
- **Frontend.** Call commands through one typed module (a wrapper per command, or generated bindings) instead of raw `invoke` strings across components; handle the error shape on every call. Events are for push updates from Rust; unlisten on unmount.
- **Checks.** The Rust side's tests and clippy, the frontend's checks, and for behavior, run the app the way the project documents (`tauri dev`), not just the web build.
