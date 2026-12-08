# implement (Change)

Status: drafted, loads with `unelos inspect`; not run yet.

Generic sub-workflow for implementing and proving any agreed change. Specializations (ui-change, api-change, ...) copy this shape and swap build skills, possibly a domain agent, and the verify method.

## Scope

Owns: build (read around, break down, inner loop, ripple, scope, self-review), project checks, independent verification. pstack's build-and-prove is merged in: every caller wants the change proven, and a specialization (ui-change, ...) swaps build skills and verify method in one place.

Not owned: independent review (Review), commits/PR (Deliver), approach approval (Design + router gate), worktree setup (Deliver: isolate).

## Shape

```
u-implement (S)
  inputs: none (the request) · optional context: plan.md, design.md, a diagnosis → build
  build ─done→ checks ─pass→ verify ─pass→ end: done
    │next-task → build   │fail → build  │fail → build
    │blocked → stuck gate (reject: retry with guidance · approve: end blocked)
    │needs-design → end: needs-design
                                        │inconclusive → verify-gate (approve: done · reject: verify again)
  outputs: change.md, checks.md, verification.md
```

- build: one task, agent u-builder. Its steps share one working context; nodes only pay off for a different agent, a human gate, fan-out or a context reset.
- checks: mechanical; runs only project-defined commands that cover the changed files' stacks/areas (plus checks reading changed config); lists skipped ones; never fixes.
- verify: independent; runs the "How to prove it" build wrote into change.md (copied from plan/design, else derived from the request). Reads checks.md and never reruns it. Scaled: user-visible → real surface; internal → one direct check; plus one check aimed at what the change could break. No pass without evidence.
- Gates inside: stuck (blocked) and verify-gate (inconclusive), so a retry keeps its context. No other gates; approach gates are placed before by the router.
- needs-design ends the workflow. Inline chains cannot route backward, so in a chain it maps to stop; recipe workflows can loop to their own design node.
- Task loop: one plan task per build pass; checks and verify run once after the last task.
- Retry cap: fifth failed round → blocked (prompt-level, in u-implementing).
- Agents: u-builder (smart), u-verifier (balanced; Unelos sets models per agent, so checks and verify share one).

- Inputs vs context: declared inputs are required (Unelos asks the coordinator for missing ones), so u-implement declares none. Plan, design or diagnosis arrive as optional `context` (workflow-node call, start/handoff, inline step) and land on build, the first node.

## Trial 1 (r-000006, unelos-app eslint ignores target)

Shape and prompts worked; build was trivial and honest. Fixed after: optional inputs listed as missing (→ context), brief.md had no producer (→ request), checks ran the whole suite (→ scoped), verify repeated checks (→ reads checks.md, aims at what could break).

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

workflows/u-implement.yaml · tasks/u-{build,run-checks,verify} · agents/u-{builder,verifier} · skills/u-{implementing,smallest-change,boundary-and-types,test-behavior,prove-it,worker}
