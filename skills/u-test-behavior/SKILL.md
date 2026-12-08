---
name: u-test-behavior
description: "Write tests that assert observable behavior, test-first when practical, with explicit exceptions."
---

# Test Behavior

## What to assert

A test is a claim about what users of the code observe through its interface: return values, errors, state they can read back, effects on outside systems. Private helpers, call order and intermediate data are implementation.

Judge each test against two imagined edits:

- **Break the behavior.** If the test still passes, it proves nothing (loose assertion, expected value computed by the code under test, asserting data the test built itself).
- **Change the internals, keep the results.** If the test fails, it is pinned to the implementation.

Use concrete inputs and derive expected values from the requirement. Assert the error type callers branch on, not the message. Pair "this never happens" with a case where it does.

## When to write it first

When there is a practical test path, write the narrowest test first, run it and watch it fail for the intended reason, then make it pass with the smallest change. Prefer the closest existing unit, component or integration test; do not build harnesses or brittle mocks just to claim test-first.

Skip a new test for config, generated code, copy changes and throwaway prototypes, or when no practical test path exists. Then use the closest executable check and say why. Never weaken a valid assertion to make it pass.
