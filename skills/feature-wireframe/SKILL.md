---
name: feature-wireframe
description: Wireframe one feature on a conception board in Excalidraw+ — screens as boxes, archetypes, widgets and their states, reference labels and real interface text — from its validated use cases and grammar. Use when the user asks to wireframe or draw the screens of a feature. One feature (sprint) at a time. Not for the data (feature-data), the demo (feature-demo), layout or components.
---

# Feature wireframe

Draw the wireframe of **one** feature. Every screen and every action traces back to a use case.

## 1. Gather

- Read sections 3, 5, 6 and 7 of the conception board standard (`${CLAUDE_SKILL_DIR}/../board-tools/STANDARD.md`). It holds the rules; they win over this file.
- Follow `${CLAUDE_SKILL_DIR}/../excalidraw-skill/references/conception-board.md` for every step on the board.
- Follow [references/screen-frame.md](references/screen-frame.md) for the header, footer, menu and drawer of every phone screen. Plan each action as a drawer first; give it a page only when it needs one.
- Read the project's spec (standard section 9): the feature's use cases and grammar table in `Grammar.md`, and the `## Writing style` of its user roles in `Avatars/<Role>.md`.
- Read the board: the layout, the components, and the widgets and archetypes already drawn, which are referenced and never redrawn.
- Missing (use cases not validated, no grammar table, no layout, no writing style): say what, and ask whether to continue.
- Read the board's rules file, if there is one (`<board>_rules.md` beside the board, standard section 9): the project's own rules. They win over the standard and this file.

## 2. Plan, in the chat

Read [examples/good.md](examples/good.md) and [examples/refused.md](examples/refused.md) first.

1. **Screens:** name, its boxes, the use cases it serves.
2. **Archetypes and widgets:** name, states, the use cases of each state. Mark those that already exist, and those that are shared (their own box, outside the feature).
3. **Components:** those used. A missing one is listed for `board-components`.
4. **Use case coverage:** each use case, with where it is done. A use case with no place, or an action with no use case, is a numbered question.
5. **Interface text:** each heading, label and message, in the style of the role, with the names of the grammar.

Check the plan against the rules of section 6 before showing it. Then wait for the confirmation of the screens.

## 3. Draw

In this order, each batch checked on the render:

1. The feature box only: no global "Use cases" frame around it (the user finds it useless).
2. The widgets, each with its states. Components get no label: the user finds blue component labels (`button.primary`…) useless noise, since a button reads as a button. Only widgets (orange) and archetypes (green) are labeled.
3. The archetypes, with their states.
4. The screens start from a plain page frame at the real size of the device (desktop 1440 × 900, phone 390 × 844), never shrunk to fit the content, holding the widgets in their main state. Keep it simple: no browser chrome (tabs, address bar) and no phone bezel. Colors, as the user set them: the page frame has a light gray background (`#f8f9fa`) and a thin border (1), to stand apart from the board; the header bar has a `#868e96` border; widgets on the page are white; each state card in a variation box has a `#f8f9fa` background. Each widget's states are wrapped in one box with only a dashed blue border (`#1971c2`), its title (widget name and use cases) inside at the top, also in blue; arrows from the widget on the page to that box are blue too. Blue means a link to an element, so it never marks a label. Where a widget is used, only the widget is labeled.

