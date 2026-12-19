# Good example of a plan (`proposed`: invented, not validated by the user)

Never reuse its screens or texts in a real project. Feature: Loans. Role: Librarian, direct voice, one sentence of context.

1. **Screens**

| Screen | Boxes | Use cases |
| -- | -- | -- |
| Requests | sidebar, header, content | UC-05, UC-06 |

2. **Archetypes and widgets**

| Element | States | Use cases |
| -- | -- | -- |
| archetype `sidebar` | default | exists, shared, not redrawn |
| archetype `header` | default | – |
| widget `request-card` | default, `request-card.declining`, `request-card.approved`, `request-card.declined` | UC-05, UC-06 |

3. **Components:** `button.primary`, `button.secondary`, `tag.pending`. Missing: `text-field.filled`, for the reason of UC-06.

4. **Coverage**

| Use case | Where |
| -- | -- |
| UC-05 *approve* a request | `request-card`, *Approve request* |
| UC-06 *decline* a request with a `reason` | `request-card`, *Decline request*, then `request-card.declining` |

5. **Interface text** (`request-card`)

| Element | Text |
| -- | -- |
| Heading | Review the request to extend the loan. |
| Context | The reader has an exam, and asks for 14 May instead of 12 May. |
| Actions | Approve request · Decline request |
| In `declining` | Give the reason. · Decline request · Cancel |

Q1. Can the librarian change a decision after `approved`? No use case says it.

## Why it is good

* Both dates are beside the decision.
* Each state has a use case. What no use case says is a question.
* The sidebar is referenced, not redrawn.
