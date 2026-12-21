# Working on a conception board

Shared by `board-components`, `board-layout`, `feature-wireframe`, `feature-data` and `feature-demo`. What a board must contain is in the conception board standard (`${CLAUDE_SKILL_DIR}/../board-tools/STANDARD.md`): read the section your skill names, and section 5. It wins over this file. This file says only how to work.

## Identifiers: the first rule

Everything drawn that someone may point at carries a short identifier at the start of its title or label, so the user and Claude can reference it in the chat, in findings and in issues ("W12.3", not "the QR card on the right"). Set by the user on 2026-12-16.

| What | Form | Example |
| -- | -- | -- |
| Screen | `S` + two digits | `S04 · Contact · UC-62` |
| Widget box (a widget's states) | `W` + two digits | `W12 · contact-invitation · UC-12` |
| State in a widget box | box id, a dot, a number | `W12.3 · contact-invitation.qr` |
| Component | `C` + two digits | `C01 · button.primary` |
| Layout pattern (header, footer, drawer…) | `L` + two digits | `L03 · footer.list` |

- Given in reading order the first time (part by part, top to bottom, then left to right).
- **An identifier never changes and is never reused.** A new element takes the next free number (read the board for the highest one). A deleted element leaves a gap. Renumbering would break every reference already made.
- It is written in the same text element as the title or label, same font and color, followed by ` · `.
- A widget used on a screen is referenced by the screen and its name (`S04 contact-invitation`): its box holds the identifier.
- Every plan, finding and question names the elements by their identifier.

## Order

1. **Find the board.** The user names it, or the project's `Index.md` links it (standard section 9). No board: ask before creating one, create it empty, and add its link to `Index.md`.
2. **Read it** (GET, see `excalidraw-plus.md`), render it, and run `scripts/board-report.py` on it. The user draws too: what is there is kept.
3. **Write the plan in the chat:** the list of what will be drawn, each item with the use case or the rule it comes from. Draw nothing yet.
4. **Wait for the user's confirmation.** Draw only what is confirmed. Another idea stays in the chat.
5. **Say that you start**, and that the user shouldn't edit the board until you finish: keeping their edits made at the same time was never tested.
6. **Place it with `free_space.py`** (board-tools): `free_space.py SCENE_ID --size WxH --near FRAME` gives the free spot for a new frame or zone, right of the anchor on its row first. Never guess coordinates by reading the board's boxes.
7. **Draw in small batches.** A board just created: PUT. A board with content: read it again just before, then PATCH only your elements. Never PUT an existing board, and never edit it in the local canvas: the preview of step 8 is for looking only.
8. **Preview locally, then publish.** Build the changed elements, merge them into the last board read, and load the result in the local canvas for the user: `npx -y mcp-excalidraw-server import preview.excalidraw --replace`, then give them http://127.0.0.1:3000 (or `import_scene` if the MCP tools are present). The canvas is only for looking: never export it back, the PATCH is built from your own elements. Send the PATCH to Excalidraw+ only after the user confirms the preview. Set by the user on 2026-12-14.
9. **Check each batch:** read the board back, render it, look at the image. Fix overflowing text, overlaps and crossing arrows before the next batch. Run the report again.
10. **Say that you finished**, with the link, what was drawn, and what wasn't.

An open point is a numbered question, never an invented element.

## Values

| Element | Value |
| -- | -- |
| Hand-drawn (board text, labels) | `fontFamily: 5` |
| Comic Shanns (text inside a wireframe) | `fontFamily: 8` |
| Label opacity | `opacity: 50` (set by the user on 2026-12-14) |
| Label colors, unless the board already uses others | component blue `#1971c2`, widget orange `#f08c00`, archetype green `#2f9e44` |
| Wireframe colors | black `#1e1e1e`, white, grays (equal red, green and blue) |

* **Button spacing:** buttons side by side are grouped together, on the right, 16 apart (the text button just left of the box button), never pushed to opposite edges. Stacked buttons are 16 apart. An action bar hugs its buttons: 16 padding top and bottom, no empty space. Set by the user on 2026-12-11.
* **Buttons hug their text:** width = text width + 16 on each side, height 36, text 14, never a fixed or full width (the user found 48 px buttons with 16 px text too big, 2026-12-11). A text button (`button.text`) is underlined: a 1 px line under its text (Excalidraw text has no underline). Set by the user on 2026-12-11.
* Text in a box: a free-standing text element, not a bound label, which overflows in the hand-drawn font. Never put a label on a background zone.
* **No rounded drawing, ever:** every shape of a board has square corners (`roundness: null`), and pictures and avatars are squares, not circles (no `ellipse`). Always pass `--sharp` to `to-plus.py`. The user has had to repeat this many times (last on 2026-12-11).
* A label is a text of its own, at the bottom left of its element.
* The offline render has no Comic Shanns: it draws Cascadia Code instead. The text width on the image isn't exact, so leave room in each box, and ask the user to look at the board in Excalidraw+ for the final check.
