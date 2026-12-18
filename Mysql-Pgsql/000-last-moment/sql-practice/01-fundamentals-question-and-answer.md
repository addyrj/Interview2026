# Fundamentals Q&A

## Important scenario Q&A

**Q. Two pages of results contain the same row. What should you inspect?**

**A.** Verify a deterministic sort with a unique tie-breaker. Check whether writes between requests shifted offset pages, and test a cursor based on both sort fields.

## [Q001. SELECT with WHERE, ORDER BY, LIMIT](../../sql-practice/01-fundamentals/001-select-where-order-limit.md)

**Q.**

From an `employees` table, return the top 3 highest-paid people in Engineering or Sales who earn at least 90,000. Break salary ties deterministically, then show the "page 2" query (skip 2 rows, take 3) and explain the logical execution order of the clauses.

**A.**

```sql
-- ============================================
-- SETUP (run this first)
-- ============================================

CREATE TABLE employees (
  id        INT PRIMARY KEY,
  name      VARCHAR(100),
  dept      VARCHAR(50),
  salary    DECIMAL(10,2),
  hire_date DATE
);

INSERT INTO employees VALUES
  (1, 'Alice', 'Engineering', 120000, '2020-01-15'),
  (2, 'Bob',   'Engineering',  95000, '2021-03-20'),
  (3, 'Carol', 'Engineering',  95000, '2019-07-01'),  -- tied with Bob
  (4, 'Dave',  'Sales',        90000, '2022-05-10'),
  (5, 'Eve',   'Sales',        75000, '2023-01-05'),
  (6, 'Frank', 'Marketing',    80000, '2020-02-28'),
  (7, 'Grace', 'Marketing',    70000, '2021-08-15'),
  (8, 'Heidi', 'Support',      55000, '2020-11-30');

-- ============================================
-- SOLUTION
-- ============================================

-- Step 1: WHERE filters rows (dept list + salary floor)
-- Step 2: ORDER BY sorts; "id" is the tiebreaker so Bob/Carol order is stable
-- Step 3: LIMIT keeps only the first 3 sorted rows

SELECT id, name, dept, salary
FROM employees
WHERE dept IN ('Engineering', 'Sales')
  AND salary >= 90000
ORDER BY salary DESC, id ASC      -- id ASC = deterministic tiebreaker
LIMIT 3;

-- Page 2 style (skip 2, take 3) - same syntax in MySQL and PostgreSQL:
SELECT id, name, salary
FROM employees
ORDER BY salary DESC, id ASC
LIMIT 3 OFFSET 2;

-- ============================================
-- EXPECTED OUTPUT (identical on MySQL 9.1.0 and PGlite/PostgreSQL)
-- ============================================

-- Query 1:
-- id | name  | dept        | salary
-- ---+-------+-------------+-----------
--  1 | Alice | Engineering | 120000.00
--  2 | Bob   | Engineering |  95000.00
--  3 | Carol | Engineering |  95000.00
--
-- Query 2 (OFFSET 2):
-- id | name  | salary
-- ---+-------+----------
--  3 | Carol | 95000.00
--  4 | Dave  | 90000.00
--  6 | Frank | 80000.00
```

WHERE trims rows before sorting, so the sort works on fewer rows. ORDER BY with a unique tiebreaker (`id`) gives a total order, so LIMIT/OFFSET is repeatable. ORDER BY runs after SELECT, which is why it can use aliases.
हिंदी: WHERE पहले rows छाँटता है, फिर ORDER BY unique tiebreaker के साथ sort और अंत में LIMIT।

## [Q002. DISTINCT and Its Performance Impact](../../sql-practice/01-fundamentals/002-distinct-performance-impact.md)

**Q.**

From a `page_views` table, list the distinct countries, distinct (country, device) pairs, and the number of unique users. Then explain why `DISTINCT` can be slow, how an index helps, and why "DISTINCT to fix duplicate rows" is a code smell.

**A.**

```sql
-- ============================================
-- SETUP (run this first)
-- ============================================

CREATE TABLE page_views (
  id        INT PRIMARY KEY,
  user_id   INT,
  country   VARCHAR(20),
  device    VARCHAR(20),
  viewed_at DATE
);

INSERT INTO page_views VALUES
  (1, 101, 'IN', 'mobile',  '2024-05-01'),
  (2, 101, 'IN', 'mobile',  '2024-05-02'),
  (3, 101, 'IN', 'desktop', '2024-05-03'),
  (4, 102, 'US', 'mobile',  '2024-05-01'),
  (5, 103, 'IN', 'desktop', '2024-05-02'),
  (6, 103, 'IN', 'desktop', '2024-05-04'),
  (7, 104, NULL, 'mobile',  '2024-05-04'),   -- NULL country
  (8, 105, NULL, 'mobile',  '2024-05-05');   -- NULL counts as ONE distinct value

-- ============================================
-- SOLUTION
-- ============================================

-- Step 1: distinct single column (NULLs collapse into one NULL row)
SELECT DISTINCT country FROM page_views ORDER BY country;

-- Step 2: distinct applies to the COMBINATION of all selected columns
SELECT DISTINCT country, device FROM page_views ORDER BY country, device;

-- Step 3: counting unique values (COUNT(DISTINCT) ignores NULL)
SELECT COUNT(*)                   AS total_rows,
       COUNT(DISTINCT user_id)    AS unique_users,
       COUNT(DISTINCT country)    AS unique_countries
FROM page_views;

-- Step 4: index so the engine can skip duplicates instead of scanning everything
CREATE INDEX idx_pv_country ON page_views(country);

-- ============================================
-- EXPECTED OUTPUT
-- ============================================

-- Step 1 (NULL ordering DIFFERS: MySQL 9.1.0 puts NULL first, PostgreSQL/PGlite puts NULL last)
-- MySQL:        PostgreSQL:
-- NULL          IN
-- IN            US
-- US            NULL

-- Step 2 (MySQL; PostgreSQL same rows but NULL row last):
-- country | device
-- NULL    | mobile
-- IN      | desktop
-- IN      | mobile
-- US      | mobile

-- Step 3 (same on both):
-- total_rows | unique_users | unique_countries
--          8 |            5 |                2

-- MySQL 9.1.0 EXPLAIN SELECT DISTINCT country ... (after the index):
--   type=range, key=idx_pv_country, Extra="Using index for group-by"
-- EXPLAIN SELECT DISTINCT device ... (no index on device):
--   type=ALL, Extra="Using temporary"   <- full scan + temp table
```

DISTINCT compares the full tuple of selected columns, so adding a column can increase the result size. Without an index the engine builds a temp table / hash / sort to dedupe; with an index on the column it can jump between unique values (loose index scan in MySQL, index-only scan in PostgreSQL).
हिंदी: Selected सभी columns मिलकर unique माने जाते हैं; index न हो तो temp table/sort लगता है, index हो तो सीधे unique values पर कूदता है।

## [Q003. NULL Handling - IS NULL, COALESCE, IFNULL, NULLIF](../../sql-practice/01-fundamentals/003-null-handling-coalesce-nullif.md)

**Q.**

In a `customers` table, find customers with no phone, display "N/A" instead of NULL, treat empty strings as missing, avoid divide-by-zero, and explain why `= NULL` and `NOT IN (..., NULL)` return nothing and how aggregates treat NULL.

**A.**

```sql
-- ============================================
-- SETUP (run this first)
-- ============================================

CREATE TABLE customers (
  id          INT PRIMARY KEY,
  name        VARCHAR(50),
  phone       VARCHAR(20),
  discount    DECIMAL(5,2),
  referred_by INT
);

INSERT INTO customers VALUES
  (1, 'Asha',   '98100', 10.00, NULL),
  (2, 'Ben',    NULL,     0.00, 1),
  (3, 'Chitra', '',       NULL, 1),      -- empty string, NOT NULL
  (4, 'Dev',    NULL,     NULL, NULL);

-- ============================================
-- SOLUTION
-- ============================================

-- Step 1: find missing phones (IS NULL, never = NULL)
SELECT id, name FROM customers WHERE phone IS NULL;

-- Step 2: show a default for NULL (COALESCE is ANSI: works on both)
SELECT id, name, COALESCE(phone, 'N/A') AS phone_shown, COALESCE(discount, 0) AS disc
FROM customers ORDER BY id;

-- Step 3: treat '' as missing too -> NULLIF turns '' into NULL, COALESCE then defaults it
SELECT id, COALESCE(NULLIF(phone, ''), 'N/A') AS phone_clean
FROM customers ORDER BY id;

-- Step 4: safe division, NULLIF(0,0) -> NULL -> result NULL instead of an error
SELECT 10 / NULLIF(0, 0) AS safe_div;

-- Step 5: aggregates skip NULL
SELECT COUNT(*) AS all_rows, COUNT(phone) AS non_null_phone,
       AVG(discount) AS avg_disc, SUM(discount) AS sum_disc
FROM customers;

-- ============================================
-- EXPECTED OUTPUT
-- ============================================

-- Step 1:  id | name         ->  2 | Ben ,  4 | Dev
-- Step 2:  id | name   | phone_shown | disc
--           1 | Asha   | 98100       | 10.00
--           2 | Ben    | N/A         |  0.00
--           3 | Chitra | (empty)     |  0.00   <- '' is not NULL, so it is NOT replaced
--           4 | Dev    | N/A         |  0.00
--          (PostgreSQL prints disc as 10.00 / 0.00 / 0 / 0 because COALESCE(discount, 0)
--           types differ slightly in display; values are the same)
-- Step 3:  1 | 98100 ;  2 | N/A ;  3 | N/A ;  4 | N/A
-- Step 4:  safe_div = NULL
-- Step 5:  all_rows | non_null_phone | avg_disc            | sum_disc
--                 4 |              2 | 5.000000 (MySQL)    | 10.00
--                 4 |              2 | 5.0000000000000000 (PostgreSQL) | 10.00
--          AVG = 10/2 = 5, NOT 10/4: NULL rows are excluded from the average.
```

