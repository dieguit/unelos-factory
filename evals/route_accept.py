"""Shared acceptance for u-route cases: the engine accepted the handoff and the chain has the expected shape.

Usage: route_accept.py --first W[,alternative] [--has W,...] [--not W,...] [--last W] [--patch FILE]   (run by a case's accept.sh)
"""
import argparse, json, os, subprocess, sys

ap = argparse.ArgumentParser()
ap.add_argument("--first", required=True)
ap.add_argument("--has", default="")
ap.add_argument("--not", dest="forbid", default="")
ap.add_argument("--last")
ap.add_argument("--patch", help="the case's seed patch: the only allowed project change")
a = ap.parse_args()
fail = 0

def check(label, ok):
    global fail
    print(("ok   " if ok else "FAIL ") + label)
    fail |= not ok

outcomes = open(os.environ["OUTCOMES"]).read().split("\n")
check("triaged as route", "triage route" in outcomes)
handoff = json.load(open(os.environ["HANDOFF"])) if os.path.exists(os.environ["HANDOFF"]) else {}
args = handoff.get("arguments")
check(f"engine accepted handoff.yaml ({handoff.get('error')})", bool(args))
args = args or {}
chain = [args["workflow"]] if args.get("workflow") else [s.get("workflow") or "gate" for s in args.get("steps", [])]
print("     chain:", " -> ".join(chain))
check(f"starts with {a.first}", chain[:1] and chain[0] in a.first.split(","))
for w in filter(None, a.has.split(",")):
    check(f"includes {w}", w in chain)
for w in filter(None, a.forbid.split(",")):
    check(f"skips {w}", w not in chain)
if a.last:
    check(f"ends with {a.last}", chain[-1:] == [a.last])
check("request carried to the next run", len(args.get("request", "")) > 20)
check("plan.md written", os.path.exists(os.path.join(os.environ["ARTIFACTS"], "route/plan.md")))
if a.patch:
    subprocess.run(["git", "apply", "-R", a.patch], capture_output=True)
check("no project files changed", subprocess.run(["git", "status", "--porcelain"], capture_output=True, text=True).stdout == "")
sys.exit(fail)
