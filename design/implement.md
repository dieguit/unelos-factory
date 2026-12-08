# implement (Change)

Status: drafted, loads with `unelos inspect`; not run yet.

Generic sub-workflow for implementing any agreed change. Specializations (ui-change, api-change, ...) reuse this shape and add skills, possibly a domain agent, and extra inner checks.

## Scope

Owns: set up context, read around, break down, inner loop (test → code → run → fix), follow the ripple (callers, types, config, fixtures, docs), hold scope, self-review the diff.

Not owned: full checks and real-surface proof (Verify), independent review (Review), commits/PR (Deliver), approach approval (Design + router gate), worktree setup (Deliver: isolate).

## Shape

```
implement (S)
  inputs: brief.md · optional: plan.md, design.md   (missing ones never block)
  build ──done──────────▶ end: done
    │──next-task──▶ build          (task loop: plan has more tasks)
    │──blocked────▶ end: blocked   (caller decides)
    └──needs-design▶ end: needs-design (no design and one is needed, or the given one is wrong)
  outputs: change.md
```

- `build` is one task, one generic `builder` agent. Its steps share one working context; nodes only pay off for a different agent, a human gate, fan-out or a context reset, and those already exist as other activities.
- No human gates inside. Gates live before code (router, by risk), in recipes, on `blocked` (caller) and in Deliver.
- Task loop: one plan task per pass; progress in change.md. No plan: one pass.
- `needs-design`: when the approach is not obvious (several viable options with consequences, new data shape, public API), do not guess.

## Size × risk

The router drops activities for small work; inside `build` the steps scale by instruction from size/risk in the brief/triage, else the builder judges.

| Step | Trivial | Small | Medium/large |
|---|---|---|---|
| Read around | glance | yes | yes |
| Break down | skip | skip | yes |
| Test | none new | if logic changes | TDD per step |
| Ripple | grep callers | yes | yes |
| Self-review | quick | yes | yes |

Never dropped: hold scope, relevant checks, evidence for claims, read own diff. If a "trivial" change grows, escalate to the bigger shape.

## change.md

Files touched (per task when looping), what and why, tests added, deviations from plan/design, follow-ups not done, self-review notes.

## Skills (layers)

| Layer | Attached to | Examples |
|---|---|---|
| Conduct | agent | worker rules (scope, evidence, safety, autonomy) |
| Method | build task | implementing (steps above), TDD, verification-before-completion |
| Principles | build task, curated 5-7 | from ps-principle-* |
| Domain | specialization | react, typescript, accessibility |
| Project | personalization | conventions, check commands |

Separate skills (not bundled), curated per task so project overrides by name keep working.

Candidate build principles: fix-root-causes, laziness-protocol / subtract-before-you-add (merge?), minimize-reader-load, boundary-discipline, type-system-discipline, test-behavior-not-implementation, migrate-callers-then-delete-legacy-apis, prove-it-works, make-operations-idempotent, attack-the-premise.

## Decided

- No per-task independent review on the task loop (self-review per task, one Review at the end).
- No commits per task (Deliver commits; change.md lists files per task).
- build runs the relevant checks once at the end (overlaps Verify on purpose: no handing off broken code).
- Fifth failed round → blocked (prompt-level cap; the engine does not count visits).
- Skills unelos inlines every attached skill body into the prompt, so build keeps a short always-on set: implementing, smallest-change, boundary-and-types, test-behavior, prove-it. Conditional principles attach where their situation is guaranteed (bug-fix: fix-root-causes, attack-the-premise, full TDD; refactor: minimize-reader-load, migrate-callers; data/jobs: idempotency; risky/review: blast-radius). Agent conduct: u-worker.

## Files

workflows/u-implement.yaml · tasks/u-build · agents/u-builder · skills/u-{implementing,smallest-change,boundary-and-types,test-behavior,prove-it,worker}
