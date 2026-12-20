---
name: avatar-walkthrough
description: Tell the experience of a wireframe as one validated avatar, in the first person and screen by screen (what I see, understand, expect, hesitate about), then list the unclear points by element label. Runs in a separate agent that sees only the avatar and the screens, never the use cases. Use when the user asks what an avatar or a user role would see, understand or feel on a wireframe or demo, or asks for a walkthrough or a simulated user test.
---

# Avatar walkthrough

Run **one** walkthrough: one validated avatar, one wireframe. It is a simulation: it finds unclear screens, and doesn't replace a real user. Always say so.

## 1. Prepare

- Read section 6, and the review question of section 7, of the conception board standard (`${CLAUDE_SKILL_DIR}/../board-tools/STANDARD.md`).
- The avatar must be in its file of the project's spec, `Avatars/<Role>.md` (standard section 9), without any `proposed` mark, or validated in this conversation. Otherwise stop, and propose the `avatar` skill.
- The user names the board and the feature. Use its demo if there is one, otherwise its screens.
- Make the images, in a new folder of the scratchpad that holds nothing else:
  1. Read the board (GET, see `${CLAUDE_SKILL_DIR}/../excalidraw-skill/references/excalidraw-plus.md`).
  2. `python3 ${CLAUDE_SKILL_DIR}/../excalidraw-skill/scripts/board-report.py board.excalidraw --strip-labels clean.excalidraw`: a real user never sees the labels.
  3. Render one image per screen: `npx -y mcp-excalidraw-server render clean.excalidraw --out screen-1.png --scale 2`, with `--frame <id>` or `--ids <ids>`. Leave out the explanations around the screens.
  4. Look at each image: no label, no explanation, no use case number left. File names are only `screen-1.png`, `screen-2.png`…
- Keep `clean.excalidraw` and the board out of that folder.

## 2. Run the separate agent

Start **one fresh agent** (general-purpose, never a fork: a fork sees this conversation). Its prompt holds only:

- the avatar's block, copied;
- the goal in the avatar's own terms, in one sentence taken from the need. Not a use case, not the name of a button;
- the absolute paths of the images, in order;
- the instructions in [references/agent-prompt.md](references/agent-prompt.md), copied.

Never add the use cases, the grammar, the writing style, the project's name, or what you think of the screens. When the agent answers, check that it read only the images. If it read anything else, say so and run it again.

## 3. Report

Read [examples/good.md](examples/good.md) and [examples/refused.md](examples/refused.md) first. In the chat:

1. **The story**, as the agent told it. Don't improve it.
2. **The points**, numbered: screen, label of the element (found on the board by you, the agent doesn't know it), what was unclear, and its kind: confusing word, unclear action, missing context.
3. **Understood differently:** now compare with the use cases. Where the avatar understood something else than what the use case says, add it.
4. One sentence: it is a simulation.

Propose no redesign. Ask which points to fix. Nothing is drawn or saved: an accepted point goes to `feature-wireframe`, or becomes an issue in the project tracker.
