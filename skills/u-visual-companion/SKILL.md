---
name: u-visual-companion
description: "Show mockups, layouts, diagrams and side-by-side options in a browser tab during a conversation, and read what the person clicked. Scripts adapted from superpowers' brainstorming visual companion."
---

# Visual companion

A browser tab for things better seen than read. A tool, not a mode: per question, ask whether they would understand it better by seeing it. Mockups, layouts, diagrams and side-by-side designs go in the browser; requirements, scope, trade-offs and conceptual choices stay in text. A question about a UI topic is not automatically a visual one.

## Start (only after they accepted)

`bash <this skill's directory>/scripts/start-server.sh --open` prints JSON with `url`, `screen_dir` and `state_dir`; keep them. The server backgrounds itself and stops after 4 hours idle. Always give the complete `url`, key included. If your environment reaps background processes, add `--foreground` and run it with your background mechanism.

## Each visual question

1. Check the server is alive: `state_dir/server-info` exists and `state_dir/server-stopped` does not; otherwise start it again.
2. Write a new HTML fragment to `screen_dir` with a new semantic name (`layout.html`, `layout-v2.html`; never reuse a name). The newest file is shown. A fragment (no `<html>`) gets the frame: classes `options`/`option` (`data-choice`, `onclick="toggleSelect(this)"`, `data-multiselect` on the container), `cards`/`card`, `mockup`/`mockup-header`/`mockup-body`, `split`, `pros-cons`, `mock-nav`, `mock-sidebar`, `mock-content`, `mock-button`, `mock-input`, `placeholder`, `subtitle`, `section`, `label`.
3. Put the question on the page. Two to four options, fidelity matched to the question, real content when it matters.
4. In your message: the URL, one line on what is on screen, and ask them to answer in the conversation (clicking to select is optional). End your turn.
5. Next turn: their message comes first; `state_dir/events` (JSON lines of clicks, last choice usually final) adds detail. Iterate with a new file, or move on.
6. When the next question is not visual, push a `waiting-N.html` with "Continuing in the conversation…" so a stale screen is not left up.

## Stop

When the conversation ends: `bash <this skill's directory>/scripts/stop-server.sh <session dir (parent of screen_dir)>`. Record in the agreed document what was chosen from each screen; the screens are deleted.
