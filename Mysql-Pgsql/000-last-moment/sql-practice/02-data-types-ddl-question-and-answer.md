# Data Types Ddl Q&A

## Important scenario Q&A

**Q. A migration changes a nullable field to required but old rows still exist. How do you roll it out?**

**A.** Add compatible behavior first, backfill and validate rows, then enforce the constraint. Test both app versions before retiring the old path.

## [Q021. INT vs BIGINT vs TINYINT — When to Use](../../sql-practice/02-data-types-ddl/021-int-vs-bigint-vs-tinyint.md)

**Q.**

What are the ranges and storage sizes of TINYINT, SMALLINT, INT and BIGINT? How do you pick one for ids, flags and counters? What happens on overflow, and what is the PostgreSQL equivalent of TINYINT?

**A.**

```sql
-- ============================================
-- SETUP (MySQL) — run this first
-- ============================================
--  type      bytes   signed range                          unsigned (MySQL only)
--  TINYINT     1     -128 .. 127                            0 .. 255
--  SMALLINT    2     -32,768 .. 32,767                      0 .. 65,535
--  INT         4     -2,147,483,648 .. 2,147,483,647        0 .. 4,294,967,295
--  BIGINT      8     -9.22e18 .. 9.22e18                    0 .. 1.84e19
-- PgSQL: SMALLINT / INTEGER / BIGINT only (no TINYINT, no UNSIGNED).

CREATE TABLE page_views (
  id          BIGINT UNSIGNED NOT NULL PRIMARY KEY,   -- high-volume event table => BIGINT
  user_id     INT NOT NULL,                           -- bounded by user count
  rating      TINYINT UNSIGNED,                       -- 0..255 is plenty for a 1-5 score
  is_bot      TINYINT(1) NOT NULL DEFAULT 0,          -- MySQL "boolean" (BOOLEAN is an alias)
  http_status SMALLINT                                -- 100..599
);

-- ============================================
-- SOLUTION
-- ============================================

INSERT INTO page_views VALUES (1, 100, 5, 0, 200);
INSERT INTO page_views VALUES (2, 2147483647, 255, 1, 404);   -- exactly at the maximums
SELECT * FROM page_views;

-- Overflow in strict mode (default sql_mode) is an ERROR, not silent truncation:
INSERT INTO page_views VALUES (4, 1, 256, 0, 200);
-- ERROR 1264 (22003): Out of range value for column 'rating' at row 1
INSERT INTO page_views VALUES (5, 1, 5, 0, 40000);
-- ERROR 1264 (22003): Out of range value for column 'http_status' at row 1
INSERT INTO page_views VALUES (3, 2147483648, 5, 0, 200);
-- ERROR 1264 (22003): Out of range value for column 'user_id' at row 1

-- Literal arithmetic is promoted automatically in MySQL:
SELECT 2147483647 + 1 AS lit;        -- 2147483648

-- ============================================
-- EXPECTED OUTPUT
-- ============================================
-- SELECT * FROM page_views;
-- id | user_id    | rating | is_bot | http_status
-- 1  | 100        | 5      | 0      | 200
-- 2  | 2147483647 | 255    | 1      | 404
--
-- (all three errors above were produced by MySQL 9.1.0 exactly as written)
-- With sql_mode='' the same inserts are clamped silently with only a warning:
--   user_id -> 2147483647, rating -> 255, http_status -> 32767   (verified)

-- ============================================
-- PostgreSQL version
-- ============================================
CREATE TABLE page_views (
  id          BIGINT PRIMARY KEY,
  user_id     INT NOT NULL,
  rating      SMALLINT CHECK (rating BETWEEN 0 AND 255),   -- emulate TINYINT UNSIGNED
  is_bot      BOOLEAN NOT NULL DEFAULT false,              -- real boolean type
  http_status SMALLINT
);
INSERT INTO page_views VALUES (1,100,5,false,200),(2,2147483647,255,true,404);
INSERT INTO page_views VALUES (3,2147483648,5,false,200);  -- ERROR: integer out of range
INSERT INTO page_views VALUES (4,1,5,false,40000);         -- ERROR: smallint out of range
SELECT 2147483647 + 1;                                     -- ERROR: integer out of range (int + int stays int!)
SELECT 2147483647::bigint + 1;                             -- 2147483648
SELECT pg_column_size(1::smallint) s, pg_column_size(1::int) i, pg_column_size(1::bigint) b;
-- s | i | b
-- 2 | 4 | 8            (verified on PostgreSQL 18 via PGlite)
```

Each type has a fixed width, so the engine can reject values outside the range (strict mode) and index/page sizes shrink with smaller types — every secondary index in InnoDB also carries the primary key, so a BIGINT PK makes all indexes wider. Overflow of an AUTO_INCREMENT id is a hard outage, which is why high-growth tables start with BIGINT.
हिंदी: Fixed width से range तय होती है; PK बड़ा हो तो हर secondary index भी बड़ा होता है।

## [Q022. VARCHAR vs TEXT vs CHAR — Storage Difference](../../sql-practice/02-data-types-ddl/022-varchar-vs-text-vs-char.md)

**Q.**

Explain CHAR(n), VARCHAR(n) and TEXT: storage, padding, indexing and comparison behaviour. When should you use each in MySQL vs PostgreSQL?

**A.**

```sql
-- ============================================
-- SETUP (MySQL 8.0+ / 9.x) — run this first
-- ============================================

CREATE TABLE products (
  id           INT PRIMARY KEY,
  country_code CHAR(2)      NOT NULL,   -- always exactly 2 letters => CHAR
  sku          CHAR(8)      NOT NULL,   -- fixed-width code
  title        VARCHAR(100) NOT NULL,   -- bounded text, indexed/searched
  description  TEXT                     -- long free text, rarely filtered
);

INSERT INTO products VALUES
  (1, 'IN', 'AB12', 'Cotton Kurta', 'Soft cotton kurta, regular fit'),
  (2, 'US', 'XY99', 'Denim Jacket', NULL);

-- ============================================
-- SOLUTION
-- ============================================

-- 1) CHAR is padded on storage; MySQL strips trailing spaces on READ
SELECT id, CONCAT('[', sku, ']') AS sku_bracketed, LENGTH(sku) AS sku_len, CHAR_LENGTH(title) AS title_chars
FROM products;
-- id | sku_bracketed | sku_len | title_chars
-- 1  | [AB12]        | 4       | 12
-- 2  | [XY99]        | 4       | 12

-- 2) Multibyte: LENGTH() = bytes, CHAR_LENGTH() = characters
SELECT LENGTH('हिंदी') AS bytes, CHAR_LENGTH('हिंदी') AS chars;
-- bytes | chars
-- 15    | 5
-- With utf8mb4 MySQL reserves up to 4 bytes per CHAR/VARCHAR character (see below).

-- 3) Too-long value: strict mode rejects it
INSERT INTO products VALUES (3, 'IND', 'AB12', 'x', 'y');
-- ERROR 1406 (22001): Data too long for column 'country_code' at row 1
-- (with sql_mode='' it is silently truncated: 'TOOLONG123456' -> 'TOOLONG1')

-- 4) Reserved bytes per column (utf8mb4 = up to 4 bytes/char), from information_schema:
SELECT column_name, data_type, character_maximum_length AS max_chars, character_octet_length AS max_bytes
FROM information_schema.columns
WHERE table_schema = DATABASE() AND table_name = 'products' ORDER BY column_name;
-- country_code | char    | 2     | 8
-- description  | text    | 65535 | 65535
-- id           | int     | NULL  | NULL
-- sku          | char    | 8     | 32
-- title        | varchar | 100   | 400

-- 5) Indexing: VARCHAR is fine, TEXT needs a prefix length
CREATE INDEX idx_title ON products(title);                 -- OK
CREATE INDEX idx_desc  ON products(description);
-- ERROR 1170 (42000): BLOB/TEXT column 'description' used in key specification without a key length
CREATE INDEX idx_desc  ON products(description(50));       -- OK: prefix index (first 50 chars)

-- 6) Trailing-space comparison depends on the COLLATION (MySQL 8 default utf8mb4_0900_ai_ci is NO PAD)
SELECT 'ab' COLLATE utf8mb4_general_ci = 'ab   ' COLLATE utf8mb4_general_ci AS pad_space_collation,
       'ab' COLLATE utf8mb4_0900_ai_ci = 'ab   ' COLLATE utf8mb4_0900_ai_ci AS no_pad_default;
-- pad_space_collation | no_pad_default
-- 1                   | 0

-- ============================================
-- EXPECTED OUTPUT
-- ============================================
-- Results above were copied from MySQL 9.1.0 (all blocks run, incl. ERROR 1170 and the
-- working prefix index shown as Sub_part = 50 in SHOW INDEX). Sizes: TEXT max 65,535 bytes (MEDIUMTEXT 16 MB, LONGTEXT 4 GB).
```

MySQL stores VARCHAR as 1-2 length bytes + data inline, CHAR padded to the full width, and TEXT as a pointer to off-page storage once rows get large (InnoDB DYNAMIC). PostgreSQL stores every variable-length string as a varlena (1-4 byte header + data), compresses/TOASTs values over ~2 KB automatically, and CHAR(n) only adds blank padding.
हिंदी: MySQL में TEXT off-page जा सकता है; PgSQL में सब varlena + TOAST से चलते हैं।

## [Q023. DECIMAL vs FLOAT vs DOUBLE — For Money](../../sql-practice/02-data-types-ddl/023-decimal-vs-float-vs-double.md)

**Q.**

