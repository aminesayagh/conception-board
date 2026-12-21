# Screen frame: header, footer, menu, drawer

The rules of the frame around every phone screen of a conception board. Shared by `feature-wireframe`, `board-layout` and `wireframe-review`. They come from the user's two goals for the experience (set on 2026-12-16):

1. **Simplicity:** the person does more with fewer pages and less navigation.
2. **Consistency:** the same thing always sits in the same place, so the person learns the app fast by repetition.

The generic version of each pattern is drawn once, in the Layout part of the board ("Header and footer", "Drawer"), with placeholder text ("Title", "Record"). A screen uses it and is labeled with its name (green).

The conception board standard (`${CLAUDE_SKILL_DIR}/../board-tools/STANDARD.md`) wins over this file where they differ. Two of its rules are known to differ on boards made in December 2026: elbowed arrows were used to route under screens, and the invitation ring is round. Both are reported by `wireframe-review` until the user settles them.

## Header (64 high)

| Name | When | Left | Centre | Right |
| -- | -- | -- | -- | -- |
| `header.list` | every list page, the home pages (Spaces, Goals) included | the bell (notifications) | the page title | the contacts icon (opens Contacts), then ⋮ |
| `header.single` | a record page | back arrow, then the **record's name** ("Blue Heron", not "Contact") | — | ⋮ |
| `header.logo` | the screens before signing in | logo | — | — |

- **A record page has a back arrow and the record's name on the left, ⋮ on the right; it is never drawn as a list page** (title in the centre). Set by the user on 2026-12-19, on the Manager's Space page.
- **Every list page uses `header.list`**, the home pages too: there is no other list header. Set by the user on 2026-12-20.
- **Exception: Contacts** (opened by the contacts icon) keeps a back arrow (`header.single`), since it has no home tabs to go back with. Set by the user on 2026-12-20.
- **The Manager's pages have no contacts icon:** a Manager manages Spaces, not contacts. Their `header.list` keeps the bell and ⋮ (their profile). Set by the user on 2026-12-21.
- **A Visitor's Space chat keeps its back arrow** (`header.single`), to the Visitor's home: the list of their Spaces, with `header.list` (bell, title, ⋮ = their profile; no contacts icon) and no footer tabs, since a Visitor has no goals until they become a Member. A Visitor can scan the QR of another Space, find it listed, and connect there. Set by the user on 2026-12-21.
- **The contacts icon opens Contacts; your profile and Settings are items of the ⋮ menu** of the home pages, never a card on the page. Set by the user on 2026-12-20.
- A list page's create action (+) is in the footer, on the right, never in the header.
- ⋮ shows only when the page has something in its menu.
- The record's name is in the header, so the content doesn't repeat it as a heading.

## Footer (72 high on a screen, 64 in the Layout samples)

**Search is always on the left. An action is always on the right.**

**Manager screens have no search:** their footer keeps only the action, on the right (+ to create a Space, + to add an event). Set by the user on 2026-12-19.

The same holds everywhere, not only in the footer: **the next action is always the right-most button** (action bars before signing in, drawers, cards), with the secondary choice just to its left. Set by the user on 2026-12-16.

**Exception: the sign-in screens** (S04 Sign in, S05 Waiting page, `action-bar.two`) keep their buttons stacked and aligned to the left, the main one on top. Set by the user on 2026-12-16.

| Name | When | Content |
| -- | -- | -- |
| `footer.list` | a list page, no action | the search line ("Describe your goal"), full width |
| `footer.list.action` | a list page with an action | the search line, then the action (a black + button) |
| `footer.single` | a record page, no action | only the search icon, on the left, so nobody thinks it searches the record |
| `footer.single.action` | a record page with an action | the search icon on the left, the action on the right |
| `footer.chat` | a chat (a Space or a goal) | the message line on the left, send on the right |
| `footer.tabs` | the two home pages (Spaces, Goals) | Spaces and Goals on the left (the current one in black), + on the right to start a new goal |

- **In this app, the search is the chat** (set by the user on 2026-12-18). "Describe your goal" opens the goal drawer, then a goal's chat. In a chat, the message line takes the place of the search, so `footer.chat` keeps "search on the left, action on the right".

- **A footer with only one action shows its label next to the icon** ("+ Create Space", "+ Add event"), never the icon alone. With a search beside it, the action stays an icon. Set by the user on 2026-12-19.
- The footer's button is the **next step of the workflow** (Continue, Yes, +). Nothing that leaves the workflow goes there.
- **The footer always shows what comes next.** When the next step needs input (a description, a choice), the footer's button opens a drawer that asks for it, step by step. Never leave that input as a form on the page: a person who sees only a Decline button doesn't notice that the next action is to write a description. Set by the user on 2026-12-16, on the received invitation (Accept opens a drawer: describe the inviter, then accept).
- Answering something (Accept / Decline an invitation, Yes / No to a request) is the workflow itself: both answers sit in the footer, the main one on the right.
- The screens before signing in keep the action bar (main action on top, second choice below).
- A slot that can't be used yet (an invitation waiting) shows a progress ring in the action's place.

## Menu (⋮ in the header)

- **Exits go in the menu**, never in the footer: remove, delete, leave.
- Also in the menu: actions on the page that aren't the next step (Add a circle, Manage circles). **Never a filter.**
- Draw the menu open as a compact overlay under ⋮, 180 wide, items 48 high, one arrow from each item that leads somewhere.

## Filter

- **A filter is never in the menu.** A list that can be filtered shows a small **Filter** button just before its first group (before "Today"), with the active filters listed on its right as chips.
- The button opens the filter options in a drawer ("Filter contacts"). With no active filter, the button stands alone.
- Set by the user on 2026-12-16, on S08 Contacts. The Map uses the same pattern (W34): its drawer lists the circles; tap one to filter the map, or Edit it.

## Drawer

- An action that needs no page of its own opens in a **drawer** from the bottom. The current page stays visible above it, so the person never leaves the record they are on.
- A drawer is only as tall as its content: grab handle, title, the fields, one button.
- **Its title is a verb and an object:** "Invite someone", "Add someone to Atlas alumni", "Create a circle", "Accept Hamza's invitation". Set by the user on 2026-12-16.
- **Editing opens a drawer** (contact details, recommendation, profile): the person stays on the record.
- **A confirmation before an exit is a drawer** (remove, delete, leave, decline). Its final button is black, the same for every exit, with "Keep it" as the text button on its left. Set by the user on 2026-12-16.
- A flow of several steps stays in the same drawer, with "Step 1 of 3" under the title.
- **Create and edit share one form:** empty to create, filled to edit ("Create a circle" / "Edit Atlas alumni", "Save changes"). Set by the user on 2026-12-16.
- **A drawer can be information only** (the invitation ring: who was invited, time left), with no button: the grab handle closes it. Set by the user on 2026-12-16.
- Only a real new object with many fields (Add a contact) gets its own page. A drawer that needs one sends the person there.

## Labels

- **One action, one label, everywhere.** The same action never has two wordings across screens and drawers: "Send invitation", never "Send an invitation" elsewhere. Set by the user on 2026-12-16.

## How to check

`python3 ${CLAUDE_SKILL_DIR}/../wireframe-review/scripts/screen-review.py board.excalidraw` reports what breaks these rules on every screen. It sees positions and labels only: the review of the flows is done by reading the board (see `wireframe-review`).