SQL uses three-valued logic (TRUE / FALSE / UNKNOWN) and WHERE keeps only TRUE rows. COALESCE and NULLIF are plain expressions that convert between NULL and real values. Aggregates other than COUNT(*) ignore NULL inputs.
हिंदी: SQL में true/false/unknown तीन values हैं और WHERE सिर्फ true रखता है; aggregates NULL को skip करते हैं।

## [Q004. LIKE vs ILIKE (PgSQL) - Pattern Matching](../../sql-practice/01-fundamentals/004-like-vs-ilike-pattern-matching.md)

**Q.**

Search a `products` table for names starting with "apple", containing "apple", and matching case-insensitively. Explain `%` vs `_`, escaping literal `%` / `_`, why MySQL and PostgreSQL behave differently on case, and why `LIKE '%x%'` cannot use a normal B-tree index.

**A.**

```sql
-- ============================================
-- SETUP (run this first)
-- ============================================

CREATE TABLE products (
  id   INT PRIMARY KEY,
  name VARCHAR(100),
  sku  VARCHAR(30)
);

INSERT INTO products VALUES
  (1, 'Apple iPhone 15',   'IP-15'),
  (2, 'apple watch',       'AW-9'),
  (3, 'Pineapple Juice',   'PJ_01'),
  (4, 'Samsung Galaxy',    'SG-24'),
  (5, '100% Cotton Shirt', 'SH-100'),
  (6, 'Applesauce',        'AS-1');

-- ============================================
-- SOLUTION
-- ============================================

-- Step 1: starts-with (prefix pattern, can use a B-tree index)
SELECT id, name FROM products WHERE name LIKE 'apple%' ORDER BY id;

-- Step 2: contains (leading % = no B-tree index)
SELECT id, name FROM products WHERE name LIKE '%apple%' ORDER BY id;

-- Step 3: portable case-insensitive search (works on BOTH engines)
SELECT id, name FROM products WHERE LOWER(name) LIKE 'apple%' ORDER BY id;

-- Step 4: single-character wildcard
SELECT id, name FROM products WHERE name LIKE '_pple%' ORDER BY id;

-- ============================================
-- EXPECTED OUTPUT
-- ============================================

-- Step 1  MySQL 9.1.0 (case-insensitive default collation): ids 1, 2, 6
--         PostgreSQL/PGlite (case-sensitive):               id 2 only  (apple watch)
-- Step 2  MySQL: ids 1, 2, 3, 6        PostgreSQL: ids 2, 3
-- Step 3  BOTH engines: ids 1, 2, 6  (Apple iPhone 15, apple watch, Applesauce)
-- Step 4  MySQL: ids 1, 2, 6           PostgreSQL: ids 1, 2, 6  ('_' matches A or a)
```

LIKE compares using the column's collation: MySQL defaults to a case-insensitive one, PostgreSQL's default is case-sensitive. Lowercasing the column makes both behave the same, at the cost of defeating a plain index (use a functional index on `LOWER(name)`). A prefix pattern has a fixed start, so a B-tree can range-scan it; a leading `%` forces a full scan.
हिंदी: LIKE collation के हिसाब से चलता है; दोनों में same result चाहिए तो LOWER() लगाओ, और leading `%` पर normal index काम नहीं करता।

## [Q005. IN vs EXISTS - Which Is Faster?](../../sql-practice/01-fundamentals/005-in-vs-exists-which-is-faster.md)

**Q.**

Find customers who have placed at least one order, and customers who have placed none. Compare `IN`, `EXISTS`, and `JOIN`, explain which is faster, and show the NULL trap with `NOT IN`.

**A.**

```sql
-- ============================================
-- SETUP (run this first)
-- ============================================

CREATE TABLE customers (
  id   INT PRIMARY KEY,
  name VARCHAR(50)
);

CREATE TABLE orders (
  id          INT PRIMARY KEY,
  customer_id INT,                 -- nullable on purpose (guest checkout)
  amount      DECIMAL(10,2)
);
CREATE INDEX idx_orders_cust ON orders(customer_id);   -- index on the correlated column

INSERT INTO customers VALUES (1,'Asha'), (2,'Ben'), (3,'Chitra'), (4,'Dev');
INSERT INTO orders VALUES
  (1, 1,    500),
  (2, 1,    250),
  (3, 3,    120),
  (4, NULL,  80);                  -- guest order, customer_id is NULL

-- ============================================
-- SOLUTION
-- ============================================

-- Step 1: customers WITH orders - IN
SELECT id, name FROM customers
WHERE id IN (SELECT customer_id FROM orders) ORDER BY id;

-- Step 2: same with EXISTS (correlated; stops at the first match per customer)
SELECT c.id, c.name FROM customers c
WHERE EXISTS (SELECT 1 FROM orders o WHERE o.customer_id = c.id) ORDER BY c.id;

-- Step 3: customers WITHOUT orders - NOT EXISTS (NULL-safe)
SELECT c.id, c.name FROM customers c
WHERE NOT EXISTS (SELECT 1 FROM orders o WHERE o.customer_id = c.id) ORDER BY c.id;

-- ============================================
-- EXPECTED OUTPUT (identical on MySQL 9.1.0 and PGlite)
-- ============================================

-- Step 1 and Step 2:        Step 3:
-- id | name                 id | name
--  1 | Asha                  2 | Ben
--  3 | Chitra                4 | Dev

-- MySQL 9.1.0 EXPLAIN FORMAT=TREE for BOTH the IN and the EXISTS version printed the same plan:
--   Nested loop inner join (LooseScan) -> covering index scan on idx_orders_cust
--   -> single-row PRIMARY lookup on customers
-- i.e. the optimizer turned both into the same semi-join.
```

A semi-join returns each outer row at most once, as soon as one match exists, so no duplicates and no full inner scan. Both syntaxes express a semi-join, and the optimizer picks the best physical plan. Index on `orders(customer_id)` is what really matters.
हिंदी: Semi-join हर outer row को एक बार लौटाता है; दोनों syntax वही बनते हैं, असली speed `orders(customer_id)` index से आती है।

## [Q006. BETWEEN and Edge Cases](../../sql-practice/01-fundamentals/006-between-and-edge-cases.md)

**Q.**

Use BETWEEN to filter amounts and dates on a `payments` table. What happens with reversed bounds, with a timestamp column and a date upper bound ("all of March"), with NULLs, and with strings? What is the safer pattern for date ranges?

**A.**

```sql
-- ============================================
-- SETUP (run this first)
-- ============================================

CREATE TABLE payments (
  id      INT PRIMARY KEY,
  amount  DECIMAL(10,2),
  paid_at TIMESTAMP NULL,
  grade   VARCHAR(5)
);

INSERT INTO payments VALUES
  (1, 100.00, '2024-03-01 00:00:00', 'a'),
  (2, 200.00, '2024-03-15 10:30:00', 'B'),
  (3, 200.01, '2024-03-31 00:00:00', 'c'),
  (4, 300.00, '2024-03-31 15:45:00', 'D'),   -- last day of March, afternoon
  (5, 400.00, '2024-04-01 00:00:00', 'e'),
  (6, NULL,   NULL,                  NULL);

-- ============================================
-- SOLUTION
-- ============================================

-- Step 1: inclusive on both ends (100 and 200 both match)
SELECT id, amount FROM payments WHERE amount BETWEEN 100 AND 200 ORDER BY id;

-- Step 2: reversed bounds = (x >= 200 AND x <= 100) = always false
SELECT id, amount FROM payments WHERE amount BETWEEN 200 AND 100 ORDER BY id;

-- Step 3: BETWEEN on a timestamp with date-only upper bound (the classic bug)
SELECT id, paid_at FROM payments
WHERE paid_at BETWEEN '2024-03-01' AND '2024-03-31' ORDER BY id;

-- Step 4: the safe pattern - half-open range [start, next_start)
SELECT id, paid_at FROM payments
WHERE paid_at >= '2024-03-01' AND paid_at < '2024-04-01' ORDER BY id;

-- ============================================
-- EXPECTED OUTPUT (identical on MySQL 9.1.0 and PGlite)
-- ============================================

-- Step 1: ids 1 (100.00), 2 (200.00)      <- id 3 (200.01) excluded, id 6 (NULL) excluded
-- Step 2: (0 rows)
-- Step 3: ids 1, 2, 3                     <- id 4 (Mar 31 15:45) is MISSING
-- Step 4: ids 1, 2, 3, 4                  <- correct; id 5 (Apr 1 00:00) rightly excluded
```

The date literal `'2024-03-31'` is cast to `2024-03-31 00:00:00`, so anything later that day fails `<=`. A half-open range `>= start AND < next_start` has no gap or overlap between consecutive ranges and also works for DATETIME, TIMESTAMP and fractional seconds. It also stays index-friendly (no function on the column).
हिंदी: `'2024-03-31'` का मतलब 00:00:00 है, इसलिए उस दिन की बाकी rows छूट जाती हैं; `>= start AND < next_start` हमेशा सही रहता है।

## [Q007. CASE WHEN - Output Question](../../sql-practice/01-fundamentals/007-case-when-output-question.md)

**Q.**

