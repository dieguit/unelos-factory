import contextlib
import io
import os
import tempfile
import unittest
from pathlib import Path

from todo.cli import main


class CliTest(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        os.environ["TODO_FILE"] = str(Path(self.dir.name) / "todo.json")

    def tearDown(self):
        self.dir.cleanup()

    def run_cli(self, *argv):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            main(list(argv))
        return out.getvalue()

    def test_add_list(self):
        self.run_cli("add", "milk")
        self.run_cli("add", "eggs")
        self.assertEqual(self.run_cli("list"), "1. [ ] milk\n2. [ ] eggs\n")


if __name__ == "__main__":
    unittest.main()
