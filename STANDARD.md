# Conception board standard

What every project's Excalidraw board must contain, so that the conception is designed and communicated to the technical team with the least effort and good quality.

A board describes the experience the use cases ask for, and serves it to developers as wireframes. The skills of this plugin read the sections named below; where a skill and this file differ, this file wins.

## 1. Parts of a board

| Part | What it shows |
| -- | -- |
| **Components** | Every component used in the wireframes, with its variations, and the text sizes |
| **Layout** | The grids, the padding, the distribution of content, and the navigation across business objects |
| **Use cases** | The business workflows, step by step, as wireframes. Contains the widgets and the archetypes |
| **Demo** | Under the board: the clickable demo of the whole delivery, made from the wireframes (section 3) |
| **Data structure** | The data that serves all the screens |

Components come first, then layout, then use cases. The data structure is developed in parallel with the use cases, one feature at a time.

## 2. Layout

The layout is explained by drawing.

* Show the different layout grids, the padding, and how content is distributed.
* Show how navigation across business objects is managed.
* Describe the screen sizes the app supports (phone, tablet, laptop… depending on the app), each with its own grid system.
* Draw the page grid once, here, to describe how content is distributed. Don't repeat it on the use case screens.

## 3. Use cases

This part explains a business workflow as a series of experiences, with the app screens wireframed according to the layout rules.

* It is one global frame: a box that groups feature boxes. A feature develops several use cases: authentication, for example.
* Features can use different archetypes, which use different widgets, all composed on the same screen.
* A widget or an archetype doesn't have to be inside the box of the feature that uses it. It can have its own box outside, and be referenced by several features.
* Everything is a box inside another box. There is no generic grouping: choose the one that best explains the expected user story.
* Don't repeat a wireframe. A sidebar, for example, is not redrawn on every screen.
* Draw a screen once as boxes, then link each box to all its possible variations. A common screen is 3 boxes: a sidebar, and a body with a header and content.

**Screen → 0..n archetypes → 0..n widgets**

| Box | Content |
| -- | -- |
| **Widgets** | Complex components that have several variations, depending on the state |
| **Archetypes** | Compositions of widgets and components that make up a common screen, such as a header or a sidebar. Their behavior changes with the state |
| **Demo** | One section under the board, for the whole delivery. Full screens only, exactly what the person sees: no labels, no widget boxes, no notes. One row per feature, in the order a person meets them. A small gray number above each screen (D01…) to talk about it. Every clickable element leads to the screen it opens, so a business owner clicks through the whole navigation in view mode. Every screen is copied from the wireframe, never drawn by hand |

The demo is the exception to the no-repeat rule. The layout is repeated as needed: 20 screens can each have their own sidebar. It gives the reader space to visualize the experience, without confusing it with the source of truth, which is the widgets and archetypes designed before it.

## 4. Components

* List every component used in the wireframes, with its variations.
* List the text sizes needed for development.
* The purpose: developers know what to prepare before starting development.
* Claude keeps this list in sync with the wireframes, at every change.

## 5. Drawing style

* Wireframes use only black, white and levels of gray.
* Text inside a wireframe uses **Comic Shanns**.
* Text of the board, and explanations outside the wireframes, use **Hand-drawn**.

### Reference labels

Every element of the wireframes has a label, so it can be referenced everywhere on the screens. Labels are the only color on the wireframes.

| Element | Color | Label |
| -- | -- | -- |
| Component | Blue | `name.variant` |
| Widget | Orange | `name.state`. The default state is not written |
| Archetype | Green | `name.state`, such as a header or a sidebar. The default state is not written |

A label is at the bottom left of the element, with 60% opacity, in the Hand-drawn font. Where a widget is explained, its components are labeled. Where it is used, only the widget is labeled.

## 6. Interface

* **Use the fewest elements that let the user act confidently.** Remove an element if the user can still identify the object, make the decision, and understand the result. A visible due date earns its place if removing it forces the user to open another screen.
* **Present one decision at a time in a guided flow, make it clear, and label each valid outcome.** Keep each valid outcome available. On a workspace or board, reveal the relevant actions when the user selects an object. On a request, *Approve* and *Decline* record different decisions. *Cancel* leaves the request pending. All three can belong on a simple screen if the user can predict what each will do.
* **Keep the evidence beside the decision.** If two values must be compared, show them together. For a rescheduling request, place the current date and proposed date beside the approval controls.