Which numeric type should you use for money, and why? Show the rounding errors of FLOAT/DOUBLE, the exact behaviour of DECIMAL, and the precision/scale overflow rules in MySQL and PostgreSQL.

**A.**

```sql
-- ============================================
-- SETUP (MySQL) — run this first
-- ============================================

CREATE TABLE wallet_txn (
  id         INT PRIMARY KEY,
  amount_dec DECIMAL(12,2),   -- exact: 10 digits before the point, 2 after
  amount_flt FLOAT,           -- 4-byte binary approx (~7 digits)
  amount_dbl DOUBLE           -- 8-byte binary approx (~15-16 digits)
);

INSERT INTO wallet_txn VALUES
  (1, 0.10, 0.10, 0.10),
  (2, 0.20, 0.20, 0.20),
  (3, 19.99, 19.99, 19.99);

-- ============================================
-- SOLUTION
-- ============================================

-- 1) Summing 0.10 + 0.20 in each type
SELECT SUM(amount_dec) AS sum_dec, SUM(amount_flt) AS sum_flt, SUM(amount_dbl) AS sum_dbl
FROM wallet_txn WHERE id IN (1, 2);
-- sum_dec | sum_flt             | sum_dbl
-- 0.30    | 0.30000000447034836 | 0.30000000000000004

-- 2) Equality test
SELECT 0.1 + 0.2 = 0.3 AS decimal_literal_equal,      -- MySQL literals 0.1 are DECIMAL
       0.1e0 + 0.2e0 = 0.3e0 AS double_equal;         -- 1e0 forces DOUBLE
-- decimal_literal_equal | double_equal
-- 1                     | 0

-- 3) Equality on a FLOAT column fails to match what you typed
SELECT id FROM wallet_txn WHERE amount_flt = 0.1;      -- Empty set: stored FLOAT is 0.100000001490116...
SELECT id FROM wallet_txn WHERE amount_dec = 0.10;     -- returns id 1 (exact match)

-- 4) Tax calculation stays exact with DECIMAL
SELECT ROUND(SUM(amount_dec) * 1.18, 2) AS with_gst FROM wallet_txn;
-- with_gst
-- 23.94              (20.29 * 1.18 = 23.9422 -> 23.94)

-- 5) FLOAT loses cents at large values (7 significant digits)
SELECT CAST(10000000.01 AS FLOAT) AS float_loses_cents;
-- 10000000

-- 6) Precision/scale overflow (strict mode = ERROR)
INSERT INTO wallet_txn VALUES (4, 12345678901.999, 0, 0);
-- ERROR 1264 (22003): Out of range value for column 'amount_dec' at row 1
-- (with sql_mode='' it clamps to 9999999999.99 — verified)

-- 7) Division keeps scale in DECIMAL, DOUBLE keeps digits
SELECT 1/3 AS dec_div, 1e0/3 AS dbl_div;
-- 0.3333 | 0.3333333333333333

-- ============================================
-- EXPECTED OUTPUT
-- ============================================
-- All numbers above were copied from MySQL 9.1.0 runs. (div_precision_increment = 4,
-- so 1/3 shows 4 decimals.)
```

DECIMAL stores decimal digits (MySQL packs 9 digits per 4 bytes; PgSQL NUMERIC is arbitrary-precision base-10000), so base-10 fractions stay exact. FLOAT/DOUBLE keep a binary mantissa; 0.1 is a repeating fraction in base 2, so tiny errors appear and grow when summed.
हिंदी: DECIMAL base-10 digits रखता है इसलिए exact; FLOAT/DOUBLE binary में 0.1 सही store नहीं कर पाते।

## [Q024. DATETIME vs TIMESTAMP — MySQL Storage Difference](../../sql-practice/02-data-types-ddl/024-datetime-vs-timestamp-mysql.md)

**Q.**

In MySQL, what is the difference between DATETIME and TIMESTAMP in range, storage, and time-zone handling? When would you choose each? Show the session time-zone effect and the 2038 limit.

**A.**

```sql
-- ============================================
-- SETUP (MySQL 8.0+ / 9.x) — run this first
-- ============================================

SET time_zone = '+00:00';

CREATE TABLE audit_events (
  id          INT PRIMARY KEY AUTO_INCREMENT,
  event_name  VARCHAR(50),
  occurred_dt DATETIME,                      -- wall clock, no conversion
  occurred_ts TIMESTAMP NULL,                -- UTC internally, converted per session
  updated_at  TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
);

-- ============================================
-- SOLUTION
-- ============================================

-- Step 1: insert the same literal into both columns while session tz = UTC
INSERT INTO audit_events (event_name, occurred_dt, occurred_ts)
VALUES ('login', '2024-06-01 12:00:00', '2024-06-01 12:00:00');

SELECT event_name, occurred_dt, occurred_ts FROM audit_events;
-- event_name | occurred_dt         | occurred_ts
-- login      | 2024-06-01 12:00:00 | 2024-06-01 12:00:00

-- Step 2: read it back from a session in India (+05:30)
SET time_zone = '+05:30';
SELECT event_name, occurred_dt, occurred_ts FROM audit_events;
-- event_name | occurred_dt         | occurred_ts
-- login      | 2024-06-01 12:00:00 | 2024-06-01 17:30:00    <- TIMESTAMP shifted, DATETIME did not

-- Step 3: the 2038 limit — TIMESTAMP rejects out-of-range values (strict mode)
SET time_zone = '+00:00';
INSERT INTO audit_events (event_name, occurred_ts) VALUES ('edge',  '2038-01-19 03:14:07');   -- OK
INSERT INTO audit_events (event_name, occurred_ts) VALUES ('edge2', '2038-01-19 03:14:08');
-- ERROR 1292 (22007): Incorrect datetime value: '2038-01-19 03:14:08' for column 'occurred_ts' at row 1
INSERT INTO audit_events (event_name, occurred_ts) VALUES ('far_future', '2100-01-01 00:00:00');
-- ERROR 1292 (22007): Incorrect datetime value: '2100-01-01 00:00:00' for column 'occurred_ts' at row 1

-- DATETIME has no such limit:
INSERT INTO audit_events (event_name, occurred_dt) VALUES ('legacy_date', '9999-12-31 23:59:59');
SELECT event_name, occurred_dt FROM audit_events WHERE event_name = 'legacy_date';
-- legacy_date | 9999-12-31 23:59:59

-- Step 4: auto-maintained "last modified" column
UPDATE audit_events SET event_name = 'login2' WHERE id = 1;     -- updated_at becomes NOW()
SELECT id, event_name, updated_at FROM audit_events WHERE id = 1;
-- 1 | login2 | 2026-11-06 05:19:15   (value = time of your run)

-- Step 5: fractional seconds (both support up to 6 digits: DATETIME(6), TIMESTAMP(6))
SELECT NOW(), NOW(6);
-- 2026-11-06 05:19:15 | 2026-11-06 05:19:15.801644      (time of your run)

-- ============================================
-- EXPECTED OUTPUT
-- ============================================
-- Copied from MySQL 9.1.0 runs (explicit_defaults_for_timestamp = ON, the 8.0+ default).
-- Storage: TIMESTAMP 4 bytes (+0-3 for fractions); DATETIME 5 bytes (+0-3), since MySQL 5.6.4.
```

On write, TIMESTAMP converts the session-zone literal to UTC epoch seconds; on read it converts back using the reader's `time_zone`, so one stored instant looks different per session. DATETIME is just packed Y-M-D H:M:S bytes with zero zone logic, so the app must manage zones itself.
हिंदी: TIMESTAMP read/write पर session timezone से convert होता है; DATETIME कोई conversion नहीं करता।

## [Q025. TIMESTAMP WITH TIME ZONE vs WITHOUT (PgSQL)](../../sql-practice/02-data-types-ddl/025-timestamptz-vs-timestamp-pgsql.md)

**Q.**

What is the difference between `TIMESTAMP` (without time zone) and `TIMESTAMPTZ` (with time zone) in PostgreSQL? Show how the session `TimeZone` changes what you read back, what `AT TIME ZONE` does, and which one you should use by default.

**A.**

