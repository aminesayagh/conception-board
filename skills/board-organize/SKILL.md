---
name: board-organize
description: Organize a whole conception board on Excalidraw+ so a new reader finds their way — the feature boxes grouped into columns read left to right (0 · Start here with a legend and a clickable table of contents, 1 · Foundations for layout, components and shared widgets, 2 · the delivery with its features numbered in the order a person meets them, 3 · Draft for what is parked), boxes stretched to cover their content, and the user's own hand edits on the local canvas kept. Use whenever the user says the board is one long list, hard to navigate, messy, or asks to group, sort, reorder, tidy, restructure the board, to add a table of contents, an index, links to boxes, or a legend, or to move a feature to draft or back. Not for drawing screens (feature-wireframe), the layout part (board-layout), the components part (board-components), or reviewing the experience (wireframe-review).
---

# Board organize

Turn a board that grew as one column into lists a newcomer can read: where to start, the rules, what we deliver, what is parked. The content of each box never changes; only where the boxes sit, their titles' numbers, and the Start here column.

## 1. Gather

- Follow `${CLAUDE_SKILL_DIR}/../excalidraw-skill/references/conception-board.md` and `excalidraw-plus.md` (reading, PATCH, the API key).
- Take the board as it will be published: the live board, or the preview waiting for the user's OK (say which).
- **Keep the user's hand edits.** The user draws on the local canvas between builds (on 2026-12-18: three black dividers between the columns, "please keep it"). Before any rebuild, export the canvas (`npx -y mcp-excalidraw-server export --out canvas_now.excalidraw`) and pass it with the scene last loaded into it (`--canvas`, `--last`). Text width differences there are only the canvas re-measuring fonts: ignore them. Load the result with `board-tools` (`canvas.py load OUT --last LAST`), which also keeps the edits stored in `user-edits.json`.
- List the boxes: dashed gray rectangles with a 36 px title. Their names are what the plan refers to.
- Read the board's rules file, if there is one (`<Board> rules.md` beside the board, standard section 9): the project's own rules. They win over the standard and this file.

## 2. Propose, in the chat

The user wants a proposal before anything moves ("don't apply, give me a proposition"). Give:

- **The lists** (columns), each with one line saying what it holds. The default is the four of `assets/plan.example.json`: Start here, Foundations, the delivery, Draft. A new list (a second delivery) is one more column on the right.
- **The order of the delivery's features: the flow of the experience**, not the order they were drawn. The user asked for this (2026-12-18). Walk through a person's journey: who sets things up first, how someone arrives, where they land, what they do first, what needs something earlier to have value (contacts before the requests that go through contacts), and which journey a feature closes (Login after the invitation it ends). Say in one line why each feature sits where it does.
- **Shared widgets** (used by several features) belong in Foundations, in their own box, with a note instead of an arrow where a feature used them: they live in one known place.
- **What moves, what doesn't:** every box moves whole (screens, arrows, ids unchanged); boxes are stretched to cover content that overflows them; new feature boxes drawn wider than needed are fitted (`fit`).
- **What to decide:** a feature whose place depends on an open question (say which), columns or rows (columns: each list stays short, zooming out shows four labeled blocks; the cost is a wide board).

Wait for the user's choice.

## 3. Apply, on the local canvas

1. Write `plan.json` from `assets/plan.example.json`: `scene_url` (the board's Excalidraw+ URL), `columns` (title, subtitle, items as `[box name, number or null]`), `fit`. The box names are the titles without a past run's number.
2. Run:
   ```
   python3 ${CLAUDE_SKILL_DIR}/../board-organize/scripts/organize.py SCENE plan.json OUT [--canvas canvas_now.excalidraw --last LAST_LOADED]
   ```
   It stops if the plan and the board name different boxes: fix the plan, never drop a box silently. `OUT.moved.json` lists the changed elements (for the PATCH), the box ids, and the user's elements it kept.
3. Render OUT and look at it: titles, Start here, nothing overlapping. Then `npx -y mcp-excalidraw-server import OUT --replace`. Keep OUT as LAST for the next run.
4. Log the decisions taken (a feature placed while a question is open, boxes stretched) where the project keeps them.

What the script draws:
- the column headers (72 px title, gray subtitle), numbers in the delivery's titles (`2.3 · Home`);
- **0 · Start here**: *How to read the board* (one real sample per color: green archetype, orange widget state, blue widget box, gray note, typewriter interface text; the id letters), and the *Table of contents*, one blue line per box with an element link (`<scene_url>?element=<box id>`): clicking it zooms to the box.

Everything it draws is tagged (`customData.boardOrganize`): a re-run reuses it, so running again on an organized board changes nothing (`scripts/test_organize.py` checks this). An element taller than every box (a divider drawn across the board) stays where it is. The user's elements are not tagged and are kept as drawn; if the columns move, tell the user their dividers may need moving.

## 4. Publish, after the user's OK

- Use `board-tools` `publish.py SCENE_ID OUT`: dry run, then `--apply`. It backs up the live board, sends what changed, matches the new ids, rewrites the table-of-contents links and checks them.
- The table-of-contents links point at the local canvas while previewing and jump there in view mode; `publish.py` rewrites them to the board. Check one link opens its box.
