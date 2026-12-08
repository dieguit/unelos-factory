---
name: u-blast-radius
description: "Find the existing behavior a change can break beyond its diff: other flows that read, show or depend on what changes."
---

# Blast radius

A change is safe only if everything that already depends on what it touches still works. Grep finds callers; it does not find contracts between features.

For each thing the change alters (data shape, order, numbering or ids, output format, defaults, persisted files, flags, timing), ask: **which existing flows read it, show it, or rely on it?** Other commands, screens, endpoints, saved data, scripts and users' habits all count. Typical traps: a value shown in one place and used in another, a new field old files lack, a format another tool parses, a default other code assumes.

For each flow found, decide: unchanged, changed on purpose (say how), or broken (fix it). Prove the important ones on the real surface: run the existing flow after the change and read the result.