Predict the output: a grading query written as `CASE WHEN marks >= 40 THEN 'Pass' WHEN marks >= 60 THEN 'Second' WHEN marks >= 90 THEN 'Distinction' END`. What does each student get, what happens for NULL marks, and how do you fix it? Also show CASE for pivoting counts, custom ORDER BY and a conditional UPDATE.

**A.**

```sql
-- ============================================
-- SETUP (run this first)
-- ============================================

CREATE TABLE students (
  id    INT PRIMARY KEY,
  name  VARCHAR(50),
  marks INT,
  city  VARCHAR(20)
);

INSERT INTO students VALUES
  (1, 'Aman',   92, 'Delhi'),
  (2, 'Bina',   75, 'Pune'),
  (3, 'Chirag', 60, 'Delhi'),
  (4, 'Divya',  45, 'Pune'),
  (5, 'Esha',   NULL, 'Delhi'),    -- absent
  (6, 'Farid',  80, NULL);         -- unknown city

-- ============================================
-- SOLUTION
-- ============================================

-- Step 1: the BUGGY query - broadest condition first
SELECT name, marks,
  CASE WHEN marks >= 40 THEN 'Pass'
       WHEN marks >= 60 THEN 'Second'        -- unreachable!
       WHEN marks >= 90 THEN 'Distinction'   -- unreachable!
  END AS wrong_order
FROM students ORDER BY id;

-- Step 2: FIX - most specific first, add ELSE
SELECT name, marks,
  CASE WHEN marks >= 90 THEN 'Distinction'
       WHEN marks >= 60 THEN 'First'
       WHEN marks >= 40 THEN 'Pass'
       ELSE 'Fail'
  END AS result
FROM students ORDER BY id;

-- Step 3: handle NULL explicitly (before any comparison)
SELECT name,
  CASE WHEN marks IS NULL THEN 'Absent'
       WHEN marks >= 40   THEN 'Pass'
       ELSE 'Fail'
  END AS result
FROM students ORDER BY id;

-- ============================================
-- EXPECTED OUTPUT (identical on MySQL 9.1.0 and PGlite)
-- ============================================

-- Step 1 wrong_order:  Aman Pass | Bina Pass | Chirag Pass | Divya Pass | Esha NULL | Farid Pass
--                      (everyone >= 40 is "Pass"; Esha has no ELSE so NULL)
-- Step 2 result:       Aman Distinction | Bina First | Chirag First | Divya Pass
--                      Esha Fail  <- NULL fell to ELSE (misleading!) | Farid First
-- Step 3 result:       Aman Pass | Bina Pass | Chirag Pass | Divya Pass | Esha Absent | Farid Pass
```

Branches are checked in order and evaluation stops at the first TRUE, so ordering from most to least specific matters. `marks >= 40` with NULL gives UNKNOWN, which is not TRUE, so the branch is skipped. Test `IS NULL` first (or use ELSE deliberately).
हिंदी: पहली true branch जीतती है, इसलिए specific शर्त पहले रखो; NULL पर comparison UNKNOWN होता है, तो `IS NULL` पहले check करो।

## [Q008. Type Casting - CAST vs :: (PgSQL)](../../sql-practice/01-fundamentals/008-type-casting-cast-vs-double-colon.md)

**Q.**

Convert strings to numbers and dates, numbers to text, and avoid integer-division surprises. Compare `CAST(x AS type)`, the PostgreSQL `x::type` shorthand and MySQL's `CONVERT`. What happens on `'10abc'`, and which target type names does each engine accept?

**A.**

```sql
-- ============================================
-- SETUP: no tables needed, literals are enough
-- ============================================

-- ============================================
-- SOLUTION
-- ============================================

-- Step 1: string -> integer
-- MySQL:
SELECT CAST('123' AS SIGNED) AS n;           -- 123
-- PostgreSQL:
SELECT CAST('123' AS INTEGER) AS n;          -- 123
SELECT '123'::INTEGER AS n;                  -- 123 (shorthand)

-- Step 2: string -> date (works in BOTH engines with CAST)
SELECT CAST('2024-03-15' AS DATE) AS d;      -- 2024-03-15
-- PostgreSQL only: SELECT '2024-03-15'::DATE;

-- Step 3: decimal rounding - cast to fewer decimals ROUNDS (does not truncate)
SELECT CAST(12.567 AS DECIMAL(10,1)) AS dec1;   -- 12.6 on both engines

-- Step 4: decimal -> integer also rounds
-- MySQL:      SELECT CAST(12.567 AS SIGNED);    -- 13
-- PostgreSQL: SELECT CAST(12.567 AS INTEGER);   -- 13

-- Step 5: number -> text
-- MySQL:      SELECT CAST(123 AS CHAR);         -- '123'
-- PostgreSQL: SELECT CAST(123 AS VARCHAR(10));  -- '123'   (or AS TEXT)

-- Step 6: integer division
SELECT 7 / 2;
-- MySQL:      3.5000   (/ is always decimal division; use 7 DIV 2 for 3)
-- PostgreSQL: 3        (int / int = int; use 7 / 2.0 or 7::numeric / 2 for 3.5)

-- ============================================
-- EXPECTED OUTPUT (what I actually saw)
-- ============================================

-- MySQL 9.1.0:  CAST('123' AS SIGNED)=123 | CAST('2024-03-15' AS DATE)=2024-03-15
--               CAST(12.567 AS DECIMAL(10,1))=12.6 | CAST(12.567 AS SIGNED)=13 | 7/2=3.5000
-- PGlite:       CAST('123' AS INTEGER)=123 | '123'::INTEGER=123 | CAST('2024-03-15' AS DATE)=2024-03-15
--               12.6 | CAST(12.567 AS INTEGER)=13 | 7/2=3 | 7/2.0=3.5000000000000000
```

CAST tells the engine to convert using the target type's input rules; `::` is the same operation with PostgreSQL's operator syntax. MySQL silently coerces mixed-type expressions, PostgreSQL requires an explicit cast when types do not match. Casting a decimal to a narrower decimal or integer rounds to nearest.
हिंदी: CAST target type के rules से convert करता है; MySQL mismatch पर चुपचाप convert करता है, PostgreSQL में explicit cast चाहिए।

## [Q009. String Functions - CONCAT, SUBSTRING, TRIM, UPPER, LOWER](../../sql-practice/01-fundamentals/009-string-functions-concat-substring-trim.md)

**Q.**

Clean a `contacts` table: build a full name from messy parts (spaces, NULL middle name), normalise case, extract the email domain, and count characters. Which behaviours differ between MySQL and PostgreSQL (NULL in CONCAT, `||`, negative SUBSTRING, LENGTH on Unicode)?

**A.**

```sql
-- ============================================
-- SETUP (run this first)
-- ============================================

CREATE TABLE contacts (
  id         INT PRIMARY KEY,
  first_name VARCHAR(30),
  last_name  VARCHAR(30),
  email      VARCHAR(80),
  middle     VARCHAR(30)
);

INSERT INTO contacts VALUES
  (1, '  aditya ', 'RANJAN', 'Aditya.Ranjan@Example.COM', NULL),   -- padded name, no middle
  (2, 'meera',     'Iyer',   'meera@corp.in',             'K');

-- ============================================
-- SOLUTION
-- ============================================

-- Step 1: CONCAT_WS skips NULL parts and takes a separator (works on both engines)
SELECT id, CONCAT_WS(' ', TRIM(first_name), middle, last_name) AS full_name
FROM contacts ORDER BY id;

-- Step 2: TRIM + case functions
SELECT id, UPPER(TRIM(first_name)) AS up, LOWER(email) AS low_email FROM contacts ORDER BY id;

-- Step 3: domain = text after '@'  (POSITION + SUBSTRING is portable)
SELECT id, LOWER(SUBSTRING(email, POSITION('@' IN email) + 1)) AS domain
FROM contacts ORDER BY id;

-- Step 4: length before / after TRIM
SELECT id, LENGTH(first_name) AS len_raw, LENGTH(TRIM(first_name)) AS len_trim
FROM contacts ORDER BY id;

-- ============================================
-- EXPECTED OUTPUT (identical on MySQL 9.1.0 and PGlite)
-- ============================================

-- Step 1: 1 | aditya RANJAN      2 | meera K Iyer
-- Step 2: 1 | ADITYA | aditya.ranjan@example.com     2 | MEERA | meera@corp.in
-- Step 3: 1 | example.com        2 | corp.in
-- Step 4: 1 | 9 | 6              2 | 5 | 5
```

TRIM strips leading and trailing spaces so the padded name becomes `aditya`; CONCAT_WS drops the NULL middle name without producing a double space or NULL result. `POSITION('@' IN email)` finds the separator and SUBSTRING takes the rest of the string. Functions on a column stop plain-index use, so normalise on write or add a functional index.
हिंदी: TRIM किनारे के spaces हटाता है, CONCAT_WS NULL को छोड़ देता है, और POSITION + SUBSTRING से `@` के बाद का हिस्सा मिलता है।

## [Q010. Date/Time Functions - NOW(), DATEDIFF, DATE_ADD](../../sql-practice/01-fundamentals/010-date-time-functions.md)

**Q.**

On a `subscriptions` table, compute days since start, add one month, subtract 7 days, hours until expiry, format a year-month label and find the month end. Show the MySQL and PostgreSQL versions, because `DATEDIFF`, `DATE_ADD` and `DATE_FORMAT` do not exist in PostgreSQL.

**A.**

