# Good example (`proposed`: invented, not validated by the user)

Never reuse its values in a real project.

## Screen sizes

| Size | Needed by |
| -- | -- |
| Desktop 1280 × 800 | Librarian, "works alone at the desk" |
| Phone 390 × 844 | Reader, who checks a loan away from the library |

## Layout

| Size | Columns | Gutter | Margin |
| -- | -- | -- | -- |
| Desktop | 12 | 24 | 32 |
| Phone | 4 | 16 | 16 |

* **Padding:** 8 inside a component, 16 inside a box, 32 between boxes.
* **Distribution:** desktop: sidebar (2 columns), body (10 columns) with a header and content. Phone: header, content, and the sidebar becomes a bottom bar.
* **Navigation:** from everywhere: loans, requests. From a loan: its requests, and back. From a request: its loan.

Question: Q1. The object *reader* is reached from nowhere. Does the librarian open a reader from a loan?

## Why it is good

* Each size has the role that needs it.
* The names are the objects of the grammar.
* What is missing is a question, not an invented screen.
