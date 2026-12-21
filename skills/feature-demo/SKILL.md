---
name: feature-demo
description: Draw the demo of one feature on a conception board in Excalidraw+ — full screens in the order of the user story, built only from the validated wireframe and referencing its elements by label. Use when the user asks for the demo of a feature, or to tell the user story with full screens. One demo per feature. Not for designing new widgets or screens (feature-wireframe).
---

# Feature demo

Draw the demo of **one** feature. It tells the story with full screens; the widgets and archetypes remain the source of truth.

## 1. Gather

- Read section 3 (Demo) and section 5 of the conception board standard (`${CLAUDE_SKILL_DIR}/../board-tools/STANDARD.md`). It holds the rules; they win over this file.
- Follow `${CLAUDE_SKILL_DIR}/../excalidraw-skill/references/conception-board.md` for every step on the board.
- Read the project's spec (standard section 9): the use cases in `Grammar.md`, the user roles and their writing styles in `Avatars/`; and the feature's wireframe on the board. The wireframe isn't validated: say so, and ask whether to continue.
- Read the board's rules file, if there is one (`<Board> rules.md` beside the board, standard section 9): the project's own rules. They win over the standard and this file.

## 2. The story, in the chat

Read [examples/good.md](examples/good.md) and [examples/refused.md](examples/refused.md) first.

- One line per screen, in order: the number, the user role, what they do, the elements by label and state, the use case, and what changes on the next screen.
- Every use case of the feature appears at least once, the refusals and errors included. One that can't be told with the wireframe is a numbered question.
- The data of the story is one coherent case: the same names and dates from the first screen to the last.

Wait for the confirmation of the story.

## 3. Draw

- Full screens, left to right, at the size of the layout, in the demo area of the feature. The layout is repeated as needed.
- Copy each widget and archetype from the wireframe, in the state of the story. Only its data changes.
- Under each screen, in Hand-drawn: its number, what happens, and the labels it references.
- An element missing from the wireframe is never drawn here: it is a question for `feature-wireframe`.
