---
name: board-tools
description: Shared tools for Excalidraw+ conception boards — publish a local preview safely (backup, two-step PATCH, new ids matched, links rewritten, board checked), keep the user's hand edits on the local canvas across rebuilds, measure text with the app's real fonts, check the layout (text overflow, overlaps, notes inside phone screens, arrows across cards), catalog every widget state drawn on the board (so a demo copies the wireframe instead of retyping it), and draft issues from gaps and review findings. Use whenever a board skill (feature-wireframe, board-organize, board-demo, board-components, wireframe-review) loads a preview on the canvas, publishes to Excalidraw+, measures or wraps text, checks a render, or turns gaps into issues — and whenever the user asks to publish a board, keep their canvas edits, or check a board's layout.
---

# Board tools

Scripts in `${CLAUDE_SKILL_DIR}/../board-tools/scripts/`. Run them with `uv run --with fonttools,brotli python` (it has fontTools for the real fonts). Calls to Excalidraw+ need the sandbox off.

| Tool | When | Command |
| -- | -- | -- |
| canvas | every time a rebuilt scene goes on the local canvas | `canvas.py load NEW --last LAST` |
| layout_check | before showing a render to the user | `layout_check.py SCENE [--demo]` |
| render | to look at one part of a board | `render.py SCENE OUT.png --demo D17,D18 \| --row "2.7 · Add" \| --box Intro \| --area x,y,w,h` |
| click_test | after loading links on the canvas, and after a publish | `click_test.js`, run in the browser (see below) |
| free_space | before placing a new frame or zone: never guess coordinates | `free_space.py SCENE_ID\|FILE --size WxH [--near FRAME\|x,y] [--margin 200]` → one JSON line `{x, y, side}` |
| measure | any script placing or wrapping text | `from measure import width, wrap` |
| catalog | to reuse widget states (demo), or list the states a demo misses | `catalog.py SCENE OUT.json [--used REPORT.demo.json]` |
| issue_drafts | after a demo or a review: the gaps not fixed now | `issue_drafts.py OUT.json --demo R.demo.json [--findings F.json] --project NAME` |
| canvas_links | runs inside canvas.py; alone after the canvas is reinstalled | `canvas_links.py`, then refresh the page (element links jump, `?go=W09` opens on a box) |
| link_check | runs inside demo.py (fails the build); alone on any board | `link_check.py SCENE [--demo-only] [--report R.demo.json]` |
| to_html | after a demo is built or rebuilt, so people can try it on a phone or a laptop | `to_html.py BOARD.excalidraw REPORT.demo.json OUT.html` → one offline file, one page per screen, links between them |
| vault_links | to put a board in the Obsidian vault, or bring a vault copy back to the canvas | `vault_links.py FILE` (links → `[[FILE#^ID]]`), `vault_links.py FILE --local` (back to localhost) |
| doc_comment | to ask a question about a spec file, or read and close the user's answers (standard section 9) | `doc_comment.py list FILE...`, `add FILE --quote Q --text T`, `reply FILE ID --text T [--resolve]` |
| publish | after the user's OK to publish | `publish.py SCENE_ID PREVIEW` (dry run), then `--apply` |

## canvas: keep what the user drew

The user draws on the local canvas between builds (dividers, moved notes). `load` exports the canvas, compares it with LAST (the scene loaded last time; canvas noise such as text widths, versions and rounded corners is ignored), stores every added, changed or deleted element in `user-edits.json` beside NEW, applies all stored edits to NEW and loads it. Edits survive every later rebuild. Say in the chat what was kept. To drop one, remove it from `user-edits.json`.

## Links: local first, rewritten on publish

The user wants links to stay on the local canvas while previewing (2026-12-18). Every `?element=` link a tool draws points at `http://localhost:3000/?element=ID`. The local canvas doesn't handle such links by itself (a click reloads the page), so `canvas_links.py` patches its code, in the npx copies and in `~/.local/share/excalidraw-mcp` (the running server). A click in view mode (Alt+R) then zooms to the element. On a narrow window (under about 730 px), Excalidraw only follows a link from its small link icon. `publish.py` rewrites the local links to the board's address, then to the new ids the server gives.

### Boxes named in the chat

