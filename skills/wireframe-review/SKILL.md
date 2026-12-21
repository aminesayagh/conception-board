---
name: wireframe-review
description: Review the wireframes of a conception board for the user's two goals, simplicity (more done with fewer pages and less navigation) and consistency (the same thing always in the same place), and for the screen-frame rules (header, footer, menu, drawer). A script checks every screen; Claude then reads the flows. Reports and proposes; fixes nothing until the user chooses. Use when the user asks to review, audit or check the experience, the simplicity, the consistency or the navigation of the wireframes. Not for comparing a feature with its spec (feature-check) or for the interface text (ux-microcopy-audit).
---

# Wireframe review

Review the screens of a board against the user's two goals. **Fix nothing** before the user chooses.

## 1. Gather

- Read `${CLAUDE_SKILL_DIR}/../feature-wireframe/references/screen-frame.md`: the goals and the rules.
- Read the board: the vault file for conception boards (since 2026-12-20, see the top of `excalidraw-skill`), or GET from Excalidraw+ for older boards (`${CLAUDE_SKILL_DIR}/../excalidraw-skill/references/excalidraw-plus.md`). If a preview is waiting for the user's OK, review the preview: say so.
- Run `python3 ${CLAUDE_SKILL_DIR}/../wireframe-review/scripts/screen-review.py board.excalidraw` and `board-tools` `layout_check.py board.excalidraw` (overflow, overlaps, notes in screens, arrows across cards), then render the board and look at it: the script sees positions and labels, not the flows.
- Read the board's rules file, if there is one (`<board>_rules.md` beside the board, standard section 9): the project's own rules. They win over the standard and this file.

## 2. Review

Go screen by screen, then flow by flow. Don't sample.

**Simplicity**

- A page that could be a drawer: the action needs no page of its own, and leaving the current record costs a step.
- The same action reached in two different ways (an inline block on one page, a drawer on another).
- A flow that leaves the page and comes back to finish.
- A page or state that nothing leads to, or a link that leads nowhere drawn (an icon with no destination).

**Consistency**

- The same pattern in two shapes: two list pages with different headers, two menus with different item sizes, a sheet and a drawer for the same idea.
- The same action with different labels ("Send invitation" / "Send an invitation"), or titles in different forms ("Invite someone", "Add to…", "New circle").
- Anything the script reports.

## 3. Report

In the chat, numbered, the ones that cost the person the most first. Each finding gives:

- the goal (**Simplicity** or **Consistency**),
- where (the screen title, or the state label),
- what is there now,
- the proposal, in one sentence.

Then what the script found that is only a rule to settle (not a fix), and what wasn't checked.

Ask which findings to fix now. Fix the chosen ones with `feature-wireframe` (preview on the local canvas, then save to the vault after the user's OK). Each finding not fixed now becomes an issue in the project tracker (Improvement, Deep focus): draft them with `board-tools` `issue_drafts.py --findings`.