```sql
-- ============================================
-- SETUP (PostgreSQL) — run this first
-- ============================================

SET TIME ZONE 'UTC';

CREATE TABLE flight_schedule (
  id            SERIAL PRIMARY KEY,
  flight_no     VARCHAR(10),
  departs_naive TIMESTAMP,        -- = TIMESTAMP WITHOUT TIME ZONE
  departs_tz    TIMESTAMPTZ       -- = TIMESTAMP WITH TIME ZONE
);

-- Same literal with an explicit +05:30 offset into both columns
INSERT INTO flight_schedule (flight_no, departs_naive, departs_tz)
VALUES ('AI101', '2024-06-01 12:00:00+05:30', '2024-06-01 12:00:00+05:30');

-- ============================================
-- SOLUTION
-- ============================================

-- Session in UTC. (::text so you see exactly what PostgreSQL prints)
SELECT flight_no, departs_naive::text AS naive, departs_tz::text AS tz FROM flight_schedule;
-- flight_no | naive               | tz
-- AI101     | 2024-06-01 12:00:00 | 2024-06-01 06:30:00+00      <- offset IGNORED by naive, honoured by tz

SET TIME ZONE 'Asia/Kolkata';
SELECT flight_no, departs_naive::text AS naive, departs_tz::text AS tz FROM flight_schedule;
-- AI101     | 2024-06-01 12:00:00 | 2024-06-01 12:00:00+05:30   <- same instant, shown in IST

SET TIME ZONE 'America/New_York';
SELECT flight_no, departs_naive::text AS naive, departs_tz::text AS tz FROM flight_schedule;
-- AI101     | 2024-06-01 12:00:00 | 2024-06-01 02:30:00-04      <- naive never changes; tz follows session

-- AT TIME ZONE converts between the two kinds (the result type flips!)
SET TIME ZONE 'UTC';
SELECT ('2024-06-01 12:00:00'::timestamp AT TIME ZONE 'Asia/Kolkata')::text AS naive_read_as_ist;
-- 2024-06-01 06:30:00+00         timestamp  -> timestamptz  ("this wall clock was in IST")

SELECT ('2024-06-01 12:00:00+05:30'::timestamptz AT TIME ZONE 'Asia/Kolkata')::text AS ist_wall_clock;
-- 2024-06-01 12:00:00            timestamptz -> timestamp   ("what did a clock in IST show?")

SELECT pg_typeof(departs_tz AT TIME ZONE 'UTC') AS result_type FROM flight_schedule;
-- timestamp without time zone

-- A zone written inside a literal is dropped when cast to plain timestamp:
SELECT '2024-06-01 12:00:00 Asia/Kolkata'::timestamp::text AS naive_silently_drops_zone;
-- 2024-06-01 12:00:00

-- Storage: identical
SELECT pg_column_size(departs_naive) a, pg_column_size(departs_tz) b FROM flight_schedule;
-- a | b
-- 8 | 8

-- now() returns timestamptz; localtimestamp returns plain timestamp
SELECT pg_typeof(now()) AS now_type, pg_typeof(localtimestamp) AS lt_type;
-- timestamp with time zone | timestamp without time zone

-- ============================================
-- EXPECTED OUTPUT
-- ============================================
-- All results copied from PostgreSQL 18 via PGlite. Printed values for timestamptz depend
-- on the session TimeZone at the moment you run it (that is the whole point).
```

On input, TIMESTAMPTZ converts the literal (using its offset, or the session zone if none is given) to UTC; on output it converts UTC to the session zone. TIMESTAMP does neither, so it only has meaning if every writer and reader agree on an implicit zone.
हिंदी: TIMESTAMPTZ input पर UTC में बदलता है और output पर session zone में; TIMESTAMP कुछ नहीं बदलता।

## [Q026. ENUM Type — MySQL vs PgSQL Approach](../../sql-practice/02-data-types-ddl/026-enum-type-mysql-vs-pgsql.md)

**Q.**

How do ENUMs work in MySQL vs PostgreSQL? Show ordering, invalid-value handling, and adding values later. What are the alternatives (lookup table, CHECK constraint) and when would you avoid ENUM?

**A.**

```sql
-- ============================================
-- SETUP (MySQL) — run this first
-- ============================================

CREATE TABLE support_tickets (
  id       INT PRIMARY KEY AUTO_INCREMENT,
  subject  VARCHAR(100),
  priority ENUM('low','medium','high','urgent') NOT NULL DEFAULT 'medium'
);

INSERT INTO support_tickets (subject, priority) VALUES
  ('Login broken',   'urgent'),
  ('Typo on page',   'low'),
  ('Slow dashboard', 'high'),
  ('Feature ask',    'medium');

-- ============================================
-- SOLUTION (MySQL 9.1.0, all verified)
-- ============================================

-- 1) ORDER BY uses the internal index (definition order), not the text
SELECT subject, priority, priority + 0 AS enum_index
FROM support_tickets ORDER BY priority DESC;
-- subject        | priority | enum_index
-- Login broken   | urgent   | 4
-- Slow dashboard | high     | 3
-- Feature ask    | medium   | 2
-- Typo on page   | low      | 1

-- 2) Alphabetical order needs a cast
SELECT subject, priority FROM support_tickets ORDER BY CAST(priority AS CHAR);
-- Slow dashboard high | Typo on page low | Feature ask medium | Login broken urgent

-- 3) Filter by label or by index (index form is a trap: 2 = 'medium')
SELECT subject FROM support_tickets WHERE priority = 'high';   -- Slow dashboard
SELECT subject FROM support_tickets WHERE priority = 2;        -- Feature ask

-- 4) Invalid value: strict mode => error
INSERT INTO support_tickets (subject, priority) VALUES ('Bad value', 'critical');
-- ERROR 1265 (01000): Data truncated for column 'priority' at row 1
-- With sql_mode='' it silently stores the special empty-string error value '' (index 0).

-- 5) Add a value at the END (documented as a metadata-only change); middle/reorder rebuilds the table
--    (ALTER ran fine on MySQL 9.1.0; INSTANT-vs-rebuild timing itself was not measured)
ALTER TABLE support_tickets
  MODIFY priority ENUM('low','medium','high','urgent','blocker') NOT NULL DEFAULT 'medium';

-- ============================================
-- PostgreSQL version (verified on PostgreSQL 18 via PGlite)
-- ============================================
CREATE TYPE ticket_priority AS ENUM ('low','medium','high','urgent');

CREATE TABLE support_tickets (
  id       SERIAL PRIMARY KEY,
  subject  VARCHAR(100),
  priority ticket_priority NOT NULL DEFAULT 'medium'
);
INSERT INTO support_tickets (subject, priority) VALUES
  ('Login broken','urgent'),('Typo on page','low'),('Slow dashboard','high'),('Feature ask','medium');

SELECT subject, priority FROM support_tickets ORDER BY priority DESC;
-- Login broken | urgent / Slow dashboard | high / Feature ask | medium / Typo on page | low

SELECT subject FROM support_tickets WHERE priority >= 'high' ORDER BY subject;   -- comparison by enum order
-- Login broken, Slow dashboard

INSERT INTO support_tickets (subject, priority) VALUES ('Bad value','critical');
-- ERROR: invalid input value for enum ticket_priority: "critical"

SELECT enum_range(NULL::ticket_priority);          -- {low,medium,high,urgent}
ALTER TYPE ticket_priority ADD VALUE 'blocker' AFTER 'urgent';   -- no rewrite; can place anywhere
SELECT enum_range(NULL::ticket_priority);          -- {low,medium,high,urgent,blocker}
SELECT pg_column_size('high'::ticket_priority);    -- 4

-- ============================================
-- EXPECTED OUTPUT
-- ============================================
-- Shown inline above. Row order is only deterministic where ORDER BY is given.
```

Both engines store a compact numeric position and map it to the label, so comparisons and sorts follow the declared order and storage is small. PostgreSQL's separate type is reusable across tables and supports `ADD VALUE`; but neither engine lets you easily drop or rename-and-reorder labels in use (PgSQL can `RENAME VALUE`, not drop).
हिंदी: दोनों में label के पीछे number रहता है, इसलिए sort/compare declared order में होता है।

## [Q027. JSON vs JSONB — PgSQL Difference](../../sql-practice/02-data-types-ddl/027-json-vs-jsonb-pgsql.md)

**Q.**

What is the difference between `JSON` and `JSONB` in PostgreSQL? Cover storage, duplicate keys, key order, operators, indexing and equality. How does MySQL's JSON type compare?

**A.**

```sql
-- ============================================
-- SETUP (PostgreSQL) — run this first
-- ============================================

CREATE TABLE api_logs (
  id            SERIAL PRIMARY KEY,
  payload_json  JSON,
  payload_jsonb JSONB
);

-- Same document into both; note extra spaces and a DUPLICATE key "plan"
INSERT INTO api_logs (payload_json, payload_jsonb) VALUES (
  '{"user": "asha",   "plan": "pro", "plan": "free", "tags": ["a","b"]}',
  '{"user": "asha",   "plan": "pro", "plan": "free", "tags": ["a","b"]}'
);

-- ============================================
-- SOLUTION
-- ============================================

-- 1) What got stored?
SELECT payload_json::text AS json_text, payload_jsonb::text AS jsonb_text FROM api_logs;
-- json_text  | {"user": "asha",   "plan": "pro", "plan": "free", "tags": ["a","b"]}   <- verbatim
-- jsonb_text | {"plan": "free", "tags": ["a", "b"], "user": "asha"}   <- sorted, deduped, normalized

-- 2) Extraction operators work on both (->  returns json(b), ->> returns text)
SELECT payload_jsonb->>'plan' AS plan, payload_jsonb->'tags'->>0 AS first_tag, payload_json->>'plan' AS plan_json
FROM api_logs;
-- plan | first_tag | plan_json
-- free | a         | free        <- even JSON returns the LAST duplicate when read

-- 3) Containment / existence operators: JSONB only
SELECT id FROM api_logs WHERE payload_jsonb @> '{"plan":"free"}';       -- 1
SELECT id FROM api_logs WHERE payload_json  @> '{"plan":"free"}';
-- ERROR: operator does not exist: json @> unknown
SELECT payload_jsonb ? 'user' AS has_user, payload_jsonb ?| array['nope','plan'] AS has_any FROM api_logs;
-- true | true

-- 4) Indexing: GIN works on JSONB only
CREATE INDEX idx_payload_gin ON api_logs USING GIN (payload_jsonb);     -- OK
CREATE INDEX idx_payload_json_gin ON api_logs USING GIN (payload_json);
-- ERROR: data type json has no default operator class for access method "gin"

-- 5) Equality: JSONB yes, JSON no
SELECT '{"a":1,"b":2}'::jsonb = '{"b":2,"a":1}'::jsonb AS jsonb_equal;   -- true
SELECT '{"a":1,"b":2}'::json  = '{"b":2,"a":1}'::json;
-- ERROR: operator does not exist: json = json

-- 6) Modify in place (JSONB has rich functions)
SELECT jsonb_set(payload_jsonb, '{plan}', '"enterprise"') ->> 'plan' AS updated FROM api_logs;
-- enterprise

-- 7) Quirks
SELECT ('{"a": 1, "a": 2}'::jsonb)::text AS dup_key, ('[1,   2]'::json)::text AS json_ws;
-- {"a": 2} | [1,   2]
SELECT '{"a":"x\u0000y"}'::jsonb;
-- ERROR: unsupported Unicode escape sequence   (\u0000 is allowed in JSON, rejected by JSONB)

-- ============================================
-- EXPECTED OUTPUT
-- ============================================
-- Everything above was run on PostgreSQL 18 via PGlite (GIN index creation succeeded on
-- the tiny table; the index's real performance benefit was not benchmarked).
```

