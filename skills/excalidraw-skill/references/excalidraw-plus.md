# Excalidraw+ API

Boards live on Excalidraw+ (app.excalidraw.com), in the workspace and collection set in `~/.config/excalidraw/` (see the README); this file calls that collection
**Main**. Calls and rejections were tried against the live API on 2026-11-28. From the docs only, never tested: PATCH keeping edits the user makes at the same time, PATCH showing live in an open tab, PUT forcing a reload.

## Access

```bash
K=$(cat ~/.config/excalidraw/api-key)   # workspace key: reaches shared collections only, never private ones
W=$(cat ~/.config/excalidraw/workspace)
C=$(cat ~/.config/excalidraw/collection)
B=https://api.excalidraw.com/api/v1
H=(-H "Authorization: Bearer $K" -H 'Content-Type: application/json')
```

Never print the key, and never paste it into a command: always read it from the file.
Limit: 600 requests per minute per key.

## Calls

| Task | Call |
|---|---|
| List boards in Main | `curl -s "${H[@]}" "$B/collections/$C/scenes?limit=100"` → `data[].metadata.{id,name}` (the name may sit at the top level too) |
| Create an empty board | `curl -s "${H[@]}" -X POST "$B/scenes" -d '{"name":"<name>","collectionId":"'"$C"'"}'` → `metadata.id` |
| Read a board | `curl -s "${H[@]}" "$B/scenes/<id>/content" -o board.excalidraw` |
| Fill a **new** board | `curl -s "${H[@]}" -X PUT "$B/scenes/<id>/content" --data-binary @body.json` |
| Change an **existing** board | `curl -s "${H[@]}" -X PATCH "$B/scenes/<id>/content" --data-binary '{"elements":[...]}'` |
| Delete a board | `curl -s "${H[@]}" -X DELETE "$B/scenes/<id>"`. Only when the user asks |

Board links for the user: `https://app.excalidraw.com/s/$W/<id>`.

## PUT or PATCH

- **PUT** replaces the whole board: elements missing from the body are deleted, and anyone who has the board open is forced to reload. Use it only to fill a board you just created.
- **PATCH** merges element by element: the higher `version` wins, and on a tie the lower `versionNonce` wins. The user can keep drawing while you patch. Send only the elements you change, each with:
  - `version` = the current value + 1;
  - a new random `versionNonce`;
  - `updated` = now, in epoch milliseconds.
- To delete an element with PATCH, send it with `isDeleted: true` (and the version bumped).
- `appState` merges shallowly. Files are added or replaced by id.

## What the API rejects (each one seen in practice)

- An element without `index` (its z-order key, a string such as `a0`, `a1`), or without a numeric `width`/`height`.
- An arrow binding without `fixedPoint: [x, y]` (where the arrow end sits on the shape's box, from 0 to 1) and `mode` (`inside`, `orbit` or `skip`). The old `focus`/`gap` format is refused.
- A shape whose `boundElements` lists an arrow that doesn't bind to it.
- An image element whose `fileId` has no entry in `files`, or a body with no `files` object at all.

`${CLAUDE_PLUGIN_ROOT}/skills/excalidraw-skill/scripts/to-plus.py in.excalidraw out.json [--sharp]` fixes all of these in one pass.

## Quirks

- **The server replaces short ids** (`title` comes back as `NJcSFadTb3xEYXh1UyJ2C`), and it rewrites the references (`containerId`, bindings) to match. Read the board back before you PATCH it, and target elements by their text or their position, not by the ids you sent.
- The **local canvas forces rounded corners** on rectangles, even with `roundness: null`. Pass `--sharp` to `to-plus.py` when the user wants square corners.
- Importing an existing board into the local canvas changes it: versions reset to 1, `index` is renumbered, and corners and text wraps change. **Never round-trip an existing Excalidraw+ board through the canvas.** Edit it with PATCH.

- **Z-order follows `index`, not array order.** The app sorts by `index`, while the offline `render` draws in file order. A filled background created after its content hides it on the board but not in the render. Give backgrounds a lower `index` than their content, and render a file sorted by `index` to check.
- **Images through PATCH work** (tested 2026-12-06): send `{"elements":[...],"files":{<fileId>:{mimeType,id,dataURL,created}}}`; SVG icons (`image/svg+xml`, base64 dataURL) come back with their files and render.
- An image element without `crop` (send `crop: null`). Seen on 2026-12-11.

## Quirk: PATCH renames new elements (seen 2026-12-14)

- A new element sent with PATCH is stored under a **new id** chosen by the server; its bindings are rewritten to match.
- So after a PATCH, never check new elements by id: match them by type, position and text. Checking by id made them look missing, and a resend created duplicates.
- Elements that already exist keep their id.

## Seen while testing the publish tool (2026-12-18)

- The server **keeps 21-character ids** (the ones the board scripts generate) and renames only short ones. Links to new elements stay valid when their ids are long; `board-tools` `publish.py` still matches and rewrites the others.
- `customData: null` is refused (400, "expected record"): leave the key out instead.
- Use `board-tools` `publish.py` for every publish: backup, diff, two-step PATCH, link rewrite, checks.