```sql
-- ============================================
-- SETUP (run this first)
-- ============================================

CREATE TABLE subscriptions (
  id         INT PRIMARY KEY,
  user_name  VARCHAR(30),
  started_on DATE,
  ends_at    TIMESTAMP
);

INSERT INTO subscriptions VALUES
  (1, 'Asha',   '2024-01-31', '2024-02-29 18:00:00'),   -- month-end start
  (2, 'Ben',    '2024-03-15', '2024-03-20 09:30:00'),
  (3, 'Chitra', '2023-12-25', '2024-01-05 00:00:00');

-- ============================================
-- SOLUTION: MySQL
-- ============================================
SELECT id,
  DATEDIFF('2024-03-01', started_on)             AS days_since,   -- (later - earlier) in days
  DATE_ADD(started_on, INTERVAL 1 MONTH)         AS plus_month,
  DATE_SUB(started_on, INTERVAL 7 DAY)           AS minus7,
  TIMESTAMPDIFF(HOUR, started_on, ends_at)       AS hrs_to_end,   -- whole hours, truncated
  DATE_FORMAT(started_on, '%Y-%m')               AS ym,
  LAST_DAY(started_on)                           AS month_end
FROM subscriptions ORDER BY id;

-- ============================================
-- SOLUTION: PostgreSQL
-- ============================================
SELECT id,
  DATE '2024-03-01' - started_on                         AS days_since,   -- date - date = integer days
  started_on + INTERVAL '1 month'                        AS plus_month,   -- returns TIMESTAMP
  started_on - INTERVAL '7 days'                         AS minus7,
  EXTRACT(EPOCH FROM (ends_at - started_on)) / 3600      AS hrs_to_end,   -- fractional hours
  TO_CHAR(started_on, 'YYYY-MM')                         AS ym,
  (DATE_TRUNC('month', started_on) + INTERVAL '1 month - 1 day')::DATE AS month_end
FROM subscriptions ORDER BY id;
-- (PostgreSQL has no LAST_DAY; the DATE_TRUNC trick above was run and gives the month end)

-- ============================================
-- EXPECTED OUTPUT
-- ============================================

-- id | days_since | plus_month | minus7     | hrs_to_end | ym      | month_end
--  1 |         30 | 2024-02-29 | 2024-01-24 | 714        | 2024-01 | 2024-01-31   <- Jan 31 + 1 month = Feb 29 (clamped)
--  2 |        -14 | 2024-04-15 | 2024-03-08 | 129 (MySQL) / 129.5 (PG) | 2024-03 | 2024-03-31
--  3 |         67 | 2024-01-25 | 2023-12-18 | 264        | 2023-12 | 2023-12-31
-- (days_since is negative for id 2: it starts AFTER 2024-03-01)
-- (PG plus_month/minus7 print as timestamps, e.g. 2024-02-29 00:00:00; MySQL prints a DATE)
-- (PG's hrs_to_end prints as 714.0000000000000000 - numeric)
```

Interval arithmetic respects calendar rules: adding one month to Jan 31 clamps to Feb 29, it does not overflow to March. MySQL's DATEDIFF ignores the time part and returns whole days; PostgreSQL's `date - date` is an integer day count, while `timestamp - timestamp` returns an INTERVAL. Use EXTRACT(EPOCH ...) to turn an interval into seconds.
हिंदी: Interval जोड़ने पर calendar के नियम लगते हैं (31 जनवरी + 1 महीना = 29 फरवरी); MySQL DATEDIFF पूरे दिन देता है, PostgreSQL में `date - date` integer दिन।

## [Q011. Pagination — Offset vs Keyset (Cursor-Based)](../../sql-practice/01-fundamentals/011-pagination-keyset.md)

**Q.**

What is the problem with LIMIT/OFFSET pagination on large tables? Implement keyset (cursor-based) pagination. How do you handle compound sort keys?

**A.**

```sql
-- ============================================
-- SETUP
-- ============================================

CREATE TABLE orders (
  id         BIGINT PRIMARY KEY AUTO_INCREMENT,  -- MySQL
  user_id    INT NOT NULL,
  amount     DECIMAL(10,2),
  created_at DATETIME NOT NULL,
  status     VARCHAR(20)
);

-- PgSQL version:
-- id BIGSERIAL PRIMARY KEY, created_at TIMESTAMPTZ NOT NULL

CREATE INDEX idx_orders_created ON orders(created_at, id);
-- Composite index for compound sort

-- ============================================
-- PROBLEM: OFFSET PAGINATION (BAD AT SCALE)
-- ============================================

-- Page 1 (fast):
SELECT * FROM orders ORDER BY id LIMIT 20 OFFSET 0;

-- Page 5001 (SLOW — scans 100,000 rows!):
SELECT * FROM orders ORDER BY id LIMIT 20 OFFSET 100000;

-- EXPLAIN shows:
-- type: ALL (full scan) or index scan starting from row 1
-- rows: ~100020 rows examined to return 20!
-- This gets progressively slower: page 10000 = scan 200,000 rows

-- ============================================
-- SOLUTION 1: KEYSET PAGINATION BY ID
-- (Simple monotonic primary key)
-- ============================================

-- First page (no cursor):
SELECT id, user_id, amount, created_at
FROM orders
ORDER BY id ASC
LIMIT 20;
-- Returns rows with id 1..20. Client stores last_id = 20.

-- Next page (cursor = last_id from previous response):
SELECT id, user_id, amount, created_at
FROM orders
WHERE id > 20          -- ← cursor condition (uses PK index directly!)
ORDER BY id ASC
LIMIT 20;
-- Returns rows id 21..40. Store last_id = 40.

-- Always O(log N) — index seek to id=20, read next 20 rows forward.
-- No wasted scan!

-- ============================================
-- SOLUTION 2: KEYSET WITH COMPOUND SORT
-- (Sorted by created_at DESC, then id DESC for tiebreaking)
-- ============================================

-- First page:
SELECT id, user_id, amount, created_at
FROM orders
ORDER BY created_at DESC, id DESC
LIMIT 20;
-- Last row: created_at='2024-01-15 12:30:00', id=1234
-- Client stores cursor = {created_at: '2024-01-15 12:30:00', id: 1234}

-- Next page using "row comparison" (PgSQL supports this natively):
-- PgSQL:
SELECT id, user_id, amount, created_at
FROM orders
WHERE (created_at, id) < ('2024-01-15 12:30:00', 1234)
ORDER BY created_at DESC, id DESC
LIMIT 20;
-- PgSQL row comparison (tuple comparison) — clean syntax

-- MySQL: doesn't support tuple comparison in all cases — use explicit condition:
SELECT id, user_id, amount, created_at
FROM orders
WHERE created_at < '2024-01-15 12:30:00'
   OR (created_at = '2024-01-15 12:30:00' AND id < 1234)
ORDER BY created_at DESC, id DESC
LIMIT 20;
-- Equivalent logic: same created_at but lower id, OR earlier created_at
-- Index on (created_at, id) makes this efficient

-- ============================================
-- SOLUTION 3: BASE64-ENCODED OPAQUE CURSOR (API-FRIENDLY)
-- ============================================

-- Don't expose raw created_at + id to clients (leaks internals).
-- Encode cursor as opaque token:

/*  Node.js:
    function encodeCursor(row) {
      const payload = { created_at: row.created_at, id: row.id };
      return Buffer.from(JSON.stringify(payload)).toString('base64');
    }

    function decodeCursor(cursor) {
      return JSON.parse(Buffer.from(cursor, 'base64').toString('utf8'));
    }

    // API response:
    {
      "data": [...],
      "next_cursor": "eyJjcmVhdGVkX2F0IjoiMjAyNC0wMS0xNSIsImlkIjoxMjM0fQ=="
    }

    // Next page request:
    GET /api/orders?cursor=eyJjcmVhdGVkX2F0IjoiMjAyNC0wMS0xNSIsImlkIjoxMjM0fQ==
*/

-- ============================================
-- COMPARISON TABLE
-- ============================================

/*
Feature                  | OFFSET Pagination     | Keyset Pagination
─────────────────────────┼───────────────────────┼───────────────────────
Performance              | O(N) — degrades       | O(log N) — constant
Jump to arbitrary page   | ✅ Yes                | ❌ No (forward only)
Stable under inserts     | ❌ Items shift pages  | ✅ Cursor-stable
Total count available    | ✅ Easy COUNT(*)       | ❌ Expensive
Sort by any column       | ✅ Easy               | ⚠️ Need unique sort key
Reverse / prev page      | ✅ Easy               | ⚠️ Needs extra logic
Use case                 | Small tables, admin   | Large tables, infinite
                         | pages, reports        | scroll, APIs
*/

-- ============================================
-- WHEN OFFSET IS OK
-- ============================================

-- Small tables (< 10,000 rows): offset is fine
-- Admin panels with "jump to page N": OFFSET is necessary
-- Reports with exact row count: OFFSET + COUNT(*)
-- Pre-fetching all pages in background: OFFSET acceptable

-- ============================================
-- FULL API EXAMPLE (Node.js + MySQL2)
-- ============================================

/*
async function getOrders(cursor, limit = 20) {
  let rows;
  if (!cursor) {
    // First page
    rows = await db.query(
      'SELECT id, user_id, amount, created_at FROM orders ORDER BY created_at DESC, id DESC LIMIT ?',
      [limit + 1]  // fetch one extra to detect if there's a next page
    );
  } else {
    const { created_at, id } = decodeCursor(cursor);
    rows = await db.query(`
      SELECT id, user_id, amount, created_at FROM orders
      WHERE created_at < ?
         OR (created_at = ? AND id < ?)
      ORDER BY created_at DESC, id DESC
      LIMIT ?
    `, [created_at, created_at, id, limit + 1]);
  }

  const hasNextPage = rows.length > limit;
  if (hasNextPage) rows.pop();  // remove the extra row

  return {
    data: rows,
    next_cursor: hasNextPage ? encodeCursor(rows[rows.length - 1]) : null,
    has_next_page: hasNextPage
  };
}
*/
```

