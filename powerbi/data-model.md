# Data model

A star schema with three fact tables, one per grain:

```
                 dim_date ─────────────┬──────────────────┬───────────────────┐
                    │                  │                  │                   │
dim_department ─ dim_provider ─ fact_provider_activity   fact_provider_fte   fact_department_budget
      │                              │                                        │
      │                          dim_payer                                    │
      └───────────────────────────────────────────────────────────────────────┘
```

| Table | Grain | Key measures |
|---|---|---|
| fact_provider_activity | provider × month × payer | wRVUs, encounters, charges, collections |
| fact_provider_fte | provider × month | clinical FTE |
| fact_department_budget | department × month | budget wRVUs, budget collections |

## Design choices
- **Separate facts for separate grains.** FTE belongs to a provider-month, not to a payer. Storing it on the activity table would repeat it once per payer and overstate FTE about 3–4×.
- **FTE-weighted benchmarks.** Departments have different benchmarks, so the all-department benchmark is weighted by clinical FTE, not averaged. A simple average would misstate % of benchmark.
- **Budget at department level.** Budgets aren't set per provider, so provider-level filters don't apply to budget measures. Show budget only in department-level visuals.
- **Fiscal calendar.** July–June fiscal years, with `fiscal_year_num` and `fiscal_month` for prior-year comparisons.
