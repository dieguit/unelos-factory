import json
from pathlib import Path


def load(path: Path) -> list[dict]:
    if not path.exists():
        return []
    return json.loads(path.read_text())


def save(path: Path, items: list[dict]) -> None:
    # Keep items another todo process may have added since we loaded.
    existing = load(path)
    merged = existing + [item for item in items if item not in existing]
    path.write_text(json.dumps(merged, indent=2))
