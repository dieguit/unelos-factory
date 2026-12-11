---
name: u-separate-shared-state
description: "When concurrent actors may write the same file, row, key or object, remove the sharing before adding locks. Adapted from Pstack."
---

# Separate before serializing shared state

When two actors (threads, requests, processes, workers, tabs) might write the same file, row, key or object, first ask whether they need one shared object or are publishing independent facts.

- Default: give each actor its own file, key, row or directory, and merge where the data is read. Two writers updating their own field of one document is still shared mutation.
- Only when one shared target is a real invariant, serialize structurally: a single writer, a transaction or row lock, compare-and-swap with a version, sequential phases. A comment or convention is not concurrency control.
- Check every read-modify-write on shared state: what happens if another writer lands between the read and the write?
