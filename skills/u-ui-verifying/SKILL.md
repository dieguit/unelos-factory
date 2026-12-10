---
name: u-ui-verifying
description: "Verify a UI change in a real browser with the Playwright tools and leave screenshots a person can judge at the gate."
---

# UI verifying

Start the app the way the project's docs say, then drive it with the Playwright tools. Start your own server and use the exact URL it prints: another app may already hold the default port (pass a free port when the command takes one), and a page on a port you did not start is not this project. Read the page through `browser_snapshot` (roles and accessible names) and act through it; a page that renders proves nothing. Dialogs and sheets animate: after opening or closing one, wait a moment (`browser_wait_for`) and take a fresh snapshot before judging; when a result contradicts the builder's proof, repeat it once before calling it a failure. Screenshots go straight into a `shots/` folder next to your report: give `browser_take_screenshot` the absolute path.

Work through this list in order. Each step ends with its screenshot, taken before you move on:

1. **Each requirement, end to end.** Do the requested flow, then each state it has (the request's, and the states listed in change.md: confirm, cancel, empty, error, long content). Screenshot each result.
2. **One existing flow** on the changed screen that relies on what changed. Screenshot.
3. **Keyboard only.** Redo the main flow without the mouse: tab order, visible focus, Enter and Escape, no shortcut firing while typing in a field. Dialogs: focus moves in, Tab stays inside, Escape closes, focus returns to the trigger. Screenshot the focused dialog.
4. **Widths.** The key screen at 390px and at 1280px; nothing cut off, overlapping or unreachable. Add dark mode only when the project defines dark theme colors. Screenshot each.
5. **Built like the house.** A browser-native dialog (`alert`, `confirm`, `prompt`), a hard-coded color, or controls that share one accessible name across items ("Delete" on every row) is a failure.
6. **Console.** Read `browser_console_messages`; an error caused by the change is a failure.

Compare your screenshots with the "before" shots in change.md. In the report's table, every row embeds its screenshot as `![what it shows](shots/name.png)`.

Do every step before you decide. `inconclusive` is for a step you could not do (the app does not start, the browser is unavailable), named in the report; never for a step you skipped. A row without a screenshot is not a pass.

Leave no screenshots or tool folders (such as `.playwright-mcp/`) in the project, and stop the servers you started.