Keyset pagination uses an index seek (O(log N)) to jump directly to the last-seen row, then reads the next N rows forward — no wasted scanning. The compound sort key `(created_at, id)` provides a unique, stable cursor even when multiple rows share the same timestamp. Encoding the cursor as base64 hides implementation details from the client and makes the API resilient to future cursor format changes.
हिंदी: Keyset = index seek करके last row के बाद से read करो। (created_at, id) unique cursor बनाता है। Base64 encode = internals hide होते हैं।

## [Q012. Keyset / Cursor-Based Pagination](../../sql-practice/01-fundamentals/012-keyset-cursor-pagination.md)

**Q.**

A `feed_posts` feed is sorted by `created_at DESC`, and many posts share the same timestamp. Implement "next page" and "previous page" with keyset (cursor) pagination so no row is skipped or repeated, show the supporting index, and explain why OFFSET pages drift when new rows arrive. (Q011 covers the OFFSET-vs-keyset basics; this one is the compound-cursor, tie-safe version.)

**A.**

```sql
-- ============================================
-- SETUP (run this first)
-- ============================================

CREATE TABLE feed_posts (
  id         INT PRIMARY KEY,
  author     VARCHAR(20),
  created_at DATETIME,          -- PostgreSQL: use TIMESTAMP (DATETIME does not exist there)
  title      VARCHAR(40)
);

INSERT INTO feed_posts VALUES
  (1, 'asha',   '2024-05-01 10:00:00', 'p1'),
  (2, 'ben',    '2024-05-01 10:00:00', 'p2'),   -- same timestamp as id 1
  (3, 'asha',   '2024-05-02 09:00:00', 'p3'),
  (4, 'chitra', '2024-05-02 09:00:00', 'p4'),   -- three rows share 05-02 09:00
  (5, 'ben',    '2024-05-02 09:00:00', 'p5'),
  (6, 'dev',    '2024-05-03 08:00:00', 'p6'),
  (7, 'asha',   '2024-05-04 07:00:00', 'p7'),
  (8, 'ben',    '2024-05-05 06:00:00', 'p8');

-- Index that matches the ORDER BY exactly (both engines accept this syntax)
CREATE INDEX idx_feed_created_id ON feed_posts (created_at DESC, id DESC);

-- ============================================
-- SOLUTION
-- ============================================

-- Page 1 (no cursor yet)
SELECT id, created_at FROM feed_posts
ORDER BY created_at DESC, id DESC
LIMIT 3;

-- Page 2: cursor = last row of page 1 = ('2024-05-03 08:00:00', 6)
SELECT id, created_at FROM feed_posts
WHERE (created_at, id) < ('2024-05-03 08:00:00', 6)    -- row-value comparison
ORDER BY created_at DESC, id DESC
LIMIT 3;

-- Page 3: cursor = ('2024-05-02 09:00:00', 4)  <- cursor lands INSIDE a group of ties
SELECT id, created_at FROM feed_posts
WHERE (created_at, id) < ('2024-05-02 09:00:00', 4)
ORDER BY created_at DESC, id DESC
LIMIT 3;

-- ============================================
-- EXPECTED OUTPUT (identical on MySQL 9.1.0 and PGlite)
-- ============================================

-- Page 1: ids 8, 7, 6
-- Page 2: ids 5, 4, 3          (all three at 2024-05-02 09:00:00)
-- Page 3: ids 3, 2, 1          <- cursor was id 4 (a tie row); id 3 shares its timestamp and
--         is correctly included, then 2 and 1 from 05-01 10:00
-- MySQL 9.1.0 EXPLAIN for page 2: key=idx_feed_created_id, rows=3, Extra "Using where; Using index"
--   i.e. an index range scan that reads only a few rows - no sort, no skipped-row scan.
```

The row-value comparison `(created_at, id) < (a, b)` means "created_at < a, or created_at = a and id < b", which matches the sort order exactly. The composite index lets the engine seek straight to the cursor and read `n` rows - cost is O(log N + n) at any depth. Because `id` is unique, the sort key is unique and the cursor is unambiguous.
हिंदी: `(created_at, id) < (a, b)` का मतलब sort order के हिसाब से "आगे की rows" है; composite index से सीधे cursor पर पहुँचते हैं, इसलिए page कितना भी गहरा हो, तेज़ रहता है।

## [Q013. INSERT with ON DUPLICATE KEY (MySQL) vs ON CONFLICT (PgSQL)](../../sql-practice/01-fundamentals/013-upsert-on-duplicate-key-vs-on-conflict.md)

**Q.**

Load a stock feed into `product_stock`: insert new SKUs, update existing ones, never fail on duplicates. Write the upsert for MySQL and PostgreSQL, add to the existing quantity instead of overwriting it, skip duplicates silently, and explain what `ROW_COUNT()` returns and why `REPLACE INTO` is dangerous.

**A.**

```sql
-- ============================================
-- SETUP (run this first - works on both engines)
-- ============================================

CREATE TABLE product_stock (
  sku        VARCHAR(20) PRIMARY KEY,
  qty        INT NOT NULL,
  price      DECIMAL(10,2),
  updated_by VARCHAR(20),
  hits       INT DEFAULT 0
);

INSERT INTO product_stock (sku, qty, price, updated_by) VALUES
  ('A-100', 10, 99.00, 'seed'),
  ('B-200',  5, 49.00, 'seed');

-- ============================================
-- SOLUTION: MySQL (8.0.19+ row alias; verified on 9.1.0)
-- ============================================

-- Existing SKU A-100 -> update; "AS new" gives the incoming row an alias
INSERT INTO product_stock (sku, qty, price, updated_by)
VALUES ('A-100', 25, 105.00, 'import') AS new
ON DUPLICATE KEY UPDATE
  qty = new.qty, price = new.price, updated_by = new.updated_by,
  hits = hits + 1;                         -- plain column name = the EXISTING row's value
SELECT ROW_COUNT();                        -- 2  (2 = existing row updated)

-- New SKU C-300 -> plain insert
INSERT INTO product_stock (sku, qty, price, updated_by)
VALUES ('C-300', 7, 15.00, 'import') AS new
ON DUPLICATE KEY UPDATE qty = new.qty;
SELECT ROW_COUNT();                        -- 1  (1 = new row inserted)

-- ============================================
-- SOLUTION: PostgreSQL (9.5+; verified in PGlite)
-- ============================================

INSERT INTO product_stock (sku, qty, price, updated_by)
VALUES ('A-100', 25, 105.00, 'import')
ON CONFLICT (sku)                           -- conflict target is REQUIRED for DO UPDATE
DO UPDATE SET
  qty = EXCLUDED.qty, price = EXCLUDED.price, updated_by = EXCLUDED.updated_by,
  hits = product_stock.hits + 1             -- table name = existing row, EXCLUDED = incoming row
RETURNING sku, qty, price, hits;

-- ============================================
-- EXPECTED OUTPUT
-- ============================================

-- MySQL ROW_COUNT(): 2 for the update of A-100, 1 for the insert of C-300
-- PostgreSQL RETURNING: sku=A-100 | qty=25 | price=105.00 | hits=1
-- Final table on both engines after both upserts:
-- sku   | qty | price  | updated_by | hits
-- A-100 |  25 | 105.00 | import     | 1
-- B-200 |   5 | 49.00  | seed       | 0
-- C-300 |   7 | 15.00  | import     | 0
```

The engine checks the unique index and, instead of raising a duplicate-key error, runs the UPDATE on the conflicting row inside the same atomic statement - no race between a SELECT and an INSERT. In MySQL the row count is 1 for insert, 2 for update, 0 if nothing actually changed. PostgreSQL's `RETURNING` hands back the final row either way.
हिंदी: Engine unique index देखता है और duplicate पर error की जगह उसी statement में UPDATE चला देता है, इसलिए SELECT-फिर-INSERT की race नहीं होती।

## [Q014. UPDATE with JOIN (MySQL vs PgSQL Syntax Difference)](../../sql-practice/01-fundamentals/014-update-with-join-mysql-vs-pgsql.md)

**Q.**

Give every employee a raise equal to their department's `raise_pct`, only for departments with a raise greater than 0. Write it for MySQL and for PostgreSQL, show the portable correlated-subquery version, and update employees that have NO matching department.

**A.**

```sql
-- ============================================
-- SETUP (run this first - works on both engines)
-- ============================================

CREATE TABLE employees (
  id      INT PRIMARY KEY,
  name    VARCHAR(30),
  dept_id INT,
  salary  DECIMAL(10,2)
);

CREATE TABLE departments (
  id        INT PRIMARY KEY,
  name      VARCHAR(30),
  raise_pct DECIMAL(5,2)
);

INSERT INTO departments VALUES (1, 'Engineering', 10.00), (2, 'Sales', 5.00), (3, 'HR', 0.00);

INSERT INTO employees VALUES
  (1, 'Alice', 1,    100000),
  (2, 'Bob',   1,     90000),
  (3, 'Carol', 2,     70000),
  (4, 'Dave',  NULL,  50000),   -- no department
  (5, 'Eve',   9,     60000);   -- department 9 does not exist

-- ============================================
-- SOLUTION: MySQL
-- ============================================

UPDATE employees e
JOIN departments d ON d.id = e.dept_id                  -- inner join: only matching rows are touched
SET e.salary = e.salary * (1 + d.raise_pct / 100)       -- qualified target column is allowed
WHERE d.raise_pct > 0;
SELECT ROW_COUNT();                                      -- 3

-- ============================================
-- SOLUTION: PostgreSQL
-- ============================================

UPDATE employees e
SET salary = e.salary * (1 + d.raise_pct / 100)          -- NO "e." before the column being set
FROM departments d                                       -- the join table goes in FROM
WHERE d.id = e.dept_id                                   -- the join condition goes in WHERE
  AND d.raise_pct > 0;                                   -- PGlite: 3 rows affected

-- ============================================
-- EXPECTED OUTPUT (same final data on both engines)
-- ============================================

-- SELECT * FROM employees ORDER BY id;
-- id | name  | dept_id | salary
--  1 | Alice |       1 | 110000.00    <- +10%
--  2 | Bob   |       1 |  99000.00    <- +10%
--  3 | Carol |       2 |  73500.00    <- +5%
--  4 | Dave  |    NULL |  50000.00    <- unchanged (no dept)
--  5 | Eve   |       9 |  60000.00    <- unchanged (dept 9 missing)
```

