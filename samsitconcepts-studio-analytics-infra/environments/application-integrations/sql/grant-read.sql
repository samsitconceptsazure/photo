-- DBA, after successful PreSync. Grant before exercising app Aurora aggregate probe.
GRANT SELECT ON studio_analytics.studio_orders TO studio_analytics_app;
-- Verify actual grants and no inherited/implicit DDL or DML privilege.
SELECT has_schema_privilege('studio_analytics_app','studio_analytics','CREATE') AS app_can_create,
       has_table_privilege('studio_analytics_app','studio_analytics.studio_orders','SELECT') AS app_can_read,
       has_table_privilege('studio_analytics_app','studio_analytics.studio_orders','INSERT') AS app_can_insert,
       has_table_privilege('studio_analytics_app','studio_analytics.studio_orders','UPDATE') AS app_can_update,
       has_table_privilege('studio_analytics_app','studio_analytics.studio_orders','DELETE') AS app_can_delete;
