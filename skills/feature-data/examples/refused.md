# Refused example (`proposed`: invented, not validated by the user)

```
LoanRequest
- id: PK
- loan: string
- status: text ("APPROVED", "isDeclined")
- kind: smallint
- createdBy: varchar(255)
- expected_date: timestamptz
- meta: jsonb
- score: float
```

| Line | Reason |
| -- | -- |
| `LoanRequest` | Tables are English, `snake_case`, plural, with the parent in singular: `loan_requests` (D6, D7) |
| `loan: string` | A foreign key is `loan_id #` (D10) |
| `status: text` | A closed list is a `smallint` (D17), in a block named `loan_requests.status` (D21) |
| `"APPROVED"`, `"isDeclined"` | Values are `snake_case` and read as a state (D20) |
| `kind` | The list is named `type`, never `kind` (D17) |
| `varchar(255)`, `timestamptz` | The exact type is an SQL decision (D22) |
| `expected_date` | A moment is `<moment>_expected` (D14) |
| `meta: jsonb` | Free content that no use case has |
| `score` | No use case and no screen needs it |
