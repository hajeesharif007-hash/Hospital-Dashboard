-- Load sample CSV data into staging tables for dashboard/API testing.
--
-- Usage from the repository root:
--   python3 data/generate_sample_data.py
--   psql "$DATABASE_URL" -f docs/warehouse_schema.sql
--   psql "$DATABASE_URL" -f data/load_sample_data.sql
--
-- These staging tables preserve the deterministic demo identifiers from the
-- CSV files. Transform them into analytics.* fact/dimension tables in an ETL
-- step when you want to validate the production warehouse model.

CREATE SCHEMA IF NOT EXISTS staging;

DROP TABLE IF EXISTS staging.sample_patients;
CREATE TABLE staging.sample_patients (
  patient_key TEXT PRIMARY KEY,
  age INTEGER,
  age_band TEXT,
  gender TEXT,
  city TEXT,
  state TEXT,
  country TEXT,
  patient_category TEXT
);
\copy staging.sample_patients FROM 'data/patients.csv' CSV HEADER;

DROP TABLE IF EXISTS staging.sample_visits;
CREATE TABLE staging.sample_visits (
  visit_id TEXT PRIMARY KEY,
  patient_key TEXT REFERENCES staging.sample_patients(patient_key),
  department TEXT,
  doctor_code TEXT,
  doctor_name TEXT,
  visit_type TEXT,
  visit_started_at TIMESTAMP,
  payer_type TEXT,
  city TEXT,
  diagnosis_code TEXT,
  procedure_code TEXT,
  admission_type TEXT
);
\copy staging.sample_visits FROM 'data/visits.csv' CSV HEADER;

DROP TABLE IF EXISTS staging.sample_billing;
CREATE TABLE staging.sample_billing (
  bill_id TEXT PRIMARY KEY,
  visit_id TEXT REFERENCES staging.sample_visits(visit_id),
  bill_date DATE,
  department TEXT,
  doctor_name TEXT,
  payer_type TEXT,
  gross_amount NUMERIC,
  discount_amount NUMERIC,
  net_amount NUMERIC,
  cost_amount NUMERIC,
  payment_status TEXT
);
\copy staging.sample_billing FROM 'data/billing.csv' CSV HEADER;

DROP TABLE IF EXISTS staging.sample_budgets;
CREATE TABLE staging.sample_budgets (
  period_start DATE,
  department TEXT,
  service_line TEXT,
  budget_amount NUMERIC,
  actual_amount NUMERIC,
  variance_amount NUMERIC,
  approval_status TEXT
);
\copy staging.sample_budgets FROM 'data/budgets.csv' CSV HEADER;

DROP TABLE IF EXISTS staging.sample_quality_events;
CREATE TABLE staging.sample_quality_events (
  event_id TEXT PRIMARY KEY,
  event_at DATE,
  department TEXT,
  event_type TEXT,
  severity TEXT,
  capa_status TEXT
);
\copy staging.sample_quality_events FROM 'data/quality_events.csv' CSV HEADER;

DROP TABLE IF EXISTS staging.sample_inventory;
CREATE TABLE staging.sample_inventory (
  item_code TEXT PRIMARY KEY,
  item_name TEXT,
  category TEXT,
  stock_qty INTEGER,
  reorder_level INTEGER,
  stock_value NUMERIC,
  expiry_date DATE,
  abc_class TEXT,
  ved_class TEXT,
  vendor TEXT
);
\copy staging.sample_inventory FROM 'data/inventory.csv' CSV HEADER;

DROP TABLE IF EXISTS staging.sample_ar_aging;
CREATE TABLE staging.sample_ar_aging (
  payer TEXT PRIMARY KEY,
  current_amount NUMERIC,
  days_31_60 NUMERIC,
  days_61_90 NUMERIC,
  days_over_90 NUMERIC,
  claims_pending INTEGER,
  owner TEXT
);
\copy staging.sample_ar_aging FROM 'data/ar_aging.csv' CSV HEADER;

CREATE OR REPLACE VIEW staging.v_sample_revenue_by_department AS
SELECT
  department,
  payer_type,
  COUNT(*) AS bill_count,
  SUM(net_amount) AS net_revenue,
  SUM(net_amount - cost_amount) AS contribution_margin
FROM staging.sample_billing
GROUP BY department, payer_type;

CREATE OR REPLACE VIEW staging.v_sample_doctor_performance AS
SELECT
  v.doctor_name,
  v.department,
  COUNT(*) AS visit_count,
  SUM(b.net_amount) AS net_revenue,
  AVG(b.net_amount) AS average_bill_value
FROM staging.sample_visits v
JOIN staging.sample_billing b ON b.visit_id = v.visit_id
GROUP BY v.doctor_name, v.department;
