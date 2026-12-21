#!/usr/bin/env python3
"""Run a factory eval case end to end, unattended.

Usage: evals/run.py <case-dir> [--unelos BIN] [--models FILE] [--main-model MODEL] [--keep]

A case dir holds:
  case.json   {"request": "...", "workflow": "u-x"} or {"request": "...", "steps": [...]},
              optional "gates": {"<node>": "approve"|"reject: <reason>"} (default approve),
              optional "answers": ["..."] for NEEDS_CONTEXT questions, in order,
              optional "user": "..." what the simulated user privately wants; a fast model plays
                them in `execution: main` conversations (and sees visual companion screens),
              optional "stubs": {"<node>": {"outcome": "...", "files": {"<output>": "<case file>"}}}
                replaces that node's first visit: copies the files to its outputs, no worker;
                a list of stubs replaces successive visits (followed runs reuse node ids),
              optional "project": "<path>" seed project relative to the case (default project/),
              optional "patch": "<case file>" applied after committing the seed,
              optional "setup": "<case file>" bash script run in the project after the patch (env CASE, TMP),
              optional "bin": "<case dir>" prepended to workers' PATH (fake CLIs such as gh),
              optional "follow": true starts the finished run's handoff as the next run, as the harness does
  project/    seed project, copied fresh and git-initialised per run
  accept.sh   run in the project after the workflow finishes; exit 0 = pass.
              Env: ARTIFACTS (the first run's artifact dir; followed runs are in artifacts-<runId>/), OUTCOMES (file, one "<node> <outcome>" per line),
              CONVERSATION (main-node transcript, markdown), COMPANION (visual companion session dirs, one per line),
              HANDOFF (the finished run's handoff as the engine validated it: arguments or error)

Each run gets its own temp dir: project copy, factory definitions in .unelos/,
and an isolated Unelos home, so runs never see each other or real run state.
Workers run with `opencode run` on the model their agent's alias maps to
(~/.config/unelos/models.json by default, or --models for this eval only).
Results (live worker transcripts and stderr, run artifacts, diff, verdict) go
to evals/results/. Each worker invocation has an eight-minute timeout.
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
WORKER_TIMEOUT = 480
WORKER_HANDOFF = (
    "This is an unattended worker invocation. Use tools only to do the task and write its artifacts. "
    "Send the required result block in your final text, not through a tool. "
    "Only the eval runner submits results and advances the workflow."
)
MAX_TURNS = 15
RESUME = "You stopped responding. Continue the task from where you left off; do not redo finished work."
MAIN_HANDOFF = (
    "You are the main session, talking with the user (in this eval, a simulated user). Do not call Unelos tools. "
    "To say something to the user and wait for their reply, end your turn with your message as plain text "
    "(no question or interview tools; only your final text reaches the user). "
    "When the task is done and every output is written, end your turn instead with "
    '<unelos-worker-result>{"status": "FINISHED", "outcome": <one declared outcome, or null when none>, '
    '"summary": "<one paragraph>"}</unelos-worker-result>.'
)
USER_ROLE = (
    "You are role-playing a person who asked an AI assistant for something; it is now talking with you. "
    "What you privately know and want:\n\n{brief}\n\n"
    "Reply to each assistant message as this person: short, plain, in your own words, answering what was asked. "
    "Answer only from what you know; when you have no view, say so or tell it to decide. Do not volunteer everything at once, "
    "but when asked whether anything is wrong or missing, say what matters to you that has not come up. "
    "If it offers to show something in a browser, accept; you will be told what the page shows. "
    "Do not use tools. Reply with your message only.\n\nThe assistant says:\n\n"
)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("case")
    ap.add_argument("--unelos", default=str(REAL_HOME / "projects/unelos/unelos-app/target/debug/unelos"))
    ap.add_argument("--models", type=Path, default=REAL_HOME / ".config/unelos/models.json")
    ap.add_argument("--keep", action="store_true", help="keep the temp dir")
    ap.add_argument("--main-model", help="opencode model for `execution: main` steps (the coordinator's seat)")
    args = ap.parse_args()
    case_dir = Path(args.case).resolve()
    case = json.loads((case_dir / "case.json").read_text())
    models = json.loads(args.models.read_text())

    tmp = Path(tempfile.mkdtemp(prefix=f"ufeval-{case_dir.name}-"))
    proj, home = tmp / "proj", tmp / "home"
    shutil.copytree(case_dir / case.get("project", "project"), proj)
    shutil.copytree(FACTORY, proj / ".unelos", ignore=lambda d, names: [
        n for n in names if Path(d) == FACTORY and n not in ("agents", "skills", "tasks", "workflows", "mcps")])
    (proj / ".unelos/project.yaml").write_text("{}\n")
    git(proj, "init", "-q")
    (proj / ".git/info/exclude").write_text(".unelos/\nopencode.json\n")
    git(proj, "add", "-A")
    git(proj, "commit", "-qm", "seed")
    if "patch" in case:
        git(proj, "apply", str(case_dir / case["patch"]))
    if "setup" in case:
        subprocess.run(["bash", str(case_dir / case["setup"])], cwd=proj, check=True,
                       env=dict(os.environ, CASE=str(case_dir), TMP=str(tmp)))
    worker_env = dict(os.environ)
    if "bin" in case:
        worker_env["PATH"] = f"{case_dir / case['bin']}{os.pathsep}{worker_env['PATH']}"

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

    def start(arguments):
        """Start a run through the controller MCP, as the harness does (it alone takes request, from, context)."""
        ctx = {"harness": "opencode", "sessionId": "eval", "project": str(proj), "role": "controller"}
        msgs = [{"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {"protocolVersion": "2025-03-26",
                 "capabilities": {}, "clientInfo": {"name": "factory-eval", "version": "1"}}},
                {"jsonrpc": "2.0", "method": "notifications/initialized"},
                {"jsonrpc": "2.0", "id": 2, "method": "tools/call",
                 "params": {"name": "start", "arguments": {**arguments, "unelos_context": ctx}}}]
        p = subprocess.run([args.unelos, "mcp"], input="".join(json.dumps(m) + "\n" for m in msgs), capture_output=True,
                           text=True, cwd=proj, env=dict(os.environ, HOME=str(home)), timeout=60)
        reply = next((json.loads(l) for l in p.stdout.splitlines() if l.startswith("{") and json.loads(l).get("id") == 2), None)
        data = json.loads(reply["result"]["content"][0]["text"]) if reply and "result" in reply else {"error": p.stdout + p.stderr}
        if "error" in data:
            raise SystemExit(f"unelos start failed: {data['error']}")
        return data["runId"]

    unelos("session", "activate", "--harness", "opencode", "--session", "eval", "--mode", "new")
    target = {"steps": case["steps"]} if "steps" in case else {"workflow": case["workflow"]}
    run = start({**target, "request": case["request"]})
    runs_seen = [run]
    say(f"# {case_dir.name} ({run})\n\nRequest: {case['request']}\n")

    answers = list(case.get("answers", []))
    opened = tmp / "companion-opened"
    (tmp / "open.sh").write_text(f'#!/bin/sh\necho "$1" >> "{opened}"\n')
    (tmp / "open.sh").chmod(0o755)
    main_env = dict(worker_env, BRAINSTORM_OPEN_CMD=str(tmp / "open.sh"))
    companions = set()
    conversation = open(out / "conversation.md", "w")
    stubs = dict(case.get("stubs", {}))
    outcomes = open(out / "outcomes", "w")
    verdict = "error"
    for step in range(MAX_STEPS):
        pkg = unelos("execution", "next", "--run", run)
        exp = pkg.get("expected") or {}
        if pkg.get("status") == "finished":
            say(f"Finished at `{(pkg.get('packet') or {}).get('nodeId')}`.")
            if pkg.get("handoff"):
                (out / "handoff.json").write_text(json.dumps(pkg["handoff"], indent=2))
                say(f"Handoff: {json.dumps(pkg['handoff'].get('arguments') or pkg['handoff'].get('error'))}")
                if case.get("follow") and pkg["handoff"].get("arguments"):
                    run = start({**pkg["handoff"]["arguments"], "from": run})
                    runs_seen.append(run)
                    say(f"\n## Handoff started {run}\n")
                    continue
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
        if exp["kind"] == "task" and pkg["packet"].get("execution") == "main":
            packet = pkg["packet"]
            mapped = models[packet["model"]]["opencode"]
            model = args.main_model or mapped["model"] + (f"#{mapped['effort']}" if mapped.get("effort") else "")
            fast = models["fast"]["opencode"]
            user_model = fast["model"] + (f"#{fast['effort']}" if fast.get("effort") else "")
            transcript = out / f"{step:02d}-{node.replace('/', '_')}.jsonl"
            say(f"- `{node}` (main, {packet['agent']}, {model}; user {user_model}): starting → `{transcript.name}`")
            if "user" not in case:
                say("  Case has no \"user\" to play the conversation.")
                break
            (tmp / "user").mkdir(exist_ok=True)
            conversation.write(f"# {node}\n\n")
            try:
                text, session = worker(main_prompt(packet), model, proj, transcript, env=main_env, last=True)
                result, usession = parse(text), None
                for turn in range(MAX_TURNS):
                    if result:
                        break
                    conversation.write(f"**assistant:** {text.strip()}\n\n")
                    screen = companion_screen(opened, companions)
                    msg = text + (f"\n\n[The browser tab now shows {screen[0]}:]\n{screen[1]}" if screen else "")
                    if screen:
                        conversation.write(f"*(browser shows {screen[0]})*\n\n")
                    reply, usession = worker((USER_ROLE.format(brief=case["user"]) if not usession else "") + msg,
                                             user_model, tmp / "user", out / f"{step:02d}-user.jsonl", usession)
                    conversation.write(f"**user:** {reply.strip()}\n\n")
                    conversation.flush()
                    text, session = worker(reply, model, proj, transcript, session, env=main_env, last=True)
                    result = parse(text)
            except RuntimeError as e:
                say(f"- `{node}`: {e}")
                break
            conversation.write(f"**assistant (final):** {RESULT_RE.sub('', text).strip()}\n\n")
            conversation.flush()
            if not result or result.get("status") != "FINISHED":
                say(f"- `{node}`: no FINISHED result after {MAX_TURNS} user turns: {result}")
                break
            say(f"- `{node}` (main, {turn} user turns) → **{result.get('outcome')}**: {result.get('summary')}")
            outcomes.write(f"{node} {result.get('outcome')}\n")
            o = result.get("outcome")
            unelos("complete", "--run", run, *(["--outcome", o] if o else []), node)
            continue
        if exp["kind"] == "parallel":
            packet = pkg["packet"]
            prompts = {p["key"]: p["prompt"] for p in pkg["workerPrompts"]}
            enable_mcps(proj, sorted({m for w in packet["workers"] for m in w.get("mcps", [])}))

            def lane(w):
                mapped = models[w["model"]]["opencode"]
                model = mapped["model"] + (f"#{mapped['effort']}" if mapped.get("effort") else "")
                transcript = out / f"{step:02d}-{node.replace('/', '_')}-{w['key']}.jsonl"
                say(f"- `{node}/{w['key']}` ({w['agent']}, {model}): starting → `{transcript.name}`")
                text, _ = worker(f"{WORKER_HANDOFF}\n\n{prompts[w['key']]}", model, proj, transcript, env=worker_env)
                return w, model, parse(text)

            from concurrent.futures import ThreadPoolExecutor
            try:
                with ThreadPoolExecutor(len(packet["workers"])) as pool:
                    lanes = list(pool.map(lane, packet["workers"]))
            except RuntimeError as e:
                say(f"- `{node}`: {e}")
                break
            failed = [(w["key"], r) for w, _, r in lanes if not r or r.get("status") != "FINISHED"]
            if failed:
                say(f"- `{node}`: workers without a FINISHED result: {failed}")
                break
            for w, model, r in lanes:
                say(f"- `{node}/{w['key']}` ({w['agent']}, {model}) → **finished**: {r.get('summary')}")
            # The controller writes the aggregate outputs: an index of the worker reports.
            index = "".join(f"## {w['key']}\n\n- agent: {w['agent']}\n- report: {w['outputs'][0]['path']}\n- summary: {r.get('summary')}\n\n"
                            for w, _, r in lanes)
            for o in packet["outputs"]:
                Path(o["path"]).write_text(f"# {node}\n\n{index}")
            outcomes.write(f"{node} done\n")
            frames = "\n".join(f"<unelos-worker-result>{json.dumps(r)}</unelos-worker-result>" for _, _, r in lanes)
            unelos("execution", "complete", "--run", run, stdin=json.dumps({"expected": exp, "resultText": frames}))
            continue
        if exp["kind"] != "task" or pkg["packet"].get("execution") != "subagent":
            say(f"Unsupported step {exp} (only main and subagent tasks and gates).")
            break
        packet = pkg["packet"]
        if node in stubs:
            stub = stubs[node].pop(0) if isinstance(stubs[node], list) else stubs.pop(node)
            if stubs.get(node) == []:
                del stubs[node]
            for o in packet["outputs"]:
                shutil.copy(case_dir / stub["files"][o["name"]], o["path"])
            text = "<unelos-worker-result>" + json.dumps({"taskId": packet["taskId"], "status": "FINISHED",
                "outcome": stub["outcome"], "summary": "eval stub", "changedPaths": [o["path"] for o in packet["outputs"]],
                "verification": []}) + "</unelos-worker-result>"
            say(f"- `{node}` stubbed → **{stub['outcome']}**")
            outcomes.write(f"{node} {stub['outcome']}\n")
            unelos("execution", "complete", "--run", run, stdin=json.dumps({"expected": exp, "resultText": text}))
            continue
        mapped = models[packet["model"]]["opencode"]
        model = mapped["model"] + (f"#{mapped['effort']}" if mapped.get("effort") else "")
        transcript = out / f"{step:02d}-{node.replace('/', '_')}.jsonl"
        say(f"- `{node}` ({packet['agent']}, {model}): starting → `{transcript.name}`")
        try:
            enable_mcps(proj, packet.get("mcps", []))
            text, session = worker(f"{WORKER_HANDOFF}\n\n{pkg['workerPrompt']}", model, proj, transcript, env=worker_env)
            result = parse(text)
            corrected = False
            while not result or result.get("status") == "NEEDS_CONTEXT":
                if not session:
                    break
                if not result:
                    if corrected:
                        break
                    corrected = True
                    say(f"- `{node}`: missing result block; asking the same worker to correct it")
                    reply = ("Resend your result only, including the literal <unelos-worker-result> "
                             "opening and </unelos-worker-result> closing tags. Do not redo the task.")
                else:
                    say(f"- `{node}` asked: {result.get('question')}")
                    if not answers:
                        say("  No scripted answer: eval fails (a worker should not need one here).")
                        break
                    reply = answers.pop(0)
                text, session = worker(reply, model, proj, transcript, session, env=worker_env)
                result = parse(text)
        except RuntimeError as e:
            say(f"- `{node}`: {e}")
            break
        if not result or result.get("status") != "FINISHED":
            say(f"- `{node}` ({packet['agent']}, {model}): no FINISHED result: {result}")
            break
        say(f"- `{node}` ({packet['agent']}, {model}) → **{result.get('outcome')}**: {result.get('summary')}")
        outcomes.write(f"{node} {result.get('outcome')}\n")
        # Workers sometimes repeat the block mid-text; the engine wants exactly one frame: send the final one.
        ctl = {"expected": exp, "resultText": f"<unelos-worker-result>{json.dumps(result)}</unelos-worker-result>"}
        unelos("execution", "complete", "--run", run, stdin=json.dumps(ctl))
    else:
        say(f"Stopped after {MAX_STEPS} steps.")

    for i, r in enumerate(runs_seen):
        runs = home / ".config/unelos/runs" / r
        if not runs.is_dir():
            runs = proj / ".unelos/runs" / r
        if runs.exists():
            shutil.copytree(runs, out / ("artifacts" if i == 0 else f"artifacts-{r}"), ignore=shutil.ignore_patterns("state.json"))
    (out / "diff.patch").write_text(git(proj, "diff"))
    conversation.close()
    companion_screen(opened, companions)
    (out / "companion").write_text("".join(f"{d}\n" for d in sorted(companions)))
    if verdict is None:
        outcomes.close()
        env = dict(os.environ, ARTIFACTS=str(out / "artifacts"), OUTCOMES=str(out / "outcomes"),
                   CONVERSATION=str(out / "conversation.md"), COMPANION=str(out / "companion"),
                   HANDOFF=str(out / "handoff.json"))
        p = subprocess.run(["bash", str(case_dir / "accept.sh")], cwd=proj, capture_output=True, text=True, env=env)
        (out / "accept.log").write_text(p.stdout + p.stderr)
        verdict = "pass" if p.returncode == 0 else "fail"
        say(f"\naccept.sh exit {p.returncode}:\n```\n{(p.stdout + p.stderr).strip()[-2000:]}\n```")
    for d in companions:  # never leave a companion server running, whatever the verdict
        script = proj / ".unelos/skills/u-visual-companion/scripts/stop-server.sh"
        if script.exists() and Path(d).exists() and not (Path(d) / "state/server-stopped").exists():
            subprocess.run(["bash", str(script), d], capture_output=True)
            say(f"- visual companion {d} was left running; stopped it")
    say(f"\nVerdict: **{verdict}**  (results: {out})")
    try:
        write_readability_report(out)
    except (OSError, ValueError, subprocess.TimeoutExpired) as e:
        say(f"Readability report unavailable: {e}")
    if not args.keep:
        shutil.rmtree(tmp)
    sys.exit(0 if verdict == "pass" else 1)


def write_readability_report(out):
    """Record checker findings without affecting the eval verdict."""
    checker = FACTORY / "skills/u-technical-writing/scripts/check.py"
    markdown = sorted(path.relative_to(out) for path in out.glob("artifacts*/**/*.md") if path.is_file())
    result = subprocess.run([sys.executable, str(checker), *map(str, markdown)], cwd=out,
                            capture_output=True, encoding="utf-8", errors="replace", timeout=30)
    findings = result.stdout.splitlines()
    report = ["# Readability report", "", f"Markdown artifacts submitted: {len(markdown)}. "
              f"Findings: {len(findings)}. Review findings before editing."]
    if result.returncode not in (0, 1):
        report += [f"Checker exited {result.returncode}; results may be incomplete.", "",
                   *(f"    {line}" for line in result.stderr.splitlines())]
    if findings:
        report += ["", *(f"    {line}" for line in findings)]
    (out / "readability.md").write_text("\n".join(report) + "\n")


def git(cwd, *argv):
    return subprocess.run(["git", *argv], cwd=cwd, capture_output=True, text=True, check=True).stdout


def enable_mcps(proj, ids):
    """Give this step's worker the MCP servers its agent declares, as the harness does, via project config."""
    import yaml
    config = proj / "opencode.json"
    config.unlink(missing_ok=True)
    servers = {}
    for mcp_id in ids:
        path = proj / ".unelos/mcps" / f"{mcp_id}.yaml"  # project definitions win, as in the engine
        d = yaml.safe_load((path if path.exists() else REAL_HOME / ".config/unelos/mcps" / f"{mcp_id}.yaml").read_text())
        if d.get("type") == "local":
            command = list(d["command"])
            if mcp_id == "playwright":
                command.append("--headless")  # unattended evals must not open windows on the desktop
            servers[mcp_id] = {"type": "local", "command": command, "enabled": True,
                               **({"environment": d["environment"]} if d.get("environment") else {})}
        else:
            servers[mcp_id] = {"type": "remote", "url": d["url"], "enabled": True,
                               **({"headers": d["headers"]} if d.get("headers") else {})}
    if servers:
        config.write_text(json.dumps({"$schema": "https://opencode.ai/config.json", "mcp": servers}))