JSON is validated text, so every operator re-parses it; JSONB is parsed once on insert into a binary tree with unique, sorted keys, enabling fast key lookup, `@>` containment and GIN indexing. The price is a little extra insert time and loss of original formatting/duplicate keys.
हिंदी: JSON हर बार parse होता है; JSONB एक बार parse होकर index-योग्य बन जाता है, formatting चली जाती है।

## [Q028. UUID Primary Key vs BIGINT AUTO_INCREMENT](../../sql-practice/02-data-types-ddl/028-uuid-vs-bigint-auto-increment.md)

**Q.**

Should a primary key be a UUID or a BIGINT auto-increment? Compare size, index locality, insert performance, security/leakage and distributed-ID needs. How do you store UUIDs efficiently in MySQL and PostgreSQL?

**A.**

```sql
-- ============================================
-- SETUP (MySQL 8.0+ / 9.x) — run this first
-- ============================================

-- Option A: BIGINT AUTO_INCREMENT (default choice)
CREATE TABLE orders_seq (
  id          BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  customer_id INT NOT NULL,
  total       DECIMAL(10,2)
);

-- Option B: UUID stored compactly as BINARY(16)
CREATE TABLE orders_uuid (
  id          BINARY(16) PRIMARY KEY,
  customer_id INT NOT NULL,
  total       DECIMAL(10,2)
);

-- Option C: UUID as CHAR(36) — anti-pattern (36 bytes x utf8mb4 index overhead, copied into every secondary index)
CREATE TABLE orders_uuid_char (
  id          CHAR(36) PRIMARY KEY,
  customer_id INT NOT NULL,
  total       DECIMAL(10,2)
);

-- ============================================
-- SOLUTION
-- ============================================

INSERT INTO orders_seq (customer_id, total) VALUES (1, 99.50), (2, 10.00);
INSERT INTO orders_uuid VALUES (UUID_TO_BIN(UUID(), 1), 1, 99.50), (UUID_TO_BIN(UUID(), 1), 2, 10.00);
-- second arg 1 = swap_flag: moves the time-low/time-high parts to the front so keys are roughly ascending

SELECT id, customer_id FROM orders_seq;
-- id | customer_id
-- 1  | 1
-- 2  | 2

SELECT LENGTH(id) AS bin_bytes, LENGTH(BIN_TO_UUID(id, 1)) AS text_len FROM orders_uuid;
-- bin_bytes | text_len
-- 16        | 36              (two rows, same values)

-- What the swap flag does (known UUID v1 input):
SELECT HEX(UUID_TO_BIN('6ccd780c-baba-1026-9564-5b8c656024db'))    AS no_swap,
       HEX(UUID_TO_BIN('6ccd780c-baba-1026-9564-5b8c656024db', 1)) AS with_swap;
-- no_swap   | 6CCD780CBABA102695645B8C656024DB
-- with_swap | 1026BABA6CCD780C95645B8C656024DB      <- timestamp bytes now lead => sequential-ish
-- NOTE: the swap flag only helps with UUID v1 (MySQL's UUID()); random v4 stays random.

-- ============================================
-- PostgreSQL version (verified on PostgreSQL 18 via PGlite)
-- ============================================
CREATE TABLE orders_seq  (id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY, customer_id INT NOT NULL, total NUMERIC(10,2));
CREATE TABLE orders_uuid (id UUID PRIMARY KEY DEFAULT gen_random_uuid(),       customer_id INT NOT NULL, total NUMERIC(10,2));

SELECT pg_column_size(id) AS uuid_bytes, length(id::text) AS text_len, pg_typeof(id) AS typ FROM orders_uuid LIMIT 1;
-- uuid_bytes | text_len | typ
-- 16         | 36       | uuid          <- native 16-byte type, no BINARY(16) gymnastics needed
SELECT pg_column_size(1::bigint) AS bigint_bytes;                     -- 8
SELECT gen_random_uuid() <> gen_random_uuid() AS unique_each_call;    -- true  (v4, built in since PG 13)
SELECT uuidv7();                                                      -- e.g. 01a1af4d-de1c-7fff-8e50-7b68aeaf41f8 (time-ordered, PG 18+)
SELECT '123'::uuid;                                                   -- ERROR: invalid input syntax for type uuid: "123"
SELECT 'AAAAAAAA-bbbb-4ccc-8ddd-eeeeeeeeeeee'::uuid::text;            -- aaaaaaaa-bbbb-4ccc-8ddd-eeeeeeeeeeee (normalized lowercase)

-- ============================================
-- EXPECTED OUTPUT
-- ============================================
-- Copied from MySQL 9.1.0 and PostgreSQL 18 (PGlite). UUID values change on every run.
-- Insert-throughput / index-bloat claims below are standard B-tree behaviour; they were
-- NOT benchmarked in this run.
```

In InnoDB the primary key is the clustered index and is copied into every secondary index, so a 16-byte (or 36-byte text) key bloats everything and random keys split pages all over the tree. PostgreSQL heap tables are not clustered, so the penalty is mostly index-side (WAL volume, cache misses), but the same locality argument applies to the PK index.
हिंदी: InnoDB में PK हर secondary index में कॉपी होती है, इसलिए बड़ी और random PK सब कुछ भारी कर देती है।

## [Q029. SERIAL vs IDENTITY vs AUTO_INCREMENT](../../sql-practice/02-data-types-ddl/029-serial-vs-identity-vs-auto-increment.md)

**Q.**

How do you auto-generate surrogate keys in MySQL (AUTO_INCREMENT) and PostgreSQL (SERIAL vs GENERATED AS IDENTITY)? What are the differences, the gap behaviour, and which should you use in PostgreSQL today?

**A.**

```sql
-- ============================================
-- SETUP (MySQL) — run this first
-- ============================================

CREATE TABLE invoices (
  id     INT AUTO_INCREMENT PRIMARY KEY,
  number VARCHAR(20) UNIQUE,
  amount DECIMAL(10,2)
);

-- ============================================
-- SOLUTION (MySQL 9.1.0, verified)
-- ============================================

INSERT INTO invoices (number, amount) VALUES ('INV-1', 100), ('INV-2', 200);
SELECT LAST_INSERT_ID() AS last_id;
-- last_id = 1                 <- multi-row insert: returns the FIRST generated id

-- A FAILED insert still consumes an id => gap
INSERT INTO invoices (number, amount) VALUES ('INV-1', 999);
-- ERROR 1062 (23000): Duplicate entry 'INV-1' for key 'invoices.number'
INSERT INTO invoices (number, amount) VALUES ('INV-3', 300);
SELECT id, number FROM invoices ORDER BY id;
-- id | number
-- 1  | INV-1
-- 2  | INV-2
-- 4  | INV-3                  <- id 3 was burned by the failed insert (innodb_autoinc_lock_mode = 2)

-- Manual id bumps the counter forward
INSERT INTO invoices (id, number, amount) VALUES (100, 'INV-100', 1);
INSERT INTO invoices (number, amount) VALUES ('INV-101', 2);
SELECT id, number FROM invoices ORDER BY id;
-- 1 INV-1 | 2 INV-2 | 4 INV-3 | 100 INV-100 | 101 INV-101

-- Deleting the newest rows does NOT roll the counter back
DELETE FROM invoices WHERE id >= 100;
INSERT INTO invoices (number, amount) VALUES ('INV-AFTER-DELETE', 5);
SELECT MAX(id) AS max_id FROM invoices;
-- max_id = 102
SELECT AUTO_INCREMENT FROM information_schema.tables WHERE table_schema = DATABASE() AND table_name = 'invoices';
-- 103   (MySQL 8+ persists the counter across restarts; 5.7 recomputed MAX(id)+1 and could reuse ids)

-- ============================================
-- PostgreSQL version (verified on PostgreSQL 18 via PGlite)
-- ============================================
CREATE TABLE invoices_serial   (id SERIAL PRIMARY KEY, number VARCHAR(20) UNIQUE, amount NUMERIC(10,2));
CREATE TABLE invoices_identity (id INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY, number VARCHAR(20) UNIQUE, amount NUMERIC(10,2));
CREATE TABLE invoices_by_default (id INT GENERATED BY DEFAULT AS IDENTITY PRIMARY KEY, number VARCHAR(20) UNIQUE, amount NUMERIC(10,2));

INSERT INTO invoices_serial (number, amount) VALUES ('INV-1',100),('INV-2',200);
INSERT INTO invoices_serial (number, amount) VALUES ('INV-1',999);        -- ERROR: duplicate key value violates unique constraint "invoices_serial_number_key"
INSERT INTO invoices_serial (number, amount) VALUES ('INV-3',300) RETURNING id;
-- id = 4                                    <- gap again: sequences are non-transactional

-- Manual id does NOT move the sequence => later collision
INSERT INTO invoices_serial (id, number, amount) VALUES (50,'INV-50',1);   -- OK, sequence still at 4
-- ...four more normal inserts (INV-X..W) take ids 5,6,7,8; the sequence would hit 50 later => pkey violation

-- GENERATED ALWAYS blocks manual ids unless you explicitly override
INSERT INTO invoices_identity (number, amount) VALUES ('INV-1',100) RETURNING id;      -- 1
INSERT INTO invoices_identity (id, number, amount) VALUES (7,'INV-7',1);
-- ERROR: cannot insert a non-DEFAULT value into column "id"
INSERT INTO invoices_identity (id, number, amount) OVERRIDING SYSTEM VALUE VALUES (7,'INV-7',1) RETURNING id;   -- 7

-- BY DEFAULT identity has the same trap as SERIAL if you mix manual and automatic ids
INSERT INTO invoices_by_default (id, number, amount) VALUES (1,'INV-1',1);
INSERT INTO invoices_by_default (number, amount) VALUES ('INV-2',1);
-- ERROR: duplicate key value violates unique constraint "invoices_by_default_pkey"   (sequence also gave 1)

-- Introspection
SELECT pg_get_serial_sequence('invoices_serial','id')   AS serial_seq,
       pg_get_serial_sequence('invoices_identity','id') AS identity_seq;
-- public.invoices_serial_id_seq | public.invoices_identity_id_seq
SELECT column_default FROM information_schema.columns WHERE table_name='invoices_serial' AND column_name='id';
-- nextval('invoices_serial_id_seq'::regclass)          <- SERIAL = plain DEFAULT
SELECT is_identity, identity_generation FROM information_schema.columns WHERE table_name='invoices_identity' AND column_name='id';
-- YES | ALWAYS

-- Restart / resync
ALTER TABLE invoices_identity ALTER COLUMN id RESTART WITH 1000;
INSERT INTO invoices_identity (number, amount) VALUES ('INV-1000',1) RETURNING id;     -- 1000
SELECT setval(pg_get_serial_sequence('invoices_serial','id'), (SELECT MAX(id) FROM invoices_serial));   -- 50
INSERT INTO invoices_serial (number, amount) VALUES ('INV-NEXT',1) RETURNING id;       -- 51

-- ============================================
-- EXPECTED OUTPUT
-- ============================================
-- All values above copied from the real runs (MySQL 9.1.0 / PostgreSQL 18 via PGlite).
```

