---
name: board-demo
description: Build the clickable demo of a conception board on Excalidraw+ — a "Demo" section under the board with only full screens, exactly what the person sees (no labels, no widget boxes, no notes, no use cases), one row per feature, a small gray number above each screen (D01…) to talk about it, and every clickable element (buttons, rows, back arrow, tabs, menu items, links) linked to the screen it leads to, so a business owner clicks through the whole navigation in view mode. Also reports the navigation gaps (a clickable that leads nowhere drawn, a screen nothing leads to). Use whenever the user asks for a demo, a prototype, a click-through, a clickable or navigable version of the wireframes, to show the experience to a business owner or client, or to check the navigation end to end. Not for designing screens or widgets (feature-wireframe), the one-feature story with labels (feature-demo), or arranging the board (board-organize).
---

# Board demo

A business owner should see the whole navigation without thinking about boxes, compositions, labels or use cases (the user's words, 2026-12-18). The demo is built only from the validated wireframe: it adds nothing new.

## 1. Gather

- Follow `${CLAUDE_SKILL_DIR}/../excalidraw-skill/references/conception-board.md` and `excalidraw-plus.md`.
- The board should already be organized (`board-organize`): the demo goes under its columns, as **4 · Demo**.
- Read the delivery's features on the board, in their order, and the project's `Avatars/` folder for the user roles (standard section 9).
- List, per feature, every page and every widget state. A demo screen is a page with one state shown: a drawer open over it, a card added to a chat, a menu open.
- Read the board's rules file, if there is one (`<Board> rules.md` beside the board, standard section 9): the project's own rules. They win over the standard and this file.

Before rebuilding, export the local canvas and keep the user's hand edits (see `board-organize`, step 1).

## 2. Propose, in the chat

- **The story:** one coherent case from start to end, with the same names, times and places on every screen. Say whose phone each screen is (the role: Owner, User, the invited person), because the perspective changes.
- **The screens per feature**, with their count, and the batches: the features redesigned recently first, older ones after (they will show mismatches the user should see first).
- **The rules:** screens only, no labels; one small gray number above each screen (`D07 · Owner · first sign-in`) so people can talk about it, set by the user; links on everything clickable; time-based steps get a gray "later →" link in the number line, since no click leads there.
- Flag a conflict with the conception board standard (its Demo section asks for one demo per feature with labels): the user's request wins; ask before changing the standard.

Wait for the user's choices.

## 3. Build

1. Write the story file in the project (format: [references/story-format.md](references/story-format.md)).
   **The demo stays in sync with the drawing** (the user's rule, 2026-12-19). Every screen is copied from the wireframe: `copy='S21'` for a page, `('state', 'W58.1')` for a drawer or a card. Never type a screen by hand. Only the story's data changes (`repl`). A screen or element missing from the drawing is never drawn here: it's a question for `feature-wireframe`, drawn there first, then copied. The build prints `NOT IN SYNC` with the D numbers of any typed screen; the demo isn't done until that list is empty.
   **When a drawing changes, rebuild the demo** in the same task, so the two never differ.
2. Link every clickable: buttons, rows, back, ⋮, tabs, +, menu items, text links, the dim behind a drawer (closes it). Rows of the same kind (other Spaces, other goals) open the one drawn example. A control that leaves the app (print, photos, copy) goes in `system`, with what the phone does.
3. Run:
   ```
   python3 ${CLAUDE_SKILL_DIR}/../board-demo/scripts/demo.py BOARD STORY OUT
   ```
   It draws the section under the board, tags everything `customData.boardDemo` (a re-run replaces it; `board-organize` leaves it alone), and writes `OUT.demo.json`: the screens' frame ids, the links, the **gaps** (a clickable that leads nowhere drawn) and **no way in** (a screen nothing links to).
4. The build runs `board-tools` `link_check.py`: one link per clickable, buttons as one element (label bound to its box). It stops on a fault and lists the icons that lead nowhere as design gaps. Render and look (`board-tools` `render.py OUT x.png --row "2.7 · Add"` or `--demo D17,D18`): text inside the screens, drawers over a dimmed page, nothing overlapping. Then load OUT with `board-tools` (`canvas.py load OUT --last LAST`), so the user's canvas edits are kept.

Run `demo.py` with `uv run --with fonttools,brotli python` for the real text widths. Prefer `('state', 'W53.1', {...})` blocks: the card is copied from the wireframe, so the demo can't drift from it. `catalog.py BOARD OUT --used OUT.demo.json` lists the states the demo doesn't show yet.

## 4. Report

- Run `board-tools` `click_test.js` on the canvas and give its result (clicked, passed, failed by D number).
- The screens and links counts, and how to click through: view mode (Alt+R) on Excalidraw+; in view mode a click anywhere on a linked element follows it.
- **The gaps and the screens with no way in**, grouped and explained in plain words: they are the holes a business owner would fall into. Separate the expected ones (an entry from outside the app, such as scanning a poster or a notification) from the real ones. Each real one not fixed now becomes an issue in the project tracker: draft them with `board-tools` (`issue_drafts.py`).
- Log the story decisions where the project keeps them.

## 5. Publish, after the user's OK

- Locally, links point at the canvas (`http://localhost:3000/?element=…`) and jump there in view mode (`board-tools` patches the canvas). `publish.py` rewrites them to the board.
- Use `board-tools` `publish.py`: dry run, then `--apply`. It matches the new ids the server gives, rewrites every `?element=` link and checks them. Check a few links in view mode.
