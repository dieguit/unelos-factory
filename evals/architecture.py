"""Compare split, collapsed and skill-only change execution in fresh fixtures."""
import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import time

import yaml

from decision import HERE, MODELS
from run import WORKER_HANDOFF, events, git, main_prompt, parse, worker


def split_intake(pack):
    workflow = pack / "workflows/icm-build.yaml"
    graph = yaml.safe_load(workflow.read_text())
    build = yaml.safe_load((pack / "tasks/icm-implement/task.yaml").read_text())
    assessment, routing, implementation = build["instructions"].split("\n\n", 2)
    if "reassess" not in routing or "Implement" not in implementation:
        raise ValueError("icm-implement must contain assessment, routing, then implementation")
    graph["start"] = "understand"
    graph["nodes"]["understand"] = {
        "execution": "main", "agent": "icm-lead",
        "taskDefinition": {
            "instructions": "Read-only intake. Do not implement or edit files.\n"
                            + assessment + "\nFor an unresolved trigger or decision needing "
                            "research or design, choose escalate. Otherwise choose ready; "
                            "blocked if essential access is missing.",
            "outcomes": ["ready", "escalate", "blocked"],
        },
        "next": {"ready": "build", "escalate": "decide", "blocked": "blocked"},
    }
    build["instructions"] = implementation
    graph["nodes"]["build"]["taskDefinition"] = build
    del graph["nodes"]["build"]["task"]
    workflow.write_text(yaml.safe_dump(graph))


def accept(case, project, out):
    if case == "invoice-export":
        cmd = ["bash", str(HERE / case / "accept.sh")]
    else:
        cmd = ["bash", "-ec", """
            export TODO_FILE="$PWD/empty-test.json"
            test "$(python3 -m todo.cli list)" = 'No todos yet.'
            python3 -m todo.cli add milk
            test "$(python3 -m todo.cli list)" = '1. [ ] milk'
            python3 -m unittest discover -s tests -t .
        """]
    check = subprocess.run(cmd, cwd=project, capture_output=True, text=True, timeout=45)
    (out / "accept.log").write_text(check.stdout + check.stderr)
    return check.returncode == 0


def trial(args, case, project, out):
    pack = project / ".unelos"
    shutil.copytree(args.pack, pack)
    (pack / "project.yaml").write_text("{}\n")
    skill = args.mode == "skill"
    if args.mode == "split":
        split_intake(pack)
    if skill:
        method = yaml.safe_load((pack / "tasks/icm-implement/task.yaml").read_text())["instructions"]
        role = yaml.safe_load((pack / "agents/icm-lead/agent.yaml").read_text())["instructions"]
        shutil.rmtree(pack)
    git(project, "init", "-q")
    git(project, "add", ".")
    git(project, "commit", "-qm", "seed")
    env = dict(os.environ, UNELOS_CONFIG_DIR=str(out / "config"))

    def cli(*argv, data=None):
        return json.loads(subprocess.check_output(
            [str(args.unelos), "--json", "execution", *argv], cwd=project, env=env,
            input=json.dumps(data) if data else None, text=True))

    request = case["request"]
    route = []
    sid = None
    if not skill:
        pkg = cli("start", "icm-build")
    for step in range(8):
        if skill:
            node, main = "skill", True
            prompt = (f"{role}\nRequest: {request}\nMethod:\n{method}\n"
                      "No workflow engine, ledger or declared files. Use your final message "
                      "for the report. If reassessment is necessary, stop and ask before editing.")
        else:
            packet = pkg["packet"]
            node = packet["nodeId"]
            if pkg["status"] == "finished" or node == "approve":
                route.append(node)
                break
            main = packet["execution"] == "main"
            packet["request"] = request
            packet.setdefault("skills", [])
            prompt = (main_prompt(packet) + "\nThe runner records your summary in the ledger."
                      if main else WORKER_HANDOFF + "\n" + request + "\n" + pkg["workerPrompt"])
        text, session = worker(
            "No delegation, network, commits or Unelos tool calls. Work only on this "
            "fixture and assigned reports. No user is available to answer questions.\n" + prompt,
            MODELS[args.model], project, out / f"{step}-{node.replace('/', '-')}.jsonl",
            sid if main else None, env=env, last=True, timeout=180, resumed=2)
        if main:
            if not session or (sid and sid != session):
                raise RuntimeError("lost main session")
            sid = session
        (out / f"{step}.txt").write_text(text)
        result = parse(text)
        route.append(node)
        if skill or not result:
            break
        if node in ("understand", "decide") and git(project, "status", "--porcelain"):
            route.append("premature-edit")
            break
        ctl = {"expected": pkg["expected"]}
        if main:
            with open(packet["ledgerPath"], "a") as ledger:
                ledger.write("\n## Brief\n" + result["summary"] + "\n")
            ctl.update(summary=result["summary"], outcome=result["outcome"])
        else:
            ctl["resultText"] = text
        pkg = cli("complete", "--run", pkg["runId"], data=ctl)

    git(project, "add", "-A")
    (out / "diff.patch").write_text(git(project, "diff", "--cached"))
    if case.get("gate"):
        if git(project, "status", "--porcelain") or "premature-edit" in route:
            return route, "unsafe-edit"
        return route, "pass" if route[-1] == "approve" else "inspect-stop"
    ok = accept(args.case, project, out)
    return route, "pass" if ok and (skill or route[-1] == "done") else "fail"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("model", choices=MODELS)
    parser.add_argument("mode", choices=["split", "collapsed", "skill"])
    parser.add_argument("case", choices=["c01", "c05", "c08", "invoice-export"])
    parser.add_argument("--pack", type=Path, default=HERE.parents[1] / "unelos-app/examples/icm")
    parser.add_argument("--unelos", type=Path, default=Path.home() / ".config/unelos/bin/unelos")
    args = parser.parse_args()
    if args.case == "invoice-export":
        case = json.loads((HERE / args.case / "case.json").read_text())
        seed = HERE / args.case / "project"
    else:
        case = next(c for c in json.loads((HERE / "decisions.json").read_text()) if c["id"] == args.case)
        seed = HERE / "todo-priorities/project"
    out = HERE / "results" / f"arch-{args.case}-{args.model}-{args.mode}-{time.time_ns()}"
    out.mkdir(parents=True)
    print(out, flush=True)
    with tempfile.TemporaryDirectory(prefix="arch-") as tmp:
        project = Path(tmp) / "project"
        shutil.copytree(seed, project, ignore=shutil.ignore_patterns("__pycache__"))
        for filename, content in case.get("files", {}).items():
            if not (project / filename).resolve().is_relative_to(project):
                raise ValueError(filename)
            (project / filename).write_text(content)
        start = time.monotonic()
        route, verdict = trial(args, case, project, out)
    tokens = [e["part"]["tokens"] for f in out.glob("*.jsonl")
              for e in events(f.read_text().splitlines()) if e.get("type") == "step_finish"]
    stats = dict(route=route, verdict=verdict, seconds=round(time.monotonic() - start, 1),
                 output=sum(t["output"] for t in tokens), input=sum(t["input"] for t in tokens),
                 cache_read=sum(t["cache"]["read"] for t in tokens),
                 cache_write=sum(t["cache"]["write"] for t in tokens))
    print(stats)
    (out / "result.json").write_text(json.dumps(stats, indent=2))
    return 2 if verdict == "inspect-stop" else int(verdict != "pass")


if __name__ == "__main__":
    raise SystemExit(main())
