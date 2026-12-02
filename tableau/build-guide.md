# Tableau build guide

Time: about 2 hours. Works in **Tableau Public** (free, Windows/Mac). Tableau Public saves your workbook online, so you get a shareable link for your resume.

## 1. Connect
1. **Connect → Text file** → `data/tableau/provider_month_productivity.csv`.
2. Drag `department_month_budget.csv` onto the canvas and relate it on **Department Key** and **Month Key**.
3. Add a second data source for `provider_month_payer.csv`.
4. Check types: `Month Start` = Date; keys and `Fiscal Year Num` = Number (whole); money = Number (decimal).

## 2. Create the parameter and calculated fields
Create **p_FiscalYear** and every field in [calculated-fields.md](calculated-fields.md). Show the parameter control on the dashboard.

## 3. Build the sheets
| Sheet | How |
|---|---|
| KPI – wRVUs | Text mark: `wRVUs (selected FY)`, with `Budget Variance %` below it |
| KPI – Productivity | `wRVUs per cFTE (annualized)`, with `% of Benchmark` |
| KPI – Collections | `Collections (selected FY)`, with `Collection Rate` |
| KPI – YoY | `YoY wRVU Growth %` |
| Trend | Columns: `MONTH(Month Start)`; Rows: `wRVUs (selected FY)` and `Budget wRVUs (selected FY)` on one dual-mark (Measure Values) line chart. Use one shared axis, not dual axes |
| Benchmark | Rows: `Department`; Columns: `% of Benchmark`; add a reference line at 1 (constant) labeled "Benchmark" |
| Payer mix | Payer source. Rows: `Department`; Columns: `Payer Mix %`; Color: `Payer Name`. Stacked bar |
| Department table | Rows: `Department`; Measure Names/Values: wRVUs, Avg Clinical FTE, Collection Rate, Budget Variance %, YoY |

Formatting: percentages to 1 decimal; currency with no decimals; light gridlines only; colors from the palette in `powerbi/theme.json`.

## 4. Assemble the dashboard
Size: 1400 × 860. Layout: title, 4 KPIs across the top, then trend + benchmark, then payer mix + table (see `images/dashboard_prototype.png`). Add a **Department** filter that applies to all worksheets using related data sources.

## 5. Validate
With p_FiscalYear = 2026 and all departments, check against [docs/expected-results.md](../docs/expected-results.md):
Total wRVUs **540,345** · wRVUs per cFTE **6,623** · % of benchmark **99.5%** · Collection rate **40.3%** · YoY **+9.8%**.

## 6. Publish and save
**File → Save to Tableau Public.** Add the public link to the README, download the `.twbx` into `tableau/`, and save a screenshot as `images/tableau_dashboard.png`.
