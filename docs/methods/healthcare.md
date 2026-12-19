# Healthcare

The payer is single, age 27, no children. Same person as the tax rows.

Fields:

- `public_annual_usd`: the mandatory flat premium, from an official table, for a year. Stored only where the health payment is not a share of pay: where the law sets it as a share of pay (a health insurance contribution, a health tax), the income law in code computes it at the salary as the health layer (`docs/methods/tax.md`) and it is not stored.
- `other_annual_usd`: the other bill required to use care.
- `other_kind`: `deductible`, `mandatory_topup`, or `employee_plan`. Name the plan on the cell.

Where there is no mandatory public premium, the other bill is the employee share of a named employer plan. It is not an unsubsidized individual-market premium.

Health is never inside income tax A.

If that bill does not exist, the value is null and the cell has a gap. Do not write zero unless the statute says the resident pays zero.
