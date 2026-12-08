---
name: u-smallest-change
description: "Make the smallest change that fully solves the problem: remove before adding, no speculative code, one source of truth per decision."
---

# Smallest Change

- **Minimize the diff.** The smallest change that fully solves the problem. Fewer lines beat elegant boilerplate.
- **Subtract first.** When dead code, redundant guards or stubs stand in the way, remove them, then build on the simpler base.
- **Build for observed use.** No options, validators, guards, layers or "for later" code the request does not need.
- **One source of truth.** Do not repeat a decision in several places; put it in one place and pass the result.
- **Smallest is not partial.** Every caller, test and fixture the change breaks is part of the change.