### Six rules from Rosenberg's method

These are paraphrases, based on Rosenberg's published explanation and the book's companion exercises.

| Rule | How to apply it in a wireframe | Source |
| -- | -- | -- |
| **1. Define the objects, actions, and attributes before drawing screens.** | Write the task in the user's language. In "The owner reschedules a milestone," the milestone is the object, *reschedule* is the action, and the date is the attribute that changes. Use that relationship to decide what belongs on screen. | IxDF |
| **2. Give each concept a consistent name and each action a precise verb.** | Rosenberg's example is a form that said *Enter a PIN* when the user needed to create one. The wrong verb sent him looking for an existing PIN. *Create a PIN* tells users to choose a new value. If users work with a *mission*, use *mission* in navigation, forms, and feedback. Give different outcomes different verbs, such as *Save draft* and *Publish*. When reviewing a label, ask what the user will assume they already need to have or know. | IxDF |
| **3. Make shared actions behave predictably across objects.** | Use the grammar table (section 9). If both a mission and a milestone support *Reschedule*, check that the interaction works the same way for both, with the same date-selection and confirmation behavior. Investigate each exception and keep those the domain requires. Rosenberg calls this quality symmetry in the grammar. | IxDF |
| **4. Choose controls whose appearance predicts their behavior.** | A date picker lets the user choose a date. An *Approve request* button commits a decision. If the user must open a control to discover whether it selects a value, reveals settings, or immediately performs an action, revise it. | IxDF |
| **5. Make it clear which object an action affects.** | Place *Reschedule* on the milestone row or show it when that milestone is selected. The user should be able to identify the affected milestone before activating the control. A row action applies to one item. A selection toolbar applies to the selected items and shows how many are selected. Rosenberg illustrates this relationship with a drawing tool that exposes color settings for the selected shape. | IxDF |
| **6. Simplify the complete task flow.** | Walk through a real task from start to finish. Look for screens that make the user find the same object again, remember a value from the previous step, repeat a choice, or click through to the real action. | Rosenberg, *UX Magic* |

## 7. Writing in the interface

* **Define the project vocabulary once, and one writing style by user role.** The vocabulary is the objects and actions of the grammar tables (section 9): keep the same names for shared objects and actions across roles. For each role, use the questionnaire (section 9) to choose the terminology, information order, familiarity, voice, level of detail, and language.
* **On a screen shared by several roles, write for the role that knows least.** For example, if one role answers Q1 A and the other Q1 C, the shared screen uses everyday language.
* **Write an action label as the action, then the object.** *Delete draft* instead of *OK*, *Send feedback* instead of *Submit*, *Approve request* instead of *Yes*. The action and the object are the names in the grammar table. *Cancel* stays a single word, because it leaves everything as it was.
* **Give context at the point of action.** A field hint tells the user what value to provide. A confirmation identifies what will change. A result message tells the user what happened. Each piece of copy has a specific job.
* **Use the vocabulary of the people doing the work.** A term such as *milestone* belongs in an interface for people who use it. Describe a system constraint when it changes what the user can do, and express it in actionable terms. For example, "Choose an end date on or after the start date."
* **Keep the words that change understanding.** Remove filler and repeated headings. Keep the object, consequence, or qualifier when it matters. *Delete draft* is two words longer than *OK* only in appearance of complexity: the user can predict what the button does.

> A useful review question for every wireframe is **"Can the user tell what they're acting on, what they can do, and what will happen, using only what's on this screen?"**

## 8. Data structure

**Drawing**

* D1. A small concept map sits beside the tables: business objects only, in singular, with no fields.
* D2. On the concept map, an arrow can carry a verb. `is` links an object to its kinds.
* D3. A table is a plain text block without a box: its name on the first line, then one field per line, starting with `-`.
* D4. An arrow goes from the table that holds the key to the table it points to. Not every key needs one: leave out an arrow that makes the schema hard to read without showing an essential link.
* D5. Everything is black, hand-drawn, in one text size (20).

