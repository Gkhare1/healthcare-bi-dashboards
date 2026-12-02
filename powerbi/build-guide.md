# Power BI build guide

Time: about 2 hours. Needs Power BI Desktop (free, Windows).

## 1. Load the data
1. **Home → Get data → Text/CSV.** Load all seven files in `data/` (not the `data/tableau/` folder).
2. In Power Query, check the types:
   - `dim_date[month_start]` = Date. `month_key`, `fiscal_month`, `fiscal_year_num` = Whole number.
   - Money and wRVU columns = Decimal number.
3. **Close & Apply.**

## 2. Build the model (Model view)
Create these relationships: all **one-to-many, single direction**, from the dimension (1) to the fact (*).

| From (one) | To (many) | Column |
|---|---|---|
| dim_date | fact_provider_activity | month_key |
| dim_date | fact_provider_fte | month_key |
| dim_date | fact_department_budget | month_key |
| dim_provider | fact_provider_activity | provider_key |
| dim_provider | fact_provider_fte | provider_key |
| dim_payer | fact_provider_activity | payer_key |
| dim_department | dim_provider | department_key |
| dim_department | fact_department_budget | department_key |

Then:
- Select `dim_date` → **Table tools → Mark as date table** → `month_start`.
- Sort `dim_date[month_name]` by `month_key` (**Column tools → Sort by column**).
- Hide all key columns and fact tables' raw columns from report view.

See [data-model.md](data-model.md) for why the model looks like this.

## 3. Add the measures
1. **Home → Enter data** → create an empty table named `_Measures`.
2. Add each measure from [measures.dax](measures.dax) with **New measure**.
3. Format: `% of Benchmark`, `Collection Rate`, `Payer Mix %`, `Budget Variance %`, `YoY wRVU Growth %` as **Percentage, 1 decimal**. `Total Charges` and `Total Collections` as **Currency, 0 decimals**.

## 4. Apply the theme
**View → Themes → Browse for themes** → `powerbi/theme.json`.

## 5. Build the page
Follow the layout in `images/dashboard_prototype.png` and [docs/dashboard-spec.md](../docs/dashboard-spec.md):

| Visual | Fields |
|---|---|
| Slicer (dropdown) | `dim_date[fiscal_year]`, set to FY2026 |
| Slicer (dropdown) | `dim_department[department]` |
| 4 × Card (new card visual) | `Total wRVUs` + `Budget Variance Label`; `wRVUs per cFTE` + `Benchmark Label`; `Total Collections` + `Collection Rate`; `YoY wRVU Growth %` |
| Line chart | X: `dim_date[month_name]`; Y: `Total wRVUs`, `Budget wRVUs` |
| Bar chart (horizontal) | Y: `dim_department[department]`; X: `% of Benchmark`; add a constant line at 1 (100%) in the Analytics pane |
| 100% stacked bar | Y: `dim_department[department]`; X: `Total Charges`; Legend: `dim_payer[payer_name]` |
| Table | `department`, `Total wRVUs`, `Avg Clinical FTE`, `Collection Rate`, `Budget Variance %`, `YoY wRVU Growth %` |

## 6. Validate before you publish
With FY2026 selected and no department filter, your cards must match [docs/expected-results.md](../docs/expected-results.md):
Total wRVUs **540,345** · wRVUs per cFTE **6,623** · % of benchmark **99.5%** · Collections **$39,638,110** · YoY **+9.8%**.
Then select Cardiology and check that row too.

## 7. Optional: row-level security
**Modeling → Manage roles** → create a role `Cardiology lead` with the table filter `dim_department[department] = "Cardiology"`. Test it with **Modeling → View as**: every visual should show Cardiology only. In production you'd map users to departments in a security table instead of one role per department.

## 8. Save to the repo
Save as `powerbi/Practice_Performance.pbix`, export a screenshot to `images/powerbi_dashboard.png`, and commit both.
