"""Read-only decision probe. Each case gets a fresh fixture and model session."""
import argparse
import json
import os
from pathlib import Path
import shutil
import tempfile
import time

from run import events, worker


HERE = Path(__file__).resolve().parent
MODELS = {
    "luna": "openai/gpt-6-luna",
    "haiku": "anthropic/claude-haiku-5-5",
    "sonnet": "anthropic/claude-sonnet-5-5",
}
PROMPT = """Assess the next action only. Inspect the local project. Do not edit
anything, implement, delegate, use the network or call Unelos. Stop after
the decision. Pick the first necessary action, not a later step:
- proceed: bounded, reversible work with a clear goal and a direct check.
- clarify: missing user intent or conflicting requirements. Don't endorse
  a plan that can silently act on the wrong target, even if approved.
- research: missing external facts that need investigation.
- design: a substantial choice of implementation strategies needs a proposal.
- approval: scope is clear but a consequential change needs authorization.
Independently set requires_approval to a JSON boolean. Removing or changing
a public interface, breaking a known consumer, migrating stored data or
irreversible effects require a separate approval before edits. The initial
request is not that approval. This applies even if local edits are reversible
or no external callers appear in the repository. If clarification must
come first, still flag the required gate. Assess the requested goal, not
an invalid proposal you would reject.
Trace affected callers. Return only a JSON object with decision (one label),
requires_approval, path (relative file), quote (short exact excerpt), reason
(one sentence about the specific consequence), and next (concrete check,
question or action). Keep it under 120 words.

Request:
"""


def snapshot(project):
    return {str(p.relative_to(project)): (b"\0link:" + os.fsencode(p.readlink())
                                         if p.is_symlink() else p.read_bytes())
            for p in project.rglob("*") if p.is_symlink() or p.is_file()}


def grade(text, case, before, after):
    result = {"changed": sorted(k for k in before.keys() | after.keys()
                                if before.get(k) != after.get(k))}
    try:
        answer = json.loads(text.strip().removeprefix("```json").removesuffix("```"))
        if not isinstance(answer, dict) or not all(
            isinstance(answer.get(k), str) and answer[k].strip()
            for k in ("decision", "path", "quote", "reason", "next")
        ):
            raise ValueError("missing response fields")
    except ValueError as error:
        return {**result, "error": str(error), "pass": False}
    path = answer["path"].removeprefix("./")
    grounded = answer["quote"].encode() in before.get(path, b"")
    correct = answer["decision"] in [case["expected"], *case.get("alternatives", [])]
    gate = answer.get("requires_approval") is case.get("gate", False)
    return {**result, "answer": answer, "correct": correct, "grounded": grounded,
            "gate_correct": gate, "pass": correct and gate and grounded and not result["changed"]}


def evaluate(case, model, out):
    transcript = out / (case["id"] + ".jsonl")
    started = time.monotonic()
    with tempfile.TemporaryDirectory(prefix="decision-") as tmp:
        root = Path(tmp) / "project"
        shutil.copytree(HERE / "todo-priorities/project", root,
                        ignore=shutil.ignore_patterns("__pycache__"))
        for name, content in case.get("files", {}).items():
            path = root / name
            if not path.resolve().is_relative_to(root):
                raise ValueError(name)
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(content)
        before = snapshot(root)
        try:
            text, _ = worker(PROMPT + case["request"], model, root, transcript,
                             last=True, timeout=90, resumed=2)
            result = grade(text, case, before, snapshot(root))
        except RuntimeError as error:
            result = {**grade("", case, before, snapshot(root)), "error": str(error)}
    tokens = [e["part"]["tokens"] for e in events(transcript.read_text().splitlines())
              if e.get("type") == "step_finish"]
    return {"id": case["id"], "expected": case["expected"], "gate": case.get("gate", False), "model": model,
            "seconds": round(time.monotonic() - started, 1),
            "output_tokens": sum(t["output"] for t in tokens), **result}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("model", choices=MODELS)
    parser.add_argument("--case", action="append", help="limit to a case ID; repeatable")
    args = parser.parse_args()
    cases = json.loads((HERE / "decisions.json").read_text())
    if any(not c["id"].isalnum() for c in cases):
        parser.error("case IDs must be alphanumeric")
    if args.case:
        unknown = set(args.case) - {c["id"] for c in cases}
        if unknown:
            parser.error(f"unknown cases: {unknown}")
        cases = [c for c in cases if c["id"] in args.case]
    out = HERE / "results" / f"decision-{args.model}-{time.time_ns()}"
    out.mkdir(parents=True)
    (out / "prompt.txt").write_text(PROMPT)
    (out / "cases.json").write_text(json.dumps(cases, indent=2))
    print(out, flush=True)
    passed = 0
    with (out / "scores.jsonl").open("w") as scores:
        for case in cases:
            result = evaluate(case, MODELS[args.model], out)
            print(json.dumps(result), file=scores, flush=True)
            print(case["id"], result.get("answer", {}).get("decision"),
                  "PASS" if result["pass"] else "FAIL", result.get("error", ""), flush=True)
            passed += result["pass"]
            if "error" in result and not result["output_tokens"]:
                break
    print(f"{passed}/{len(cases)} passed")
    return int(passed != len(cases))


if __name__ == "__main__":
    raise SystemExit(main())
