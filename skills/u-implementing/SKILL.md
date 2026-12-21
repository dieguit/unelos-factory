---
name: u-implementing
description: "Implement an agreed change in the project: size it, read around, test-code-run with the smallest change, follow the ripple, self-review, prove it. Scales from a one-line fix to a multi-task plan."
---

# Implementing

## Size it first

Take size and risk from the plan, design or diagnosis when given; otherwise judge: **trivial** (one obvious edit: typo, rename, config value), **small** (one area, clear behavior), **large** (several areas or a plan with tasks). Auth, money, data, migrations, public APIs and concurrency are high risk at any size. If the change outgrows its size while you work, switch to the bigger shape instead of pushing through.

## Steps

1. **Read around.** Find where the change belongs, the project's conventions, and code or helpers to reuse. Trivial: a glance at the edited spot.
2. **Decide the approach.** If it is not obvious (several viable options with real consequences, a new data shape, a public API or schema) and no design covers it, stop with `needs-design`. Same if the given design proves wrong.
3. **Break down** (large only). A short list of steps that each compile and can be checked. Not a plan document.
4. **Test, code, run.** Per step: write the narrowest test first when there is a practical path and watch it fail for the intended reason, make the smallest change that passes it, run it. Trivial changes get no new test; small ones get one when logic changes.
5. **Follow the ripple.** Update every caller, type, fixture, config, schema, doc and test the change touches, in the same change. Replacing an internal API: migrate all callers, then delete the old one.
6. **Self-review the diff.** With a plan, check it first: each Provides entry exists once, under its name, and every place the plan says uses it does. Then read the whole diff as a reviewer: complete against the request, nothing extra, no debug or dead code, names match the project, tests prove behavior, and every existing flow that reads, shows or relies on what you changed still works (u-blast-radius; the plan's Affected behavior when given). Run the relevant project checks once at the end.

## Smallest change

- The smallest diff that fully solves the problem. When dead code, redundant guards or stubs stand in the way, remove them first.
- No options, validators, layers or "for later" code the request does not need. One source of truth per decision.
- Smallest is not partial: every caller, test and fixture the change breaks is part of it. No unrelated cleanup, renames or refactors: note them as follow-ups.
- Minimize reader load: collapse pass-through layers, keep state at the smallest scope, and derive values instead of syncing copies.
- Prefer the shape that lets a new reader find where a value comes from and what can change it without tracing unrelated layers.

## Tests

- A test claims what users of the code observe through its interface: return values, errors, state they can read back, effects outside. Private helpers, call order and intermediate data are implementation.
- Check each test against two edits: break the behavior (it must fail) and change the internals keeping the results (it must pass). Derive expected values from the requirement, not from the code under test. Assert the error type callers branch on, not the message.
- Prefer the closest existing unit, component or integration test; no harnesses or brittle mocks just to claim test-first. Skip a new test for config, generated code and copy changes, and say which check you ran instead. Never weaken a valid assertion to make it pass.

## Evidence

- Before saying something works or passed, run it in this round and read the output and exit status. Earlier runs, other agents' reports and "it compiles" do not count. Anything not checked is stated as unverified.
- Passing tests are one check; walk the request's requirements too and say which are met.
- When a check fails unexpectedly, confirm the check itself is right before changing the system.

## Task loop

With a plan that lists tasks, do one task per pass: the first not yet done in change.md, or the one the feedback names. Choose `next-task` while tasks remain, `done` after the last.

## When to stop

- `needs-design`: step 2. Say which decision is open and the options you see.
- `blocked`: no safe next action without a human decision, or the fifth round after failed checks or verification. Give what you tried, the evidence and the one question to answer. Difficulty alone is not blocked: propose a split instead.
- Keep safe partial work and list its files. Revert only your own unsafe changes, never changes you did not make.

## change.md

- What changed and why, in a few lines.
- Every file touched (per task when looping), for review and rollback.
- Tests added or changed, with the command and result you saw.
- Deviations from the plan or design and why; follow-ups noted, not done.
- Self-review notes and anything unverified, stated as unverified.
- `## How to prove it`: map each spec.md criterion by its `AC-n` ID to the behavior-focused test name(s) and the surface check with its expected result. Say when no automated test applies. Without a spec, use the request or original repro, and use the plan or design's checks when provided. Keep AC IDs out of code comments.
- `## Decisions`: each real choice between options, assumption, or unasked-for change; give file:line, what was picked and why in one or two sentences. None is fine.
- `## Judgment calls`: unresolved confirmed findings with several reasonable fixes or a scope/interface change; give file:line and a recommendation with its reason. Leave the decision to the user. Keep live references current on re-entry.

On re-entry, feedback from failed checks, verification or review comes first; update change.md in place. Never commit, push or open PRs, and never edit the plan or design.
