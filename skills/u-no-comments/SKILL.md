---
name: u-no-comments
description: "Judge comments and suppressions in a change: keep the few that state a constraint the code cannot, flag narration and stale notes. Adapted from Pstack."
---

# Comments

A comment is a claim the compiler does not check. In a change, keep only:
- license headers and public API documentation;
- non-obvious behavior forced by something the project cannot change (a vendor, platform or protocol quirk), ideally with a link;
- the business reason for a decision the code cannot show;
- formatter directives, and lint suppressions for pedantic or style rules, with the reason.

Flag: comments that narrate what the code does, restate a name, describe history ("changed to fix…"), leave commented-out code or TODOs without an owner, or suppress a correctness or safety lint. When a comment explains surprising code, the better fix is usually code that makes the behavior plain: a name, a type, a smaller function, a test.
