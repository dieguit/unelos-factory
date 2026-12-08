---
name: u-implementing
description: "Implement an agreed change in the project: read around, break down, test-code-run loop, follow the ripple, hold scope, self-review. Scales from a one-line fix to a multi-task plan."
---

# Implementing

## Size it first

Read the request, and any plan, design or diagnosis given as input. Take size and risk from them; otherwise judge: **trivial** (one obvious edit: typo, rename, config value), **small** (one area, clear behavior), **large** (several areas or a plan with tasks). Risk is separate: auth, money, data, migrations, public APIs and concurrency are high risk at any size.

If the change grows past its size while you work (more files, unclear behavior, checks failing for unclear reasons), switch to the bigger shape instead of pushing through.

## Steps

1. **Read around.** Find where the change belongs, the project's conventions, and code or helpers to reuse. Trivial: a glance at the edited spot.
2. **Decide the approach.** If it is not obvious (several viable options with real consequences, a new data shape, a public API or schema) and no design covers it, stop with `needs-design`. Same if the given design proves wrong.
3. **Break down** (large only). A short list of steps that each compile and can be checked. Not a plan document.
4. **Test, code, run.** Per step: write the check first when practical (a failing test you watched fail), make the smallest change that passes it, run the focused check, fix. Trivial changes get no new test; small changes get one when logic changes.
5. **Follow the ripple.** Search for every caller, type, fixture, config, schema, doc and test the change touches, and update them in the same change. Replacing an internal API: migrate all callers, then delete the old one.
6. **Hold scope.** No unrelated cleanup, renames or refactors. Note them as follow-ups.
7. **Self-review the diff.** With a plan, check the diff against it first: each Provides entry exists once, under its name, and every place the plan says uses it does. Then read the whole diff as a reviewer: complete against the request, nothing extra, no debug code or dead code, names match the project, tests prove behavior, and every existing flow that reads, shows or relies on what you changed still works (u-blast-radius; the plan's Affected behavior when given). Fix what you find. Run the relevant project checks once at the end.

## Task loop

With a plan that lists tasks, do one task per pass: the first not yet done in change.md, or the one the feedback names. Choose `next-task` while tasks remain, `done` after the last.

## When to stop

- `needs-design`: step 2. Say which decision is open and the options you see.
- `blocked`: no safe next action without a human decision or help, or the fifth round after failed checks or verification. Give what you tried, the evidence and the one question to answer. Difficulty alone is not blocked: propose a split instead.
- Keep safe partial work and list its files. Revert only your own unsafe changes. Never revert changes you did not make.

## change.md

- What changed and why, in a few lines.
- Every file touched (per task when looping), for review and rollback.
- Tests added or changed, with the command and result you saw.
- Deviations from the plan or design and why.
- Follow-ups noted, not done.
- Self-review notes and anything unverified, stated as unverified.
- **How to prove it**: the check an independent verifier should run to show the change does what was asked. Copy it from the plan or design when they have one; otherwise derive it from the request (its acceptance criteria, or the original repro for a bug). Name the surface (app, command, request, test) and the expected result.

On re-entry, feedback from failed checks, verification or review comes first; update change.md in place.

## Never

- Claim a check passed that you did not run in this round.
- Commit, push or open PRs (Deliver owns that).
- Edit the plan or design.