All three pull the next value from a counter that is deliberately outside transaction rollback (so concurrent inserts never block each other) — hence gaps after failures or rollbacks. IDENTITY differs from SERIAL by being a real column property (owned sequence, dropped with the table, permission-simple, `ALWAYS` guards against manual ids).
हिंदी: Counter transaction से बाहर रहता है इसलिए rollback पर भी id जल जाती है; IDENTITY sequence को column से सही जोड़ता है।

## [Q030. Constraints — PRIMARY KEY, UNIQUE, NOT NULL, CHECK, DEFAULT](../../sql-practice/02-data-types-ddl/030-constraints-pk-unique-notnull-check-default.md)

**Q.**

Define an `employees` table using PRIMARY KEY, UNIQUE, NOT NULL, CHECK, DEFAULT and a FOREIGN KEY. Show what error each constraint raises, how NULLs behave in UNIQUE and CHECK, and the MySQL vs PostgreSQL differences.

**A.**

```sql
-- ============================================
-- SETUP (run this first; MySQL 8.0.16+ / PostgreSQL — for PgSQL write NUMERIC instead of DECIMAL if you prefer)
-- ============================================

CREATE TABLE departments (
  id   INT PRIMARY KEY,
  name VARCHAR(50) NOT NULL UNIQUE
);

CREATE TABLE employees (
  id         INT PRIMARY KEY,                               -- unique + NOT NULL, one per table
  email      VARCHAR(100) NOT NULL,
  name       VARCHAR(100) NOT NULL,
  salary     DECIMAL(10,2) NOT NULL DEFAULT 30000.00,       -- DEFAULT used when column is omitted
  status     VARCHAR(10)   NOT NULL DEFAULT 'active',
  dept_id    INT,                                           -- nullable FK = "no department yet"
  joined_on  DATE,
  CONSTRAINT uq_emp_email   UNIQUE (email),                 -- name constraints: error messages & ALTER get clearer
  CONSTRAINT chk_emp_salary CHECK (salary >= 0),
  CONSTRAINT chk_emp_status CHECK (status IN ('active','inactive')),
  CONSTRAINT fk_emp_dept    FOREIGN KEY (dept_id) REFERENCES departments(id)
);

INSERT INTO departments VALUES (1, 'Engineering'), (2, 'Sales');
INSERT INTO employees (id, email, name, dept_id) VALUES (1, 'asha@corp.com', 'Asha', 1);

SELECT id, email, salary, status FROM employees;
-- id | email         | salary   | status
-- 1  | asha@corp.com | 30000.00 | active          <- salary and status came from DEFAULT

-- ============================================
-- SOLUTION: each violation and its error (each statement run on its own)
-- ============================================

-- PRIMARY KEY duplicate
INSERT INTO employees (id,email,name) VALUES (1,'x@corp.com','X');
-- MySQL: ERROR 1062 (23000): Duplicate entry '1' for key 'employees.PRIMARY'
-- PgSQL: ERROR: duplicate key value violates unique constraint "employees_pkey"

-- UNIQUE duplicate
INSERT INTO employees (id,email,name) VALUES (2,'asha@corp.com','Dup');
-- MySQL: ERROR 1062 (23000): Duplicate entry 'asha@corp.com' for key 'employees.uq_emp_email'
-- PgSQL: ERROR: duplicate key value violates unique constraint "uq_emp_email"

-- NOT NULL
INSERT INTO employees (id,email,name) VALUES (3,NULL,'NoEmail');
-- MySQL: ERROR 1048 (23000): Column 'email' cannot be null
-- PgSQL: ERROR: null value in column "email" of relation "employees" violates not-null constraint

-- CHECK
INSERT INTO employees (id,email,name,salary) VALUES (4,'neg@corp.com','Neg',-5);
-- MySQL: ERROR 3819 (HY000): Check constraint 'chk_emp_salary' is violated.
-- PgSQL: ERROR: new row for relation "employees" violates check constraint "chk_emp_salary"
INSERT INTO employees (id,email,name,status) VALUES (5,'st@corp.com','St','retired');
-- MySQL: ERROR 3819 ... 'chk_emp_status' is violated.   PgSQL: ... violates check constraint "chk_emp_status"

-- FOREIGN KEY: child side and parent side
INSERT INTO employees (id,email,name,dept_id) VALUES (6,'fk@corp.com','Fk',99);
-- MySQL: ERROR 1452 (23000): Cannot add or update a child row: a foreign key constraint fails (...)
-- PgSQL: ERROR: insert or update on table "employees" violates foreign key constraint "fk_emp_dept"
DELETE FROM departments WHERE id = 1;
-- MySQL: ERROR 1451 (23000): Cannot delete or update a parent row: a foreign key constraint fails (...)
-- PgSQL: ERROR: update or delete on table "departments" violates foreign key constraint "fk_emp_dept" on table "employees"

-- NULL is allowed in UNIQUE (multiple NULLs OK) — and passes CHECK (NULL = unknown, not false)
-- (here joined_on is NULL for both rows; the UNIQUE one is shown with a composite key below)
INSERT INTO employees (id,email,name,joined_on) VALUES (7,'ok1@corp.com','Ok1',NULL);
INSERT INTO employees (id,email,name,joined_on) VALUES (8,'ok2@corp.com','Ok2',NULL);

CREATE TABLE tmp_u (a INT, b INT, UNIQUE (a,b));
INSERT INTO tmp_u VALUES (1,NULL),(1,NULL);
SELECT COUNT(*) AS rows_with_null_dups FROM tmp_u;
-- rows_with_null_dups = 2          (both engines)

SELECT id, email, salary, status FROM employees ORDER BY id;
-- id | email         | salary   | status
-- 1  | asha@corp.com | 30000.00 | active
-- 7  | ok1@corp.com  | 30000.00 | active
-- 8  | ok2@corp.com  | 30000.00 | active

-- ============================================
-- EXPECTED OUTPUT
-- ============================================
-- Every error message above is the real text from MySQL 9.1.0 and PostgreSQL 18 (PGlite),
-- with the setup using DECIMAL(10,2) on MySQL and NUMERIC(10,2) on PGlite (identical in PgSQL).
-- In MySQL the FK error text also lists `q30`.`employees` etc. (schema name) — trimmed with "(...)".
```

Constraints are checked per statement inside the engine, atomically with the write, so no race or buggy client can bypass them. UNIQUE and CHECK use SQL three-valued logic: a NULL makes a UNIQUE comparison "unknown" (so it never conflicts) and a CHECK evaluate to unknown (which passes) — you must add NOT NULL when NULL should be rejected.
हिंदी: Constraint engine के अंदर चलते हैं; NULL UNIQUE में duplicate नहीं गिना जाता और CHECK में pass हो जाता है।

## [Q031. FOREIGN KEY — ON DELETE CASCADE vs SET NULL vs RESTRICT](../../sql-practice/02-data-types-ddl/031-fk-on-delete-cascade-vs-set-null-vs-restrict.md)

**Q.**

