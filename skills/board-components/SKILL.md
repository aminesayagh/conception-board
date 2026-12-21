---
name: board-components
description: Draw the Components part of a conception board on Excalidraw+ (every component of the wireframes with its variations, and the text sizes) and keep it in sync with the wireframes. Use when the user asks for the components list or part of a board, or to check or sync it after a wireframe changed. Not for drawing screens (feature-wireframe) or layout (board-layout).
---

# Board components

Draw or update the **Components** part of one board, so developers know what to prepare.

## 1. Gather

- Read sections 4 and 5 of the conception board standard (`${CLAUDE_SKILL_DIR}/../board-tools/STANDARD.md`). It holds the rules; they win over this file.
- Follow `${CLAUDE_SKILL_DIR}/../excalidraw-skill/references/conception-board.md` for every step on the board.
- Read `Grammar.md` of the project's spec (standard section 9): the grammar tables (actions and objects) and the attributes of the use cases.
- Two modes: **first list**, when the board has no wireframe yet; **sync**, when it has some.
- Read the board's rules file, if there is one (`<Board> rules.md` beside the board, standard section 9): the project's own rules. They win over the standard and this file.

## Icons

Icons come from Lucide, by their Lucide name, fetched from a pinned version of `lucide-static` (`https://cdn.jsdelivr.net/npm/lucide-static@<version>/icons/<name>.svg`) and placed as SVG image elements, never as text characters (⚙, ‹, ⋯). The user chose Lucide for the wireframes and the code (2026-12-06). Icons are **not** listed in the Components part: no icon block, no icon variations (the user found it useless, 2026-12-08).

## 2. First list

Read [examples/good.md](examples/good.md) and [examples/refused.md](examples/refused.md) first.

- Propose only the components that the confirmed use cases need, each with the use case that needs it: an action needs something to press, an attribute needs something to read or fill.
- Variations: only those a use case needs. No complete design system "for later".
- Propose the text sizes, few, each with its use.
- Wait for the user to confirm the list. Then draw it, each variation with its `name.variant` label.

## 3. Sync

Run `python3 ${CLAUDE_SKILL_DIR}/../excalidraw-skill/scripts/board-report.py` on the board, compare the component labels of the wireframes with those of the Components part, and look at the render: an unlabeled component isn't in the report.

Report in the chat, then wait for the confirmation before drawing:

| | Component | Where |
| -- | -- | -- |
| **Added** | used in a wireframe, not in the list | the screen |
| **Changed** | drawn differently in the two places | both |
| **No longer used** | in the list, in no wireframe | – |
| **Text size** | a size used and not listed, or listed and not used | the screen |

When a wireframe and the list differ, ask which one is right. Never change the wireframe here. Nothing to report: say so, and draw nothing.
