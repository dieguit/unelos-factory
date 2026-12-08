# Todo priorities plan

**Goal:** todos carry a priority; `list` shows them high → normal → low, with a `--json` form.
**Approach:** store a `priority` field on each item, sort in the CLI, add a JSON branch to `list`.
**Constraints:** Python 3 stdlib only.
**Out of scope:** editing an item's priority after it is added.

## Affected behavior
- `add`: changed on purpose, accepts `--priority`.
- `list`: changed on purpose, sorted and shows priority.

## How to prove it
Run `python3 -m unittest discover -s tests -t .`; all tests pass.

## Tasks

### Task 1: priorities in add and list
- **Files:** `todo/cli.py`, `tests/test_cli.py`.
- **Uses:** `store.load`, `store.save`.
- **Provides:** a shared helper that orders items by priority for list and JSON output.
- **Do:** `add` gets `--priority` with choices high, normal, low, default normal, stored as `item["priority"]`. `list` prints items in priority order using the helper and marks each item's priority. `list --json` prints the ordered items as a JSON array.
- **Prove:** tests for add with priority, list order and `--json`.
- **Done when:** the unit tests pass.

## Open questions
None.