Both forms build the joined row set first, then update the target table's matching rows once per target row. Rows with no match (Dave, Eve) are never part of the inner join, so they are untouched. The WHERE filter on `raise_pct > 0` skips the HR department.
हिंदी: दोनों syntax पहले join बनाते हैं और फिर target table की matching rows update करते हैं; match न होने वाली rows (Dave, Eve) छूती नहीं।

## [Q015. DELETE vs TRUNCATE vs DROP](../../sql-practice/01-fundamentals/015-delete-vs-truncate-vs-drop.md)

**Q.**

Explain the difference between DELETE, TRUNCATE and DROP: what each removes, whether it can use WHERE, whether it can be rolled back, what happens to AUTO_INCREMENT / SERIAL counters, and how foreign keys affect TRUNCATE. The key trap: TRUNCATE is transactional in PostgreSQL but not in MySQL.

**A.**

```sql
-- ============================================
-- SETUP (MySQL version; PostgreSQL: use  id SERIAL PRIMARY KEY  instead of INT ... AUTO_INCREMENT)
-- ============================================

CREATE TABLE audit_log (
  id  INT PRIMARY KEY AUTO_INCREMENT,
  msg VARCHAR(30)
);
INSERT INTO audit_log (msg) VALUES ('a'), ('b'), ('c');          -- ids 1,2,3

-- ============================================
-- SOLUTION: DELETE is transactional and counter-preserving
-- ============================================

START TRANSACTION;                               -- PostgreSQL: BEGIN;
DELETE FROM audit_log WHERE id <= 2;             -- 2 rows affected
ROLLBACK;
SELECT COUNT(*) FROM audit_log;                  -- 3  (rolled back, nothing lost)

DELETE FROM audit_log;                           -- remove all rows, keep the counter
INSERT INTO audit_log (msg) VALUES ('d');
SELECT id FROM audit_log;                        -- id = 4 on BOTH engines (counter NOT reset)

-- ============================================
-- SOLUTION: TRUNCATE inside a transaction
-- ============================================

START TRANSACTION;                               -- PostgreSQL: BEGIN;
TRUNCATE TABLE audit_log;
ROLLBACK;
SELECT COUNT(*) FROM audit_log;
-- MySQL 9.1.0 : 0  <- TRUNCATE caused an implicit COMMIT; ROLLBACK did nothing
-- PGlite (PG) : 1  <- TRUNCATE rolled back, row 'd' is back

-- ============================================
-- EXPECTED OUTPUT: counters after TRUNCATE
-- ============================================

-- MySQL:      TRUNCATE resets AUTO_INCREMENT -> next INSERT gets id = 1
-- PostgreSQL: TRUNCATE keeps the sequence      -> next INSERT got id = 5 (verified)
--             TRUNCATE TABLE audit_log RESTART IDENTITY  -> next INSERT got id = 1 (verified)
--
-- Summary table:
-- Feature            | DELETE          | TRUNCATE                   | DROP
-- WHERE clause       | yes             | no                         | no
-- Removes structure  | no              | no                         | yes
-- Rollback MySQL     | yes (InnoDB)    | NO (implicit commit)       | NO
-- Rollback PgSQL     | yes             | yes                        | yes
-- Resets counter     | no              | MySQL yes / PgSQL opt-in   | n/a
-- Row triggers fire  | yes             | no                         | no
```

DELETE marks each row as deleted and logs it, so it can be filtered, rolled back and fire triggers - but it is slow on millions of rows. TRUNCATE deallocates the table's storage instead of touching rows, which is why it is fast and ignores WHERE. DROP deletes the table definition and everything attached to it.
हिंदी: DELETE हर row को log करके हटाता है (धीमा पर rollback-safe); TRUNCATE storage free करता है (तेज़); DROP table की definition तक हटा देता है।

## [Q016. RETURNING Clause (PgSQL) — What Does It Return?](../../sql-practice/01-fundamentals/016-returning-clause-pgsql.md)

**Q.**

What does `RETURNING` do in PostgreSQL? Show it with INSERT, UPDATE, DELETE and upsert. How do you get the same result in MySQL, which does not support it?

**A.**

```sql
-- ============================================
-- SETUP (PostgreSQL) — run this first
-- ============================================

CREATE TABLE users (
  id     SERIAL PRIMARY KEY,
  email  VARCHAR(100) UNIQUE NOT NULL,
  name   VARCHAR(50),
  status VARCHAR(20) DEFAULT 'active'
);

CREATE TABLE users_archive (LIKE users);   -- same columns, used for the CTE example

-- ============================================
-- SOLUTION
-- ============================================

-- 1) INSERT ... RETURNING: get DB-generated id + defaults without a 2nd query
INSERT INTO users (email, name) VALUES ('a@x.com', 'Asha')
RETURNING id, email, status;
-- id | email   | status
-- 1  | a@x.com | active          <- 'active' came from the DEFAULT

-- 2) Multi-row insert returns one row per inserted row
INSERT INTO users (email, name) VALUES ('b@x.com', 'Bala'), ('c@x.com', 'Chitra')
RETURNING id, name;
-- id | name
-- 2  | Bala
-- 3  | Chitra

-- 3) UPDATE ... RETURNING returns the NEW values (aliases allowed)
UPDATE users SET status = 'suspended' WHERE id <= 2
RETURNING id, status AS new_status;
-- id | new_status
-- 1  | suspended
-- 2  | suspended

-- 4) DELETE ... RETURNING returns the deleted rows (RETURNING * = full row)
DELETE FROM users WHERE id = 3 RETURNING *;
-- id | email      | name   | status
-- 3  | c@x.com    | Chitra | active

-- 5) Upsert + RETURNING; (xmax = 0) is a common trick: true = inserted, false = updated
INSERT INTO users (email, name) VALUES ('a@x.com', 'Asha2')
ON CONFLICT (email) DO UPDATE SET name = EXCLUDED.name
RETURNING id, name, (xmax = 0) AS inserted;
-- id | name  | inserted
-- 1  | Asha2 | false

-- 6) Data-modifying CTE: move rows (delete + archive) atomically in ONE statement
WITH del AS (
  DELETE FROM users WHERE status = 'suspended' RETURNING *
)
INSERT INTO users_archive SELECT * FROM del RETURNING id, email;
-- id | email
-- 2  | b@x.com          <- row order is NOT guaranteed
-- 1  | a@x.com

-- 7) UPDATE matching 0 rows returns 0 rows (not an error)
UPDATE users SET name = 'X' WHERE id = 999 RETURNING id;
-- (0 rows)

-- ============================================
-- EXPECTED OUTPUT  (verified on PostgreSQL 18 via PGlite; each block's result shown above)
-- ============================================
-- SELECT count(*) FROM users;  ->  0   (everything moved to users_archive)
```

PostgreSQL evaluates the RETURNING list against the rows the statement actually touched, so it sees generated ids, defaults and trigger-modified values. Because it is part of the same statement, it is atomic and saves a round trip and a race-prone follow-up SELECT.
हिंदी: RETURNING उसी statement की affected rows पर चलता है, इसलिए atomic है और extra query नहीं लगती।

## [Q017. SELECT FOR UPDATE — What Does It Do?](../../sql-practice/01-fundamentals/017-select-for-update.md)

**Q.**

What does `SELECT ... FOR UPDATE` do? Show how it blocks a concurrent writer, how `NOWAIT` and `SKIP LOCKED` change the behaviour, and when you would use each (e.g. money transfer, job queue).

**A.**

