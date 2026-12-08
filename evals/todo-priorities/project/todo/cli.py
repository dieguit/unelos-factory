import argparse
import os
from pathlib import Path

from todo import store


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(prog="todo")
    sub = parser.add_subparsers(dest="cmd", required=True)
    add = sub.add_parser("add")
    add.add_argument("text")
    sub.add_parser("list")
    done = sub.add_parser("done")
    done.add_argument("index", type=int)
    args = parser.parse_args(argv)

    path = Path(os.environ.get("TODO_FILE", "todo.json"))
    items = store.load(path)
    if args.cmd == "add":
        items.append({"text": args.text, "done": False})
        store.save(path, items)
    elif args.cmd == "list":
        for i, item in enumerate(items, 1):
            print(f"{i}. [{'x' if item['done'] else ' '}] {item['text']}")
    elif args.cmd == "done":
        items[args.index - 1]["done"] = True
        store.save(path, items)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