def main_prompt(packet):
    """What a harness gives the main session for an `execution: main` task, as one prompt."""
    parts = [MAIN_HANDOFF, f"# Request\n\n{packet['request']}", f"# Your role\n\n{packet['agentInstructions']}",
             f"# Task\n\n{packet['taskInstructions']}"]
    parts += [f"# Skill {s['id']} (directory: {s['directory']})\n\n{s['content']}" for s in packet["skills"]]
    parts.append("# Inputs, feedback, outputs, outcomes\n\n" + json.dumps(
        {k: packet.get(k) for k in ("inputs", "feedback", "outputs", "outcomes")}, indent=2))
    parts.append(packet["completionInstructions"])
    return "\n\n".join(parts)


def companion_screen(opened, companions):
    """Newest screen of the visual companion the worker opened (via BRAINSTORM_OPEN_CMD), if any."""
    if not opened.exists():
        return None
    ports = {m.group(1) for m in re.finditer(r"localhost:(\d+)/", opened.read_text())}
    for info in Path("/tmp").glob("brainstorm-*/state/server-info"):
        try:
            if str(json.loads(info.read_text()).get("port")) in ports:
                companions.add(str(info.parent.parent))
        except (OSError, ValueError):
            pass
    screens = [f for d in companions for f in Path(d, "content").glob("*.html")]
    if not screens:
        return None
    newest = max(screens, key=lambda f: f.stat().st_mtime)
    return newest.name, newest.read_text()


