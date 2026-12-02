# Physician Practice Performance — Power BI & Tableau

A healthcare finance and productivity dashboard, built the way I build BI products: **requirements → star schema → governed KPI definitions → measures in DAX, Tableau and SQL → validation against an independent calculation.**

![Dashboard prototype](images/dashboard_prototype.png)

> ⚠️ **All data is synthetic:** 120 fictional providers in 6 departments over two fiscal years. Benchmarks are made up for the demo. No employer data is included.

## What's here

| Folder | Contents |
|---|---|
| `data/` | Star schema CSVs: 4 dimensions, 3 fact tables at different grains |
| `data/tableau/` | Flat extracts for Tableau, one per grain |
| `powerbi/` | [DAX measures](powerbi/measures.dax), [data model notes](powerbi/data-model.md), [build guide](powerbi/build-guide.md), [theme](powerbi/theme.json) |
| `tableau/` | [Calculated fields](tableau/calculated-fields.md), [build guide](tableau/build-guide.md) |
| `sql/` | [The same KPIs in SQL](sql/kpi_queries.sql), plus a below-benchmark provider list |
| `docs/` | [Dashboard spec](docs/dashboard-spec.md), [expected results](docs/expected-results.md) |
| `scripts/` | Data generator, independent KPI calculation and prototype, SQL validation |

## KPIs (FY2026)

| KPI | Value |
|---|---|
| Total wRVUs | 540,345 (+3.6% vs budget) |
| wRVUs per clinical FTE | 6,623 (99.5% of FTE-weighted benchmark) |
| Collections | $39.6M (40.3% gross collection rate) |
| YoY wRVU growth | +9.8% |

The same numbers come out of pandas, SQL and the Tableau extracts. That three-way match is the test the Power BI and Tableau builds must pass.

## Modeling decisions worth noting

- **One fact table per grain.** FTE is per provider-month, activity per provider-month-payer, budget per department-month. Putting FTE on the activity table would overstate it about 3–4×.
- **FTE-weighted benchmarks.** Each department has a different benchmark, so the all-department figure is weighted by clinical FTE instead of averaged.
- **Prior year without time-intelligence surprises.** YoY compares the same fiscal months one fiscal year back, using `fiscal_year_num`, so it works with a July–June fiscal calendar.
- **Validate before release.** `scripts/expected_results.py` recalculates every KPI outside the BI tool. Dashboards aren't "done" until they match.

## Rebuild everything

```bash
pip install pandas numpy matplotlib
python scripts/generate_data.py      # star schema + Tableau extracts
python scripts/expected_results.py   # expected KPIs + prototype image
python scripts/validate_sql.py       # same KPIs in SQL
```

Then build the dashboards with the [Power BI guide](powerbi/build-guide.md) and the [Tableau guide](tableau/build-guide.md).

## Live dashboards
- Tableau Public: *add link*
- Power BI: see `powerbi/Practice_Performance.pbix` and `images/powerbi_dashboard.png`

---
Built by **Gauri Khare**, Data Product Manager