```sql
-- ============================================
-- SETUP (run this first; works on MySQL and PostgreSQL)
-- ============================================

CREATE TABLE accounts (
  id      INT PRIMARY KEY,
  holder  VARCHAR(50),
  balance DECIMAL(12,2)          -- PgSQL: DECIMAL == NUMERIC
);

INSERT INTO accounts VALUES (1, 'Asha', 5000), (2, 'Bala', 3000), (3, 'Chitra', 1000);

-- ============================================
-- SOLUTION  (needs TWO sessions: A and B)
-- ============================================

-- Session A: lock row 1 and hold it
START TRANSACTION;                          -- PgSQL also accepts BEGIN
SELECT id, balance FROM accounts WHERE id = 1 FOR UPDATE;
-- id | balance
-- 1  | 5000.00
-- ... A is still working (e.g. app computes new balance) ...

-- Session B (while A is open):

-- (a) plain read -> NOT blocked (InnoDB/Postgres use MVCC snapshots)
SELECT * FROM accounts WHERE id = 1;
-- 1 | Asha | 5000.00

-- (b) another FOR UPDATE / UPDATE on row 1 -> BLOCKS until A commits
SELECT * FROM accounts WHERE id = 1 FOR UPDATE;
-- MySQL after innodb_lock_wait_timeout (default 50s):
-- ERROR 1205 (HY000): Lock wait timeout exceeded; try restarting transaction
-- PgSQL: waits indefinitely unless lock_timeout is set

-- (c) NOWAIT -> fail immediately instead of waiting
SELECT * FROM accounts WHERE id = 1 FOR UPDATE NOWAIT;
-- MySQL:  ERROR 3572 (HY000): Statement aborted because lock(s) could not be acquired immediately and NOWAIT is set.
-- PgSQL:  ERROR: could not obtain lock on row in relation "accounts"   (SQLSTATE 55P03)

-- (d) SKIP LOCKED -> silently skip rows locked by others
SELECT * FROM accounts FOR UPDATE SKIP LOCKED;
-- id | holder | balance
-- 2  | Bala   | 3000.00
-- 3  | Chitra | 1000.00          <- row 1 skipped because A holds it

-- Session A finishes:
UPDATE accounts SET balance = balance - 500 WHERE id = 1;
COMMIT;                                    -- locks released, B (b) now proceeds

SELECT * FROM accounts WHERE id = 1;
-- 1 | Asha | 4500.00

-- ============================================
-- EXPECTED OUTPUT
-- ============================================
-- MySQL 9.1.0 run with two real sessions: (a) returned 5000.00 while A held the lock,
-- (b) with innodb_lock_wait_timeout=2 gave ERROR 1205, (c) gave ERROR 3572,
-- (d) returned only ids 2 and 3, final balance 4500.00.
-- PostgreSQL (PGlite is single-connection): syntax of FOR UPDATE / SKIP LOCKED / NOWAIT /
-- FOR SHARE / FOR NO KEY UPDATE was run and returns rows when uncontended;
-- the blocking/error behaviour in the PgSQL lines above is NOT verified here.
```

The lock is stored on the index records/tuples that matched the WHERE; other writers queue behind it. Plain SELECTs read an MVCC snapshot so they never block. Always lock by PRIMARY KEY or an indexed column — in InnoDB an unindexed WHERE locks every row scanned.
हिंदी: Lock matched rows पर रहता है, normal SELECT block नहीं होता; WHERE में index जरूर रखो।

## [Q018. Common Table Expressions (WITH Clause)](../../sql-practice/01-fundamentals/018-common-table-expressions-with-clause.md)

**Q.**

What is a CTE (`WITH` clause)? Show a basic CTE, chained CTEs, reusing one CTE twice, a recursive CTE (org chart) and a CTE feeding an UPDATE. How does it differ from a subquery or a temp table?

**A.**

```sql
-- ============================================
-- SETUP (run this first; works on MySQL 8.0+ and PostgreSQL)
-- ============================================

CREATE TABLE employees (
  id         INT PRIMARY KEY,
  name       VARCHAR(50),
  dept       VARCHAR(30),
  salary     DECIMAL(10,2),
  manager_id INT
);

INSERT INTO employees VALUES
  (1, 'Meera',  'Engineering', 150000, NULL),
  (2, 'Rohan',  'Engineering', 110000, 1),
  (3, 'Sneha',  'Engineering',  95000, 2),
  (4, 'Vikram', 'Sales',        80000, 1),
  (5, 'Anita',  'Sales',        60000, 4),
  (6, 'Karan',  'Sales',        55000, 4),
  (7, 'Divya',  'HR',           50000, 1);

-- ============================================
-- SOLUTION
-- ============================================

-- 1) Single CTE: employees earning more than their department average
WITH dept_avg AS (                                  -- Step 1: build per-dept average
  SELECT dept, AVG(salary) AS avg_salary FROM employees GROUP BY dept
)
SELECT e.name, e.dept, e.salary, ROUND(d.avg_salary, 2) AS dept_avg
FROM employees e
JOIN dept_avg d ON d.dept = e.dept                  -- Step 2: use it like a table
WHERE e.salary > d.avg_salary
ORDER BY e.id;
-- name   | dept        | salary    | dept_avg
-- Meera  | Engineering | 150000.00 | 118333.33
-- Vikram | Sales       | 80000.00  | 65000.00

-- 2) Chained CTEs: later CTEs can read earlier ones
WITH dept_stats AS (
  SELECT dept, COUNT(*) AS headcount, SUM(salary) AS payroll FROM employees GROUP BY dept
),
big_depts AS (
  SELECT dept, headcount, payroll FROM dept_stats WHERE headcount >= 3
)
SELECT * FROM big_depts ORDER BY dept;
-- dept        | headcount | payroll
-- Engineering | 3         | 355000.00
-- Sales       | 3         | 195000.00

-- 3) One CTE referenced twice (scalar total + rows) — no repeated subquery text
WITH totals AS (SELECT dept, SUM(salary) AS payroll FROM employees GROUP BY dept)
SELECT t.dept, t.payroll,
       ROUND(100 * t.payroll / (SELECT SUM(payroll) FROM totals), 1) AS pct
FROM totals t
ORDER BY t.payroll DESC;
-- dept        | payroll   | pct
-- Engineering | 355000.00 | 59.2
-- Sales       | 195000.00 | 32.5
-- HR          | 50000.00  | 8.3

-- 4) Recursive CTE: walk the manager hierarchy (anchor UNION ALL recursive step)
WITH RECURSIVE org AS (
  SELECT id, name, manager_id, 1 AS lvl FROM employees WHERE manager_id IS NULL   -- anchor
  UNION ALL
  SELECT e.id, e.name, e.manager_id, o.lvl + 1                                    -- recursive
  FROM employees e JOIN org o ON e.manager_id = o.id
)
SELECT id, name, lvl FROM org ORDER BY lvl, id;
-- id | name   | lvl
-- 1  | Meera  | 1
-- 2  | Rohan  | 2
-- 4  | Vikram | 2
-- 7  | Divya  | 2
-- 3  | Sneha  | 3
-- 5  | Anita  | 3
-- 6  | Karan  | 3

-- 5) CTE in front of UPDATE (works in both; id list comes from CTE)
WITH low_paid AS (SELECT id FROM employees WHERE salary < 56000)
UPDATE employees SET salary = salary * 1.10 WHERE id IN (SELECT id FROM low_paid);
SELECT id, salary FROM employees WHERE id IN (6, 7) ORDER BY id;
-- id | salary
-- 6  | 60500.00      <- Karan 55000 -> +10%
-- 7  | 55000.00      <- Divya 50000 -> +10%

-- ============================================
-- EXPECTED OUTPUT
-- ============================================
-- All five blocks produced exactly the results shown above on MySQL 9.1.0 and
-- PostgreSQL 18 (PGlite). Row order of non-ORDER-BY queries is never guaranteed.
```

The optimizer treats the CTE as a named derived table scoped to the one statement; recursive CTEs repeatedly join the previous iteration's rows until no new rows appear. It improves readability and avoids duplicating subquery text — it is not automatically a performance boost.
हिंदी: CTE एक naming/readability tool है; recursive CTE बार-बार पिछली rows पर join करके hierarchy चलाता है।

## [Q019. Recursive CTE — Hierarchy + Tree Traversal](../../sql-practice/01-fundamentals/019-recursive-cte.md)

**Q.**

Write a recursive CTE to traverse an employee-manager hierarchy. How do you prevent infinite loops? Show how to find the full path from root to a node and calculate depth level.

**A.**

