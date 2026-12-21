import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

from run import worker, write_readability_report


class WorkerTest(unittest.TestCase):
    def test_live_transcript_survives_timeout_and_resumes_without_replaying_old_text(self):
        with tempfile.TemporaryDirectory() as tmp:
            cwd = Path(tmp)
            fake = cwd / "opencode"
            fake.write_text(f"""#!{sys.executable}
import json, os, sys, time
prompt = sys.argv[-1]
print(json.dumps({{"type": "text", "part": {{"text": prompt}}, "sessionID": "session"}}), flush=True)
print(prompt, file=sys.stderr, flush=True)
if prompt == "stall" or (prompt.startswith("You stopped") and os.path.exists("always")):
    time.sleep(60)
if prompt == "error":
    sys.exit(7)
""")
            fake.chmod(0o755)
            transcript = cwd / "worker.jsonl"
            with patch.dict(os.environ, PATH=f"{cwd}{os.pathsep}{os.environ['PATH']}"):
                text, sid = worker("stall", "model", cwd, transcript, timeout=1)
                self.assertTrue(text.startswith("You stopped") and sid == "session", text)
                (cwd / "always").touch()
                with self.assertRaisesRegex(RuntimeError, "timed out after 1s"):
                    worker("stall", "model", cwd, transcript, timeout=1)
                (cwd / "always").unlink()
                self.assertIn("stall", transcript.read_text())
                self.assertIn("stall", transcript.with_suffix(".stderr").read_text())
                self.assertEqual(worker("reply", "model", cwd, transcript, "session"), ("reply", "session"))
                with self.assertRaisesRegex(RuntimeError, "exited 7"):
                    worker("error", "model", cwd, transcript)


class ReadabilityReportTest(unittest.TestCase):
    def test_reports_findings_from_first_and_followed_runs(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)
            for directory in ["artifacts", "artifacts-r-000002"]:
                node = out / directory / "node"
                node.mkdir(parents=True)
                (node / "notes.md").write_text("# Better Docs\n\nUse `crucial` here.\n")
            (out / "conversation.md").write_text("Let me know if this helps.\n")
            write_readability_report(out)
            report = (out / "readability.md").read_text()
            self.assertIn("Markdown artifacts submitted: 2. Findings: 2.", report)
            self.assertIn("artifacts/node/notes.md:1: rule 17:", report)
            self.assertIn("artifacts-r-000002/node/notes.md:1: rule 17:", report)
            self.assertNotIn("Checker exited", report)

    def test_reports_read_error_alongside_other_findings(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)
            artifacts = out / "artifacts"
            artifacts.mkdir()
            (artifacts / "bad.md").write_bytes(b"\xff")
            (artifacts / "good.md").write_text("This is crucial.\n")
            write_readability_report(out)
            report = (out / "readability.md").read_text()
            self.assertIn("Checker exited 2", report)
            self.assertIn("artifacts/bad.md:", report)
            self.assertIn("artifacts/good.md:1: rule 7:", report)
