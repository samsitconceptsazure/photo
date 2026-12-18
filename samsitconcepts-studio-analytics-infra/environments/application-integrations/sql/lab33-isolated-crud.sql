-- Dedicated disposable PostgreSQL test database ONLY; authorized DBA/test identity.
-- Never grant write or TEMP to runtime API solely to pass this test.
\set ON_ERROR_STOP on
BEGIN;
CREATE TEMP TABLE lab33_synthetic_order (id integer PRIMARY KEY, amount numeric(12,2) NOT NULL) ON COMMIT DROP;
INSERT INTO lab33_synthetic_order VALUES (1, 12.50);
DO $$ BEGIN
 IF (SELECT amount FROM lab33_synthetic_order WHERE id=1) IS DISTINCT FROM 12.50 THEN RAISE EXCEPTION 'create/read failed'; END IF;
END $$;
UPDATE lab33_synthetic_order SET amount=15.00 WHERE id=1;
DO $$ BEGIN
 IF (SELECT amount FROM lab33_synthetic_order WHERE id=1) IS DISTINCT FROM 15.00 THEN RAISE EXCEPTION 'update failed'; END IF;
END $$;
DELETE FROM lab33_synthetic_order WHERE id=1;
DO $$ BEGIN
 IF EXISTS (SELECT 1 FROM lab33_synthetic_order) THEN RAISE EXCEPTION 'delete failed'; END IF;
END $$;
ROLLBACK;
SELECT 'LAB33 isolated transactional CRUD PASS' AS result;
