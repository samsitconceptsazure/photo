-- Execute as authorized DATA OWNER in a dedicated disposable catalog.
-- Replace every studio_analytics_REPLACE with an approved dedicated synthetic catalog.
-- No production dpf_reporting changes. CREATE without IF NOT EXISTS deliberately stops on collisions.
CREATE CATALOG studio_analytics_REPLACE;
CREATE SCHEMA studio_analytics_REPLACE.silver;
CREATE SCHEMA studio_analytics_REPLACE.gold;
CREATE TABLE studio_analytics_REPLACE.silver.studio_orders
 (order_id STRING, order_day DATE, amount DECIMAL(12,2)) USING DELTA;
INSERT INTO studio_analytics_REPLACE.silver.studio_orders VALUES
 ('SYN-M08-001', DATE '2026-12-01',125), ('SYN-M08-002', DATE '2026-12-01',245),
 ('SYN-M08-003', DATE '2026-12-02',98);
CREATE TABLE studio_analytics_REPLACE.gold.studio_daily_sales USING DELTA AS
 SELECT order_day, COUNT(*) AS orders, SUM(amount) AS amount
 FROM studio_analytics_REPLACE.silver.studio_orders GROUP BY order_day;
-- Data owner validates count 3, count 2, sum 468 in each table.
-- Replace principal with approved SQL service principal application ID:
-- GRANT USE CATALOG ON CATALOG studio_analytics_REPLACE TO `SQL_SERVICE_PRINCIPAL_ID`;
-- GRANT USE SCHEMA ON SCHEMA studio_analytics_REPLACE.silver TO `SQL_SERVICE_PRINCIPAL_ID`;
-- GRANT USE SCHEMA ON SCHEMA studio_analytics_REPLACE.gold TO `SQL_SERVICE_PRINCIPAL_ID`;
-- GRANT SELECT ON TABLE studio_analytics_REPLACE.silver.studio_orders TO `SQL_SERVICE_PRINCIPAL_ID`;
-- GRANT SELECT ON TABLE studio_analytics_REPLACE.gold.studio_daily_sales TO `SQL_SERVICE_PRINCIPAL_ID`;
-- Assign CAN USE warehouse to SQL principal separately. AI principal only CAN QUERY approved serving endpoint.
