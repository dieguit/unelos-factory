---
name: u-ui-building
description: "Build a user-facing UI change the way a careful frontend developer does: house components first, every state, accessible, tested by behavior, checked in a real browser with before/after screenshots."
---

# UI building

1. **Look before you build.** Find the screen, the components it uses, the house primitives (`components/ui` or the project's equivalent), tokens and existing tests. Start the app the way the project's docs say and screenshot the affected screen as it is now (the "before"). Start your own server and use the exact URL it prints: another app may already hold the default port (pass a free port when the command takes one), and a page on a port you did not start is not this project.
2. **List the states.** Write down every state the change has: default, interaction steps (open, confirm, cancel), empty, loading, error, disabled, long or missing content. This list is what you build, test and screenshot.
3. **House first.** Use the project's components, variants and tokens; the design system's look is the target. Never use a browser-native dialog (`alert`, `confirm`, `prompt`) or a raw control where the house has a component. Add custom UI only for a real gap, built from the same primitives and tokens; no hard-coded colors. If the project has stories (Storybook, Ladle), add or update one per state.
4. **Accessible by construction.**
   - Semantic elements (button, link, label, list, heading) and a unique accessible name for every control: a repeated control says which item it acts on ("Delete Rent", not "Delete").
   - Keyboard reachable in a sensible order with visible focus; no key handler that fires while the user types in a field; reduced motion respected.
   - Dialogs: focus moves inside on open, Tab stays inside, Escape closes, focus returns to the trigger.
5. **Test behavior.** Add or extend a test with the project's UI test tools that drives the main flow the way a user does: find elements by role and accessible name, act with real user events, assert what the user sees. Run the project's accessibility checks (axe or similar) on the new states when the project has them.
6. **Check it in the browser.** With the Playwright tools, do the flow with clicks and keys, then screenshot every state from step 2, at 390px and 1280px wide for the main screen, and in dark mode when the project defines dark theme colors. Look at each screenshot and fix what is off. Also run one existing flow on that screen.
7. **Proof in change.md.** Save each screenshot straight into a `shots/` folder next to change.md (give `browser_take_screenshot` the absolute path) and add a **Proof** section: before and after of the screen, then one screenshot per state, each embedded as `![what it shows](shots/name.png)`, plus the test and check commands with their results. A UI change without this proof is not done. Leave no screenshots, logs or tool folders (such as `.playwright-mcp/`) in the project, and stop the servers you started.

## React

When the project uses React:
- Derive values during render (totals, filtered lists, validity); no state that mirrors props or other state, and no `useEffect` for that or to react to an event: do it in the event handler. Effects only sync with outside systems.
- State lives in the nearest common owner of the components that use it; children get data and callbacks as typed props.
- Stable keys from data ids, never the array index for lists that change.
- An input is either controlled (`value` + `onChange`) or uncontrolled (`defaultValue`) for its whole life.
- Compose house primitives the way the project already does (`asChild`, `render` props, variants) instead of wrapping or restyling them.
