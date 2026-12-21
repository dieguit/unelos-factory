# Building good Unelos workflows

What the engine does, and the rules the factory follows. Sources: unelos-app README, `crates/core/src/instructions/*.md`, the built-in `unelos-workflow-design` skill (`~/.config/unelos/skills/unelos-workflow-design/`), `crates/core/src/{validation,compose,runtime/*}.rs`, the examples (superpowers-dev, council), and our own trial runs.

## 1. What the engine guarantees

Unelos makes the **process** deterministic, not the work: phases, gates, who does each step and the evidence it must leave. The coordinator never decides what comes next; it dispatches, collects and talks to the user.

| Fact | Consequence for authors |
|---|---|
| A node's declared outputs must exist before it can complete. | Outputs are the contract. Describe their sections. |
| Every worker receives the **request** (the user's goal, passed to `unelos_start`). Main steps may add a `## Brief` to the ledger, which is also passed to workers. | Do not invent a `brief.md` just to carry the goal. |
| A **missing declared input never blocks**. The worker prompt lists it under "Missing inputs (ask the coordinator)"; the coordinator answers from what it has or asks the user. Runtime also treats an input whose producer did not run on the path taken as missing. | Declared inputs work as optional inputs. The task must say what to do when one is absent ("without plan.md, work from the request"). Workflow-level `inputs:` let a workflow run standalone or as a child. |
| Static validation: every node input needs a producer in the workflow or a workflow-level `inputs:` entry; one producer per artifact; a declared input can't also be produced. | Declare at workflow level whatever a caller may pass in. |
| On a transition, the next node gets **feedback**: the previous node's outputs, its outcome and, from a gate rejection, the reason. | This is how a failing report reaches the fixer. |
| Re-entering a node finds its earlier outputs in place. | Every looped task says "on re-entry, update in place". |
| Outputs are stored per node: `~/.config/unelos/runs/<run>/<node>/<name>`. | Names are logical; never hardcode paths. |
| Skills attached to a task or agent are **inlined in full** into every prompt for that step. | Every attached skill costs context on every run. Attach only what always applies. |
| Model, effort and MCPs are set **per agent**, not per task. Main steps ignore them (they run on the session's model). | Two tasks needing different models need two agents. |
| Outcomes are fixed per task; transitions map outcomes to nodes. | Routing lives in YAML, never in prose. |

## 2. Composition

### Child workflow (`type: workflow`)

```yaml
build:
  type: workflow
  workflow: u-implement
  inputs: {plan.md: plan.md, design.md: design.md}
  outputs: {change.md: change.md}     # child output -> parent artifact
  context: [triage.md]                # optional extra files, child's first step only
  next: {done: review, blocked: stop-gate, needs-design: design}
```

- Child end-node ids become the call's outcomes; every one must be routed.
- `inputs` must map every declared child input to a parent output or declared parent input. The mapping is required even when the file may be missing at runtime. `context` hands over extra files the child does not declare; only its first step gets them.
- A recipe workflow can loop back to its own earlier nodes (e.g. `needs-design → design`).

### Inline chains (router / coordinator)

- `steps: [{workflow, inputs?, on?}, {gate: "question?"}]`.
- A later step's declared inputs **bind automatically by filename** to the latest earlier output with that name. Explicit `inputs` override.
- A step whose workflow has several ends must map each in `on` to `next`, `stop` or a later step id. **No backward routes**: in a chain, an ending that needs earlier work (like `needs-design`) can only stop.
- Files from a predecessor run come in through start `context`; declared inputs read them only through explicit `inputs` mapping.

### Handoff

A run that finishes with a valid `handoff.yaml` (start arguments: `workflow`/`steps`, `inputs`, `context`, `name`, `request`) starts the next run in the same session. The producing workflow must own the approval gate, and must never leave `handoff.yaml` behind on a rejected path.

## 3. Building blocks

| Piece | Use it for | Rule |
|---|---|---|
| **Task** | One unit of work, one agent, one set of outcomes. | Most reusable pieces are tasks. |
| **Workflow** | Only when something is routed: a loop, a gate, parallel lanes, a branch. | "Then, if X, go back and…" in task prose means it should be a workflow. |
| **Agent** | A role (builder, verifier, lead) with a model sized to the job and only the MCPs it needs. | Report-only roles say so explicitly: never edit, never fix, never rerun a failure to make it pass. |
| **Skill** | Knowledge two or more tasks or agents need. | Project detail goes in skills, so generic tasks stay portable. |
| **MCP** | A tool an agent needs. | Every MCP costs context on every step of that agent. |

When to split a node: only when a step needs a different agent (independent judgment), a human gate in between, fan-out, or a context reset. Steps that share one working context stay one task.

When to split a task: when the same outcome word would mean opposite things (a failed reproduction is bad news; a failed verification means the fix is wrong).

### Main vs subagent

- `execution: main` runs in the user's session: the orchestrator takes the role. Use it only for conversations (intake, questions, agreeing a contract) and for writing down what was agreed, so later steps need no chat history.
- Everything else is `execution: subagent`. A subagent that needs the user returns NEEDS_CONTEXT; the coordinator asks and continues the same worker. Use a human gate when the user must approve a result, not answer a question.
- Conversation agreement is never gate approval.

### Outcomes

- Name outcomes for what the next step needs to know (`ui-only` / `rust-touched`), not for the work done.
- Checking tasks get `blocked` (or `inconclusive`) separate from `fail`. "Could not check" never looks like a pass and is not something a fixer can fix: route it to a human.
- A task with a single next step declares no outcomes.

### Gates

Put a gate only where a human must decide: agreeing a spec or plan, waiving a missing repro, accepting a visual result, an inconclusive verification, before external effects. A gate's description says exactly what approval moves to. Rejection feedback goes to the target node.

## 4. Writing task instructions

In this order:

1. **Read**: which inputs, what to do when an optional one is missing, feedback first on re-entry.
2. **Do**: the method, with the why behind each rule. Repeatable commands verbatim, or point to the skill/project doc that has them; the model is for judgment.
3. **Write**: each output as sections the next step consumes (e.g. change.md carries "How to prove it" for the verifier).
4. **Choose**: when each outcome applies.
5. **Re-entry**: "update your outputs in place using the feedback".

Ask for evidence: exact command, exit status, first error with file:line, screenshots inline. A report without evidence cannot be trusted by the next step.

## 5. Validate

1. `unelos inspect <workflow>` loads and validates the graph.
2. `unelos inspect <workflow> --node <id>` shows the resolved node definition. Use a running packet to check actual input bindings and transition feedback.
3. Walk every branch in a throwaway copy: `~/.config/unelos/skills/unelos-workflow-design/scripts/walk-workflow.py <project> <workflow> <node[:outcome|approve|reject]>...` (happy path, each failure loop, each gate rejection). For inline chains, pass `--steps-file` with the sequence under a top-level `steps:` key.
4. Eval on a real task whose answer you know, unattended: `evals/run.py evals/<case>` runs the workflow or chain in a fresh, isolated copy, each worker on its agent's mapped model via `opencode run`, and passes only if the case's `accept.sh` passes. A case is a seed project, the request and an acceptance script that checks behavior on the real surface, including the trap the case is about. `execution: main` steps (conversations) run against a simulated user: the case's `"user"` holds what that person privately wants, and a fast model plays them; `--main-model` sets the coordinator's model. Runs start through the controller MCP like a harness would (request, `from`, context); with `"follow": true` the runner starts a finished run's `handoff.yaml` as the next run, so one request can be tested end to end.

## 6. Factory conventions

- Ids: every workflow, task, agent and skill starts with `u-`. Node ids are local and plain.
- Model aliases: `fast`, `balanced`, `smart`, `smarter`.
- The goal comes from the request; a plan, design or diagnosis is a declared (optional) input, used when bound.
- Work and delivery stay apart: work workflows end at their artifacts; commits, PRs and releases are separate Deliver workflows with their own gates.
- Specializations copy the generic shape and swap skills, agent and checks; the router picks the most specific workflow that matches.

## 7. Lessons from trial runs

- Treated declared inputs as required and proposed an engine change for "optional inputs". The engine already treats missing inputs as non-blocking; the task just has to say what to do without them.
- Workers get the raw request in every packet of a run. A neutral `brief.md` in the same run cannot shield a reviewer from the original framing. `u-second-opinion` starts a fresh run with only the approved brief as its request.
- A local release CLI at `unelos-app/target/release/unelos` can lag `target/debug/unelos`. Check the binary you actually run for inline `on` routing and support for following finished handoffs.
- Older CLIs store artifacts under `.unelos/runs/<id>` in the project. Current builds can store them in the Unelos config directory. Use the paths in the run packets.
- Checks with "scope to the change when supported" still ran the whole suite. Say which checks to run in terms of the changed files' stacks/areas, and list skipped ones.
- Verify reran what checks had run. Give it checks.md and require evidence that adds to it, aimed at what the change could break.
