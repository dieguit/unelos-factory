# Unelos factory

An opinionated workflow pack for [Unelos](https://github.com/dieguit/unelos-workflows): small, generic workflows for everyday software work, and a router that chains them to fit each request.

Start with `u-route` and describe what you need. It triages the request, proposes the smallest chain (for example `u-diagnose → u-implement → u-open-pr`), and starts it once you approve.

| Workflow | Does | Ends |
|---|---|---|
| `u-route` | Triage any request and hand off to the right chain | handoff, no-change |
| `u-clarify` | Turn a vague request into an agreed `spec.md` with acceptance criteria through conversation (optional browser mockups); a fresh reader checks it before you approve | agreed |
| `u-explain` | Answer a question about the code with references and evidence; read-only | answered |
| `u-diagnose` | Reproduce a bug and find its root cause (`diagnosis.md`); fixes nothing | diagnosed, not-a-bug, cannot-reproduce |
| `u-design` | Settle the approach in `design.md` | designed |
| `u-plan` | Split large work into tasks that each end green; a fresh reader checks the plan | planned, trivial, needs-design |
| `u-implement` | Build, run project checks, verify independently | done, blocked, needs-design |
| `u-ui-change` | Same, for UI: house components, every state, real-browser proof with screenshots, visual review gate | done, blocked, needs-design |
| `u-review` | Independent review, then confirm each finding | clean, findings |
| `u-open-pr` | Draft the PR, open it on approval, watch CI, fix code failures (up to 3 pushes) | green, not-green, not-opened |
| `u-respond-to-review` | Judge open review comments on evidence, then on approval fix, push, reply to each and watch CI | green, not-green, replied, no-feedback |
| `u-isolate` | New git worktree and branch with a test baseline; continue in a new session there | isolated, not-isolated |

[CATALOG.md](CATALOG.md) has the full tree and what is still planned; [docs/unelos-authoring.md](docs/unelos-authoring.md) has the engine facts and rules the pack follows.

## Install

Unelos imports one workflow per folder, so install the pack by copying it into your project:

```sh
cd your-project
unelos init                      # once, if the project has no .unelos/
for d in agents skills tasks workflows mcps; do
  mkdir -p .unelos/$d && cp -r /path/to/unelos-factory/$d/. .unelos/$d/
done
unelos harness build             # generates the native agents and MCP config
```

Then open a new harness session and type `/unelos` (or `/unelos fix the login redirect bug`). Reopen the session if the agents don't show up.

### Requirements

- **Model aliases** (Unelos GUI → Model mappings, or `~/.config/unelos/models.json`). Agents use:
  | Alias | Used by | Pick |
  |---|---|---|
  | `smart` | architect, builder, UI builder | your strongest coding model |
  | `smart-2` | reviewer | a strong model from a *different* family than `smart`, so reviews are independent |
  | `balanced` | verifier, UI verifier | a capable, cheaper model |

  `u-clarify` runs in your main session, on its model.
- **Node + npx** for the Playwright MCP (`mcps/playwright.yaml`), used by `u-ui-change`. It runs an isolated browser profile, keeps its tool output in `/tmp/playwright-mcp` so nothing lands in your repo, and may write outside the project so screenshots go straight into run artifacts.
- **`gh`**, authenticated, for `u-open-pr` and `u-respond-to-review`.
- **Python 3** only for running the evals.

## Personalization

The pack is a starting point; your copy in `.unelos/` is yours to change. Run `unelos harness build` after editing.

- **Project conventions go in your project, not the pack.** Agents read `AGENTS.md` (or the project's contributing docs) for how to run, test and check; put commands, style rules and "never touch X" there. This is the highest-value step.
- **Add a domain skill.** Write `.unelos/skills/<name>/SKILL.md` (your API rules, design system notes, data conventions) and add it to an agent's `skills:` list. Skills are inlined into every prompt for that agent, so keep them short and always relevant.
- **Override by name.** Edit a copied task or skill in place (for example, tighten `u-build` or loosen `u-review`). Keep ids the same so workflows keep resolving them; keep the `u-` prefix for pack items and use your own prefix for new ones.
- **Gates.** Each workflow owns the gates around external effects (send, open PR, CI). Remove a gate by routing its node straight to the next one, or add one with a `type: human-gate` node.
- **Browser.** For headless runs, add `--headless` to `mcps/playwright.yaml`; to reuse a logged-in profile, drop `--isolated`.
- **CI fix budget.** The 3-push limit is in `tasks/u-fix-pr-ci` and `tasks/u-watch-pr-ci`; change both.
- **Worktrees.** `u-isolate` uses plain `git worktree` next to the repo; name your own tool or location in `AGENTS.md` (for example "create worktrees with `herdr worktree create`").
- **Specialize.** For a stack or kind of change the generic workflow handles poorly, copy it (for example `u-ui-change` → `u-ui-change-mobile`), swap the agent or skills, and name it so `u-route` picks it ("pick the most specific workflow that fits").

## Evals

Each workflow is tested end to end on real models in a throwaway project and home directory: `evals/<case>/` has a seed project, a request and an `accept.sh` that checks the result (files, tests, browser behavior, artifacts).

```sh
python3 evals/run.py evals/react-expenses                         # uses ~/.config/unelos/models.json
python3 evals/run.py evals/clarify-favorites --main-model openai/gpt-6.1-terra
python3 -m unittest discover -s evals -p test_run.py             # the runner's own tests
```

- `--models <file>` swaps the alias mapping (for example, every alias to a cheap model). `--main-model` sets the model for main-session steps, where a simulated user answers from the case's `"user"` script.
- Gates are approved automatically; `"follow": true` starts the handoff of a finished `u-route` run as the next run.
- Results (transcripts, artifacts, diff, verdict) go to `evals/results/` (git-ignored).
- `open-pr` and `respond-review` need `GIT_ALLOW_PROTOCOL=file`; it uses a local origin and a fake `gh` that runs the real tests as CI.
- `react-expenses` installs its `node_modules` once per lockfile into `~/.cache/unelos-factory/`.