A parent row (`customers`) is deleted while child rows (`orders`) still reference it. Show what each referential action does: `ON DELETE CASCADE`, `ON DELETE SET NULL`, `ON DELETE RESTRICT` (and the default `NO ACTION`). Which one do you pick for orders, audit logs and optional references?

**A.**

```sql
-- ============================================
-- SETUP (run this first) — same SQL on MySQL 8+/9 and PostgreSQL
-- ============================================

CREATE TABLE customers (
  id   INT PRIMARY KEY,
  name VARCHAR(100)
);

-- CASCADE: child dies with parent
CREATE TABLE orders_cascade (
  id INT PRIMARY KEY, customer_id INT,
  FOREIGN KEY (customer_id) REFERENCES customers(id) ON DELETE CASCADE
);
-- SET NULL: child survives, link removed (column MUST be nullable)
CREATE TABLE orders_setnull (
  id INT PRIMARY KEY, customer_id INT NULL,
  FOREIGN KEY (customer_id) REFERENCES customers(id) ON DELETE SET NULL
);
-- RESTRICT: parent delete is refused while children exist
CREATE TABLE orders_restrict (
  id INT PRIMARY KEY, customer_id INT NOT NULL,
  FOREIGN KEY (customer_id) REFERENCES customers(id) ON DELETE RESTRICT
);

INSERT INTO customers VALUES (1,'Asha'),(2,'Bilal'),(3,'Chen');
INSERT INTO orders_cascade  VALUES (10,1),(11,1),(12,2);
INSERT INTO orders_setnull  VALUES (20,1),(21,2),(22,3);
INSERT INTO orders_restrict VALUES (30,3);

-- ============================================
-- SOLUTION
-- ============================================

-- Step 1: delete Chen (id 3) -> RESTRICT table blocks it
DELETE FROM customers WHERE id = 3;
-- MySQL : ERROR 1451 (23000): Cannot delete or update a parent row: a foreign key constraint fails ...
-- PgSQL : ERROR: update or delete on table "customers" violates RESTRICT setting of foreign key constraint ...

-- Step 2: delete Asha (id 1) -> works, CASCADE + SET NULL fire
DELETE FROM customers WHERE id = 1;

SELECT * FROM orders_cascade ORDER BY id;
SELECT * FROM orders_setnull ORDER BY id;
SELECT * FROM customers ORDER BY id;

-- ============================================
-- EXPECTED OUTPUT (identical on MySQL 9.1 and PGlite/PostgreSQL 18)
-- ============================================

-- orders_cascade (Asha's orders 10, 11 are gone):
-- id | customer_id
-- 12 | 2

-- orders_setnull (order 20 kept, customer_id nulled):
-- id | customer_id
-- 20 | NULL
-- 21 | 2
-- 22 | 3

-- customers (Chen survived because RESTRICT blocked step 1):
-- id | name
-- 2  | Bilal
-- 3  | Chen
```

The FK check runs when the parent row is deleted: CASCADE issues an implicit DELETE on children, SET NULL an implicit UPDATE, RESTRICT raises an error immediately. Step 1 failed as a whole statement, so nothing was removed for Chen.
हिंदी: FK action parent delete के समय child पर चलता है; RESTRICT error देकर पूरा statement रोक देता है।

## [Q032. ALTER TABLE — Add Column With Default Value (Online vs Offline)](../../sql-practice/02-data-types-ddl/032-alter-table-add-column-with-default-online-vs-offline.md)

**Q.**

You must add `status VARCHAR(20) NOT NULL DEFAULT 'active'` to a 200M-row `users` table in production. When is this a metadata-only change (instant), when does it rewrite the table, and how do you do it safely on MySQL and PostgreSQL?

**A.**

```sql
-- ============================================
-- SETUP (run this first)
-- ============================================

CREATE TABLE users (
  id         INT PRIMARY KEY,
  email      VARCHAR(100) NOT NULL,
  created_at DATE
);

INSERT INTO users VALUES
  (1,'a@x.com','2024-01-01'),
  (2,'b@x.com','2024-02-01'),
  (3,'c@x.com','2024-03-01');

-- ============================================
-- SOLUTION — MySQL 8.0+ (verified on 9.1.0)
-- ============================================

-- Step 1: ask for INSTANT explicitly -> if impossible, MySQL ERRORS instead of silently copying the table
ALTER TABLE users
  ADD COLUMN status VARCHAR(20) NOT NULL DEFAULT 'active',
  ALGORITHM=INSTANT;

-- Step 2: INPLACE + LOCK=NONE also works (no copy-lock), may be slower on huge tables
ALTER TABLE users
  ADD COLUMN score INT NOT NULL DEFAULT 0,
  ALGORITHM=INPLACE, LOCK=NONE;

-- Things that CANNOT be instant (MySQL refuses because we asked for it explicitly):
ALTER TABLE users ADD COLUMN tmp_calc INT DEFAULT (id*2), ALGORITHM=INSTANT;      -- expression default
-- ERROR 1845 (0A000): ALGORITHM=INSTANT is not supported for this operation. Try ALGORITHM=COPY/INPLACE.
ALTER TABLE users MODIFY email VARCHAR(50) NOT NULL, ALGORITHM=INSTANT;           -- type/length change
-- ERROR 1846 (0A000): ALGORITHM=INSTANT is not supported. Reason: Need to rebuild the table to change column type.
ALTER TABLE users ADD COLUMN bad INT, ALGORITHM=COPY, LOCK=NONE;                  -- COPY always locks writes
-- ERROR 1846 (0A000): LOCK=NONE is not supported. Reason: COPY algorithm requires a lock. Try LOCK=SHARED.

SELECT * FROM users ORDER BY id;

-- ============================================
-- EXPECTED OUTPUT (MySQL 9.1.0)
-- ============================================

-- id | email   | created_at | status | score
-- 1  | a@x.com | 2024-01-01 | active | 0
-- 2  | b@x.com | 2024-02-01 | active | 0
-- 3  | c@x.com | 2024-03-01 | active | 0
```

For a constant default the engine records the default in the table metadata and fills it lazily when old rows are read, so no row is touched. Naming `ALGORITHM=` makes the DDL fail fast instead of silently falling back to a blocking copy.
हिंदी: Constant default metadata में store होता है, rows touch नहीं होते; `ALGORITHM=` लिखने से गलत fallback की जगह error मिलता है।

## [Q033. Adding an Index to a Large Table — Zero Downtime Approach](../../sql-practice/02-data-types-ddl/033-adding-index-to-large-table-zero-downtime.md)

**Q.**

Your `orders` table has 500M rows and serves live traffic. How do you add an index on `(customer_id, created_at)` without blocking reads/writes? What can go wrong, and how do you check the index is valid?

**A.**

```sql
-- ============================================
-- SETUP (MySQL 8.0+; small demo data, the syntax is what matters)
-- ============================================

CREATE TABLE orders (
  id          INT AUTO_INCREMENT PRIMARY KEY,
  customer_id INT NOT NULL,
  status      VARCHAR(20) NOT NULL,
  created_at  DATETIME NOT NULL
);

INSERT INTO orders (customer_id, status, created_at) VALUES
  (42,'pending','2024-01-02 10:00:00'),
  (42,'shipped','2024-01-06 11:00:00'),
  (7, 'pending','2024-01-03 09:30:00');

-- ============================================
-- SOLUTION — MySQL
-- ============================================

-- Step 1: state intent explicitly; fails fast if an online build is impossible
ALTER TABLE orders
  ADD INDEX idx_orders_customer_created (customer_id, created_at),
  ALGORITHM=INPLACE, LOCK=NONE;

-- Step 2: confirm
SHOW INDEX FROM orders;
EXPLAIN SELECT id FROM orders WHERE customer_id = 42 AND created_at >= '2024-01-05';

-- Cases that are NOT fully online:
ALTER TABLE orders ADD INDEX idx_x (status), ALGORITHM=INSTANT;      -- ERROR 1845: INSTANT not supported for ADD INDEX
ALTER TABLE orders ADD FULLTEXT INDEX ft_s (status), LOCK=NONE;      -- ERROR 1846: Fulltext index creation requires a lock

-- ============================================
-- EXPECTED OUTPUT (MySQL 9.1.0)
-- ============================================

-- SHOW INDEX (key columns only):
-- Key_name                    | Seq_in_index | Column_name | Index_type
-- PRIMARY                     | 1            | id          | BTREE
-- idx_orders_customer_created | 1            | customer_id | BTREE
-- idx_orders_customer_created | 2            | created_at  | BTREE
--
-- EXPLAIN: key = idx_orders_customer_created, Extra = "Using where; Using index"
-- (observed on an EMPTY demo table: type=index, rows=1; plan on real data may differ, typically 'range')
```

INPLACE builds the B-tree from a table scan while logging concurrent DML into a side buffer and replaying it, so the table stays readable/writable. PostgreSQL's CONCURRENTLY does two table scans and waits for old transactions, trading speed (2-3x slower) for no write lock.
हिंदी: Index build के दौरान आने वाले writes log होकर बाद में apply होते हैं, इसलिए table चालू रहती है।

## [Q034. Computed / Generated Columns](../../sql-practice/02-data-types-ddl/034-computed-generated-columns.md)

**Q.**

Create `order_items` with a `line_total` that is always `unit_price * quantity * (1 - discount%)`, without app code or triggers. Explain STORED vs VIRTUAL, whether you can write to or index them, and the MySQL vs PostgreSQL differences.

**A.**

