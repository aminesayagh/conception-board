# Good example (`proposed`: invented, not validated by the user)

Never reuse it in a real project. Feature: Loans. 6 use cases, 2 screens, 2 tables read.

| # | Check | Where | Found |
| -- | -- | -- | -- |
| 1 | C1 | UC-04 *cancel* a request | No screen has it |
| 2 | C4 | `request-card`, "Number of extensions" | No field in `loans` or `loan_requests` |
| 3 | C7 | "Extension" on `request-card`, *request* in the spec file, `loan_requests` in the data | Two names |
| 4 | C6 | `loan_requests.status` `canceled` | On no screen. Probably linked to 1 |
| 5 | C8 | `button.danger` on `loan-card` | Not in the components list |

No difference: C2, C3, C5, C9, C11, C12.

Not checked: C10, there is no demo yet.

What should be fixed?

## Why it is good

* Each difference says where, and what each side has.
* It doesn't say which side is right, and fixes nothing.
* What wasn't checked is said.
