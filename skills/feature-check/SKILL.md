---
name: feature-check
description: Compare the use cases, grammar, wireframe, demo, components and data of one feature, and the data drawn on the board with the schema the code's migrations build, and list what is missing or doesn't match. Reports only and fixes nothing. Use when the user asks to check, verify or compare a feature across its spec files and its board, or asks whether a feature is complete or ready. Not for judging the design or the text.
---

# Feature check

Compare all the levels of **one** feature. List the differences. **Fix nothing**, on the board or in the spec files.

## 1. Gather

- Read sections 3, 4, 5, 8 and 9 of the conception board standard (`${CLAUDE_SKILL_DIR}/../board-tools/STANDARD.md`). It holds the rules; they win over this file.
- Read `Grammar.md` of the project's spec: the feature's use cases and grammar table.
- Read the board (GET, see `${CLAUDE_SKILL_DIR}/../excalidraw-skill/references/excalidraw-plus.md`), run `python3 ${CLAUDE_SKILL_DIR}/../excalidraw-skill/scripts/board-report.py` on it, and render it: the report doesn't see what isn't labeled. Never write to the board.
- If the project's code has Alembic migrations, compare the board's data with them (C13):
  `python3 ${CLAUDE_SKILL_DIR}/scripts/data_code.py <board.excalidraw> [<other board>…] <migrations folder>`.
  It reads both and changes nothing. Keep the tables of the feature; a table on the board only is "not built yet", reported once, not as a difference. Types and value lists aren't compared (they live in the code), nor raw SQL (the script lists it).
- A level that doesn't exist yet is reported once ("no demo"), not as many differences.
- Read the board's rules file, if there is one (`<Board> rules.md` beside the board, standard section 9): the project's own rules. They win over the standard and this file.

## 2. Compare

| # | Check |
| -- | -- |
| C1 | A use case with no screen |
| C2 | An action on a screen with no use case |
| C3 | A use case that isn't in exactly one cell of the grammar table, or a cell with no use case |
| C4 | A field on a screen with no data behind it |
| C5 | An attribute of a use case on no screen, or in no table |
| C6 | A status value shown on a screen and missing from the data, or the reverse |
| C7 | A name that differs between `Grammar.md`, the screens and the data |
| C8 | A component or a text size missing from the components list, or listed and unused |
| C9 | A widget or an archetype without a label, or a label used for two different things |
| C10 | A use case missing from the demo, or an element of the demo missing from the wireframe |
| C11 | A color that isn't a label, or a wrong font |
| C12 | A table or field that breaks a data rule (give its number) |
| C13 | A table, field, key, `nullable` or `unique` that differs between the board's data and the schema the migrations build, or a field written twice on the board |

Go through the use cases one by one, then the screens one by one, then the tables one by one. Don't sample. Say what you couldn't check, and why.

## 3. Report

Read [examples/good.md](examples/good.md) and [examples/refused.md](examples/refused.md) first. In the chat:

- The differences, numbered, the most blocking first: the check, where (use case, label, table), what was found on each side. Not which side is right: that is the user's decision.
- The checks with no difference, in one line.
- What wasn't checked.

Then ask what to fix. Each accepted point goes to the skill of its level, or becomes an issue in the project tracker if it isn't done now.
