---
name: u-ui-verifying
description: "Verify a UI change in a real browser with the Playwright tools and leave screenshots a person can judge at the gate."
---

# UI verifying

- **Real app, real browser.** Start the app the way the project's docs say, then drive it with the Playwright tools. Read the page through `browser_snapshot` (roles and accessible names) and act through it; a page that renders proves nothing.
- **Every requirement, every state.** Do each requested flow end to end, including its empty, error and edge states, then one existing flow on the changed screen that relies on what changed.
- **Keyboard and focus.** Do the main flow with the keyboard only: tab order, visible focus, Enter/Escape, and shortcuts not firing while typing in a field.
- **Two widths.** Repeat the key screen at 390px and 1280px wide; nothing cut off, overlapping or unreachable.
- **Every check here is required.** One you skipped or could not do (a width, a screenshot, a state) makes the verdict inconclusive, never pass; say which.
- **Screenshots are evidence for the human.** Take one per requirement and state (`browser_take_screenshot`), copy them into a `shots/` folder next to your report and embed each as `![what it shows](shots/name.png)` beside the step it proves. Use them to judge layout; use the snapshot to judge behavior.
- **Check the console.** Read `browser_console_messages`; an error caused by the change is a failure.
- Stop the servers you started.
