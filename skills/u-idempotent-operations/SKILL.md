---
name: u-idempotent-operations
description: "Make state-changing operations (migrations, jobs, commands, setup steps) converge to the right state however often they run and wherever the last run stopped. Adapted from Pstack."
---

# Idempotent operations

Applies to anything that changes persistent state and can be retried, rerun or interrupted: migrations, jobs, webhooks, CLI commands, setup and deploy steps.

- Derive each step from the state that exists, not from what the last run meant to do: read current state, compare with the goal, apply only the difference.
- Anything a run leaves behind (a lock, a temp file, a half-written row, a claimed job) must be recognizable as stale by the next run. Write to a temporary path and rename it into place; use upserts and unique keys instead of check-then-insert.
- External calls that can be retried carry an idempotency key.
- The test: what happens if it runs twice? If it crashed at each step? If the answer depends on what was left behind, add a reconciliation step.
