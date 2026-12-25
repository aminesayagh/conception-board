# Story file format

The story is a Python file in the project (it is the project's data, not the skill's). `demo.py` runs it with `row`, `screen` and `GRAY` already defined. Keep it next to the board files, for example `wireframes/demo_story.py`.

```python
SCENE_URL = 'https://app.excalidraw.com/s/<collection>/<scene>'   # the board, for the links

row('2.1 · Space')                       # one row per feature, titled as on the board
screen('sp-page', 'Owner',             # key (stable, for links), whose phone (a role name)
       ('icons', 'Example Place'),          # header
       'single.action',                  # footer
       [('label', 'Your clients'), ...], # blocks, top to bottom
       links={'⋮': 'sp-menu', '+': 'sp-add-event'},          # clickable → screen key
       system={'Print poster': "opens the phone's print screen"},  # clickable that leaves the app
       later=None, cond=None)            # later: screen reached with time; cond: shown in the number line
```

The screens get their number (D01, D02…) from their order in the file: insert a screen and the numbers after it shift. That's fine before publishing; after it, add new screens at the end of their row.

## Copying a wireframe screen (preferred)

```python
screen('ct-pending', 'User', copy='S09',          # the wireframe screen as drawn, minus labels and notes
       hide=['Remove contact'],                       # a part the wireframe shows open (a menu), closed here
       swap=[('W14.2', 594)],                         # a widget state put on it at 594 px from the top
       links={'Show QR code': 'ct-qr'}, later='ct-joined')
screen('ct-remove', 'User', copy='S09', drawer=('state', 'W13.1'), links={'dim': 'ct-sara', 'Keep it': 'ct-sara'})
```

- `swap=[(state, top[, height to clear[, left]])]`: what lies in that band is removed first. `left` is the state's x offset (16 by default). At a custom `left` other than 0 or 16, the state keeps its width and must fit on the screen; only elements inside its horizontal bounds are cleared. With `left` 0, the band spans the full screen width, so a footer bar is removed too. At the default `left`, a card drawn wider than the screen is narrowed: rows that run past the edge move left together, wide fields shrink, texts rewrap.
- `scroll=110`: the copy as if the page had scrolled 110 px, for a state that needs more room than the page has below it. What lies between the header and the footer (the full-width bars at the screen's top and bottom) moves up by that many px; the header and footer stay as drawn. Excalidraw has no clip: a box cut by that band is cropped to it, and anything else it cuts or that leaves it is dropped, with its clickable. The scroll comes before `swap`, so a swap's `top` is measured on the scrolled page: `copy='S27', scroll=110, swap=[('W64.2', 538, 0, 0)]` opens a group folded at 648 px. Only on a copy.
- `repl={'Ana': 'Ben'}` swaps story data in every copied text.
- Clickables are found in the copy: buttons by label, underlined links, list rows (`row:<first text>`), icons (`back`, `⋮`, `search`, `+`, `send`, `close`, `fold`), tabs by their label (two or more icons on one line, each with a short label beside it). Anything else visible: `'text:Lina Bennani'`.
- A screen with a bottom state loses its footer: don't link `search` there.

## Header

| Value | Draws |
| -- | -- |
| `('home', title)` | the title, centred (the tab pages) |
| `('back', title)` / `('back', title, True)` | back arrow and title; `True` adds ⋮ |
| `('icons', title)` | bell, title, contact icon, ⋮ |

## Footer

`('tabs', 'Tasks')` (the story's tabs, the named one in black, + on the right), `'chat'` (message line and send), `'single'` (search), `'single.action'` (search and +), `('bar', rows)` (a card replacing the footer, such as a paused chat), or `None`.

The tabs are declared once in the story, in order, each with its label and a lucide icon already on the board:

```python
TABS = [('Projects', 'folder'), ('Tasks', 'list-checks')]
screen('tasks', 'User', ('home', 'Tasks'), ('tabs', 'Tasks'), links={'Projects': 'projects', '+': 'new-task'})
```

Each tab is clickable by its label (`'Projects'`), on a typed footer as on a copied screen.

## Blocks

| Block | Draws | Clickable name |
| -- | -- | -- |
| `('label', s)` | small gray section title | – |
| `('text', s[, size, color])` | plain interface text | – |
| `('status', s)` | the chat's gray sentence after an action | – |
| `('fold', s)` | a folded group with a chevron | `fold` |
| `('row', name, sub)` | a white list row with an avatar | `row:<name>` |
| `('chat', rows)` | rows with no card around them (bubbles) | its buttons and links |
| `('card', rows)` | a gray card in a chat | its buttons and links |
| `('white', rows[, name])` | a white card on a page; `name` makes the whole card clickable | `card:<name>`, its buttons |
| `('state', 'W53.1'[, {old: new}])` | the card of that widget state, copied from the wireframe; the dict swaps story data | its buttons and links, by label |
| `('gap', n)` | n px of space | – |

`rows` use the wireframe card rows: `('h', s)`, `('sub', s)`, `('p', s[, color])`, `('ai', s)`, `('me', s)`, `('field', label, value[, placeholder])`, `('select', …)`, `('chips', [(s, selected)])`, `('radio', [(s, selected)])`, `('toggle', label, hint, on)`, `('person', name, sub)`, `('path', [(name, 'on'|'off')])`, `('qr', s)`, `('link', s)`, `('buttons', secondary, primary)`, `('menu', items)`.

`drawer=rows` opens a drawer over the dimmed page (the dim is clickable as `dim`: link it to the page, to close). `menu=items` opens the ⋮ menu (`'-'` is a divider).

## How links are drawn

One clickable, one linked element: a button's label is bound to its box and the box carries the link; an icon or a text link carries its own; a row, a whole card, a tab (icon and label) or a fold gets one invisible hit area over it, placed above its texts and below anything linked inside it (a button in a card keeps its own link). The build stops if `link_check` finds a fault.

## Clickable names

Buttons and links by their label (`'Accept intro'`). Header and footer: `back`, `⋮`, `bell`, `contact`, `search`, `send`, `+`, the tabs by their label, `dim`, `later`. When a label appears twice on a screen, the second is `'Decline#2'`. With a drawer open, the drawer's controls keep their names and the page's become `under:<name>`, not clickable.

The script stops if a link names a clickable or a screen that doesn't exist, and prints what the screen has.