def worker(prompt, model, cwd, transcript, session=None, *, env=None, last=False, timeout=WORKER_TIMEOUT, resumed=0):
    """One opencode turn. A turn that hangs is resumed up to twice in the same session (or restarted if none began)."""
    cmd = ["opencode", "run", "--standalone", "--agent", "general", "-m", model, "--format", "json", "--auto", "--archived"]
    if session:
        cmd += ["-s", session]
    stderr = transcript.with_suffix(".stderr")
    evidence = f"see {transcript.name} and {stderr.name}"
    with transcript.open("a+", encoding="utf-8", errors="replace") as out, stderr.open("a") as err:
        offset = out.tell()
        try:
            p = subprocess.run([*cmd, prompt], cwd=cwd, stdout=out, stderr=err, timeout=timeout, env=env)
        except subprocess.TimeoutExpired as e:
            out.seek(offset)
            sid = session_of(out.readlines(), session)
            if resumed >= 2:
                raise RuntimeError(f"worker timed out after {timeout}s; {evidence}") from e
            err.write(f"\n[eval runner] timed out after {timeout}s; " + (f"resuming session {sid}\n" if sid else "no session started; retrying fresh\n"))
            p = None
        if p is None:  # sid is None when opencode hung before creating a session: resend the original prompt
            return worker(RESUME if sid else prompt, model, cwd, transcript, sid, env=env, last=last, timeout=timeout, resumed=resumed + 1)
        if p.returncode:
            raise RuntimeError(f"worker exited {p.returncode}; {evidence}")
        out.seek(offset)
        lines = out.readlines()
    texts = [ev["part"].get("text", "") for ev in events(lines) if ev.get("type") == "text"]
    return "\n".join(texts[-1:] if last else texts), session_of(lines, session)


def events(lines):
    for line in lines:
        try:
            yield json.loads(line)
        except ValueError:
            pass


def session_of(lines, session):
    for ev in events(lines):
        session = ev.get("sessionID", session)
    return session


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