**Table names**

* D6. English, `snake_case`, plural.
* D7. A child or link table takes the parent's name in singular, then its own in plural: `<parent>_<children>`.

**Keys**

* D8. `id: PK` comes first on every table, except link tables.
* D9. `uuid` (v7) is the public identifier. Not every table has one.
* D10. A foreign key is written `<name>_id #`. The target is added only when the name doesn't say it: `<role>_id (#<target>)`.
* D11. A foreign key can be named after the role it plays, instead of its table.

**Field names**

* D14. A planned and an actual moment are a pair: `<moment>_expected`, `<moment>_real`.

**Types**

* D17. A closed list of values is a `smallint`, never text. A status, a type and a role are closed lists. A list of kinds is named `type`, never `kind`.
* D18. For a status, `0` is the start, positive values move forward, and negative values leave the path.
* D19. Any other list starts at `1`. The exception is a list where the sign is the meaning (increase or decrease): `1` and `-1`.
* D20. Values are `snake_case`, and read as a state or a thing.
* D21. A short list is written under its field. A status, and any longer or shared list, is a separate block named `table.field`. A status block is not linked to its table by an arrow. A complex status can have a state machine drawn for it.
* D22. The type is written when it isn't obvious. Plain text usually has none. Every date or time is typed `date`: the exact type is an SQL decision, not a board decision.
* D23. `jsonb` is for data with free content. Its keys are listed under it when they're known. `smallint[]` is for several values of a closed list.
* D24. `unique` and `nullable` are written after the field. A condition is in parentheses: `<field> (<condition>)`.

Numbers D12, D13, D15 and D16 were removed on purpose.

## 9. Spec files

Every new project starts with its spec: Markdown files in the project's folder of a notes vault (an Obsidian vault, for example, with one folder per project such as `Projects/<YY-MM Name>/`). The conception board comes after them.

| File | What it contains |
| -- | -- |
| `Index.md` | The entry point: one or two lines on what the project is, then links only: each avatar, `Grammar.md`, the board, the repository. Nothing is copied into it. Update it when an avatar, `Grammar.md` or the board is created |
| `Avatars/<Role>.md` | One file per user role: its avatar, and its writing style in a `## Writing style` section. The file name is the role, and the folder is the list of roles: there is no separate list |
| `Grammar.md` | Every use case, grouped by feature, and the grammar table of each feature, in one file |

The board (the wireframes, the components, the layout and the data) is drawn after these files, in the same folder, as `Wireframing.excalidraw` by default (older boards are on Excalidraw+), and `Index.md` links it.

### File names

* A file of the vault is named like a title: a capital first letter, spaces between words, the rest lowercase except names. No underscores and no dashes between words.
* A version goes at the end of the name: `Wireframing v1.excalidraw`.
* Examples: `Index.md`, `Grammar.md`, `Wireframing.excalidraw`, `Wireframing rules.md`.

### Rules files

* Any conception file (a board, a spec file…) can have a rules file beside it, in the same folder, named after it: `<File> rules.md`. For example, `Wireframing.excalidraw` goes with `Wireframing rules.md`.
* It holds the project's own rules for that file: the ones this standard and the skills don't cover.
* A skill that writes, draws, builds or reviews a file reads its rules file first, if there is one, and follows it. The project's rules win over this standard and over the skills.
* When the user decides a rule that fits only one project, it goes in that project's rules file, never in a skill or in this standard.

### Open questions

* A question about a file is a margin comment of the Obsidian plugin Document Comments, never a section of the file.
* Each comment is anchored on the exact words it is about, and numbered Q1, Q2…
* The user answers in the comment's thread.
* Claude reads the answers from the threads, applies each one to the file, replies in the thread with what changed, and marks the thread resolved.
* A question with no answer stays open.
* The helper is `board-tools/scripts/doc_comment.py`: `list` shows the open threads, `add` asks a question, `reply --resolve` closes one.

### User roles

* A user role is a user type. Each one has its file in `Avatars/`.
* Each user role has one avatar and one writing style, set by the questionnaire.

#### Writing-style questionnaire

