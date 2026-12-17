---
name: u-slicing
description: "Cut work too large for one reviewable change into mid-sized slices: each one concern, one workflow chain, landing green on its own, with explicit dependencies and parallel groups. Sized for a human reviewer and an AI reviewer alike."
---

# Slicing

A slice is the unit someone reviews: one change a reviewer accepts or rejects on its own, that lands green and leaves the product working. Slicing decides what each slice delivers, which workflow builds it, and what can run at the same time. It does not plan the inside of a slice; that is the slice's own workflow.

## Size

- **Not too big.** A reviewer, human or model, holds the whole slice in mind at once: one concern, roughly 150–600 changed lines of hand-written code, a handful of areas. A slice that needs its own phases is two slices.
- **Not too atomic.** Every slice delivers a behavior or an enabling layer with its own proof. No slice that only adds a type, a config line, a test or docs: fold those into the slice that needs them. A test lands with the code it proves; an interface lands with its first caller.
- When unsure, fewer slices. Three to seven is typical; one means this is not slicing work.

## Cut

1. **Read the code** the work touches, as for a plan: where each part lives, callers, tests, conventions.
2. **Separate by review kind.** A pure move or rename, a schema or data migration, an auth or money change, and a UI change each get their own slice, so each review looks for one kind of mistake and high-risk slices get the heavier review.
3. **Prefer vertical.** A thin end-to-end slice first (the core path working), then slices that widen it, over a layer-by-layer cut whose first slices prove nothing users see.
4. **Prep before change.** Refactors that make the change easy land first, without behavior change. Replacing something: add the new, migrate callers, delete the old, as separate slices.
5. **Contracts before parallel work.** When two slices share an interface (a type, an API shape, a file format), the slice that defines it lands first; then they can run in parallel.
6. **Dependencies.** A slice depends on another only when it needs code or a decision that slice lands. Slices with no dependency between them and no shared files form a parallel group; say which files keep them apart.
7. **Open approach.** When a slice's approach is a real choice, its chain starts with u-design. A cross-cutting choice that shapes several slices goes in an early design slice whose decisions you then copy into Shared decisions.

## Chain per slice

Pick each slice's chain with the same rules u-route uses, from the workflows that exist: u-diagnose first for a bug; u-ui-change when users see the result in a UI, else u-implement; u-design first for an open approach; u-plan only when the slice is still too big to build in one pass (prefer cutting it); u-review-council after the change for a high-risk slice; u-open-pr last only when the requester wants pull requests.

## Three readers

Each slice serves three reviews, kept apart so each reader reads only their part:

- **Approach** (a person, before work): two or three lines on what changes and how, the risk, and what they would push back on. Approving it should take a minute.
- **Brief and Acceptance** (the builder and the AI reviewer): the full detail below.
- **Proof** (a person, after work): filled when the slice has run: the verdict and each key acceptance criterion with the one piece of evidence that shows it (command and result, screenshot, PR). Short enough to trust in a minute; the detail stays in the run's verification.md.

## Briefs

Each slice runs in a fresh run whose workers see only its brief, not this file. A brief is self-contained: the slice's goal, the shared decisions it must follow (exact values), what earlier slices provide that it uses (names, files), its numbered acceptance criteria (checkable on the real surface), and what it must not touch. Write full briefs for the slices that are ready or next to be; later slices may stay as goal, chain and dependencies, and get their brief when they become ready, from what earlier slices actually landed.

## Never

- Implement, or edit project files.
- Add work the request did not ask for; list it under Out of scope.
- Leave a slice without acceptance criteria someone can check.
