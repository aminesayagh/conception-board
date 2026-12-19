# Good example of a story (`proposed`: invented, not validated by the user)

Never reuse it in a real project. Feature: Loans. The case: a loan due on 12 May, and a reader who asks for 14 May.

| # | Role | What they do | Elements | Use case | Then |
| -- | -- | -- | -- | -- | -- |
| 1 | Reader | Creates a request to extend the loan | `header`, `loan-card`, `request-form` | UC-03 | The request is `pending` |
| 2 | Librarian | Sees the request, with both dates | `sidebar`, `header`, `request-card` | – | Two choices |
| 3 | Librarian | Approves the request | `request-card.approved` | UC-05 | The loan is due on 14 May |
| 4 | Reader | Sees the new date | `loan-card` | – | End |
| 5 | Librarian | Other path from 2: declines, with the reason | `request-card.declining` | UC-06 | The request is `declined` |
| 6 | Reader | Sees the reason | `loan-card` | – | The loan stays due on 12 May |

Q1. UC-04 (cancel a request): no widget has a *Cancel request* action. Is it missing from the wireframe?

## Why it is good

* One case, the same dates everywhere.
* The refusal is told too.
* The missing element is asked, not drawn.
