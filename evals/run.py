#!/usr/bin/env python3
"""Run a factory eval case end to end, unattended.

Usage: evals/run.py <case-dir> [--unelos BIN] [--keep]

A case dir holds:
  case.json   {"request": "...", "workflow": "u-x"} or {"request": "...", "steps": [...]},
              optional "gates": {"<node>": "approve"|"reject: <reason>"} (default approve),
              optional "answers": ["..."] for NEEDS_CONTEXT questions, in order
  project/    seed project, copied fresh and git-initialised per run
  accept.sh   run in the project after the workflow finishes; exit 0 = pass

Each run gets its own temp dir: project copy, factory definitions in .unelos/,
and an isolated Unelos home, so runs never see each other or real run state.
Workers run with `opencode run` on the model their agent's alias maps to
(~/.config/unelos/models.json), the same mapping the harness uses.
Results (worker transcripts, run artifacts, diff, verdict) go to evals/results/.
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

FACTORY = Path(__file__).resolve().parent.parent
REAL_HOME = Path.home()
RESULT_RE = re.compile(r"<unelos-worker-result>\s*(\{.*?\})\s*</unelos-worker-result>", re.S)
MAX_STEPS = 40


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("case")
    ap.add_argument("--unelos", default=str(REAL_HOME / "projects/unelos/unelos-app/target/debug/unelos"))
    ap.add_argument("--keep", action="store_true", help="keep the temp dir")
    args = ap.parse_args()
    case_dir = Path(args.case).resolve()
    case = json.loads((case_dir / "case.json").read_text())
    models = json.loads((REAL_HOME / ".config/unelos/models.json").read_text())

    tmp = Path(tempfile.mkdtemp(prefix=f"ufeval-{case_dir.name}-"))
    proj, home = tmp / "proj", tmp / "home"
    shutil.copytree(case_dir / "project", proj)
    shutil.copytree(FACTORY, proj / ".unelos", ignore=lambda d, names: [
        n for n in names if Path(d) == FACTORY and n not in ("agents", "skills", "tasks", "workflows")])
    (proj / ".unelos/project.yaml").write_text("{}\n")
    git(proj, "init", "-q")
    (proj / ".git/info/exclude").write_text(".unelos/\n")
    git(proj, "add", "-A")
    git(proj, "commit", "-qm", "seed")

    out = FACTORY / "evals/results" / f"{case_dir.name}-{time.strftime('%Y%m%d-%H%M%S')}"
    out.mkdir(parents=True)
    log = open(out / "log.md", "w")

    def say(msg):
        print(msg, flush=True)
        log.write(msg + "\n")
        log.flush()

    def unelos(*argv, stdin=None):
        env = dict(os.environ, HOME=str(home))
        p = subprocess.run([args.unelos, "--json", *argv], input=stdin, capture_output=True,
                           text=True, cwd=proj, env=env)
        data = json.loads(p.stdout or p.stderr)
        if "error" in data:
            raise SystemExit(f"unelos {argv[0:2]} failed: {data['error']}")
        return data

    if "steps" in case:
        (tmp / "steps.yaml").write_text(json.dumps({"steps": case["steps"]}))
        started = unelos("execution", "start", "--steps-file", str(tmp / "steps.yaml"))
    else:
        started = unelos("execution", "start", case["workflow"])
    run = started["runId"]
    # The CLI cannot pass a request (only the harness MCP can); set it before the first packet.
    state = home / ".config/unelos/runs" / run / "state.json"
    data = json.loads(state.read_text())
    data["request"] = case["request"]
    state.write_text(json.dumps(data))
    say(f"# {case_dir.name} ({run})\n\nRequest: {case['request']}\n")

    answers = list(case.get("answers", []))
    verdict = "error"
    for step in range(MAX_STEPS):
        pkg = unelos("execution", "next", "--run", run)
        exp = pkg.get("expected") or {}
        if pkg.get("status") == "finished":
            say(f"Finished at `{(pkg.get('packet') or {}).get('nodeId')}`.")
            verdict = None
            break
        node = exp["nodeId"]
        if exp["kind"] == "human-gate":
            decision = case.get("gates", {}).get(node, "approve")
            if decision == "approve":
                unelos("approve", "--run", run, node)
            else:
                unelos("reject", "--run", run, "--reason", decision.split(":", 1)[1].strip(), node)
            say(f"- gate `{node}`: {decision}")
            continue
        if exp["kind"] != "task" or pkg["packet"].get("execution") != "subagent":
            say(f"Unsupported step {exp} (only subagent tasks and gates).")
            break
        packet = pkg["packet"]
        mapped = models[packet["model"]]["opencode"]
        model = mapped["model"] + (f"#{mapped['effort']}" if mapped.get("effort") else "")
        transcript = out / f"{step:02d}-{node.replace('/', '_')}.jsonl"
        text, session = worker(pkg["workerPrompt"], model, proj, transcript)
        result = parse(text)
        while result and result.get("status") == "NEEDS_CONTEXT":
            say(f"- `{node}` asked: {result.get('question')}")
            if not answers:
                say("  No scripted answer: eval fails (a worker should not need one here).")
                result = None
                break
            text, session = worker(answers.pop(0), model, proj, transcript, session)
            result = parse(text)
        if not result or result.get("status") != "FINISHED":
            say(f"- `{node}` ({packet['agent']}, {model}): no FINISHED result: {result}")
            break
        say(f"- `{node}` ({packet['agent']}, {model}) → **{result.get('outcome')}**: {result.get('summary')}")
        ctl = {"expected": exp, "resultText": text}
        unelos("execution", "complete", "--run", run, stdin=json.dumps(ctl))
    else:
        say(f"Stopped after {MAX_STEPS} steps.")

    runs = home / ".config/unelos/runs" / run
    if runs.exists():
        shutil.copytree(runs, out / "artifacts", ignore=shutil.ignore_patterns("state.json"))
    (out / "diff.patch").write_text(git(proj, "diff"))
    if verdict is None:
        p = subprocess.run(["bash", str(case_dir / "accept.sh")], cwd=proj, capture_output=True, text=True)
        (out / "accept.log").write_text(p.stdout + p.stderr)
        verdict = "pass" if p.returncode == 0 else "fail"
        say(f"\naccept.sh exit {p.returncode}:\n```\n{(p.stdout + p.stderr).strip()[-2000:]}\n```")
    say(f"\nVerdict: **{verdict}**  (results: {out})")
    if not args.keep:
        shutil.rmtree(tmp)
    sys.exit(0 if verdict == "pass" else 1)


def git(cwd, *argv):
    return subprocess.run(["git", *argv], cwd=cwd, capture_output=True, text=True, check=True).stdout


def worker(prompt, model, cwd, transcript, session=None):
    cmd = ["opencode", "run", "--agent", "general", "-m", model, "--format", "json", "--auto", "--archived"]
    if session:
        cmd += ["-s", session]
    p = subprocess.run([*cmd, prompt], cwd=cwd, capture_output=True, text=True)
    with open(transcript, "a") as f:
        f.write(p.stdout)
    texts, sid = [], session
    for line in p.stdout.splitlines():
        try:
            ev = json.loads(line)
        except ValueError:
            continue
        sid = ev.get("sessionID", sid)
        if ev.get("type") == "text":
            texts.append(ev["part"].get("text", ""))
    return "\n".join(texts), sid


def parse(text):
    m = RESULT_RE.findall(text)
    if not m:
        return None
    try:
        return json.loads(m[-1])
    except ValueError:
        return None


if __name__ == "__main__":
    main()
