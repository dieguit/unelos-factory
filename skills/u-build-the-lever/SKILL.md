---
name: u-build-the-lever
description: "For edits repeated across many places, build the codemod, script or check that does it, prove it on one unit, then run it everywhere. Adapted from Pstack."
---

# Build the lever

When a change repeats across many files or call sites (a rename beyond the IDE's reach, an API migration, a sweep of similar edits), or when proving it means checking many places, build the tool that does or proves it instead of editing by hand.

- Do the first unit by hand, then write the smallest script, codemod or check that reproduces it, and prove it by rerunning it on that unit. Make it safe to rerun.
- Run it on the rest, then review the diff it produced like hand-written code.
- Prefer the project's tools (its codemod runner, lint autofix, `sed` for a literal rename) over a new framework. Keep the tool in a temp directory unless the project wants it kept.
- For a couple of obvious edits, skip it.
