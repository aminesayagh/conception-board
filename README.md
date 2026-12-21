# conception-board

**Design an app's experience on an Excalidraw+ board, with Claude Code.**

A conception board turns validated use cases into something a technical team can build from: the
layout and its grids, the components with their variations, the wireframes of each feature, a
clickable demo, and the data structure. This plugin gives Claude the skills to draw, check and
review such a board on [Excalidraw+](https://plus.excalidraw.com), following one written standard
([`STANDARD.md`](STANDARD.md)).

> **Status: experimental.** The skills are used on real projects, but the board format may still change.

## Skills

Run them roughly in this order: the layout and components once, then one feature (sprint) at a time.

| Skill | What it does |
|---|---|
| `excalidraw-skill` | The toolkit: local canvas, CLI, screenshots, and publishing to Excalidraw+ |
| `board-tools` | Shared scripts: safe publish, keep hand edits, measure text with the real fonts, layout checks, and the demo as one clickable HTML file |
| `board-layout` | Screen sizes, one grid per size, padding, navigation across business objects |
| `board-components` | Every component with its variations and the text sizes, kept in sync with the wireframes |
| `feature-wireframe` | The screens of one feature: boxes, archetypes, widgets and their states |
| `feature-data` | Proposes the data of one feature in the chat, for you to draw yourself |
| `feature-demo` / `board-demo` | The clickable demo of one feature, or of the whole board |
| `feature-check` | Compares a feature's use cases, grammar, wireframes and data |
| `wireframe-review` | Reviews the wireframes for simplicity and consistency |
| `avatar-walkthrough` | Tells the experience of a wireframe through the eyes of one user role |
| `board-organize` | Rearranges a whole board into a clean order |

Some skills read the project's **spec files** (see `STANDARD.md` section 9): an `Index.md`, one
`Avatars/<Role>.md` per user role, and a `Grammar.md` with the use cases and grammar of each
feature. Keep them in your notes vault (Obsidian, for example), and tell Claude where the project's folder is.

## Install

You need [Claude Code](https://claude.com/claude-code), Node.js (for `npx`), Python 3.10+,
[uv](https://docs.astral.sh/uv/) (for the text-measuring scripts) and an Excalidraw+ workspace.

**1. The plugin**, inside Claude Code:

```
/plugin marketplace add aminesayagh/conception-board
/plugin install conception-board@conception-board
```

Or, for standalone use, clone the repository and run `./install.sh`: it links each skill into `~/.claude/skills`.

**2. Your Excalidraw+ settings.** Each one is a file in `~/.config/excalidraw/` or an environment variable:

| File | Variable | What it is |
|---|---|---|
| `api-key` | `EXCALIDRAW_API_KEY` | An API key of your workspace (Excalidraw+ settings) |
| `workspace` | `EXCALIDRAW_WORKSPACE` | The workspace id, from any board link: `app.excalidraw.com/s/<workspace>/…` |
| `collection` | `EXCALIDRAW_COLLECTION` | The id of the collection where new boards go |

```bash
mkdir -p ~/.config/excalidraw && chmod 700 ~/.config/excalidraw
echo '<your key>'      > ~/.config/excalidraw/api-key
echo '<workspace id>'  > ~/.config/excalidraw/workspace
echo '<collection id>' > ~/.config/excalidraw/collection
```

The local drawing canvas (`npx -y mcp-excalidraw-server`) starts by itself the first time a skill needs it.

## How it works

Claude never edits your live board directly. It draws a **preview** on a local canvas
(`http://localhost:3000`), screenshots and checks it, and publishes to Excalidraw+ only after you
say yes. Publishing changes only the elements it touched (PATCH), so edits you make on the board
at the same time are kept.

## Related

- [webprint](https://github.com/aminesayagh/webprint): screenshots of a website, laid out on an Excalidraw+ board.

## License

MIT, see [`LICENSE`](LICENSE). Third-party parts are listed in [`NOTICE.md`](NOTICE.md).
