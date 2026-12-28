---
name: feature-data
description: Prepare, in the chat, a proposal of the data of one feature — concept map, tables, status blocks, state machines — from the objects of its grammar and the attributes of its use cases, following the data rules of the Conception board standard, for the user to write themselves; and review what the user wrote. Never writes or draws the data structure. Use when the user asks for the data, data structure, tables, schema or data conception of a feature. One feature (sprint) at a time. Not for SQL or migrations, or for checking a written schema against the use cases (db-review).
---

# Feature data

Prepare the data of **one** feature, in parallel with its wireframe. It serves the screens of the feature.

**The data structure is always the user's work: they write and draw it themselves.** Never write it on the board, in the spec files or in any file, never draw it, and never update it, even when it seems faster. Propose in the chat, and review what the user wrote when they ask.

## 1. Gather

- Read sections 1 and 8 of the conception board standard (`${CLAUDE_SKILL_DIR}/../board-tools/STANDARD.md`). It holds the data rules, numbered D1 and up; some numbers were removed on purpose. It wins over this file.
- Follow `${CLAUDE_SKILL_DIR}/../excalidraw-skill/references/conception-board.md` for every step on the board.
- Read `Grammar.md` of the project's spec (standard section 9): the feature's grammar table (objects) and use cases (attributes, statuses).
- Read the board: the project's existing tables, which are kept, and the feature's wireframe if it is there.
- Read the board's rules file, if there is one (`<Board> rules.md` beside the board, standard section 9): the project's own rules. They win over the standard and this file.

## 2. Plan, in the chat

Read [examples/good.md](examples/good.md) and [examples/refused.md](examples/refused.md) first.

1. **Concept map:** the business objects, and the verbs on the arrows.
2. **Tables:** as text, as they will be drawn. Mark `new`, or `changed` with the fields added to an existing table.
3. **Closed lists:** each status, type and role with its values.
4. **State machines:** only for a complex status.
5. **Coverage:** each attribute of the use cases, with its field. An attribute with no field, or a field that no use case and no screen needs, is a numbered question. Keys and link tables need no use case.
6. **Objects:** an object of the grammar with no table (or the reverse) is explained or asked.

Check each table against the data rules, and name the rule when a choice isn't obvious. Then wait for the confirmation of the tables.

**No information stored twice.** Before proposing, check every field: if its value can be computed from other fields (a flag that repeats "this key is null", a `board_id` reachable through the user, a status that follows from a date), remove it. When a field looks derived but holds a real decision, say why in one line instead of keeping it silently.

**JSON is a valid model.** When a group of values is read and written together, varies in shape, or must travel as a document (an export, a local copy in the browser), propose a `jsonb` field with its shape, instead of a child table. Keep a table when rows are queried, counted or linked one by one.

## 3. The user writes it

- Give the confirmed plan in the chat as text the user can copy. They write and draw it on the board.
- When they ask for a review: read the board, compare it with the plan, the use cases and the data rules, and report each difference in the chat. Never correct the board yourself.

## 4. After

Open questions are margin comments on the words they concern in `Grammar.md` (standard section 9), added with `board-tools` `doc_comment.py`. Don't write SQL, and don't change the wireframe: a mismatch is reported.

Once the user has turned the data into a schema (SQL, migrations or ORM models), the next step is `db-review`: it checks, read-only, whether that schema can serve the feature's use cases at the expected load.
