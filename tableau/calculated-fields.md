# Tableau calculated fields

Use the three flat extracts in `data/tableau/`. Each is at a single grain, so measures never double-count.

| Data source | Grain |
|---|---|
| provider_month_productivity.csv | provider × month (wRVUs, charges, collections, clinical FTE, benchmark) |
| provider_month_payer.csv | provider × month × payer (for payer mix) |
| department_month_budget.csv | department × month (budget) |

## Parameter
**p_FiscalYear** (Integer, list: 2025, 2026; current value 2026). Use it instead of a Fiscal Year filter, so the prior year stays available for YoY.

## Productivity source

```
// wRVUs (selected FY)
SUM(IF [Fiscal Year Num] = [p_FiscalYear] THEN [Wrvu] END)

// wRVUs (prior FY)
SUM(IF [Fiscal Year Num] = [p_FiscalYear] - 1 THEN [Wrvu] END)

// YoY wRVU Growth %
([wRVUs (selected FY)] - [wRVUs (prior FY)]) / [wRVUs (prior FY)]

// cFTE Months (selected FY)
SUM(IF [Fiscal Year Num] = [p_FiscalYear] THEN [Clinical Fte] END)

// Avg Clinical FTE
[cFTE Months (selected FY)] / COUNTD(IF [Fiscal Year Num] = [p_FiscalYear] THEN [Month Key] END)

// wRVUs per cFTE (annualized)
[wRVUs (selected FY)] / [cFTE Months (selected FY)] * 12

// Benchmark wRVUs per cFTE (FTE-weighted)
SUM(IF [Fiscal Year Num] = [p_FiscalYear] THEN [Clinical Fte] * [Benchmark Wrvu Per Cfte] END)
  / [cFTE Months (selected FY)]

// % of Benchmark
[wRVUs per cFTE (annualized)] / [Benchmark wRVUs per cFTE (FTE-weighted)]

// Collections (selected FY)
SUM(IF [Fiscal Year Num] = [p_FiscalYear] THEN [Collections] END)

// Charges (selected FY)
SUM(IF [Fiscal Year Num] = [p_FiscalYear] THEN [Charges] END)

// Collection Rate
[Collections (selected FY)] / [Charges (selected FY)]
```

## Payer source

```
// Payer Mix %  (table calculation: Compute Using → Payer Name)
SUM([Charges]) / TOTAL(SUM([Charges]))
```
Filter this source to `[Fiscal Year Num] = [p_FiscalYear]`.

## Budget vs actual
Relate `department_month_budget` to `provider_month_productivity` on **Department Key** and **Month Key** (Data Source page → drag to create a relationship). Tableau aggregates each table at its own grain, so budget isn't duplicated across providers.

```
// Budget wRVUs (selected FY)
SUM(IF [Fiscal Year Num (department_month_budget)] = [p_FiscalYear] THEN [Budget Wrvu] END)

// Budget Variance %
([wRVUs (selected FY)] - [Budget wRVUs (selected FY)]) / [Budget wRVUs (selected FY)]
```
