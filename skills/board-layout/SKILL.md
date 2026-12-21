---
name: board-layout
description: Draw the Layout part of a conception board on Excalidraw+ (the screen sizes, one grid per size, padding, content distribution, and navigation across business objects). Use when the user asks for the layout, the grids, the screen sizes or the navigation of a board. Drawn once, before the first feature. Not for screens of a feature (feature-wireframe).
---

# Board layout

Draw the **Layout** part of one board. It is the only place where the grid is drawn.

## 1. Gather

- Read sections 2 and 5 of the conception board standard (`${CLAUDE_SKILL_DIR}/../board-tools/STANDARD.md`). It holds the rules; they win over this file.
- Follow `${CLAUDE_SKILL_DIR}/../excalidraw-skill/references/conception-board.md` for every step on the board.
- Read the project's spec (standard section 9): the user roles and their situation (which device, where) in `Avatars/`, and in `Grammar.md` the features, their order and the objects of the grammar tables.
- Read the board's rules file, if there is one (`<board>_rules.md` beside the board, standard section 9): the project's own rules. They win over the standard and this file.

## 2. Screen sizes first

Propose the screen sizes, each with the user role and situation that needs it. Wait for the user's confirmation. A size no role needs is not proposed.

## 3. Then the layout

Read [examples/good.md](examples/good.md) and [examples/refused.md](examples/refused.md) first.

Propose in the chat, then wait for the confirmation:

- **Grid, per size:** width and height, columns, gutter, margin. Numbers, marked `proposed`.
- **Padding:** the few values used, and where each one is used.
- **Distribution:** the boxes of a common screen (for example a sidebar, and a body with a header and content), and what each one holds. What moves or disappears on a smaller size.
- **Header, footer and drawer:** the generic patterns of `${CLAUDE_SKILL_DIR}/../feature-wireframe/references/screen-frame.md`, drawn once with placeholder text ("Title", "Record"), each with its name and a one-line note.
- **Navigation:** the objects the user reaches from everywhere, those reached from another object, and the way back. The names are those of the grammar tables. An object reached from nowhere is a question.

## 4. Draw

- One grid per size, then the padding, the distribution, and the navigation as objects linked by arrows.
- Boxes and names only: no widget, no interface text, no feature screen.
- Drawn once. Never put the grid on a use case screen.
