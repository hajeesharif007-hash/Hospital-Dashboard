-- Useful smoke-test queries after loading data/load_sample_data.sql.

-- Executive: revenue by department and payer.
SELECT *
FROM staging.v_sample_revenue_by_department
ORDER BY net_revenue DESC;

-- Financial: actual vs budget variance.
SELECT
  department,
  period_start,
  budget_amount,
  actual_amount,
  variance_amount,
  ROUND((variance_amount / NULLIF(budget_amount, 0)) * 100, 2) AS variance_pct,
  approval_status
FROM staging.sample_budgets
ORDER BY ABS(variance_amount) DESC
LIMIT 20;

-- Doctor Performance: top doctors by revenue.
SELECT *
FROM staging.v_sample_doctor_performance
ORDER BY net_revenue DESC
LIMIT 10;

-- Front Office / OP / IP: activity by visit type and city.
SELECT
  visit_type,
  city,
  COUNT(*) AS visits
FROM staging.sample_visits
GROUP BY visit_type, city
ORDER BY visits DESC;

-- Insurance: AR aging.
SELECT
  payer,
  current_amount + days_31_60 + days_61_90 + days_over_90 AS total_outstanding,
  days_over_90,
  claims_pending,
  owner
FROM staging.sample_ar_aging
ORDER BY total_outstanding DESC;

-- Inventory / Pharmacy: low stock and near-expiry watchlist.
SELECT
  item_code,
  item_name,
  category,
  stock_qty,
  reorder_level,
  expiry_date,
  ved_class,
  vendor
FROM staging.sample_inventory
WHERE stock_qty <= reorder_level OR expiry_date <= CURRENT_DATE + INTERVAL '90 days'
ORDER BY expiry_date, stock_qty;

-- Quality / Infection Control: high-severity events by department.
SELECT
  department,
  event_type,
  severity,
  COUNT(*) AS event_count
FROM staging.sample_quality_events
GROUP BY department, event_type, severity
ORDER BY event_count DESC;
