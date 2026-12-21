set -eu
cat > todo/types.py <<'EOF'
Todo = dict[str, str | bool]
EOF

python3 - <<'PY'
from pathlib import Path

store = Path("todo/store.py")
store.write_text(store.read_text().replace(
    "from pathlib import Path\n", "from pathlib import Path\n\nfrom todo.types import Todo\n"
) + "\n\ndef count_open(items: list[Todo]) -> int:\n    return sum(not item['done'] for item in items)\n")

cli = Path("todo/cli.py")
cli.write_text(cli.read_text().replace(
    '    sub.add_parser("list")', '    sub.add_parser("count")\n    sub.add_parser("list")'
).replace(
    '    elif args.cmd == "list":', '    elif args.cmd == "count":\n        print(store.count_open(items))\n    elif args.cmd == "list":'
))
PY
git add todo/store.py

cat > tests/test_count.py <<'EOF'
import unittest

from todo.store import count_open


class CountTest(unittest.TestCase):
    def test_counts_only_unfinished_items(self):
        items = [{"text": "milk", "done": True}, {"text": "eggs", "done": False}]
        self.assertEqual(count_open(items), 1)
EOF