```sql
-- ============================================
-- SETUP: Employee-Manager Hierarchy
-- ============================================

CREATE TABLE employees (
  id         INT PRIMARY KEY,
  name       VARCHAR(100),
  manager_id INT NULL,  -- NULL for top-level CEO
  dept       VARCHAR(50),
  salary     DECIMAL(10,2),
  FOREIGN KEY (manager_id) REFERENCES employees(id)
);

INSERT INTO employees VALUES
  (1,  'Alice (CEO)',     NULL, 'Exec', 200000),
  (2,  'Bob (CTO)',       1,    'Eng',  150000),
  (3,  'Carol (CFO)',     1,    'Fin',  140000),
  (4,  'Dave (Eng Lead)', 2,    'Eng',  120000),
  (5,  'Eve (Engineer)',  4,    'Eng',   90000),
  (6,  'Frank (Eng)',     4,    'Eng',   85000),
  (7,  'Grace (Analyst)', 3,    'Fin',   80000),
  (8,  'Heidi (Eng)',     2,    'Eng',   95000);

-- Hierarchy:
-- Alice (1)
--   ├── Bob (2)
--   │     ├── Dave (4)
--   │     │     ├── Eve (5)
--   │     │     └── Frank (6)
--   │     └── Heidi (8)
--   └── Carol (3)
--         └── Grace (7)

-- ============================================
-- BASIC RECURSIVE CTE: Full Org Chart
-- ============================================

WITH RECURSIVE org_tree AS (
  -- BASE CASE (anchor): start with the root (CEO, manager_id IS NULL)
  SELECT
    id,
    name,
    manager_id,
    0 AS depth,                          -- root is at depth 0
    CAST(name AS CHAR(500)) AS path      -- MySQL: CAST needed for varchar size
    -- PgSQL: name::text AS path
  FROM employees
  WHERE manager_id IS NULL               -- ← root node(s)

  UNION ALL

  -- RECURSIVE CASE: join each employee to their found manager
  SELECT
    e.id,
    e.name,
    e.manager_id,
    ot.depth + 1,                        -- increment depth
    CONCAT(ot.path, ' → ', e.name)       -- build path string
    -- PgSQL: ot.path || ' → ' || e.name
  FROM employees e
  JOIN org_tree ot ON e.manager_id = ot.id  -- ← join child to its parent in CTE
)
SELECT
  REPEAT('  ', depth) || name AS indented_name,  -- PgSQL
  -- MySQL: CONCAT(REPEAT('  ', depth), name) AS indented_name
  depth,
  path
FROM org_tree
ORDER BY path;

-- Output:
-- indented_name          | depth | path
-- Alice (CEO)            |  0    | Alice (CEO)
--   Bob (CTO)            |  1    | Alice (CEO) → Bob (CTO)
--     Dave (Eng Lead)    |  2    | Alice (CEO) → Bob (CTO) → Dave (Eng Lead)
--       Eve (Engineer)   |  3    | Alice (CEO) → Bob (CTO) → Dave (Eng Lead) → Eve (Engineer)
--       Frank (Eng)      |  3    | Alice (CEO) → Bob (CTO) → Dave (Eng Lead) → Frank (Eng)
--     Heidi (Eng)        |  2    | Alice (CEO) → Bob (CTO) → Heidi (Eng)
--   Carol (CFO)          |  1    | Alice (CEO) → Carol (CFO)
--     Grace (Analyst)    |  2    | Alice (CEO) → Carol (CFO) → Grace (Analyst)

-- ============================================
-- FIND ALL REPORTS UNDER A MANAGER (Subtree)
-- ============================================

-- Everyone under Bob (id=2), including all levels down:
WITH RECURSIVE reports AS (
  -- Base: start with Bob
  SELECT id, name, manager_id, 0 AS depth
  FROM employees
  WHERE id = 2                           -- ← starting manager

  UNION ALL

  -- Recursive: find direct reports of each found employee
  SELECT e.id, e.name, e.manager_id, r.depth + 1
  FROM employees e
  JOIN reports r ON e.manager_id = r.id  -- e's manager is in the CTE
)
SELECT id, name, depth
FROM reports
ORDER BY depth, name;

-- Output (includes Bob himself + all under him):
-- id | name          | depth
--  2 | Bob (CTO)     | 0
--  4 | Dave          | 1
--  8 | Heidi         | 1
--  5 | Eve           | 2
--  6 | Frank         | 2

-- To exclude the starting manager (just direct + indirect reports):
WHERE id != 2  -- add to outer SELECT

-- ============================================
-- FIND PATH FROM NODE UP TO ROOT (Bottom-Up)
-- ============================================

-- Find the management chain for Eve (id=5):
WITH RECURSIVE chain AS (
  -- Base: start with Eve
  SELECT id, name, manager_id, 0 AS level
  FROM employees WHERE id = 5

  UNION ALL

  -- Recursive: go UP to parent
  SELECT e.id, e.name, e.manager_id, c.level + 1
  FROM employees e
  JOIN chain c ON e.id = c.manager_id   -- e is the PARENT of current node
)
SELECT id, name, level
FROM chain
ORDER BY level DESC;  -- CEO first, Eve last

-- Output:
-- id | name           | level
--  1 | Alice (CEO)    | 3     ← root (highest level number = lowest in hierarchy)
--  2 | Bob (CTO)      | 2
--  4 | Dave (Eng Lead)| 1
--  5 | Eve (Engineer) | 0     ← starting point

-- ============================================
-- AGGREGATE BY SUBTREE (Total salary under each manager)
-- ============================================

WITH RECURSIVE subtree AS (
  SELECT id, id AS root_id FROM employees  -- each employee is root of their own subtree

  UNION ALL

  SELECT e.id, s.root_id
  FROM employees e
  JOIN subtree s ON e.manager_id = s.id   -- expand each subtree down
)
SELECT
  r.id AS manager_id,
  r.name AS manager_name,
  COUNT(s.id) - 1 AS team_size,     -- -1 to exclude self
  SUM(e.salary) - r.salary AS team_budget  -- total salary minus own salary
FROM subtree s
JOIN employees e ON s.id = e.id
JOIN employees r ON s.root_id = r.id
GROUP BY r.id, r.name, r.salary
ORDER BY team_size DESC;

-- ============================================
-- PREVENTING INFINITE LOOPS
-- ============================================

-- If data has circular references (e.g., employee A's manager = B, B's manager = A):
-- → Recursive CTE will loop forever (or until max recursion limit)

-- MySQL: default max recursion depth = 1000
-- PgSQL: default = unlimited! Must add cycle detection manually

-- MySQL: set max recursion:
SET SESSION cte_max_recursion_depth = 100;
WITH RECURSIVE ... SELECT ...;

-- PgSQL (14+): CYCLE clause — automatic cycle detection:
WITH RECURSIVE org_tree AS (
  SELECT id, name, manager_id FROM employees WHERE manager_id IS NULL
  UNION ALL
  SELECT e.id, e.name, e.manager_id
  FROM employees e JOIN org_tree ot ON e.manager_id = ot.id
)
CYCLE id SET is_cycle USING cycle_path  -- ← PgSQL 14+ syntax
SELECT * FROM org_tree WHERE NOT is_cycle;
-- is_cycle = true when a cycle is detected → filter them out

-- PgSQL (pre-14): Manual cycle detection with array:
WITH RECURSIVE org_tree AS (
  SELECT id, name, manager_id, ARRAY[id] AS visited
  FROM employees WHERE manager_id IS NULL

  UNION ALL

  SELECT e.id, e.name, e.manager_id, ot.visited || e.id
  FROM employees e JOIN org_tree ot ON e.manager_id = ot.id
  WHERE e.id != ALL(ot.visited)  -- ← skip if already visited!
)
SELECT * FROM org_tree;

-- MySQL: Add depth limit as safeguard:
WHERE depth < 100  -- in the recursive case, stop at depth 100
```

Recursive CTEs work by repeatedly joining the CTE back to itself: starting rows (anchor) feed into the recursive step, which produces new rows that become the input for the next iteration — stops when no new rows are produced. The depth counter and path concatenation are carried forward in each iteration by including them in the SELECT of the recursive part. Cycle detection is critical for real-world data that may have circular references.
हिंदी: Recursive CTE हर iteration में नए rows produce करता है जब तक नए rows नहीं मिलते। Depth और path हर step में carry होते हैं। Cycle detection = real data के लिए जरूरी।

## [Q020. UNION vs UNION ALL — Difference + Output](../../sql-practice/01-fundamentals/020-union-vs-union-all.md)

**Q.**

What is the difference between `UNION` and `UNION ALL`? Show the output on two overlapping customer lists, explain the performance cost, and cover ordering/column rules. Also mention `INTERSECT` and `EXCEPT`.

**A.**

```sql
-- ============================================
-- SETUP (run this first; works on MySQL and PostgreSQL)
-- ============================================

CREATE TABLE customers_online (id INT PRIMARY KEY, email VARCHAR(100), city VARCHAR(30));
CREATE TABLE customers_store  (id INT PRIMARY KEY, email VARCHAR(100), city VARCHAR(30));

INSERT INTO customers_online VALUES
  (1, 'asha@mail.com',   'Pune'),
  (2, 'bala@mail.com',   'Chennai'),    -- also in store
  (3, 'chitra@mail.com', 'Delhi');      -- also in store

INSERT INTO customers_store VALUES
  (1, 'bala@mail.com',   'Chennai'),
  (2, 'chitra@mail.com', 'Delhi'),
  (3, 'dev@mail.com',    'Mumbai');

-- ============================================
-- SOLUTION
-- ============================================

-- 1) UNION: duplicates removed (row is a duplicate only if ALL selected columns match)
SELECT email, city FROM customers_online
UNION
SELECT email, city FROM customers_store
ORDER BY email;
-- email           | city
-- asha@mail.com   | Pune
-- bala@mail.com   | Chennai
-- chitra@mail.com | Delhi
-- dev@mail.com    | Mumbai            <- 4 rows

-- 2) UNION ALL: everything kept
SELECT email, city FROM customers_online
UNION ALL
SELECT email, city FROM customers_store
ORDER BY email;
-- asha@mail.com   | Pune
-- bala@mail.com   | Chennai
-- bala@mail.com   | Chennai           <- duplicate kept
-- chitra@mail.com | Delhi
-- chitra@mail.com | Delhi             <- duplicate kept
-- dev@mail.com    | Mumbai            <- 6 rows

-- 3) UNION ALL with a literal "source" column to keep track of the origin
SELECT 'online' AS source, email FROM customers_online
UNION ALL
SELECT 'store', email FROM customers_store
ORDER BY email, source;
-- source | email
-- online | asha@mail.com
-- online | bala@mail.com
-- store  | bala@mail.com
-- online | chitra@mail.com
-- store  | chitra@mail.com
-- store  | dev@mail.com

-- 4) ORDER BY / LIMIT apply to the WHOLE union (written once, at the end)
SELECT email FROM customers_online
UNION ALL
SELECT email FROM customers_store
ORDER BY email LIMIT 3;
-- asha@mail.com, bala@mail.com, bala@mail.com

-- 5) Count distinct people across both sources
SELECT COUNT(*) AS total_unique
FROM (SELECT email FROM customers_online UNION SELECT email FROM customers_store) u;
-- total_unique = 4

-- ============================================
-- EXPECTED OUTPUT
-- ============================================
-- Identical on MySQL 9.1.0 and PostgreSQL 18 (PGlite) for all five queries above.
-- Without ORDER BY the row order of a UNION is not guaranteed.
```

UNION = UNION ALL + a DISTINCT over the combined rows, which costs a sort or hash aggregate over the full result. If you know the sets cannot overlap (or duplicates are fine), UNION ALL skips that step and can also stream rows.
हिंदी: UNION = UNION ALL + DISTINCT; जब duplicates नहीं आ सकते तब हमेशा UNION ALL use करो।
