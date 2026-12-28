# unelos-factory

An opinionated set of small, generic [Unelos](https://github.com/dieguit/unelos-workflows) workflows for everyday software work, and a router that chains them to fit each request.
Start with `/unelos <request>` to get a proposed chain you can approve.

- [Why](#why)
- [What's inside](#whats-inside)
- [Getting started](#getting-started)
- [Running the workflows](#running-the-workflows)
- [The workflows](#the-workflows)
- [Personalization](#personalization)
- [Evals](#evals)
- [Limits](#limits)
- [What's missing](#whats-missing)

## Why

unelos-pstack ports one playbook to one workflow, so a bug fix, a feature and a refactor each carry their own copy of "build, check, verify". The factory goes the other way: each workflow does one job (diagnose, design, plan, implement, review, open a PR), and a router composes them into the chain a request needs. A typo goes straight to `u-implement`; a vague feature goes through `u-clarify → u-design → u-plan → u-implement`; "fix this and open a PR" becomes `u-diagnose → u-implement → u-open-pr`; work too big for one review goes to `u-split`, which cuts it into slices and runs each slice's own chain.

Generic workflows can be refined without being forked: `u-ui-change` is `u-implement` for UI, with house components, every state, and proof in a real browser. The router picks the most specific workflow that fits; the generic one can always do the job.

The method comes from [Pstack](https://github.com/cursor/plugins/tree/main/pstack) (write less, prove what you ship, someone else checks it) and [Superpowers](https://github.com/obra/superpowers) (clarify through conversation, plans a fresh reader can follow). See [Evals](#evals) for end-to-end cases that run on real models.

## What's inside

- **23 workflows.** The router chains public workflows. `u-second-opinion-verdict` is the internal follow-up to `u-second-opinion`.
- **40 tasks.** 12 shared ones live in `tasks/`; a task only one step uses is inline in its workflow (`taskDefinition`). Each task has a role and a result, such as a diagnosis, verification, or PR draft.
- **8 agents.** Architect, builder, three reviewers (one per model family, for the council), verifier, and a UI builder and UI verifier with a browser.
- **26 skills.** Method skills (`u-clarifying`, `u-planning`, `u-slicing`, `u-implementing`, `u-ui-building`, `u-ui-verifying`), principles (`u-smallest-change`, `u-blast-radius`, `u-fix-root-causes`, `u-model-the-domain`, `u-minimize-reader-load`, ...) attached to the tasks where they always apply, and stack skills (`u-react`, `u-typescript`, `u-rust`, `u-tauri`) you attach per project. Unelos inlines every attached skill into the prompt, so each stays short.
- **1 MCP.** Playwright, for the UI agents.

Everything is prefixed with `u-` so it doesn't collide with your own definitions.

Rules baked into the workflows:

- The agent that verifies a change never wrote it, and it reruns the evidence instead of trusting a report. "Inconclusive" is not a pass: the workflow stops and asks you.
- Every step writes its proof to a file in the run (`change.md`, `checks.md`, `verification.md`, with screenshots for UI), so the next step and you can read it.
- Nothing touches the outside world without your approval: opening a PR, posting review replies. Nothing ever merges or force-pushes.
- Every loop has an exit: five failed build rounds, three CI repair pushes, then it asks you.

## Getting started

The pack is project-scoped: copy it into each project where you want it. Unelos imports one workflow per folder, so copy the folders rather than importing.

1. Map the model aliases, in the Unelos app (Model mappings) or `~/.config/unelos/models.json`:

   | Alias | Used by | Pick |
   |---|---|---|
   | `smart` | architect, builder, UI builder | your strongest coding model |
   | `smart-2` | reviewer | a strong model from a *different* family than `smart`, so the review is independent |
   | `smarter` | third reviewer of `u-review-3-council` | a third family |
   | `balanced` | verifier, UI verifier | a capable, cheaper model |

   `u-clarify` runs in your main session, on its model. A missing alias fails the harness build, so do this first.

1. Copy the pack into the project and build:

   ```sh
   cd your-project
   unelos init                      # once, if the project has no .unelos/
   for d in agents skills tasks workflows mcps; do
     mkdir -p .unelos/$d && cp -r /path/to/unelos-factory/$d/. .unelos/$d/
   done
   unelos harness build             # generates the native agents and MCP config
   ```

1. Have the tools the workflows you use need:
   - **Node + npx** for the Playwright MCP (`u-ui-change`).
   - **`gh`**, logged in, for `u-open-pr` and `u-respond-to-review`.

1. Optionally, [personalize it](#personalization). The agents already read your `AGENTS.md`, README and CI config to find how to build, test and run the project.

To update, copy the folders again. That overwrites your edits to `u-*` files, so commit `.unelos/` first and reapply your changes from the diff.

## Running the workflows

Open a new session in your harness (reopen it if the agents don't show up) and start with the router:

```
/unelos todo done 0 marks the last item instead of failing, fix it and open a PR
/unelos I'd like favorites in the contacts app
/unelos how does the store merge items when it saves?
/unelos review my uncommitted change
/unelos review PR 57
/unelos address the review comments on PR 42
```

`u-route` triages the request (reads the code, reproduces a bug when it's quick, answers simple questions on the spot), proposes the smallest chain and why each step is there, and starts it when you approve. You can also start any workflow by name.

Gates are where you come in: agreeing a spec, a visual review of a UI change, opening a PR, posting review replies, or deciding what to do when a step is blocked. Rejecting sends your reason back to the step as feedback.

## The workflows

| Workflow | When to use it | What it does | Ends |
|---|---|---|---|
| `u-route` | Any request; you don't need to know the rest. | Triages it, writes the chain as a handoff, starts it on approval. Answers quick questions itself. | handoff, no-change |
| `u-clarify` | You know roughly what you want, not the details. | A conversation in your session: looks at the code first, plays back what it heard, asks one question at a time, and can show mockups in a browser tab. Writes `spec.md` with numbered acceptance criteria; a fresh agent reads it cold and the conversation settles what it finds open before you approve. | agreed |
| `u-explain` | You want to understand a behavior or an area. | Traces the code with `file:line` references and runtime evidence. For an area, maps entry points, data flow, state, and rules to preserve. | answered |
| `u-history` | You want to know why a decision was made. | Cites commits, PRs, and issues. Labels inference and gaps in the record. | answered |
| `u-recap` | You want to know where a run stands. | Summarizes progress against the goal and names one next action. | recapped |
| `u-diagnose` | Something is broken. | Reproduces it, finds the root cause and the same fault elsewhere, writes `diagnosis.md` with the regression test to write. Fixes nothing. | diagnosed, not-a-bug, cannot-reproduce |
| `u-design` | There's a real choice of approach, or high risk. | Settles the approach in `design.md`. | designed |
| `u-regrets` | The long-term consequences of a design choice matter. | Models up to three options in parallel with deterministic scripts. Compares what could go wrong, how to spot it, and what can be undone in `regrets.md`. | compared |
| `u-second-opinion` | You want an independent decision. | Asks you to approve a neutral brief, then sends only that brief to a fresh reviewer run on `smart-2`. | handoff, stopped |
| `u-second-opinion-verdict` | Internal follow-up to `u-second-opinion`. | Checks the evidence and presents the verdict. | decided |
| `u-split` | The work is too big for one review (several landable parts). | Cuts it into mid-sized slices (one concern each, ~150–600 lines, landing green), picks each slice's chain, its dependencies and what can run in parallel. Each slice has an Approach to approve before work, a Brief and Acceptance for the builder and AI reviewers, and a Proof filled after it runs. On approval it starts the next slice as `<chain> → u-split`, so each slice comes back to record its proof and offer the next. Parallel slices: start them in other worktree sessions; u-split marks them done from the code. | handoff, complete, paused |
| `u-plan` | The work is too large for one pass. | Splits it into tasks that each end green, with the proof for each; a fresh reader checks the plan before it's used. | planned, trivial, needs-design |
| `u-implement` | Build an agreed change. | Builds and runs project checks, then independently verifies and reviews the change. Fixes clear-cut findings and writes a walkthrough. | done, blocked, needs-design |
| `u-ui-change` | The result is something users see. | Adds browser checks for UI states, keyboard use, and two widths. After review and the walkthrough, you approve the UI from the screenshots. | done, blocked, needs-design |
| `u-walkthrough` | You want to read an existing change in order. | Writes numbered stops in `walkthrough.md` and a Neovim quickfix list in `walkthrough.qf`. | written, empty |
| `u-review` | You want a change reviewed. | A reviewer on a different model family, then a verifier confirms each finding and drops what it can't reproduce. Report only. | clean, findings |
| `u-review-council` | The change is high risk. | Maps the risk, then two reviewers on two model families (`smart`, `smart-2`) review in parallel, aiming at it; a verifier confirms each finding with a check (agreement is not evidence) and sets its level: blocker, major, minor, nit. Report only. | clean, findings |
| `u-review-3-council` | You want a third opinion. | Same with a third reviewer on `smarter`. | clean, findings |
| `u-review-pr` | Review someone's pull request on GitHub. | Reads the PR and its linked ticket, checks the PR out in a temporary worktree, runs `u-review-council` against the ticket's requirements, and shows a fixed-format report in your session: verdict, findings by level, requirements met, and the exact review it would post. On approval it posts one review: inline comments plus request changes (any blocker or major), comment (minor only) or approve (nits or nothing). | posted, not-posted |
| `u-open-pr` | The work is ready to ship. | Drafts the PR, opens it on approval, watches CI and fixes code failures with up to 3 pushes. | green, not-green, not-opened |
| `u-respond-to-review` | Reviewers left comments on your PR. | Judges each open comment against the code (fix, decline with evidence, or ask), then on approval pushes one commit, replies to every comment and watches CI. Never resolves threads. | green, not-green, replied, no-feedback |
| `u-isolate` | You want the work apart from your checkout. | Creates a worktree on a new branch next to the repo, copies the agent setup, records a test baseline. You continue in a new session there. | isolated, not-isolated |
| `u-encode-lesson` | Agents keep making the same mistake. | Proposes a rule or check, asks you to approve it, and proves it catches the past mistake where automated enforcement is possible. | fixed, blocked, no-lessons |

### How the pieces fit

- Workflows pass files by name when chained. `u-implement` can take `spec.md`, `design.md`, `plan.md`, and `diagnosis.md`. `u-open-pr` can take `spec.md`, `design.md`, `diagnosis.md`, `change.md`, `verification.md`, and `walkthrough.md`. These inputs are optional.
- The builder maps each `AC-n` from `spec.md` to checks under "How to prove it" in `change.md`. The verifier records one evidence row per ID in `verification.md`.
- `change.md` records choices and reasons under "Decisions". The builder fixes clear-cut review findings and leaves unresolved choices under "Judgment calls".
- Follow the final walkthrough in `walkthrough.md`, or open its stops with `nvim -q <path-to-walkthrough.qf>`. `u-open-pr` puts key rationale in the commit body and uses the decisions and walkthrough order in the PR.
- `u-open-pr` and `u-respond-to-review` share the CI watch and repair tasks.
- Three readers, kept apart: `design.md` and `plan.md` open with a short Approach for the person approving before work, then the detail builders and AI reviewers use; `verification.md` opens with a short Proof for the person checking the work was done, then the evidence table. `slices.md` carries all three per slice.
- [CATALOG.md](CATALOG.md) has the full activity tree, what's built and what's planned. [docs/unelos-authoring.md](docs/unelos-authoring.md) has the engine facts and authoring rules the pack follows.

### Understanding

[Cognitive debt](https://getdx.com/blog/cognitive-debt-the-hidden-risk-in-ai-driven-software-development/) builds when people can no longer explain what AI changed.
Intent debt builds when the reasons for those changes are lost.
Use the walkthrough to trace the code and read the decisions in the commit or PR to recover the rationale.

## Personalization

You can give this section to an agent: "personalize unelos-factory for this project following its README".

Your copy in `.unelos/` is yours to change. Run `unelos harness build` after editing. Keep ids, outcomes and routes as they are; other workflows and the router rely on them.

- **Project conventions go in your project, not the pack.** Agents read `AGENTS.md` (or your contributing docs) for how to run, test and check. Put commands, style rules and "never touch X" there. This is the highest-value step.
- **Specialize the agents for your stack.** Workflows name agents by role (`u-builder`, `u-ui-builder`, `u-reviewer*`), so you specialize a role by changing what its agent carries; the workflows and the router stay the same. The pack ships `u-react`, `u-typescript`, `u-rust` and `u-tauri`; `u-ui-builder` carries `u-react` and `u-typescript` by default. Add the backend's stack skills to `u-builder` and the reviewers' `skills:`:
  - Tauri app with a Rust core (like unelos-app): `u-builder` and reviewers get `u-rust`, `u-tauri`; `u-ui-builder` also gets `u-tauri`.
  - NestJS backend with a React frontend: `u-builder` and reviewers get `u-typescript` (it covers NestJS DTOs and pipes); put Nest-specific rules in a skill of your own.
  - Angular instead of React: write `skills/my-angular/SKILL.md` with your Angular rules and swap it for `u-react` on `u-ui-builder`.
- **Add a domain skill.** Write `.unelos/skills/<name>/SKILL.md` (API rules, design-system notes, data conventions) and add it to an agent's `skills:`. Skills are inlined into every prompt for that agent, so keep them short and always relevant. Use your own prefix for new items.
- **Tighten or loosen a step.** Edit the task in place: `tasks/<id>` when several steps share it (for example `tasks/u-build`), else the step's `taskDefinition` in the workflow file.
- **Gates.** Each workflow owns the gates around its external effects. Remove one by routing its node straight to the next, or add one with a `type: human-gate` node.
- **Browser.** For headless runs, add `--headless` to `mcps/playwright.yaml`; to reuse a logged-in profile, drop `--isolated`.
- **CI fix budget.** The 3-push limit is in `tasks/u-fix-pr-ci` and `tasks/u-watch-pr-ci`; change both.
- **Tickets.** `u-review-pr` follows every link in the PR body and reads GitHub issues with `gh`. For Linear, Jira or another tracker, say in `AGENTS.md` how to read a ticket ("read Linear tickets with the Linear MCP" or a CLI command) and give `u-architect` the MCP in `mcps:`.
- **Review levels and actions.** The levels are defined in `tasks/u-review-change` and `tasks/u-confirm-findings`; the level-to-event mapping and the report template are in the `taskDefinition` of `workflows/u-review-pr.yaml`'s review-writing step.
- **Walkthroughs.** Change the stop order or note rules in `tasks/u-write-walkthrough`.
- **Review rounds.** To change the two-round budget, update `tasks/u-build`, `tasks/u-confirm-findings`, and `tasks/u-verify` together.
- **Readability checker.** Run `python3 .unelos/skills/u-technical-writing/scripts/check.py path/to/artifact.md`. Evals collect findings in `readability.md` without changing the verdict.
- **Track slices outside the run.** `slices.md` lives in the run. To keep it where your team works, say in `AGENTS.md` where and how, and give `u-architect` the MCP when it needs one: "Track u-split slices in Linear: one issue per slice under the epic, with the Linear MCP", "in Jira project APP with the `jira` CLI", "in Notion database Roadmap", or "as markdown files in `~/vault/projects/<project>/` (Obsidian)". The slice-starting step of `u-split` publishes right after you approve each slice (Approach as the summary, Brief and Acceptance as the detail), updates status and Proof as slices land, and never deletes items. For plans and designs, add the same kind of line to the `taskDefinition` in `workflows/u-plan.yaml` or `workflows/u-design.yaml` (they run before any gate, so prefer a draft or a local file).
- **Slice size.** The range and the cutting rules are in `skills/u-slicing`; widen them for a team that reviews bigger PRs.
- **Worktrees.** `u-isolate` uses plain `git worktree` next to the repo. Name your own tool or location in `AGENTS.md` (for example "create worktrees with `herdr worktree create`").
- **Specialize.** For a stack or kind of change the generic workflow handles poorly, copy it (`u-ui-change` → `u-ui-change-mobile`), swap the agent or skills, and describe it so `u-route` picks it: it takes the most specific workflow that fits.

## Evals

For decision quality without implementation, run `python3 evals/decision.py luna`
(`haiku` and `sonnet` also available). Add `--case c04` to limit the run;
repeat the flag for more cases. Each case uses a fresh copy of the todo project.
This probes a shared policy prompt, not native workflow routing. It checks
the next action and approval requirement separately, verifies an exact source
quote, and compares project files before and after. Inspect `scores.jsonl`
for reasoning quality; a matching quote alone cannot establish it.

For execution comparisons, run `python3 evals/architecture.py haiku collapsed c01`.
Modes: `split` (separate intake), `collapsed` (installed pack's structure),
`skill` (method in one prompt without the engine). Use `c01` and `invoice-export`
for implementation, `c05` and `c08` for approval probes. No approvals are
simulated. Exit 2 means no edit was observed but the stop needs manual
inspection; check the final numbered text file. Requires PyYAML and the
`unelos-icm` example (`--pack`, default `../unelos-app/examples/icm`).

End-to-end cases run real models in a throwaway project and Unelos home. Each `evals/<case>/` has a seed project, a request, and an `accept.sh` that checks the result in files, tests, the CLI, or a browser.

```sh
python3 evals/run.py evals/react-expenses                         # uses ~/.config/unelos/models.json
python3 evals/run.py evals/clarify-favorites --main-model openai/gpt-6.1-terra
python3 -m unittest discover -s evals -p test_run.py             # the runner's own tests
```

- `--models <file>` swaps the alias mapping for one run (for example, every alias to a cheap model). `--main-model` sets the model for main-session steps, where a simulated user answers from the case's `"user"` brief.
- Gates are approved automatically. `"follow": true` starts the handoff of a finished `u-route` run as the next run, so one request is tested through the whole chain.
- Results (transcripts, artifacts, diff, verdict) go to `evals/results/` (git-ignored).
- `open-pr` and `respond-review` need `GIT_ALLOW_PROTOCOL=file`; they use a local origin and a fake `gh` that runs the real tests as CI.
- `react-expenses` installs its `node_modules` once per lockfile into `~/.cache/unelos-factory/`.

## Limits

- Unelos leaves loop limits, including the two-round implementation review cap, to agent instructions. The same applies to read-only roles and the rule against merging.
- `u-second-opinion` needs a Unelos build that follows finished handoffs to start the reviewer run.
- Unelos runs every step in the project folder, so `u-isolate` can't move a run into the worktree: you open a new session there.
- An optional input that is missing is listed to the worker as "ask the coordinator", so a weaker model sometimes stops to ask for a `spec.md` it doesn't need. The tasks say not to; it still happens about one run in four on the review route.
- Cheap models finish less of the UI checklist: the UI workflows pass on strong models and sometimes end `inconclusive` on small ones, which sends the decision to you.
- `u-split` runs slices one at a time in a session; parallel slices need another session in another worktree, started by hand. The last slice's Proof stays in `slices.md` (the tracker is synced when a slice starts).
- Nothing runs on a schedule. A run only moves while a session drives it.

## What's missing

Planned, roughly in order (see [CATALOG.md](CATALOG.md)):

- `add-tests`: cover an untested risk, each test proven by breaking the code.
- `refactor-change`: a `u-implement` specialization that pins behavior first, migrates callers, then deletes the old code.
- `release`: version, changelog, tag, publish.
- `babysit-pr`: CI, conflicts and review rounds until a PR is merge-ready. Today it's `u-open-pr` plus `u-respond-to-review` per round.
- Specializations: API and data changes, security and performance review, bug-report triage.
- `map-codebase`, `forensics`, `bake-off`, `prototype`.

The visual companion scripts in `skills/u-visual-companion/scripts` are adapted from Superpowers' brainstorming companion.
