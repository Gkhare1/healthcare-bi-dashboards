# Dashboard specification: Physician Practice Performance

## Purpose
Give department chairs and finance leaders one monthly view of clinical productivity, revenue and budget performance, so they can spot departments and providers that need attention.

## Users and questions
| User | Question | Visual |
|---|---|---|
| CFO / finance director | Are we on budget for volume this year? | wRVU card, actual vs budget line |
| Department chair | Is my department as productive as peers? | % of benchmark bar |
| Revenue cycle lead | Is our payer mix shifting, and what are we collecting? | Payer mix bar, collection rate |
| Practice manager | Which providers are well below benchmark? | Drill-through (sql query 3) |

## KPIs
| KPI | Definition | Target |
|---|---|---|
| Total wRVUs | Sum of work RVUs | Budget |
| wRVUs per cFTE | wRVUs ÷ clinical FTE-months × 12 (annualized) | ≥ 100% of benchmark |
| % of benchmark | wRVUs per cFTE ÷ FTE-weighted specialty benchmark | ≥ 100% |
| Gross collection rate | Collections ÷ charges | Track trend by payer |
| Budget variance % | (Actual − budget) ÷ budget | ≥ 0% |
| YoY growth | Same fiscal months vs prior fiscal year | Positive |

## Filters
Fiscal year (default: current), department. Provider-level detail through drill-through only.

## Security
Row-level security by department: each chair sees only their department. Finance leadership sees all.

## Data
Synthetic star schema in `data/` (see `powerbi/data-model.md`). Refresh monthly after month-end close.

## Acceptance criteria
- Every KPI matches `docs/expected-results.md` for FY2026.
- Totals across departments equal the sum of department rows (except ratios, which are recalculated, not summed).
- Page loads in under 3 seconds.
