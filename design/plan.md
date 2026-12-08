# plan (Plan)

Status: piloted twice (CLI-driven, chained u-plan → u-implement).

Orders an agreed change into tasks u-implement runs one per build pass. No design, no implementation.

## Shape

```
u-plan (W/S)
  inputs: spec.md, design.md (when available; else the request)
  plan ─planned→ cold-read ─clear→ end: planned
    │trivial → end: trivial        │questions → plan (revise)
    │needs-design → end: needs-design
  outputs: plan.md, plan-questions.md
```

- plan (u-write-plan, u-architect): reads code, writes plan.md. Trivial changes get the short form (change, why no plan, How to prove it) so a chained u-implement still binds plan.md.
- cold-read (u-cold-read-plan, u-architect, fresh subagent): reads plan.md as the builder working from it alone; lists only gaps that force a guess. Own node because it needs an independent reader.
- Blocking human questions: planner returns NEEDS_CONTEXT mid-run; non-blocking ones go under Open questions with a default.
- No gate inside; the router/recipe adds plan approval by risk.
- Loop cap: cold-read on re-entry raises only gaps the revision created; minor leftovers don't block.

## plan.md

Header (goal, approach, constraints, out of scope), How to prove it (copied by build into change.md for verify), tasks (files, uses, provides, do, prove, done when), open questions. Middle granularity: decisions, not code bodies. Phases group tasks for multi-PR work.

## Pieces

Agent u-architect (smart, never edits the project; scratch experiments only), shared with future u-design. Skills: u-planning (method + format, sequence-verifiable-units folded in), u-boundary-and-types, u-worker (agent).

## Pilot (todo CLI: priorities, sorted list, --json, legacy files)

- Run 1: every stage missed that sorting `list` changed what `done N` refers to. Plan left visible choices to the builder and proved with unit tests only; cold-read said "No gaps."; verify checked invalid input instead of existing flows.
- Fix: shared skill u-blast-radius (plan, cold-read, build, verify); plan.md gets "Affected behavior"; user-visible choices decided in the plan; How to prove it runs the real surface and an affected flow; cold-read reads adversarially from the code; verify exercises every requirement and existing flows before invalid input.
- Run 2: plan decided `done` uses the displayed index; build implemented it; verify proved it on the CLI. Caveats: planner may have seen run-1 artifacts; workers were generic subagents, not the per-agent models; cold-read's `questions` loop not yet hit in a real run.

## Files

workflows/u-plan.yaml · tasks/u-{write-plan,cold-read-plan} · agents/u-architect · skills/u-planning