One questionnaire for every project, completed once per user role. Claude proposes the answers from the avatar, marked `proposed`, until the user confirms them.

Choose one answer per question. For Q2, choose up to two, the most important first. The answers to Q2 and Q3 are the role's default: a use case can override them.

| # | Question | Options |
| -- | -- | -- |
| **Q1** | How familiar is this role with the vocabulary of the work? | **A.** New to the domain · **B.** Knows everyday terms, needs help with specialist terms · **C.** Fluent in specialist terms |
| **Q2** | What does this person most need to know when deciding what to do? | **A.** What to do next · **B.** What changed · **C.** What requires a decision and why · **D.** What someone else needs from them |
| **Q3** | How often does this person perform the task? | **A.** First time or rarely · **B.** Occasionally · **C.** Frequently |
| **Q4** | Which voice feels natural for this audience? | **A.** Direct: "Review the request." · **B.** Conversational: "Ready to review the request?" · **C.** Formal: "The request is ready for your review." |
| **Q5** | How much supporting detail should be visible by default? | **A.** Essentials only · **B.** Essentials plus one sentence of context · **C.** A short summary with details available on demand |
| **Q6** | Which language, and which form of address? | The language or languages. Where the language has several forms of address, such as French: **A.** *tu* · **B.** *vous* |

How the answers set the style:

| Answer | Writing decision |
| -- | -- |
| **Q1 Vocabulary** | **A:** use everyday language and explain required domain terms on first use. **B:** keep familiar terms and explain specialist ones where needed. **C:** use established domain vocabulary directly |
| **Q2 Information order** | Lead with the next action, the change, the decision and its reason, or the request from another person. The second choice is the supporting context |
| **Q3 Task familiarity** | **A:** state the next step and what completing it does. **B:** add a short cue where the workflow may be unfamiliar. **C:** use compact labels and show changed or exceptional conditions |
| **Q4 Voice** | Apply the voice to headings, guidance and messages. Keep action labels precise in all three voices, such as *Approve request* or *Send feedback* |
| **Q5 Detail** | Use the level for supporting copy. At every level, keep the context needed to act, and always show a consequence that changes the decision before the user acts |
| **Q6 Language** | Use the same language and form of address everywhere for this role |

Treat each answer as a separate instruction, never as a score. A useful combination such as expert vocabulary with first-time guidance stays possible.

Example, for a librarian who answers Q1 C, Q2 C then B, Q3 C, Q4 A, Q5 B, Q6 English:

> Write for a librarian who often reviews requests. Use library terms and a direct voice. Lead with the decision to make, then explain what changed in one sentence. Use compact labels.

| Element | Interface copy |
| -- | -- |
| Heading | **Review the request to extend the loan.** |
| Context | The reader asks for 14 May instead of 12 May, because of an exam. |
| Actions | **Approve request** · **Decline request** |

### Use cases

The use cases are in `Grammar.md`, each feature followed by its grammar table.

* Group the use cases by feature, not by milestone. A feature has multiple use cases.
* Features are linked in a workflow of user experience. For example, authentication comes before billing management, and before profile management.
* A use case has no more than a single interaction: one object and one action.
* The use cases define the screens, never the reverse. The same role, action and object is one use case, however many screens lead to it, and its phrase names no place on the screen (panel, tab, menu, button). A gesture that only arranges the screen (fold, scroll, hover) is not a use case, and neither is a phrase that only describes how something is shown (in a table, grouped by…, one per line): the look belongs to the wireframe and the design.
* In every use case phrase, highlight the **object**, the **action** and the **attribute**. Attributes are only highlighted here: they are presented on Excalidraw.

### Grammar

Every feature has its grammar table:

* a row for each object;
* a column for each action;
* each cell says whether the interaction between that object and that action exists or not.

A cell can be empty. The goal is fewer objects, fewer actions and fewer empty cells, to reduce the cognitive load, as the *UX Magic* book says.

### From the spec files to the board

* On Excalidraw, two processes run in parallel: the interaction design, as wireframes, and the data conception.
* They are linked by sprints. A sprint is one feature: its use cases and grammar are ready in `Grammar.md`, then its wireframes and its data are drawn together.
* The shared components and the layout come before the first sprint.