```sql
-- ============================================
-- SETUP — MySQL 8.0+ (verified on 9.1.0)
-- ============================================

CREATE TABLE order_items (
  id           INT PRIMARY KEY,
  product_name VARCHAR(100) NOT NULL,
  unit_price   DECIMAL(10,2) NOT NULL,
  quantity     INT NOT NULL,
  discount_pct DECIMAL(5,2) NOT NULL DEFAULT 0,
  -- STORED: physically saved, computed on INSERT/UPDATE
  line_total   DECIMAL(12,2) GENERATED ALWAYS AS
               (ROUND(unit_price * quantity * (1 - discount_pct / 100), 2)) STORED,
  -- VIRTUAL: computed on read, takes no space
  name_upper   VARCHAR(100) GENERATED ALWAYS AS (UPPER(product_name)) VIRTUAL
);

INSERT INTO order_items (id, product_name, unit_price, quantity, discount_pct) VALUES
  (1,'Keyboard', 49.99, 2,  0),
  (2,'Monitor', 199.50, 1, 10),
  (3,'USB Cable', 5.25, 10, 5);

-- ============================================
-- SOLUTION
-- ============================================

SELECT id, product_name, line_total, name_upper FROM order_items ORDER BY id;

-- Updating an input column recomputes automatically:
UPDATE order_items SET quantity = 3 WHERE id = 1;
SELECT id, line_total FROM order_items WHERE id = 1;

-- Writing to a generated column is rejected:
INSERT INTO order_items (id, product_name, unit_price, quantity, line_total) VALUES (4,'X',1,1,99);
-- MySQL: ERROR 3105 (HY000): The value specified for generated column 'line_total' ... is not allowed.

-- Indexes: both STORED and VIRTUAL columns can be indexed in MySQL
CREATE INDEX idx_line_total ON order_items (line_total);
CREATE INDEX idx_upper      ON order_items (name_upper);
EXPLAIN SELECT id FROM order_items WHERE name_upper = 'MONITOR';   -- type=ref, key=idx_upper

-- ============================================
-- EXPECTED OUTPUT (MySQL 9.1.0)
-- ============================================

-- id | product_name | line_total | name_upper
-- 1  | Keyboard     | 99.98      | KEYBOARD
-- 2  | Monitor      | 179.55     | MONITOR
-- 3  | USB Cable    | 49.88      | USB CABLE
--
-- After UPDATE quantity=3 for id=1:  line_total = 149.97
-- SHOW COLUMNS Extra:  line_total -> "STORED GENERATED",  name_upper -> "VIRTUAL GENERATED"
```

The expression is part of the table definition, so every write path (app, migration, manual SQL) gets the same value — no drift. STORED costs disk but reads are free and it is indexable everywhere; VIRTUAL saves disk but costs CPU on each read.
हिंदी: Expression table definition का हिस्सा है, इसलिए हर जगह से same value आती है, कभी mismatch नहीं।

## [Q036. Table Inheritance (PgSQL)](../../sql-practice/02-data-types-ddl/036-table-inheritance-pgsql.md)

**Q.**

Model `vehicles` with child tables `cars` and `trucks` using PostgreSQL `INHERITS`. How do queries on the parent behave, what is `ONLY`, and what are the gotchas (PK/FK/unique not inherited)? When should you NOT use it?

**A.**

```sql
-- ============================================
-- SETUP (PostgreSQL only; verified on PGlite = PostgreSQL 18.6)
-- ============================================

CREATE TABLE vehicles (
  id    SERIAL PRIMARY KEY,
  brand TEXT NOT NULL,
  year  INT
);
CREATE TABLE cars   (door_count INT)  INHERITS (vehicles);
CREATE TABLE trucks (payload_kg INT)  INHERITS (vehicles);

INSERT INTO vehicles (brand, year) VALUES ('Generic', 2000);
INSERT INTO cars   (brand, year, door_count) VALUES ('Honda', 2022, 4), ('Toyota', 2021, 2);
INSERT INTO trucks (brand, year, payload_kg) VALUES ('Tata', 2020, 5000);

-- ============================================
-- SOLUTION
-- ============================================

-- Step 1: parent query includes ALL descendants
SELECT * FROM vehicles ORDER BY id;

-- Step 2: ONLY = just the parent's own rows
SELECT * FROM ONLY vehicles ORDER BY id;

-- Step 3: which physical table did each row come from?
SELECT tableoid::regclass AS source_table, brand FROM vehicles ORDER BY brand;

-- Step 4: updating via the parent updates child rows too
UPDATE vehicles SET year = year + 1 WHERE brand = 'Honda';
SELECT * FROM cars ORDER BY id;

-- ============================================
-- EXPECTED OUTPUT
-- ============================================

-- Step 1:
-- id | brand   | year
-- 1  | Generic | 2000
-- 2  | Honda   | 2022
-- 3  | Toyota  | 2021
-- 4  | Tata    | 2020
--
-- Step 2:
-- id | brand   | year
-- 1  | Generic | 2000
--
-- Step 3:
-- source_table | brand
-- vehicles     | Generic
-- cars         | Honda
-- trucks       | Tata
-- cars         | Toyota
--
-- Step 4 (cars, Honda year bumped to 2023):
-- id | brand  | year | door_count
-- 2  | Honda  | 2023 | 4
-- 3  | Toyota | 2021 | 2
```

Each child is a real separate table; the parent scan is an "append" over parent plus children, and `tableoid` tells which one produced the row. `ONLY` removes the children from that scan. `SERIAL` shares the parent's sequence, so ids stay unique unless you override them.
हिंदी: हर child असली अलग table है; parent query सब children को जोड़कर पढ़ती है, `ONLY` से सिर्फ parent की rows आती हैं।

## [Q037. CHECK Constraints — Real Examples](../../sql-practice/02-data-types-ddl/037-check-constraints-real-examples.md)

**Q.**

Use CHECK constraints to enforce real business rules on a `products` table: positive price, sale price below price, non-negative stock, allowed status values, SKU format, and a valid date range. How does NULL interact with CHECK, and how do you add one to an existing big table?

**A.**

```sql
-- ============================================
-- SETUP — MySQL 8.0.16+ (verified on 9.1.0). PgSQL differences below.
-- ============================================

CREATE TABLE products (
  id         INT PRIMARY KEY,
  name       VARCHAR(100)  NOT NULL,
  price      DECIMAL(10,2) NOT NULL,
  sale_price DECIMAL(10,2) NULL,
  stock      INT           NOT NULL DEFAULT 0,
  status     VARCHAR(10)   NOT NULL DEFAULT 'draft',
  sku        VARCHAR(20)   NOT NULL,
  valid_from DATE          NOT NULL,
  valid_to   DATE          NULL,
  CONSTRAINT chk_price_positive CHECK (price > 0),
  CONSTRAINT chk_sale_lt_price  CHECK (sale_price IS NULL OR sale_price < price),
  CONSTRAINT chk_stock_nonneg   CHECK (stock >= 0),
  CONSTRAINT chk_status         CHECK (status IN ('draft','active','archived')),
  CONSTRAINT chk_sku_format     CHECK (sku REGEXP '^[A-Z]{3}-[0-9]{4}$'),   -- PgSQL: sku ~ '^[A-Z]{3}-[0-9]{4}$'
  CONSTRAINT chk_date_range     CHECK (valid_to IS NULL OR valid_to >= valid_from)
);

-- ============================================
-- SOLUTION
-- ============================================

INSERT INTO products VALUES (1,'Laptop',55000,49999,10,'active','LAP-0001','2024-01-01',NULL);   -- OK
INSERT INTO products VALUES (2,'Mouse',-5,NULL,10,'active','MOU-0001','2024-01-01',NULL);        -- violates chk_price_positive
INSERT INTO products VALUES (3,'Cable',100,150,10,'active','CAB-0001','2024-01-01',NULL);        -- violates chk_sale_lt_price
INSERT INTO products VALUES (4,'Pen',10,NULL,-1,'active','PEN-0001','2024-01-01',NULL);          -- violates chk_stock_nonneg
INSERT INTO products VALUES (5,'Pad',10,NULL,1,'deleted','PAD-0001','2024-01-01',NULL);          -- violates chk_status
INSERT INTO products VALUES (6,'Bag',10,NULL,1,'active','bag-1','2024-01-01',NULL);              -- violates chk_sku_format
INSERT INTO products VALUES (7,'Cap',10,NULL,1,'active','CAP-0001','2024-06-01','2024-01-01');   -- violates chk_date_range
INSERT INTO products VALUES (8,'Hat',10,NULL,1,'active','HAT-0001','2024-06-01',NULL);           -- OK (NULL sale_price/valid_to pass)
UPDATE products SET price = 0 WHERE id = 1;                                                     -- violates chk_price_positive

SELECT id, name, price, sale_price FROM products ORDER BY id;

-- ============================================
-- EXPECTED OUTPUT
-- ============================================

-- MySQL error text:  ERROR 3819 (HY000): Check constraint 'chk_price_positive' is violated.
-- PgSQL error text:  ERROR: new row for relation "products" violates check constraint "chk_price_positive"
-- (inserts 2-7 and the UPDATE each fail with their own constraint name; verified on both engines)
--
-- id | name   | price    | sale_price
-- 1  | Laptop | 55000.00 | 49999.00
-- 8  | Hat    | 10.00    | NULL
```

The engine evaluates every CHECK on INSERT and UPDATE; FALSE aborts the statement. Rules like `sale_price IS NULL OR sale_price < price` handle NULL explicitly, and named constraints give readable errors that your API can map to messages.
हिंदी: हर INSERT/UPDATE पर CHECK evaluate होता है; constraint को नाम दो ताकि error साफ़ दिखे।