5. The flow, drawn as a graph, never as a list (the user set this layout on the board):
   - The page sits in the centre of the feature box. Each variation box sits around it, near the widget it comes from.
   - Inside a box, the next step of the process goes to the right; an alternative or an outcome branching off goes below. Never a vertical list of cards.
   - Every arrow is one straight segment (two points), bound at both ends (`startBinding` and `endBinding` with `mode` and `fixedPoint`, plus the arrow in each element's `boundElements`). It starts at the button, the link or the card that changes the state, and ends at the state card (or, from the page, at the variation box). No elbows, no lanes, never across another card, button or arrow.
   - So that a straight line fits, the action that moves forward sits on the right of its button row and points right; the other action (Cancel, Remove, Delete) sits on the left and points down. Place the cards so that each line is short.
   - An action with two outcomes (accepted, rejected) gets one arrow per outcome. The user finds the flow essential: a wireframe without it is not finished.
6. Button order, as the user set it (2026-12-16): **the next action is always the right-most button**, wherever it is: footer, action bar, drawer or card. The secondary choice (Cancel, Back, Keep it, Decline) sits just to its left. When two buttons don't fit on one row, stack them, right-aligned, the next action on top. The same place every time lets the person find the next step without reading.

   Order menu actions by relevance and frequency of use. Group related actions together, and put destructive actions in a separate group at the bottom (a divider above them). Keep the same order across similar menus.
7. A state never asks for more than two actions at a time. Keep primary and frequently used actions visible. Group occasional, related actions in a menu when showing them all would make the interface harder to scan or use. On a row (a reviewer, a key), the second-level actions (edit a name, test, assign, remove, delete) go behind a ⋯ icon on the right, and the row shows its status instead. Draw the open menu as its own state, with one arrow from each item. A row that blocks the user (no key) keeps its one unblocking action as a button, on the right.

- An optional choice is one field with a neutral default ("No issue"), and one button whose label follows the choice ("Start review", then "Start reviewing WEB-42"). Never two parallel paths ("from an issue" / "without an issue") for what is one action with an option. The user set this on the New session screen (2026-12-06).
- Picking one item from a list of the board is a select field with search, inside the card, not a separate list state.
- Name each state after what the user sees (`searching`, `selected`), and explain the `widget.state` naming the first time a name is unclear to the user.
- The use case list doesn't cover every edge case; the wireframe does. Draw the exceptions (expired, cancelled, invalid, error) as states of their widget, even without a use case. The user set this on 2026-12-11.
- A confirmation before a destructive action (cancel, delete) is a state of the widget and needs no use case of its own. The user set this on 2026-12-11.
- Every heading (24) has a short description under it, unless there is a good reason, written the same way on every screen: plain text, 16, 40 below the heading, never a notice box in its place. And a description: never a context line alone under the header. The header title and the heading don't repeat each other. The user set this on 2026-12-11.
- A label sits just outside the element it names, never inside it: under a header bar or a widget, above an action bar pinned at the bottom. The user set this on 2026-12-11.
- Leave room for the archetype label under a header bar: whatever follows it (a tab bar, a card) starts below the label, never on top of it.
- Icons come from Lucide, by their Lucide name, fetched from a pinned version of `lucide-static` (`https://cdn.jsdelivr.net/npm/lucide-static@<version>/icons/<name>.svg`) and placed as SVG image elements, never as text characters (⚙, ‹, ⋯). Each icon used is listed in the Components part with its Lucide name. The user chose Lucide for the wireframes and the code (2026-12-06).
- Interface text is copywriting, not the spec: never restate the product rules discussed in the chat (slots, who can invite, what happens to someone else, why a code changed). Give only what the person needs to act on this screen; a heading can stand alone. The user set this on 2026-12-11, after "Omar can invite someone else" on a decline confirmation.
- Write each screen for what the user knows at that step. Never explain what comes later (comments, sending, naming) before they have met it: give the choice, not its consequences. The user corrected the New session screen on 2026-12-06.
- Real text only, never lorem ipsum. On a shared screen, write for the role that knows least.
- No grid on the screens, no repeated sidebar, no full-screen story: that is `feature-demo`.

## 4. After

Run `python3 ${CLAUDE_SKILL_DIR}/../wireframe-review/scripts/screen-review.py` and `board-tools` `layout_check.py` on the preview, and fix what they report on the new screens before asking for the OK. Measure text with `board-tools` `measure.py`, load the preview with `canvas.py load` (keeps the user's canvas edits), and publish with `publish.py` after the OK. Say which components were added, so the user can run the sync of `board-components`. Open questions are margin comments on the words they concern, in the file concerned (standard section 9), added with `board-tools` `doc_comment.py`. **If the board has a demo** (`4 · Demo`), rebuild its rows for this feature with `board-demo` in the same task, so the demo stays in sync with the drawing (the user's rule, 2026-12-19). Don't start the data or another feature.
