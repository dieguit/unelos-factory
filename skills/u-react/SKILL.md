---
name: u-react
description: "React conventions for building, verifying and reviewing components: derived values over effects, state in its owner, stable identity, house primitives, tests by role."
---

# React

Follow the project's existing patterns first (its router, data fetching, forms, state library); these rules fill the gaps.

- **Derive, don't sync.** Totals, filtered lists and validity are computed during render. No state that mirrors props or other state; no `useEffect` to transform data or to react to an event: do it in the event handler. Effects only sync with outside systems (subscriptions, timers, non-React widgets) and clean up what they set up.
- **State in its owner.** Keep state in the nearest common owner of the components that use it; children get data and callbacks as typed props. Server data goes through the project's data layer (query cache, loader, action), not hand-rolled fetch-in-effect.
- **Identity.** Stable keys from data ids, never the index of a list that changes. Reset a component's state by changing its `key`, not with an effect.
- **Inputs.** Controlled (`value` + `onChange`) or uncontrolled (`defaultValue`) for their whole life. Forms use the project's form library or actions when it has them.
- **Composition.** Compose house primitives the way the project does (`asChild`, render props, variants) instead of wrapping or restyling them. No new primitive when one exists.
- **Memoization.** Only for a measured cost, or when the project uses the React Compiler, not at all.
- **Hooks.** Top level only; a custom hook only when logic with state is shared by two or more components.
- **Tests.** React Testing Library queries by role and accessible name, `user-event` for interaction, assertions on what the user sees. No snapshot tests of markup, no testing hook internals.
