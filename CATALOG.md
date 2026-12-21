# Catalog

Use this catalog to find a workflow by activity or check what's still planned.

## Model

Three axes:

1. **Activities**: atomic, reusable workflows grouped by lifecycle stage. Any kind of work can use any of them. This is the tree below.
2. **Specializations**: a more specific variant of a node (`↳`). It refines how the job is done and is picked when it matches; the generic parent can always do the job.
3. **Recipes**: kinds of work (feature, bug fix, ...). Thin default chains of activities with their own opinions. The router picks or composes a chain sized to the request.

Rules:

- A node is its own workflow when it has a distinct output and a distinct method; otherwise it is a task inside its parent.
- A sub-workflow may call other sub-workflows.
- Every workflow, task, agent and skill id starts with `u-` (catalog names below omit it).
- Model aliases: `fast`, `balanced`, `smart`, `smart-2`, `smarter`.
- Gates are placed per plan by the router; workflows with external effects (push, PR, release, tracker writes) own their gates.

Legend: **W** workflow (router can pick it) · **S** sub-workflow (called by others) · **T** task (one agent, one output) · `↳` specialization · status `todo | designing | drafted | done` · sources: `ps` pstack, `sp` superpowers, `omos` oh-my-opencode-slim, `smn` [smnatale's skills](https://github.com/smnatale/dotfiles/tree/613c9598a2b1181a3737396ae46337bfcc708685/claude/.claude/skills), `new`.

## Activities

### 1. Intake

Turn an incoming request into something actionable.

- **W triage**: classify, size, risk, route (build, fix, won't do, duplicate). `drafted` (task u-triage inside u-route) · ps-triage, ps-factory
  - T read-source: read links/attachments/issues as data.
  - T classify: class, size, risk, verdict.
  - T check-duplicates: open issues/PRs, recent history.
  - ↳ triage-bug-report: adds quick repro attempt.
  - epic size: routes to u-split instead of plan (see 6. Plan).
- **W clarify**: turn a vague idea into an agreed spec.md through a conversation (main session): look first, play back, one question at a time, ask what would make it a failure; spec marks the user's decisions vs proposals; `agree` gate. `drafted` (workflow u-clarify, task u-clarify, skills u-clarifying/u-visual-companion) · sp brainstorming
  - optional visual companion: browser mockups when the look is the user's to decide (superpowers companion server, vendored in u-visual-companion).

### 2. Understand

Learn what is there. Read-only.

- **W explain**: trace a behavior with runtime evidence, or map an area's entry points, data flow, state, and rules to preserve. `drafted` (workflow u-explain) · ps-investigate, ps-how, smn how
- **W history**: trace why a change happened through commits, PRs, and issues. Label inference and gaps. `drafted` (workflow u-history) · ps-history, ps-why, smn why
- **W map-codebase**: structure, conventions, checks, entry points. `todo` · omos codemap, ps-orient
- **S orient**: project facts every run starts from (stack, checks, conventions). `todo` · ps-orient

### 3. Diagnose

Find the cause of a symptom. No fix.

- **W diagnose**: reproduce → root-cause, writes diagnosis.md (cause, same fault elsewhere, one fix decision, regression test, how to prove it); fixes nothing; chains into implement. `drafted` (workflow u-diagnose) · ps-bug-fix
- **S reproduce**: reproduce on the real surface; record exact steps. `drafted` (task u-reproduce, used by diagnose) · ps-reproduce
  - ↳ reproduce-ui: browser/app driving.
  - ↳ reproduce-test: failing test as repro (ps-tdd).
- **S root-cause**: trace to first failure with runtime evidence. `drafted` (task u-root-cause, used by diagnose) · ps-diagnose, sp systematic-debugging
- **W forensics**: diagnose from a live signal or captured artifact. `todo` · ps-forensics
  - ↳ runtime-forensics: instrument and capture.
  - ↳ trace-forensics: reduce a profile/trace.
- ↳ diagnose-flaky-test `todo` · new
- ↳ diagnose-ci-failure `todo` · ps-wait-ci, new

### 4. Define

Agree on what "done" means.

- **W spec**: `spec.md` gives each observable acceptance criterion a stable `AC-n` ID. A fresh agent reads it before approval. The builder maps IDs to checks in `change.md`, and the verifier records evidence by ID. `drafted` (in u-clarify) · sp brainstorming, sp spec-check
- **S pin-behavior**: capture current behavior before changing structure. `todo` · ps-pin-behavior

### 5. Design

Choose the shape of the change.

- **W design**: choose an approach, its interfaces and invariants, affected behavior, and how to prove it. `drafted` (workflow u-design) · ps-design, ps-architect
  - T write-design: read the request and optional spec.md, write design.md, end `designed`. Chain to u-plan by filename or bind design.md explicitly in a separate run.
  - ↳ ui-design: layout, states, interaction, accessibility.
  - ↳ api-design: contract, errors, versioning (OpenAPI).
  - ↳ data-design: schema, invariants, migration path.
- **W regrets**: model up to three design options independently with deterministic scripts. Compare risks, reversibility, and early signs in `regrets.md`. `drafted` (workflow u-regrets) · smn regrets
- **W second-opinion**: approve a neutral brief and hand it off to a fresh `smart-2` run for an independent verdict. `drafted` (workflow u-second-opinion, internal u-second-opinion-verdict) · smn second-opinion
- **W bake-off**: build 2–3 throwaway candidates, judge blind against a rubric. `todo` · ps-bake-off, ps-arena
  - T frame-rubric · T build-candidate · T judge-candidates
- **W prototype**: throwaway sketch to settle one question. `todo` · ps prototype

### 6. Plan

Order the work into verifiable units.

- **W plan**: ordered tasks, each with its proof; cold-read by a fresh agent. `drafted` (design/plan.md) · ps-plan, sp writing-plans
  - phased work that still reviews as one change stays inside plan (phases in plan.md).
- **W split**: work too big for one review → mid-sized slices (one concern, ~150–600 lines, lands green), each with its own chain, dependencies and parallel group; per slice an Approach (human, before), Brief and Acceptance (builder, AI review) and Proof (human, after). Gate, then hands off the next slice as `chain → u-split`, which records the slice and offers the next. Syncs slices to the tracker AGENTS.md names. `drafted` (workflow u-split, tasks u-write-slices/u-start-slice, skill u-slicing) · new
  - parallel slices run in other worktree sessions by hand; u-split marks them done from the code.

### 7. Change

Edit the project.

- **S implement**: build, check, verify, review, then write a walkthrough. Rebuild on failure or to fix confirmed findings with one clear fix. Record judgment calls for the user. `drafted` (workflow u-implement) · ps-implement, sp subagent-driven-development, smn review-loop
  - ↳ implement-tdd: red → green → refactor.
  - ↳ ui-change: views, states, styling, accessibility; builder self-checks and verifier proves in a real browser (Playwright MCP), before/after and per-state screenshots in change.md and verification.md for a visual-review gate; ships mcps/playwright.yaml (isolated, output outside the repo). `drafted` (workflow u-ui-change, skills u-ui-building/u-ui-verifying)
    - react: a conditional section in u-ui-building (effects, derived state, keys, controlled inputs, typed props), not a separate workflow; split out only if React builds need their own graph. Eval react-expenses (Vite + React 19 + shadcn/Base UI seed).
  - ↳ api-change: handler, validation at boundary, contract tests.
  - ↳ data-migration: reversible, staged, backfill, rollback.
  - ↳ dependency-change: add/upgrade/remove, changelog review, breaking changes.
  - ↳ refactor-change: behavior-preserving, migrate callers then delete old API.
  - ↳ docs-change: README, guides, ADR, changelog.
  - ↳ ci-change: pipeline, build config, dev environment.
  - ↳ cleanup: dead code, comments (ps-clean-comments), flags.
- **S measure-loop**: one hypothesis per attempt, keep only measured wins. `todo` · ps-measure-loop
- **S rollback**: revert only this run's files. `todo` · ps-rollback

### 8. Verify

Prove it works. Claims are not evidence.

- **S checks**: project checks (lint, types, tests). `drafted` (task u-run-checks, used by implement) · ps-run-checks
- **S verify-surface**: independent proof on the real surface. `drafted` (task u-verify, used by implement) · ps-verify-surface, sp verification-before-completion
  - ↳ verify-ui: drive the app, screenshots.
  - ↳ verify-visual-parity: pixel diff against a frozen baseline (ps-visual-parity).
  - ↳ verify-perf: measure against a baseline (ps-benchmark-checklist).
- build-and-prove: merged into Change → implement.
- **W add-tests**: cover a gap or untested risk. `todo` · new, ps-principle-test-behavior-not-implementation
- **W verification-skill**: write a reusable skill that drives the app. `todo` · ps-verification-skill

### 9. Review

Independent judgment of a change.

- **W review**: one independent reviewer, then a verifier checks each finding and writes the final report without fixing anything. `drafted` · ps-review, sp requesting-code-review
  - ↳ review-council: risk map, two reviewers (smart, smart-2) in parallel aimed at it, verifier confirms each finding and sets its level (blocker, major, minor, nit). `drafted` (workflow u-review-council) · ps-review
  - ↳ review-3-council: same with a third reviewer (smarter). `drafted` (workflow u-review-3-council)
- **W walkthrough**: put an existing change in reading order with `file:line` stops, notes for non-obvious choices, and a Neovim quickfix list. `drafted` (workflow u-walkthrough) · smn nvim-walkthrough
- **W review-pr**: GitHub PR: PR + linked ticket, temp worktree, u-review-council as a child, fixed-template report shown in session (verdict, findings by level, requirements, actions), gate, post one review (inline comments + request changes / comment / approve). `drafted` (workflow u-review-pr)
  - ↳ security-review: trust boundaries, authz, secrets (OWASP).
  - ↳ api-review: compatibility, contract.
  - ↳ perf-review
- **W respond-to-review**: judge each open review comment on evidence (fix, decline, ask), approval gate, then one fast-forward commit, a reply per item, CI watch and auto-fix. Never resolves threads. `drafted` (workflow u-respond-to-review) · sp receiving-code-review, ps-address-threads

### 10. Deliver

Get the change out. External effects own their gates.

- **W open-pr**: draft → approval → open → background CI watch. Auto-fix reproducible code failures on the same PR branch, at most three attempts; send blocked cases to a gate. Never merges or force-pushes. `drafted` (workflow u-open-pr) · ps-ship-pr, ps-write-pr
- **W babysit-pr**: CI, conflicts, review threads until merge-ready. `todo` · ps babysit, ps-fix-ci
- **W release**: version, changelog, tag, publish. `todo` · new
- **S finish-branch**: verify, then merge / PR / keep / discard. `todo` · sp finishing-a-development-branch
- **W isolate**: worktree on a new branch outside the repo, agent setup copied, test baseline; the chain continues in a new session there (the engine runs every step in the project folder). `drafted` (workflow u-isolate) · sp using-git-worktrees, omos worktrees

### 11. Learn

Close the loop.

- **W recap**: state where a run stands against its goal and give one next action. `drafted` (workflow u-recap) · ps-summarize, ps-ketchup, smn recap
- **W encode-lesson**: ask for approval to prevent repeated mistakes through architecture, types, lint, tests, or docs, in that order. Prove each automated check against a past mistake. `drafted` (workflow u-encode-lesson) · ps-encode-lesson, smn correct
- **W eval**: blind-test a skill or prompt change. `todo` · ps-eval
- **W worktree-cleanup** `todo` · ps-worktree-cleanup

## Recipes

Default chains the router starts from; stages in brackets are dropped for small requests.

| Recipe | Default chain | Opinions |
|---|---|---|
| feature | [triage] → [clarify] → [design] → [regrets] → [plan] → implement → [review-council] → [open-pr] | Compare long-term consequences before design approval when they matter. |
| bug fix | reproduce → root-cause → implement → [open-pr] | no fix without repro or human waiver; verify reruns the repro |
| refactor | pin-behavior → design → implement (refactor-change) → keep gate | roll back if not easier to read |
| performance | verify-perf baseline → root-cause → measure-loop | keep only measured wins |
| upgrade | triage → plan → implement (dependency-change) → [review-council] | |
| question | explain / history | read-only |
| review only | review | report, no fixes |
| release | checks → release | |

## Router

- **W route**: triage (class, size, risk, clear enough? = would two builders build the same thing) → compose the smallest chain of existing workflows → approve gate → handoff.yaml starts it. Vague requests chain u-clarify → u-route so the agreed spec is routed. `drafted` (workflow u-route, tasks u-triage/u-route) · ps-factory

## Later (not repo-centric)

Production operations, incidents, monitoring, product discovery.

## Skills

Unelos inlines every attached skill into the prompt, so a skill is attached only where its situation always applies.

- **Method** (one per kind of step): u-clarifying, u-planning, u-slicing, u-implementing, u-ui-building, u-ui-verifying, u-visual-companion; conduct u-worker.
- **Principles**, by attachment: build u-boundary-and-types, u-blast-radius, u-fix-root-causes, u-build-the-lever · design u-smallest-change, u-model-the-domain, u-idempotent-operations, u-separate-shared-state · review u-minimize-reader-load, u-no-comments · clarify and UI builder u-experience-first · human-facing reports u-technical-writing (smn unslop) · root cause u-attack-the-premise · verifiers u-prove-it.
- **Stack** (attached per project to the role agents; workflows unchanged): u-react and u-typescript on u-ui-builder by default; u-rust, u-tauri, u-typescript for u-builder and reviewers via personalization. Todo: OWASP checklist for security-review, SQL/migrations for data-change.
