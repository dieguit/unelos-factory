set -eu
artifact="$ARTIFACTS/walkthrough"
if [ ! -d "$artifact" ]; then
    # Current releases keep runs in the eval checkout rather than in the Unelos home.
    set -- .unelos/runs/*/walkthrough
    test "$#" -eq 1
    artifact="$1"
fi
md="$artifact/walkthrough.md"
qf="$artifact/walkthrough.qf"
test -s "$md"
test -s "$qf"
grep -Eq 'nvim -q .*walkthrough\.qf' "$md"
grep -Eq ':cfile .*walkthrough\.qf' "$md"
grep -q '^walkthrough written$' "$OUTCOMES"
python3 - "$md" "$qf" <<'PY'
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

markdown = Path(sys.argv[1]).read_text()
quickfix = Path(sys.argv[2])
rows = quickfix.read_text().splitlines()
assert rows, "quickfix file is empty"
parsed = []
for number, row in enumerate(rows, 1):
    match = re.fullmatch(r"(/.+):(\d+):1: \[(\d+)/(\d+)\] ([^.]+)(?:\.\s*(.*))?", row)
    assert match, f"malformed quickfix row: {row}"
    path, line, index, total, label, note = match.groups()
    file = Path(path)
    relative = file.relative_to(Path.cwd())
    assert 1 <= int(line) <= len(file.read_text().splitlines()), row
    assert int(index) == number and int(total) == len(rows), row
    assert re.search(rf"(?m)^{number}\. .*{re.escape(f'{relative}:{line}')}(?!\d)", markdown), row
    parsed.append((relative.as_posix(), int(line), (note or "").strip()))

order = ["todo/types.py", "todo/store.py", "todo/cli.py", "tests/test_count.py"]
assert list(dict.fromkeys(path for path, _, _ in parsed)) == order, parsed
assert [order.index(path) for path, _, _ in parsed] == sorted(order.index(path) for path, _, _ in parsed)
assert sum(bool(note) for _, _, note in parsed) <= 2, parsed

with tempfile.TemporaryDirectory() as temp:
    output = Path(temp) / "entries.json"
    subprocess.run([
        "vim", "-Nu", "NONE", "-i", "NONE", "-n", "-es", "-q", str(quickfix),
        "-c", f"call writefile([json_encode(getqflist())], '{output}')", "-c", "qa!",
    ], check=True)
    entries = json.loads(output.read_text())
assert len(entries) == len(parsed), entries
for entry, (_, line, _) in zip(entries, parsed):
    assert entry["valid"] and entry["lnum"] == line and entry["col"] == 1, entry
print(f"{len(entries)} valid quickfix entries in reading order")
PY
