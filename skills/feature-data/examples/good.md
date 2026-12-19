# Good example of a plan (`proposed`: invented, not validated by the user)

Never reuse its tables in a real project. Feature: Loans.

1. **Concept map:** reader → loan (*takes*), loan → request (*has*)

2. **Tables**

```
loans (new)
- id: PK
- uuid
- reader_id #
- status: smallint
- start_expected: date
- start_real: date nullable
- return_expected: date
- return_real: date nullable

loan_requests (new)
- id: PK
- loan_id #
- status: smallint
- return_expected: date
- reason_decline nullable (status = declined)
```

3. **Closed lists**

```
loans.status
0: pending
1: open
2: returned
-1: canceled

loan_requests.status
0: pending
1: approved
-1: declined
-2: canceled
```

4. **State machines:** none. Both statuses have a single path.

5. **Coverage**

| Attribute | Field |
| -- | -- |
| `return date` of a loan (UC-01) | `loans.return_expected` |
| `start date` of a loan (UC-02) | `loans.start_expected` |
| `status` of a request (UC-04) | `loan_requests.status` |
| `reason` (UC-06) | `loan_requests.reason_decline` |

6. **Objects:** *request* is `loan_requests` (D7, child of a loan). *reader* exists already.

Q1. `start_real` and `return_real` are in no use case. They come from the pair rule (D14). Keep them?

## Why it is good

* Each field comes from a use case, or is asked.
* A planned and an actual moment are a pair (D14). Negative values leave the path (D18).
