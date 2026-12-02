-- kpi_queries.sql
-- The same KPIs as the dashboards, written in SQL against the star schema.
-- Useful for validating BI tools and for ad hoc analysis.
-- Runs in SQLite (scripts/validate_sql.py loads the CSVs), standard SQL elsewhere.

-- 1. FY2026 headline KPIs
WITH act AS (
    SELECT SUM(a.wrvu) AS wrvu, SUM(a.charges) AS charges, SUM(a.collections) AS collections
    FROM fact_provider_activity a JOIN dim_date d ON d.month_key = a.month_key
    WHERE d.fiscal_year = 'FY2026'
),
fte AS (
    SELECT SUM(f.clinical_fte)                                   AS cfte_months,
           SUM(f.clinical_fte * dp.benchmark_wrvu_per_cfte)      AS bench_x_fte
    FROM fact_provider_fte f
    JOIN dim_date d        ON d.month_key = f.month_key
    JOIN dim_provider p    ON p.provider_key = f.provider_key
    JOIN dim_department dp ON dp.department_key = p.department_key
    WHERE d.fiscal_year = 'FY2026'
),
bud AS (
    SELECT SUM(b.budget_wrvu) AS budget_wrvu
    FROM fact_department_budget b JOIN dim_date d ON d.month_key = b.month_key
    WHERE d.fiscal_year = 'FY2026'
),
py AS (
    SELECT SUM(a.wrvu) AS wrvu_py
    FROM fact_provider_activity a JOIN dim_date d ON d.month_key = a.month_key
    WHERE d.fiscal_year = 'FY2025'
)
SELECT ROUND(act.wrvu, 0)                                           AS total_wrvus,
       ROUND(act.wrvu / fte.cfte_months * 12, 0)                    AS wrvu_per_cfte,
       ROUND((act.wrvu / fte.cfte_months * 12) / (fte.bench_x_fte / fte.cfte_months), 3) AS pct_of_benchmark,
       ROUND(act.collections / act.charges, 3)                      AS collection_rate,
       ROUND(act.wrvu / bud.budget_wrvu - 1, 3)                     AS budget_variance_pct,
       ROUND(act.wrvu / py.wrvu_py - 1, 3)                          AS yoy_growth
FROM act, fte, bud, py;

-- 2. Payer mix of charges, FY2026
SELECT py.payer_name,
       ROUND(SUM(a.charges) * 1.0 / SUM(SUM(a.charges)) OVER (), 3) AS share_of_charges
FROM fact_provider_activity a
JOIN dim_payer py ON py.payer_key = a.payer_key
JOIN dim_date d   ON d.month_key = a.month_key
WHERE d.fiscal_year = 'FY2026'
GROUP BY py.payer_name
ORDER BY share_of_charges DESC;

-- 3. Providers below 80% of benchmark in FY2026 (for a drill-through page)
SELECT p.provider_name, dp.department,
       ROUND(SUM(a.wrvu) / f.cfte_months * 12, 0)                         AS wrvu_per_cfte,
       ROUND(SUM(a.wrvu) / f.cfte_months * 12 / dp.benchmark_wrvu_per_cfte, 3) AS pct_of_benchmark
FROM fact_provider_activity a
JOIN dim_date d        ON d.month_key = a.month_key AND d.fiscal_year = 'FY2026'
JOIN dim_provider p    ON p.provider_key = a.provider_key
JOIN dim_department dp ON dp.department_key = p.department_key
JOIN (SELECT f.provider_key, SUM(f.clinical_fte) AS cfte_months
      FROM fact_provider_fte f JOIN dim_date d ON d.month_key = f.month_key
      WHERE d.fiscal_year = 'FY2026' GROUP BY f.provider_key) f ON f.provider_key = p.provider_key
GROUP BY p.provider_key, p.provider_name, dp.department, f.cfte_months, dp.benchmark_wrvu_per_cfte
HAVING SUM(a.wrvu) / f.cfte_months * 12 / dp.benchmark_wrvu_per_cfte < 0.8
ORDER BY pct_of_benchmark;