The user wants every box Claude names in the chat to open the board on it (2026-12-22): boards are big. So a box, a state or a page named in the chat is always a Markdown link, never bare text:

- **On the local canvas:** `[W09](http://localhost:3000/?go=W09)`, with the port of the running canvas (3000 by default). `?go=` finds the label `W09 · …` and zooms to its box, so it still works after a rebuild gives new element ids. `canvas_links.py` adds it to the canvas page. Every open tab of the same canvas moves.
- **On Excalidraw+:** the board's own `?element=ID` link, since `?go=` can't run there.

### In the Obsidian vault

A board copied into the vault (for example `<project>/Wireframing.excalidraw`, 2026-12-20) keeps its localhost links, which lead nowhere in Obsidian. Run `vault_links.py FILE` on the copy: each `?element=ID` link (local or Excalidraw+) becomes `[[FILE_NAME#^ID]]`, which the Obsidian Excalidraw plugin follows by zooming to that element. Before loading a vault copy on the local canvas, run it with `--local`. `link_check.py` and `to_html.py` read both forms; `link_check` warns (f) on vault links, which is expected there.

## render

Renders whole elements only (nothing cut at the edge), sorted by `index` like the app. `--demo` lays the chosen screens side by side with their number line; `--row` splits a long demo row into OUT-1.png, OUT-2.png… (8 screens each); `--box` takes a title with or without its number. Use it instead of writing crop scripts.

## click_test: click every link for real

1. Open the board in the chrome-devtools browser (`new_page` http://localhost:3000, or the Excalidraw+ board), then `resize_page` to 1600 × 1000: under about 730 px Excalidraw acts as a phone and only the link icon works.
2. `evaluate_script` with the text of `scripts/click_test.js` as `function` (the tool's `sourcePath` only reads files inside the project folders). Set options first with a separate call if needed: `window.CLICK_TEST = {batch: 80, restart: true, only: 'D64'}`.
3. It clicks each distinct clickable once (one per link and demo screen, and each table-of-contents line), in view mode, and checks the view lands on the target. Call it again until `done` is true; to avoid resending it, store it once as `window.__ct` and call `window.__ct()`.
4. Report `failed`: each entry gives the screen (D number), the clickable, the target and why. It clears the selection first (Excalidraw doesn't follow the link of a selected element) and restores the view at the end.

On Excalidraw+ it should work the same way (same React app); not yet tried there.

## link_check: one clickable, one link

The user set this on 2026-12-18: a thing you can tap carries exactly one link (one link icon), and a button is one element (its label bound to its box). The check reports, as errors: the same link on overlapping elements, a linked element inside another with the same link, a button whose label isn't bound, a link to a missing element. As design gaps: a header or footer icon with no link and not explained in the demo report. As warnings: links not on the local canvas while previewing. `bind_buttons()` binds the labels; demo.py runs both.

## layout_check

It reports overflow, overlapping texts, partly overlapping cards or boxes, board notes inside a phone screen, and arrows crossing a card. Fix what is new before asking for the OK. Report the rest as findings, don't fix them silently. The Layout part's zone notes ("Header: …") sit inside its frames on purpose.

## catalog

A state is an orange label `W53.1 · name.state` just outside its card. In a demo story, `('state', 'W53.1', {'Ana': 'Ben'})` copies that card onto the screen (narrowed to the screen, texts rewrapped), with its buttons clickable by label. The demo then always shows what the wireframe says. `--used` lists the states no demo screen shows.

## issue_drafts

Drafts only. Edit them with judgment: drop the expected ones (a screen entered from outside the app), merge duplicates, write titles a person understands. Show the list, and after the user's OK check each for a duplicate and create it in the project's issue tracker. Send the links.

## publish

1. Dry run first. It saves a backup in `backups/` beside the preview and prints new, changed, unchanged, conflicts and live-only counts. Check that the counts match what you changed.
2. `--base FILE`: the live board the preview was built from. Elements the user changed on Excalidraw+ since then are not overwritten; they are listed as conflicts.
3. `--apply` sends it, matches the server's new ids, rewrites the `?element=` links in a second PATCH, and checks every link, binding and container. Report the problems listed in `PREVIEW.publish.json`, and the backup path.
Live elements missing from the preview are kept unless `--delete-missing`.