## [Q038. DEFERRABLE Constraints (PgSQL)](../../sql-practice/02-data-types-ddl/038-deferrable-constraints-pgsql.md)

**Q.**

How do you swap two rows' `position` values under a UNIQUE constraint, or insert two rows that reference each other (department head and employee), without violating the constraint mid-transaction? Explain DEFERRABLE, INITIALLY DEFERRED/IMMEDIATE and `SET CONSTRAINTS`, and how to do it on MySQL.

**A.**

```sql
-- ============================================
-- SETUP (PostgreSQL; verified on PGlite = PostgreSQL 18.6)
-- ============================================

CREATE TABLE playlist_def (
  id       INT PRIMARY KEY,
  position INT NOT NULL,
  title    TEXT,
  CONSTRAINT uq_pos_def UNIQUE (position) DEFERRABLE INITIALLY IMMEDIATE
);
INSERT INTO playlist_def VALUES (1,1,'Intro'),(2,2,'Verse'),(3,3,'Chorus');

-- ============================================
-- SOLUTION — swap positions of Verse and Chorus
-- ============================================

-- Step 1: IMMEDIATE (default) mode checks per statement -> the first UPDATE already collides
BEGIN;
UPDATE playlist_def SET position = 3 WHERE id = 2;
-- ERROR: duplicate key value violates unique constraint "uq_pos_def"
ROLLBACK;

-- Step 2: defer the check to COMMIT
BEGIN;
SET CONSTRAINTS uq_pos_def DEFERRED;
UPDATE playlist_def SET position = 3 WHERE id = 2;    -- temporarily duplicate: allowed
UPDATE playlist_def SET position = 2 WHERE id = 3;    -- now consistent again
COMMIT;                                               -- constraint checked here: passes

SELECT * FROM playlist_def ORDER BY position;

-- Step 3: bonus - a DEFERRABLE (even INITIALLY IMMEDIATE) UNIQUE is checked at END OF STATEMENT,
-- so a bulk shift works without any SET CONSTRAINTS:
UPDATE playlist_def SET position = position + 1 WHERE position >= 2;
SELECT * FROM playlist_def ORDER BY position;

-- ============================================
-- EXPECTED OUTPUT
-- ============================================

-- After the swap:
-- id | position | title
-- 1  | 1        | Intro
-- 3  | 2        | Chorus
-- 2  | 3        | Verse
--
-- After the bulk +1 shift (a NON-deferrable UNIQUE fails the same UPDATE with
-- "duplicate key value violates unique constraint" — verified):
-- id | position | title
-- 1  | 1        | Intro
-- 3  | 3        | Chorus
-- 2  | 4        | Verse
```

Normal UNIQUE/FK checks happen immediately, row by row for non-deferrable unique indexes. A deferrable constraint queues its checks and runs them at COMMIT (or end of statement if IMMEDIATE), so intermediate states may be invalid as long as the final state is valid.
हिंदी: Intermediate state गलत हो सकती है, बस COMMIT पर final state सही होनी चाहिए।

## [Q039. Collation — utf8 vs utf8mb4 (MySQL) — Emoji Problem](../../sql-practice/02-data-types-ddl/039-collation-utf8-vs-utf8mb4-emoji-problem.md)

**Q.**

A MySQL `utf8` column rejects or mangles an emoji (`😀`). Why? Show the failure, the fix, and explain collations (case/accent sensitivity). How does PostgreSQL differ?

**A.**

```sql
-- ============================================
-- SETUP (MySQL 8.0+, verified on 9.1.0)
-- ============================================

SET NAMES utf8mb4;   -- client connection must also be utf8mb4

CREATE TABLE comments_legacy (id INT PRIMARY KEY, body VARCHAR(100))
  CHARACTER SET utf8mb3 COLLATE utf8mb3_general_ci;
CREATE TABLE comments_modern (id INT PRIMARY KEY, body VARCHAR(100))
  CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci;

INSERT INTO comments_modern VALUES (1,'Great product 😀'),(2,'café'),(3,'CAFE'),(4,'cafe');

-- ============================================
-- SOLUTION
-- ============================================

-- Step 1: the failure (strict sql_mode, the default)
INSERT INTO comments_legacy VALUES (1,'Great product 😀');
-- ERROR 1366 (HY000): Incorrect string value: '\xF0\x9F\x98\x80' for column 'body' at row 1

-- Step 1b: non-strict mode silently corrupts data instead (worse!)
SET SESSION sql_mode = '';
INSERT INTO comments_legacy VALUES (2,'Great product 😀');   -- Warning 1366, emoji becomes '?'
SET SESSION sql_mode = DEFAULT;
SELECT id, body, HEX(body) FROM comments_legacy;

-- Step 2: bytes vs chars on utf8mb4
SELECT id, body, CHAR_LENGTH(body) AS chars, LENGTH(body) AS bytes FROM comments_modern ORDER BY id;

-- Step 3: collation effects
SELECT id, body FROM comments_modern WHERE body = 'cafe' ORDER BY id;                              -- ai_ci: matches all 3
SELECT id, body FROM comments_modern WHERE body = 'cafe' COLLATE utf8mb4_0900_as_cs ORDER BY id;   -- exact match only

-- Step 4: the fix
ALTER TABLE comments_legacy CONVERT TO CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci;
INSERT INTO comments_legacy VALUES (3,'Now works 😀');

-- ============================================
-- EXPECTED OUTPUT (MySQL 9.1.0)
-- ============================================

-- Step 1b:  id | body            | HEX(body)
--           2  | Great product ? | 47726561742070726F64756374203F      (emoji lost; 0x3F = '?')
-- Step 2:   id | body            | chars | bytes
--           1  | Great product 😀 | 15    | 18        (emoji = 4 bytes)
--           2  | café            | 4     | 5         (é = 2 bytes)
--           3  | CAFE            | 4     | 4
--           4  | cafe            | 4     | 4
-- Step 3a:  ids 2, 3, 4 (café, CAFE, cafe)       Step 3b: id 4 only
-- Step 4:   id 2 stays 'Great product ?' (already corrupted - conversion can't restore it), id 3 = 'Now works 😀'
```

utf8mb4 is real UTF-8 (1-4 bytes); utf8mb3 can't hold code points above U+FFFF. A collation suffix means: `ai` accent-insensitive, `as` accent-sensitive, `ci` case-insensitive, `cs` case-sensitive. In MySQL 8.0+ the default is already `utf8mb4` / `utf8mb4_0900_ai_ci` (confirmed on 9.1.0).
हिंदी: utf8mb4 असली UTF-8 है; ai/as = accent, ci/cs = case sensitivity; 8.0+ में default पहले से utf8mb4 है।

## [Q040. Storage Engines — InnoDB vs MyISAM (MySQL)](../../sql-practice/02-data-types-ddl/040-storage-engines-innodb-vs-myisam-mysql.md)

**Q.**

What is the difference between InnoDB and MyISAM? Prove with SQL that MyISAM ignores transactions, name the other engines you should know, and explain how to migrate a MyISAM table to InnoDB.

**A.**

```sql
-- ============================================
-- SETUP (MySQL 8.0+, verified on 9.1.0)
-- ============================================

SELECT @@default_storage_engine;   -- InnoDB

CREATE TABLE accounts_innodb (id INT PRIMARY KEY, owner VARCHAR(50), balance DECIMAL(10,2)) ENGINE=InnoDB;
CREATE TABLE accounts_myisam (id INT PRIMARY KEY, owner VARCHAR(50), balance DECIMAL(10,2)) ENGINE=MyISAM;

INSERT INTO accounts_innodb VALUES (1,'Asha',1000),(2,'Bilal',500);
INSERT INTO accounts_myisam VALUES (1,'Asha',1000),(2,'Bilal',500);

-- ============================================
-- SOLUTION — does ROLLBACK work?
-- ============================================

START TRANSACTION;
UPDATE accounts_innodb SET balance = balance - 300 WHERE id = 1;
UPDATE accounts_myisam SET balance = balance - 300 WHERE id = 1;
ROLLBACK;   -- per MySQL docs a warning is raised (non-transactional table not rolled back); not captured in my run

SELECT 'innodb' AS engine, id, balance FROM accounts_innodb WHERE id = 1
UNION ALL
SELECT 'myisam', id, balance FROM accounts_myisam WHERE id = 1;

-- Which engines does this server support?
SELECT ENGINE, SUPPORT, TRANSACTIONS, XA, SAVEPOINTS FROM information_schema.ENGINES ORDER BY ENGINE;

-- ============================================
-- EXPECTED OUTPUT (MySQL 9.1.0)
-- ============================================

-- engine | id | balance
-- innodb | 1  | 1000.00     <- rolled back
-- myisam | 1  | 700.00      <- change persisted despite ROLLBACK
--
-- information_schema.ENGINES (trimmed): TRANSACTIONS = YES only for InnoDB (SUPPORT = DEFAULT);
--   MyISAM, MEMORY, CSV, ARCHIVE, BLACKHOLE, MRG_MYISAM: YES for support, NO for transactions;
--   FEDERATED and ndbcluster: SUPPORT = NO on this build.
```

InnoDB writes an undo log and redo log, so a ROLLBACK can reverse changes and a crash can be recovered. MyISAM writes straight to its data file with no undo, so each statement is permanent immediately and a writer locks the whole table.
हिंदी: InnoDB undo/redo log रखता है इसलिए rollback चलता है; MyISAM सीधे file में लिखता है, इसलिए बदलाव वापस नहीं होते।
