# Good example (`proposed`: invented, not validated by the user)

Never reuse its components in a real project.

## First list

| Component | Variations | Needed by |
| -- | -- | -- |
| `button` | `button.primary`, `button.secondary` | UC-05 *approve*, UC-06 *decline* a request |
| `date-field` | `date-field.empty`, `date-field.filled`, `date-field.error` | UC-01, `return date` |
| `tag` | `tag.pending`, `tag.approved`, `tag.declined` | UC-04, `status` of a request |

| Text size | Use |
| -- | -- |
| 24 | Screen heading |
| 16 | Body, fields, buttons |
| 12 | Help under a field |

## Sync, after the wireframe of Loans

| | Component | Where |
| -- | -- | -- |
| **Added** | `button.danger` | Screen Loan, on *Cancel loan* |
| **No longer used** | `tag.declined` | – |
| **Text size** | 14, used and not listed | Screen Loan, the dates |

Questions: 1. Is `button.danger` a new variation, or should *Cancel loan* be `button.secondary`? 2. Remove `tag.declined`, or is a screen missing? 3. Is 14 a new size, or 16?

## Why it is good

* Each component has the use case that needs it.
* The sync reports and asks: `tag.declined` unused may mean a missing screen.
