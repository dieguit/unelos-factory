---
name: u-ui-building
description: "Build a user-facing UI change with the project's own design system and check it yourself in a real browser before handing it off."
---

# UI building

- **House first.** Use the project's components, variants and tokens (colors, spacing, type). Add custom UI only for a real gap, styled with the same tokens. The design system's look is the target; originality happens inside it.
- **Every control and state earns its place.** Serve the user's task in hierarchy and copy; no decoration.
- **All states.** For what you change: loading, empty, error, disabled, success and long or missing content. An empty result is a designed state, not a blank area.
- **Accessible by construction.** Semantic elements (button, link, label, list, heading), an accessible name for every control, keyboard reachable in a sensible order, visible focus, no key handler that fires while the user types in a field, reduced motion respected.
- **Details.** Alignment, spacing, feedback on every action, error messages that say what to do.
- **Check it in the browser before you finish.** Run the app the way the project's docs say. With the Playwright tools: open the changed screen, read the page snapshot, do the flow with clicks and keys, take screenshots at a narrow (390px) and a wide (1280px) width, look at them, and fix what is off. Also run one existing flow on that screen. Stop the servers you started.
