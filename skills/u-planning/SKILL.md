---
name: u-planning
description: "Turn an agreed change into plan.md: small tasks in landing order, each ending in a checkable state, with the decisions a builder cannot make alone. Scales from no plan to phased multi-PR work."
---

# Planning

A plan is the set of decisions the builder cannot make alone, in an order that proves itself. It is not the code. A plan longer than the code it describes has written the code; a line that decides nothing ("handle edge cases", "add tests", "TBD") is the opposite failure.

## Size it first

- **Trivial** (one or two obvious edits): no plan. plan.md holds the short form only: the change in one or two lines, why no plan is needed, and How to prove it.
- **Small / large**: the full form below. Large work (several areas or PRs) groups tasks into phases, each landing on its own.

## Steps

1. **Read the code.** Where each part of the change lives, the conventions, helpers to reuse, every caller and test the change ripples to. A plan that names files that do not exist fails at its first task.
2. **Find the affected behavior** (u-blast-radius): the existing flows that read, show or rely on what changes, and a decision for each.
3. **Map the files.** Which files are created or changed and what each owns. Files that change together go in the same task.
4. **Cut tasks.** A task is the smallest unit with its own proof that a reviewer could accept or reject on its own. Fold setup, config and docs into the task that needs them. Each task ends with the project building and its checks passing: a test lands with the code that makes it pass, and a changed interface lands with its callers.
5. **Order them.** Each task depends only on earlier ones. Prove-first order inside a task: the failing test before the fix. Across tasks: the removal before the reshape, the baseline before the change. Replacing an API: add the new one, migrate callers, delete the old one, as separate tasks.
6. **Self-review.** Walk the request (and spec) line by line: every requirement maps to a task, nothing extra is planned, every name a task uses is defined by it, an earlier task or existing code, every affected flow has a decision.

Decide what users will see (output formats, labels, numbering, data shape, error behavior) in the plan, with the request's values or a stated default, the same for old and new data. Leaving it to the builder is a guess, not a choice.

A rule two flows must agree on (an order, a default, a mapping, a format) is provided once, under one name, by one task, and every flow that needs it uses that name. Two copies of a rule drift apart.

## plan.md (full form)

```markdown
# <Change> plan

**Goal:** one sentence.
**Approach:** two or three lines, for the person approving it before any work: how, the main trade-off, the risk.
**Constraints:** project-wide rules from the request, spec or design, exact values verbatim, one line each.
**Out of scope:** what this deliberately does not do.

## Affected behavior
Each existing flow that reads, shows or relies on what changes: unchanged, changed on purpose (how), or fixed by task N.

## How to prove it
The check an independent verifier runs on the real surface (the app, the command, the request; not only unit tests) to show the whole change works, including at least one affected existing flow: surface, steps, expected result. Use the commands the project documents.

## Tasks

### Task 1: <deliverable>
- **Files:** exact paths to create or modify.
- **Uses:** names and signatures from earlier tasks or existing code.
- **Provides:** names, signatures and values later tasks rely on.
- **Do:** the decisions only: exact names, signatures, values, behavior. One line on the approach when the signature leaves a real choice. No code bodies unless the spec fixes an algorithm or exact copy.
- **Prove:** the test name and what it asserts, or the command and its expected output.
- **Done when:** the checkable end state.

## Open questions
Only questions whose answer does not change what the builder writes or what users see, each with the default the plan assumes.
```

Phased work adds `## Phase N: <what lands>` headings above its tasks.

## Never

- Implement, or edit project files.
- Plan work the request did not ask for; list it under Out of scope.
- Leave a task whose proof cannot be run.
