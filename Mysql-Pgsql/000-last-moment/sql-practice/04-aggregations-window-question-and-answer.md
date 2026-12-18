# Aggregations Window Q&A

## Important scenario Q&A

**Q. A dashboard ranks two identical scores differently from expectations. What do you choose?**

**A.** Define whether ties share rank and whether gaps matter. Use a stable tie-breaker only where unique display ordering is needed, and verify the intended function.

**Q. A recommended index matches the WHERE clause but slows writes. How do you decide whether to keep it?**

**A.** Measure read latency, write throughput and storage on representative workloads. Keep the index if the gain justifies its cost and check overlap with existing indexes.

## [Q061. GROUP BY + HAVING — Difference from WHERE](../../sql-practice/04-aggregations-window/061-group-by-having-vs-where.md)

**Q.**

From an `orders` table, show regions whose total *completed* revenue is above 500. Explain why the status filter goes in WHERE and the revenue filter goes in HAVING.

**A.**

```sql
-- ============================================
-- SETUP (run this first)
-- ============================================

CREATE TABLE orders (
  id          INT PRIMARY KEY,
  customer_id INT,
  region      VARCHAR(20),
  amount      DECIMAL(10,2),
  status      VARCHAR(20)
);

INSERT INTO orders VALUES
 (1,101,'North',500.00,'completed'),(2,101,'North',300.00,'completed'),
 (3,102,'North',150.00,'cancelled'),(4,103,'South',900.00,'completed'),
 (5,103,'South',100.00,'completed'),(6,104,'South', 50.00,'cancelled'),
 (7,105,'East',  70.00,'completed'),(8,106,'East',  80.00,'completed'),
 (9,107,'West', 400.00,'completed'),(10,107,'West',650.00,'completed');

-- ============================================
-- SOLUTION
-- ============================================

-- Step 1: WHERE drops cancelled orders (row-level, before grouping)
-- Step 2: GROUP BY region builds one group per region
-- Step 3: HAVING keeps groups whose SUM > 500 (group-level)

SELECT region, COUNT(*) AS order_cnt, SUM(amount) AS total
FROM orders
WHERE status = 'completed'
GROUP BY region
HAVING SUM(amount) > 500
ORDER BY region;

-- ============================================
-- EXPECTED OUTPUT
-- ============================================

-- Result:
-- region | order_cnt | total
-- -------+-----------+--------
-- North  | 2         | 800.00
-- South  | 2         | 1000.00
-- West   | 2         | 1050.00
-- (East = 150.00 total -> removed by HAVING)

-- HAVING can combine several aggregates:
SELECT region, COUNT(*) AS order_cnt, SUM(amount) AS total
FROM orders
GROUP BY region
HAVING COUNT(*) >= 3 AND MAX(amount) > 600
ORDER BY region;
-- Result:
-- region | order_cnt | total
-- South  | 3         | 1050.00      (cancelled order counted: no WHERE here)
```

Logical order: FROM -> WHERE -> GROUP BY -> HAVING -> SELECT -> ORDER BY. WHERE never sees aggregates because groups do not exist yet; HAVING runs after they do.
हिंदी: Execution order: FROM, WHERE, GROUP BY, HAVING, SELECT, ORDER BY — इसलिए WHERE में SUM() नहीं चलता।

## [Q062. COUNT(*) vs COUNT(column) — NULL Difference](../../sql-practice/04-aggregations-window/062-count-star-vs-count-column.md)

**Q.**

In a `customers` table where some phone and city values are NULL, what do `COUNT(*)`, `COUNT(phone)`, `COUNT(DISTINCT city)` return? How do you count missing values?

**A.**

```sql
-- ============================================
-- SETUP (run this first)
-- ============================================

CREATE TABLE customers (
  id    INT PRIMARY KEY,
  name  VARCHAR(50),
  email VARCHAR(100),
  phone VARCHAR(20),
  city  VARCHAR(30)
);

INSERT INTO customers VALUES
 (1,'Asha',  'asha@x.com',  '9990001111','Delhi'),
 (2,'Bilal', 'bilal@x.com', NULL,        'Delhi'),
 (3,'Chitra','chitra@x.com','9990003333','Pune'),
 (4,'Dev',   'dev@x.com',   NULL,        'Pune'),
 (5,'Esha',  'esha@x.com',  NULL,        NULL),
 (6,'Farhan','farhan@x.com','9990006666','Delhi');

-- ============================================
-- SOLUTION
-- ============================================

SELECT
  COUNT(*)             AS total_rows,       -- every row
  COUNT(1)             AS count_one,        -- same as COUNT(*)
  COUNT(phone)         AS with_phone,       -- skips NULL phone
  COUNT(city)          AS with_city,        -- skips NULL city
  COUNT(DISTINCT city) AS distinct_cities,  -- distinct non-NULL
  COUNT(*) - COUNT(phone) AS missing_phone  -- trick to count NULLs
FROM customers;

-- ============================================
-- EXPECTED OUTPUT
-- ============================================

-- total_rows | count_one | with_phone | with_city | distinct_cities | missing_phone
-- -----------+-----------+------------+-----------+-----------------+--------------
-- 6          | 6         | 3          | 5         | 2               | 3

-- Per group (NULL city forms its own group):
SELECT city, COUNT(*) AS customers, COUNT(phone) AS with_phone
FROM customers GROUP BY city ORDER BY city;
-- city  | customers | with_phone
-- Delhi | 3         | 2
-- Pune  | 2         | 1
-- NULL  | 1         | 0
-- NOTE: ORDER BY puts NULL FIRST in MySQL, LAST in PostgreSQL (shown: PostgreSQL).
-- Empty input: COUNT(*) and COUNT(col) return 0 (not NULL), unlike SUM/AVG.
```

Aggregate functions ignore NULL inputs, except COUNT(*) which has no column argument and counts rows. COUNT(1) and COUNT(*) are identical in both engines.
हिंदी: Aggregates NULL को ignore करते हैं, सिर्फ COUNT(*) row गिनता है।

## [Q063. SUM/AVG/MIN/MAX with NULL](../../sql-practice/04-aggregations-window/063-sum-avg-min-max-with-null.md)

**Q.**

Some employees have a NULL `bonus`. What do SUM, AVG, MIN, MAX return, and how do you get the average bonus over ALL staff (treating NULL as 0)?

**A.**

```sql
-- ============================================
-- SETUP (run this first)
-- ============================================

CREATE TABLE emp_pay (
  id     INT PRIMARY KEY,
  name   VARCHAR(50),
  dept   VARCHAR(30),
  salary DECIMAL(10,2),
  bonus  DECIMAL(10,2)
);

INSERT INTO emp_pay VALUES
 (1,'Asha',  'Eng',  100000, 10000),
 (2,'Bilal', 'Eng',   90000, NULL),
 (3,'Chitra','Eng',   80000, 0),        -- 0 is NOT NULL
 (4,'Dev',   'Sales', 70000, NULL),
 (5,'Esha',  'Sales', 60000, NULL);

-- ============================================
-- SOLUTION
-- ============================================

SELECT SUM(bonus) AS sum_bonus, AVG(bonus) AS avg_bonus,
       MIN(bonus) AS min_bonus, MAX(bonus) AS max_bonus,
       COUNT(bonus) AS cnt_bonus, COUNT(*) AS cnt_rows
FROM emp_pay;

-- sum_bonus | avg_bonus | min_bonus | max_bonus | cnt_bonus | cnt_rows
-- ----------+-----------+-----------+-----------+-----------+---------
-- 10000.00  | 5000      | 0.00      | 10000.00  | 2         | 5
-- (avg = 10000 / 2 non-NULL rows. MySQL shows 5000.000000, PgSQL 5000.0000000000000000)

-- Average over ALL staff: treat NULL as 0
SELECT AVG(COALESCE(bonus, 0)) AS avg_bonus_all_staff FROM emp_pay;
-- Result: 2000   (10000 / 5)

-- Group with all-NULL values -> NULL, wrap with COALESCE for reports
SELECT dept, SUM(bonus) AS sum_bonus, COALESCE(SUM(bonus), 0) AS sum_or_zero
FROM emp_pay GROUP BY dept ORDER BY dept;
-- dept  | sum_bonus | sum_or_zero
-- Eng   | 10000.00  | 10000.00
-- Sales | NULL      | 0 (PgSQL: 0, MySQL: 0.00)
```

Aggregates are defined to drop NULL inputs, so AVG(bonus) = SUM/COUNT(bonus), not SUM/COUNT(*). COALESCE inside the aggregate changes the denominator; COALESCE outside only fixes an empty result.
हिंदी: AVG सिर्फ non-NULL rows से भाग देता है; सब staff चाहिए तो COALESCE(bonus,0) अंदर लगाओ।

## [Q064. GROUP BY with ROLLUP](../../sql-practice/04-aggregations-window/064-group-by-rollup.md)

**Q.**

From a `sales` table produce total per (region, product), a subtotal per region, and a grand total in ONE query. Label the subtotal rows.

**A.**

```sql
-- ============================================
-- SETUP (run this first)
-- ============================================

CREATE TABLE sales (
  id      INT PRIMARY KEY,
  region  VARCHAR(20),
  product VARCHAR(20),
  amount  DECIMAL(10,2)
);

INSERT INTO sales VALUES
 (1,'North','Laptop',1000),(2,'North','Laptop',500),(3,'North','Phone',300),
 (4,'South','Laptop', 700),(5,'South','Phone',200),(6,'South','Phone',100);

-- ============================================
-- SOLUTION  (MySQL syntax)
-- ============================================

SELECT
  CASE WHEN GROUPING(region)  = 1 THEN 'ALL REGIONS'  ELSE region  END AS region,
  CASE WHEN GROUPING(product) = 1 THEN 'ALL PRODUCTS' ELSE product END AS product,
  SUM(amount) AS total
FROM sales
GROUP BY region, product WITH ROLLUP;

-- PostgreSQL syntax (same query otherwise; add ORDER BY, rows are not ordered by itself):
--   GROUP BY ROLLUP (region, product)
--   ORDER BY GROUPING(region), region, GROUPING(product), product;

-- ============================================
-- EXPECTED OUTPUT (identical in both engines)
-- ============================================

-- region      | product      | total
-- ------------+--------------+--------
-- North       | Laptop       | 1500.00
-- North       | Phone        | 300.00
-- North       | ALL PRODUCTS | 1800.00     <- region subtotal
-- South       | Laptop       | 700.00
-- South       | Phone        | 300.00
-- South       | ALL PRODUCTS | 1000.00     <- region subtotal
-- ALL REGIONS | ALL PRODUCTS | 2800.00     <- grand total

-- Raw NULL version (no CASE): subtotal rows show NULL
--   North | NULL | 1800.00   ...   NULL | NULL | 2800.00
-- GROUPING(col) = 1 on those rolled-up rows, 0 on normal rows.
```

ROLLUP(a,b) = GROUPING SETS ((a,b),(a),()) computed in a single pass. GROUPING(col) returns 1 when the NULL is a subtotal placeholder, so you can relabel it without confusing it with genuine NULL data.
हिंदी: ROLLUP = (a,b), (a), () तीनों levels एक query में; GROUPING() से subtotal NULL अलग पहचानो।

## [Q065. GROUP BY with CUBE (PgSQL)](../../sql-practice/04-aggregations-window/065-group-by-cube-pgsql.md)

**Q.**

Produce totals for every combination of (region, product): per pair, per region, per product and the grand total. How do you do it in MySQL, which has no CUBE?

**A.**

```sql
-- ============================================
-- SETUP (run this first)
-- ============================================

CREATE TABLE sales (
  id      INT PRIMARY KEY,
  region  VARCHAR(20),
  product VARCHAR(20),
  amount  DECIMAL(10,2)
);

INSERT INTO sales VALUES
 (1,'North','Laptop',1000),(2,'North','Laptop',500),(3,'North','Phone',300),
 (4,'South','Laptop', 700),(5,'South','Phone',200),(6,'South','Phone',100);

-- ============================================
-- SOLUTION (PostgreSQL)
-- ============================================

SELECT region, product, SUM(amount) AS total
FROM sales
GROUP BY CUBE (region, product)
ORDER BY region NULLS LAST, product NULLS LAST;

-- ============================================
-- EXPECTED OUTPUT
-- ============================================

-- region | product | total
-- -------+---------+--------
-- North  | Laptop  | 1500.00
-- North  | Phone   | 300.00
-- North  | NULL    | 1800.00   <- region subtotal
-- South  | Laptop  | 700.00
-- South  | Phone   | 300.00
-- South  | NULL    | 1000.00
-- NULL   | Laptop  | 2200.00   <- product subtotal (only CUBE gives these)
-- NULL   | Phone   | 600.00
-- NULL   | NULL    | 2800.00   <- grand total

-- Label with GROUPING(a,b) bitmask: 0=detail, 1=product rolled up, 2=region rolled up, 3=grand total
SELECT COALESCE(region,'ALL') AS region, COALESCE(product,'ALL') AS product,
       SUM(amount) AS total, GROUPING(region, product) AS grp_id
FROM sales GROUP BY CUBE (region, product)
ORDER BY GROUPING(region, product), region, product;
-- (rows come out grouped by grp_id: 4 detail rows (0), 2 region rows (1), 2 product rows (2), 1 grand total (3))
```

CUBE expands to GROUPING SETS ((region,product),(region),(product),()) and the planner aggregates them in one pass. GROUPING() bitmask identifies which columns were rolled up.
हिंदी: CUBE = GROUPING SETS की सारी combinations; GROUPING() bitmask बताता है कौन सा column roll up हुआ।

## [Q066. ROW_NUMBER() vs RANK() vs DENSE_RANK() — Output Question](../../sql-practice/04-aggregations-window/066-row-number-rank-dense-rank.md)

**Q.**

Given the salaries table below, what is the output of ROW_NUMBER(), RANK(), and DENSE_RANK()? When would you use each in a real scenario?

```sql
-- employees table:
-- id | name    | dept    | salary
-- ---+---------+---------+--------
-- 1  | Alice   | Eng     | 90000
-- 2  | Bob     | Eng     | 85000
-- 3  | Carol   | Eng     | 85000
-- 4  | Dave    | Eng     | 80000
-- 5  | Eve     | Sales   | 70000
-- 6  | Frank   | Sales   | 70000
-- 7  | Grace   | Sales   | 65000
```

**A.**

```sql
-- ============================================
-- SETUP
-- ============================================

CREATE TABLE employees (
  id     INT PRIMARY KEY,
  name   VARCHAR(50),
  dept   VARCHAR(20),
  salary DECIMAL(10,2)
);

INSERT INTO employees VALUES
  (1,'Alice','Eng', 90000),
  (2,'Bob',  'Eng', 85000),
  (3,'Carol','Eng', 85000),
  (4,'Dave', 'Eng', 80000),
  (5,'Eve',  'Sales',70000),
  (6,'Frank','Sales',70000),
  (7,'Grace','Sales',65000);

-- ============================================
-- THE QUERY
-- ============================================

SELECT
  name,
  dept,
  salary,
  ROW_NUMBER() OVER (PARTITION BY dept ORDER BY salary DESC) AS row_num,
  RANK()       OVER (PARTITION BY dept ORDER BY salary DESC) AS rnk,
  DENSE_RANK() OVER (PARTITION BY dept ORDER BY salary DESC) AS dense_rnk
FROM employees
ORDER BY dept, salary DESC;

-- ============================================
-- EXPECTED OUTPUT
-- ============================================

/*
name  | dept  | salary | row_num | rnk | dense_rnk
------+-------+--------+---------+-----+-----------
Alice | Eng   | 90000  |    1    |  1  |     1      ← unique top
Bob   | Eng   | 85000  |    2    |  2  |     2      ← tied with Carol
Carol | Eng   | 85000  |    3    |  2  |     2      ← same rank (tied)
Dave  | Eng   | 80000  |    4    |  4  |     3      ← RANK skips to 4, DENSE stays 3

Eve   | Sales | 70000  |    1    |  1  |     1      ← tied with Frank
Frank | Sales | 70000  |    2    |  1  |     1      ← same rank (tied)
Grace | Sales | 65000  |    3    |  3  |     2      ← RANK skips to 3, DENSE stays 2

KEY DIFFERENCE:
Bob vs Carol (salary 85000 — tied):
  ROW_NUMBER: 2, 3    ← arbitrary order within tie
  RANK:       2, 2    ← both get rank 2
  DENSE_RANK: 2, 2    ← both get rank 2

Dave (salary 80000 — next after tie):
  RANK:       4       ← skips 3 (because two people had rank 2)
  DENSE_RANK: 3       ← consecutive, never skips
*/

-- ============================================
-- PRACTICAL USE CASES
-- ============================================

-- ROW_NUMBER: Get exactly 1 row per group (no duplicates)
-- Use: Top product per category, latest order per customer

SELECT *
FROM (
  SELECT *,
    ROW_NUMBER() OVER (PARTITION BY dept ORDER BY salary DESC) AS rn
  FROM employees
) ranked
WHERE rn = 1;   -- ← Get EXACTLY ONE employee per dept (highest paid)
-- Even if tied: arbitrarily picks one (use ORDER BY id as tiebreaker for determinism)

-- Output:
-- Alice | Eng   | 90000   ← only 1 per Eng
-- Eve   | Sales | 70000   ← only 1 per Sales (Eve or Frank, non-deterministic without tiebreaker)

-- Add tiebreaker for determinism:
ROW_NUMBER() OVER (PARTITION BY dept ORDER BY salary DESC, id ASC)

-- ─────────────────────────────────────────────

-- RANK: Medal-style ranking (Gold/Silver/Bronze), allow ties
-- Use: Leaderboards, sports rankings

SELECT name, salary,
  RANK() OVER (ORDER BY salary DESC) AS medal_rank
FROM employees;
-- Alice = 1st (Gold)
-- Bob, Carol = 2nd (Silver, Silver)  ← both get 2
-- Dave = 4th                         ← 3rd doesn't exist (skip)

-- ─────────────────────────────────────────────

-- DENSE_RANK: When you want "2nd highest" to always mean "2nd distinct value"
-- Use: "Find all employees earning the 2nd highest salary"

SELECT name, salary
FROM (
  SELECT name, salary,
    DENSE_RANK() OVER (ORDER BY salary DESC) AS dr
  FROM employees
) ranked
WHERE dr = 2;

-- Output:
-- Bob   | 85000   ← both have DENSE_RANK = 2
-- Carol | 85000

-- With RANK() instead: WHERE rank = 2 would also work here,
-- but WHERE rank = 3 would return nothing (rank 3 was skipped!)
-- With DENSE_RANK(): WHERE dr = 3 → returns Dave (no gaps!)
```

PARTITION BY restarts numbering for each department group. ORDER BY within the OVER clause determines the ranking order. The difference: ROW_NUMBER never repeats, RANK gives same number to ties but skips the next, DENSE_RANK gives same number to ties and never skips.
हिंदी: PARTITION BY हर department के लिए separately rank करता है। ROW_NUMBER कभी repeat नहीं होता, RANK ties पर same number देता है फिर skip, DENSE_RANK skip नहीं करता।

## [Q067. LEAD() and LAG() — Window Functions](../../sql-practice/04-aggregations-window/067-lead-lag.md)

**Q.**

Explain LEAD() and LAG() with real examples. Calculate day-over-day revenue change, detect gaps in sequences, and find consecutive login streaks using these functions.

**A.**

```sql
-- ============================================
-- SETUP
-- ============================================

CREATE TABLE daily_sales (
  sale_date DATE,
  product   VARCHAR(50),
  revenue   DECIMAL(12,2)
);

INSERT INTO daily_sales VALUES
  ('2024-01-01', 'App',  1000),
  ('2024-01-02', 'App',  1200),
  ('2024-01-03', 'App',   900),  -- revenue dropped
  ('2024-01-04', 'App',  1500),
  ('2024-01-05', 'App',  1400);

CREATE TABLE user_logins (
  user_id    INT,
  login_date DATE
);

INSERT INTO user_logins VALUES
  (1, '2024-01-01'),
  (1, '2024-01-02'),
  (1, '2024-01-03'),  -- 3-day streak
  (1, '2024-01-05'),  -- gap on Jan 4!
  (1, '2024-01-06'),
  (1, '2024-01-07');

-- ============================================
-- EXAMPLE 1: DAY-OVER-DAY REVENUE CHANGE
-- ============================================

SELECT
  sale_date,
  revenue,
  LAG(revenue, 1) OVER (ORDER BY sale_date) AS prev_day_revenue,
  revenue - LAG(revenue, 1) OVER (ORDER BY sale_date) AS daily_change,
  ROUND(
    (revenue - LAG(revenue, 1) OVER (ORDER BY sale_date)) /
    LAG(revenue, 1) OVER (ORDER BY sale_date) * 100,
    2
  ) AS pct_change
FROM daily_sales
WHERE product = 'App'
ORDER BY sale_date;

-- Output:
-- sale_date  | revenue | prev_day | daily_change | pct_change
-- 2024-01-01 | 1000    | NULL     | NULL         | NULL       ← no previous row
-- 2024-01-02 | 1200    | 1000     | +200         | +20.00
-- 2024-01-03 |  900    | 1200     | -300         | -25.00     ← revenue dropped!
-- 2024-01-04 | 1500    |  900     | +600         | +66.67
-- 2024-01-05 | 1400    | 1500     | -100         | -6.67

-- LAG with default value (replace NULL on first row):
LAG(revenue, 1, 0) OVER (ORDER BY sale_date)
-- ← 3rd arg = default when no previous row exists (first row returns 0 instead of NULL)

-- ============================================
-- EXAMPLE 2: PARTITION BY (per-product comparison)
-- ============================================

-- Multi-product table:
INSERT INTO daily_sales VALUES
  ('2024-01-01', 'API', 500),
  ('2024-01-02', 'API', 600),
  ('2024-01-03', 'API', 550);

SELECT
  sale_date,
  product,
  revenue,
  LAG(revenue) OVER (PARTITION BY product ORDER BY sale_date) AS prev_revenue,
  revenue - LAG(revenue) OVER (PARTITION BY product ORDER BY sale_date) AS change
FROM daily_sales
ORDER BY product, sale_date;

-- PARTITION BY product:
-- LAG() restarts for each product — App Jan 1 doesn't look back into API rows!
-- Output:
-- 2024-01-01 | App | 1000 | NULL  | NULL   ← first App row, no lookback
-- 2024-01-02 | App | 1200 | 1000  | +200
-- 2024-01-01 | API |  500 | NULL  | NULL   ← first API row, independent partition
-- 2024-01-02 | API |  600 |  500  | +100

-- ============================================
-- EXAMPLE 3: LEAD() — LOOK FORWARD
-- ============================================

-- Days until revenue exceeds 1400 again:
SELECT
  sale_date,
  revenue,
  LEAD(revenue, 1) OVER (ORDER BY sale_date) AS next_day,
  LEAD(revenue, 2) OVER (ORDER BY sale_date) AS two_days_later
FROM daily_sales
WHERE product = 'App'
ORDER BY sale_date;

-- Output:
-- 2024-01-01 | 1000 | 1200 | 900
-- 2024-01-02 | 1200 |  900 | 1500
-- 2024-01-03 |  900 | 1500 | 1400
-- 2024-01-04 | 1500 | 1400 | NULL  ← no +2 row
-- 2024-01-05 | 1400 | NULL | NULL  ← last row

-- Use case: detect upcoming drops — flag rows where next day < current:
SELECT sale_date, revenue,
  CASE WHEN LEAD(revenue) OVER (ORDER BY sale_date) < revenue
       THEN 'DROP EXPECTED TOMORROW'
       ELSE 'OK'
  END AS forecast
FROM daily_sales WHERE product = 'App';

-- ============================================
-- EXAMPLE 4: DETECT GAPS IN LOGIN SEQUENCE
-- ============================================

SELECT
  user_id,
  login_date,
  LAG(login_date) OVER (PARTITION BY user_id ORDER BY login_date) AS prev_login,
  DATEDIFF(login_date, LAG(login_date) OVER (PARTITION BY user_id ORDER BY login_date)) AS days_gap
FROM user_logins
ORDER BY user_id, login_date;

-- MySQL DATEDIFF(later, earlier) → days between
-- PgSQL: login_date - LAG(login_date) OVER (...) → interval

-- Output:
-- user_id | login_date | prev_login | days_gap
-- 1       | 2024-01-01 | NULL       | NULL
-- 1       | 2024-01-02 | 2024-01-01 | 1         ← consecutive
-- 1       | 2024-01-03 | 2024-01-02 | 1         ← consecutive
-- 1       | 2024-01-05 | 2024-01-03 | 2         ← GAP! skipped Jan 4
-- 1       | 2024-01-06 | 2024-01-05 | 1         ← consecutive
-- 1       | 2024-01-07 | 2024-01-06 | 1         ← consecutive

-- Find rows where a gap exists:
SELECT * FROM (
  SELECT
    user_id,
    login_date,
    DATEDIFF(login_date, LAG(login_date) OVER (PARTITION BY user_id ORDER BY login_date)) AS gap
  FROM user_logins
) gapped
WHERE gap > 1;
-- Output: user 1, 2024-01-05, gap=2 ← first day after the break

-- ============================================
-- EXAMPLE 5: CONSECUTIVE STREAK LENGTH (GAP AND ISLAND)
-- ============================================

-- Strategy: consecutive dates have (date - row_number) = constant
-- Group by that constant → each island = one streak

SELECT user_id, MIN(login_date) AS streak_start, MAX(login_date) AS streak_end,
  COUNT(*) AS streak_length
FROM (
  SELECT user_id, login_date,
    -- MySQL:
    DATE_SUB(login_date, INTERVAL ROW_NUMBER() OVER (PARTITION BY user_id ORDER BY login_date) DAY) AS grp
    -- PgSQL:
    -- login_date - (ROW_NUMBER() OVER (PARTITION BY user_id ORDER BY login_date) || ' days')::interval AS grp
  FROM user_logins
) grouped
GROUP BY user_id, grp
ORDER BY user_id, streak_start;

-- Output:
-- user_id | streak_start | streak_end  | streak_length
-- 1       | 2024-01-01   | 2024-01-03  | 3   ← first streak (Jan 1-3)
-- 1       | 2024-01-05   | 2024-01-07  | 3   ← second streak (Jan 5-7)

-- How the grp trick works:
-- Jan 1 = row 1 → Jan 1 - 1 day = Dec 31 → grp = 2023-12-31
-- Jan 2 = row 2 → Jan 2 - 2 days = Dec 31 → grp = 2023-12-31  ← same group!
-- Jan 3 = row 3 → Jan 3 - 3 days = Dec 31 → grp = 2023-12-31  ← same group!
-- Jan 5 = row 4 → Jan 5 - 4 days = Jan 1  → grp = 2024-01-01  ← new group!
-- Consecutive dates → same (date - rownum) → same group!

-- ============================================
-- PgSQL SYNTAX DIFFERENCES
-- ============================================

-- PgSQL uses interval arithmetic:
SELECT
  sale_date,
  revenue,
  LAG(revenue) OVER (ORDER BY sale_date) AS prev_revenue,
  revenue - LAG(revenue) OVER (ORDER BY sale_date) AS change
FROM daily_sales
WHERE product = 'App';
-- Same syntax — LAG/LEAD work identically in PgSQL

-- Date arithmetic in PgSQL (for gap detection):
login_date - LAG(login_date) OVER (PARTITION BY user_id ORDER BY login_date)
-- Returns INTERVAL type in PgSQL (not integer)
-- Extract days: EXTRACT(EPOCH FROM (login_date - prev_login)) / 86400
-- Or: (login_date - LAG(login_date) OVER (...))::int  (for date type, no time)
```

LAG/LEAD work within a defined window (ORDER BY + optional PARTITION BY) to access adjacent rows without a self-join. The window function runs after the FROM/WHERE/GROUP BY stages, so it sees the filtered and grouped dataset. The gap-and-island trick works because for consecutive dates, subtracting an incrementing row number produces the same constant value for each unbroken sequence.
हिंदी: LAG/LEAD window frame में adjacent rows access करते हैं — self-join नहीं। Gap detection: consecutive dates में (date - rownum) constant रहता है।

## [Q068. FIRST_VALUE() and LAST_VALUE()](../../sql-practice/04-aggregations-window/068-first-value-last-value.md)

**Q.**

For each employee show the top earner's name in their department and the lowest-paid name in the department. Why does LAST_VALUE often return the current row instead of the last one?

**A.**

```sql
-- ============================================
-- SETUP (run this first)
-- ============================================

CREATE TABLE employees (
  id     INT PRIMARY KEY,
  name   VARCHAR(50),
  dept   VARCHAR(30),
  salary INT
);

INSERT INTO employees VALUES
 (1,'Asha','Eng',120000),(2,'Bilal','Eng',95000),(3,'Chitra','Eng',80000),
 (4,'Dev','Sales',90000),(5,'Esha','Sales',75000),(6,'Farhan','Sales',60000);

-- ============================================
-- SOLUTION
-- ============================================

-- Step 1: FIRST_VALUE works with the default frame
-- Step 2: LAST_VALUE needs ROWS BETWEEN UNBOUNDED PRECEDING AND UNBOUNDED FOLLOWING

SELECT dept, name, salary,
  FIRST_VALUE(name) OVER w AS top_earner,
  LAST_VALUE(name)  OVER (PARTITION BY dept ORDER BY salary DESC
      ROWS BETWEEN UNBOUNDED PRECEDING AND UNBOUNDED FOLLOWING) AS lowest_paid
FROM employees
WINDOW w AS (PARTITION BY dept ORDER BY salary DESC)
ORDER BY dept, salary DESC;

-- ============================================
-- EXPECTED OUTPUT
-- ============================================

-- dept  | name   | salary | top_earner | lowest_paid
-- ------+--------+--------+------------+------------
-- Eng   | Asha   | 120000 | Asha       | Chitra
-- Eng   | Bilal  |  95000 | Asha       | Chitra
-- Eng   | Chitra |  80000 | Asha       | Chitra
-- Sales | Dev    |  90000 | Dev        | Farhan
-- Sales | Esha   |  75000 | Dev        | Farhan
-- Sales | Farhan |  60000 | Dev        | Farhan

-- The trap: LAST_VALUE(name) OVER (PARTITION BY dept ORDER BY salary DESC) gives
--   Asha, Bilal, Chitra, Dev, Esha, Farhan  (= the current row's own name)
```

With ORDER BY, the default frame is RANGE BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW, so "last row of the frame" is the current row. Widening the frame to UNBOUNDED FOLLOWING makes it the true last row of the partition.
हिंदी: Frame को UNBOUNDED FOLLOWING तक बढ़ाओ, तब LAST_VALUE partition की असली आखिरी row देगा।

## [Q069. NTILE() — Divide into Buckets](../../sql-practice/04-aggregations-window/069-ntile-buckets.md)

**Q.**

Split 10 students into 4 score quartiles (1 = top). What happens when 10 rows do not divide evenly?

**A.**

```sql
-- ============================================
-- SETUP (run this first)
-- ============================================

CREATE TABLE students (
  id    INT PRIMARY KEY,
  name  VARCHAR(50),
  score INT
);

INSERT INTO students VALUES
 (1,'Asha',95),(2,'Bilal',88),(3,'Chitra',82),(4,'Dev',77),(5,'Esha',70),
 (6,'Farhan',65),(7,'Gita',60),(8,'Harsh',55),(9,'Isha',40),(10,'Jai',35);

-- ============================================
-- SOLUTION
-- ============================================

SELECT name, score,
       NTILE(4) OVER (ORDER BY score DESC) AS quartile   -- 1 = highest scores
FROM students
ORDER BY score DESC;

-- ============================================
-- EXPECTED OUTPUT
-- ============================================

-- name   | score | quartile
-- -------+-------+---------
-- Asha   | 95    | 1
-- Bilal  | 88    | 1
-- Chitra | 82    | 1
-- Dev    | 77    | 2
-- Esha   | 70    | 2
-- Farhan | 65    | 2
-- Gita   | 60    | 3
-- Harsh  | 55    | 3
-- Isha   | 40    | 4
-- Jai    | 35    | 4
-- (10 rows / 4 buckets -> sizes 3,3,2,2 -- extras go to buckets 1 and 2)

-- Bucket summary:
SELECT quartile, COUNT(*) AS students, MIN(score) AS min_score, MAX(score) AS max_score
FROM (SELECT score, NTILE(4) OVER (ORDER BY score DESC) AS quartile FROM students) t
GROUP BY quartile ORDER BY quartile;
-- quartile | students | min_score | max_score
-- 1        | 3        | 82        | 95
-- 2        | 3        | 65        | 77
-- 3        | 2        | 55        | 60
-- 4        | 2        | 35        | 40
```

NTILE numbers rows by position, not by value, so it never looks at score ranges. Ties can land in different buckets unless you add a tiebreaker to ORDER BY.
हिंदी: NTILE value नहीं, row position देखता है; ties अलग buckets में जा सकते हैं, इसलिए tiebreaker लगाओ।

## [Q070. Running Total with SUM() OVER()](../../sql-practice/04-aggregations-window/070-running-total-sum-over.md)

**Q.**

Show each day's revenue together with the cumulative revenue so far, restarting for every region.

**A.**

```sql
-- ============================================
-- SETUP (run this first)
-- ============================================

CREATE TABLE daily_sales (
  sale_date DATE,
  region    VARCHAR(20),
  revenue   DECIMAL(10,2)
);

INSERT INTO daily_sales VALUES
 ('2024-01-01','North',100),('2024-01-02','North',150),
 ('2024-01-03','North', 50),('2024-01-04','North',200),
 ('2024-01-01','South', 80),('2024-01-02','South', 20),('2024-01-03','South',120);

-- ============================================
-- SOLUTION
-- ============================================

SELECT region, sale_date, revenue,
       SUM(revenue) OVER (
         PARTITION BY region        -- restart per region
         ORDER BY sale_date         -- accumulation order
       ) AS running_total
FROM daily_sales
ORDER BY region, sale_date;

-- ============================================
-- EXPECTED OUTPUT
-- ============================================

-- region | sale_date  | revenue | running_total
-- -------+------------+---------+--------------
-- North  | 2024-01-01 | 100.00  | 100.00
-- North  | 2024-01-02 | 150.00  | 250.00
-- North  | 2024-01-03 |  50.00  | 300.00
-- North  | 2024-01-04 | 200.00  | 500.00
-- South  | 2024-01-01 |  80.00  |  80.00
-- South  | 2024-01-02 |  20.00  | 100.00
-- South  | 2024-01-03 | 120.00  | 220.00
```

The window frame defaults to "start of partition through current row (and its ties)" once ORDER BY is present, so each row sums everything up to itself. PARTITION BY gives each region an independent accumulator.
हिंदी: Default frame partition की शुरुआत से current row तक होता है, इसलिए हर row तक का sum मिलता है।

## [Q071. Moving Average with Window Function](../../sql-practice/04-aggregations-window/071-moving-average-window.md)

**Q.**

Compute a 3-day moving average of a stock's closing price. Make the first two days return NULL (incomplete window) instead of a partial average.

**A.**

```sql
-- ============================================
-- SETUP (run this first)
-- ============================================

CREATE TABLE stock_prices (
  trade_date  DATE PRIMARY KEY,
  close_price DECIMAL(8,2)
);

INSERT INTO stock_prices VALUES      -- note: weekend gap between 01-05 and 01-08
 ('2024-01-01',100),('2024-01-02',102),('2024-01-03',101),('2024-01-04',105),
 ('2024-01-05',110),('2024-01-08',108),('2024-01-09',112);

-- ============================================
-- SOLUTION
-- ============================================

SELECT trade_date, close_price,
  CASE WHEN COUNT(*) OVER w = 3                 -- only full 3-row windows
       THEN ROUND(AVG(close_price) OVER w, 2) END AS ma_3
FROM stock_prices
WINDOW w AS (ORDER BY trade_date ROWS BETWEEN 2 PRECEDING AND CURRENT ROW)
ORDER BY trade_date;

-- ============================================
-- EXPECTED OUTPUT
-- ============================================

-- trade_date | close_price | ma_3
-- -----------+-------------+-------
-- 2024-01-01 | 100.00      | NULL
-- 2024-01-02 | 102.00      | NULL
-- 2024-01-03 | 101.00      | 101.00
-- 2024-01-04 | 105.00      | 102.67
-- 2024-01-05 | 110.00      | 105.33
-- 2024-01-08 | 108.00      | 107.67
-- 2024-01-09 | 112.00      | 110.00
-- Without the CASE, rows 1-2 show partial averages 100.00 and 101.00.
```

The frame slides one row at a time: [row-2, row]. COUNT(*) over the same frame tells how many rows the window really has, so we hide incomplete ones.
हिंदी: Frame हर row के साथ खिसकता है; COUNT(*) से पता चलता है window पूरी है या नहीं।

## [Q072. Percent of Total Using Window Function](../../sql-practice/04-aggregations-window/072-percent-of-total-window.md)

**Q.**

For each product show its revenue as a percentage of (a) total company revenue and (b) its own category. Also show category revenue share.

**A.**

```sql
-- ============================================
-- SETUP (run this first)
-- ============================================

CREATE TABLE product_sales (
  id       INT PRIMARY KEY,
  category VARCHAR(30),
  product  VARCHAR(30),
  revenue  DECIMAL(10,2)
);

INSERT INTO product_sales VALUES
 (1,'Electronics','Laptop',5000),(2,'Electronics','Phone',3000),(3,'Electronics','Tablet',2000),
 (4,'Books','Novel',600),(5,'Books','Textbook',400),(6,'Grocery','Rice',1000);

-- ============================================
-- SOLUTION
-- ============================================

SELECT category, product, revenue,
  ROUND(100 * revenue / SUM(revenue) OVER (), 2)                   AS pct_of_total,
  ROUND(100 * revenue / SUM(revenue) OVER (PARTITION BY category), 2) AS pct_of_category
FROM product_sales
ORDER BY category, revenue DESC;

-- ============================================
-- EXPECTED OUTPUT
-- ============================================

-- category    | product  | revenue | pct_of_total | pct_of_category
-- ------------+----------+---------+--------------+----------------
-- Books       | Novel    |  600.00 |  5.00        |  60.00
-- Books       | Textbook |  400.00 |  3.33        |  40.00
-- Electronics | Laptop   | 5000.00 | 41.67        |  50.00
-- Electronics | Phone    | 3000.00 | 25.00        |  30.00
-- Electronics | Tablet   | 2000.00 | 16.67        |  20.00
-- Grocery     | Rice     | 1000.00 |  8.33        | 100.00

-- Share of each category (window over an aggregate: SUM(SUM(x)) OVER ())
SELECT category, SUM(revenue) AS cat_revenue,
       ROUND(100 * SUM(revenue) / SUM(SUM(revenue)) OVER (), 2) AS pct_of_total
FROM product_sales GROUP BY category ORDER BY cat_revenue DESC;
-- Electronics | 10000.00 | 83.33
-- Books/Grocery | 1000.00 | 8.33 each (tie: their relative order is not guaranteed)
```

Window functions run after GROUP BY/WHERE and keep every row, so each row can see the total next to its own value. SUM(SUM(x)) OVER () first aggregates per group, then sums those group totals.
हिंदी: Window function row नहीं घटाता, इसलिए हर row के साथ total मिलता है; SUM(SUM(x)) OVER () group-level share देता है।

## [Q073. PARTITION BY vs GROUP BY — Difference](../../sql-practice/04-aggregations-window/073-partition-by-vs-group-by.md)

**Q.**

What is the difference between GROUP BY and a window `PARTITION BY`? List employees earning more than their department average.

**A.**

```sql
-- ============================================
-- SETUP (run this first)
-- ============================================

CREATE TABLE employees (
  id     INT PRIMARY KEY,
  name   VARCHAR(50),
  dept   VARCHAR(30),
  salary INT
);

INSERT INTO employees VALUES
 (1,'Asha','Eng',120000),(2,'Bilal','Eng',95000),(3,'Chitra','Eng',80000),
 (4,'Dev','Sales',90000),(5,'Esha','Sales',60000);

-- ============================================
-- SOLUTION
-- ============================================

-- GROUP BY: 2 rows out (one per dept)
SELECT dept, COUNT(*) AS headcount, AVG(salary) AS avg_salary
FROM employees GROUP BY dept ORDER BY dept;
-- dept  | headcount | avg_salary
-- Eng   | 3         | 98333.33
-- Sales | 2         | 75000.00

-- PARTITION BY: 5 rows out (every employee kept), aggregate beside each row
SELECT name, dept, salary,
       COUNT(*) OVER (PARTITION BY dept) AS headcount,
       AVG(salary) OVER (PARTITION BY dept) AS avg_salary,
       salary - AVG(salary) OVER (PARTITION BY dept) AS diff_from_avg
FROM employees ORDER BY dept, id;
-- name   | dept  | salary | headcount | avg_salary | diff_from_avg
-- Asha   | Eng   | 120000 | 3         | 98333.33   |  21666.67
-- Bilal  | Eng   |  95000 | 3         | 98333.33   |  -3333.33
-- Chitra | Eng   |  80000 | 3         | 98333.33   | -18333.33
-- Dev    | Sales |  90000 | 2         | 75000.00   |  15000.00
-- Esha   | Sales |  60000 | 2         | 75000.00   | -15000.00
-- (MySQL prints 4 decimals, PostgreSQL 12; values shown rounded to 2)

-- Employees above their dept average: wrap the window in a subquery (window results can't go in WHERE)
SELECT name, dept, salary
FROM (SELECT name, dept, salary, AVG(salary) OVER (PARTITION BY dept) AS avg_salary FROM employees) t
WHERE salary > avg_salary ORDER BY dept;
-- Asha | Eng | 120000
-- Dev  | Sales | 90000
```

Window functions are evaluated after WHERE/GROUP BY/HAVING and never reduce the row count, so detail and aggregate sit side by side. Because they run late, they can only appear in SELECT and ORDER BY.
हिंदी: Window function बाद में चलता है और rows नहीं घटाता, इसीलिए WHERE में नहीं लिख सकते।

## [Q074. ROWS BETWEEN vs RANGE BETWEEN](../../sql-practice/04-aggregations-window/074-rows-between-vs-range-between.md)

**Q.**

Explain the difference between ROWS and RANGE window frames using duplicate dates, and show a "last 2 days" sum using RANGE.

**A.**

```sql
-- ============================================
-- SETUP (run this first)
-- ============================================

CREATE TABLE daily_orders (
  id         INT PRIMARY KEY,
  order_date DATE,
  amount     INT
);

INSERT INTO daily_orders VALUES
 (1,'2024-01-01',10),
 (2,'2024-01-02',20),
 (3,'2024-01-02',30),     -- same date as id 2 (peer rows)
 (4,'2024-01-03',40),
 (5,'2024-01-05',50);     -- gap: no 01-04

-- ============================================
-- SOLUTION
-- ============================================

SELECT id, order_date, amount,
  SUM(amount) OVER (ORDER BY order_date ROWS  BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW) AS rows_total,
  SUM(amount) OVER (ORDER BY order_date RANGE BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW) AS range_total
FROM daily_orders
ORDER BY order_date, id;

-- ============================================
-- EXPECTED OUTPUT
-- ============================================

-- id | order_date | amount | rows_total | range_total
-- ---+------------+--------+------------+------------
-- 1  | 2024-01-01 | 10     | 10         | 10
-- 2  | 2024-01-02 | 20     | 30         | 60    <- RANGE includes peer id 3
-- 3  | 2024-01-02 | 30     | 60         | 60
-- 4  | 2024-01-03 | 40     | 100        | 100
-- 5  | 2024-01-05 | 50     | 150        | 150
-- Plain SUM(amount) OVER (ORDER BY order_date) equals range_total (the default frame is RANGE).
-- ROWS result for ids 2 and 3 depends on how ties are ordered; add id to ORDER BY to make it stable.

-- "Last 2 calendar days" (current day + previous day) vs "last 2 rows":
SELECT id, order_date, amount,
  SUM(amount) OVER (ORDER BY order_date ROWS BETWEEN 1 PRECEDING AND CURRENT ROW) AS rows_last_2_rows,
  SUM(amount) OVER (ORDER BY order_date RANGE BETWEEN INTERVAL 1 DAY PRECEDING AND CURRENT ROW) AS range_last_2_days   -- MySQL
FROM daily_orders ORDER BY order_date, id;
-- (PostgreSQL: INTERVAL '1 day' PRECEDING)
-- id | rows_last_2_rows | range_last_2_days
-- 1  | 10               | 10
-- 2  | 30               | 60
-- 3  | 50               | 60
-- 4  | 70               | 90      <- 01-02 peers (20+30) + 40
-- 5  | 90               | 50      <- 01-04 missing, so only 01-05 itself
```

ROWS is positional so it is exact but ignores values; RANGE compares the ORDER BY value (needs a single numeric/date ORDER BY column for offsets), so gaps and ties are handled by value.
हिंदी: ROWS = position, RANGE = value; gaps और duplicates में RANGE value के हिसाब से चलता है।

## [Q075. Top N Per Group — ROW_NUMBER Pattern](../../sql-practice/04-aggregations-window/075-top-n-per-group.md)

**Q.**

Get the top 3 highest-paid employees per department. Also show: top 3 most recent orders per user, and how to get the "latest record per group" (1 row per group). Handle ties.

**A.**

```sql
-- ============================================
-- SETUP
-- ============================================

CREATE TABLE employees (
  id      INT PRIMARY KEY,
  name    VARCHAR(100),
  dept    VARCHAR(50),
  salary  DECIMAL(10,2),
  hire_date DATE
);

INSERT INTO employees VALUES
  (1, 'Alice',  'Engineering', 120000, '2020-01-15'),
  (2, 'Bob',    'Engineering',  95000, '2021-03-20'),
  (3, 'Carol',  'Engineering',  95000, '2019-07-01'),  -- tied with Bob
  (4, 'Dave',   'Engineering',  85000, '2022-05-10'),
  (5, 'Eve',    'Engineering',  80000, '2023-01-05'),
  (6, 'Frank',  'Sales',        90000, '2020-02-28'),
  (7, 'Grace',  'Sales',        75000, '2021-08-15'),
  (8, 'Heidi',  'Sales',        75000, '2020-11-30'),  -- tied with Grace
  (9, 'Ivan',   'Sales',        60000, '2022-04-10'),
  (10,'Judy',   'Marketing',   100000, '2019-05-01'),
  (11,'Kevin',  'Marketing',    80000, '2020-09-15'),
  (12,'Lisa',   'Marketing',    80000, '2021-02-20');  -- tied with Kevin

-- ============================================
-- TOP 3 PER DEPARTMENT — ROW_NUMBER (strict top 3, handles ties arbitrarily)
-- ============================================

SELECT dept, name, salary, rn
FROM (
  SELECT
    dept,
    name,
    salary,
    ROW_NUMBER() OVER (
      PARTITION BY dept
      ORDER BY salary DESC, id ASC   -- id ASC = deterministic tiebreaker
    ) AS rn
  FROM employees
) ranked
WHERE rn <= 3
ORDER BY dept, rn;

-- Output:
-- dept        | name    | salary   | rn
-- Engineering | Alice   | 120000   | 1
-- Engineering | Bob     | 95000    | 2   ← Bob got rn=2 (Carol rn=3)
-- Engineering | Carol   | 95000    | 3   ← Carol got rn=3 (tied, id=3 > id=2)
-- Marketing   | Judy    | 100000   | 1
-- Marketing   | Kevin   | 80000    | 2   ← arbitrary between Kevin/Lisa
-- Marketing   | Lisa    | 80000    | 3
-- Sales       | Frank   | 90000    | 1
-- Sales       | Grace   | 75000    | 2   ← arbitrary between Grace/Heidi
-- Sales       | Heidi   | 75000    | 3

-- ============================================
-- TOP 3 SALARY TIERS PER DEPT — DENSE_RANK (all ties included)
-- ============================================

SELECT dept, name, salary, dr
FROM (
  SELECT
    dept,
    name,
    salary,
    DENSE_RANK() OVER (
      PARTITION BY dept
      ORDER BY salary DESC
    ) AS dr
  FROM employees
) ranked
WHERE dr <= 3
ORDER BY dept, dr, name;

-- Output (may return more than 3 rows per dept when ties exist!):
-- Engineering | Alice  | 120000 | 1
-- Engineering | Bob    | 95000  | 2
-- Engineering | Carol  | 95000  | 2   ← BOTH included at rank 2
-- Engineering | Dave   | 85000  | 3
-- Sales       | Frank  | 90000  | 1
-- Sales       | Grace  | 75000  | 2
-- Sales       | Heidi  | 75000  | 2   ← BOTH included at rank 2
-- Sales       | Ivan   | 60000  | 3

-- Use DENSE_RANK when: "top 3 salary levels" (ties should all appear)
-- Use ROW_NUMBER when: "exactly 3 employees per dept" (guaranteed 3 rows max)

-- ============================================
-- LATEST RECORD PER GROUP (most common use: "latest order per user")
-- ============================================

CREATE TABLE orders (
  id         INT PRIMARY KEY AUTO_INCREMENT,
  user_id    INT,
  amount     DECIMAL(10,2),
  status     VARCHAR(20),
  created_at DATETIME
);

INSERT INTO orders VALUES
  (1, 101, 49.99,  'completed', '2024-01-10 10:00:00'),
  (2, 101, 149.99, 'completed', '2024-02-15 14:30:00'),
  (3, 101, 29.99,  'pending',   '2024-03-01 09:00:00'),  -- latest for user 101
  (4, 102, 99.99,  'completed', '2024-01-20 11:00:00'),
  (5, 102, 199.99, 'refunded',  '2024-02-28 16:00:00'),  -- latest for user 102
  (6, 103, 59.99,  'completed', '2024-03-05 13:00:00');  -- only order for user 103

-- Get each user's most recent order:
SELECT user_id, id AS order_id, amount, status, created_at
FROM (
  SELECT *,
    ROW_NUMBER() OVER (
      PARTITION BY user_id
      ORDER BY created_at DESC
    ) AS rn
  FROM orders
) ranked
WHERE rn = 1;

-- Output:
-- user_id | order_id | amount | status   | created_at
-- 101     | 3        | 29.99  | pending  | 2024-03-01 09:00:00
-- 102     | 5        | 199.99 | refunded | 2024-02-28 16:00:00
-- 103     | 6        | 59.99  | completed| 2024-03-05 13:00:00

-- ============================================
-- ALTERNATIVE: LATERAL JOIN (PgSQL — elegant)
-- ============================================

-- PgSQL: LATERAL gets most recent order per user without CTE:
SELECT u.id AS user_id, o.id AS order_id, o.amount, o.created_at
FROM users u
JOIN LATERAL (
  SELECT id, amount, status, created_at
  FROM orders
  WHERE user_id = u.id
  ORDER BY created_at DESC
  LIMIT 1                    -- ← 1 row per user!
) o ON true;

-- LATERAL is conceptually: "for each user, run this subquery and take 1 row"
-- Uses index on (user_id, created_at DESC) efficiently — each subquery is index seek
-- Great for: latest message per conversation, latest event per device

-- ============================================
-- OLD MySQL (pre-8.0) — Subquery trick (no window functions)
-- ============================================

-- Top 1 per group (MySQL < 8.0):
SELECT e1.*
FROM employees e1
LEFT JOIN employees e2
  ON e1.dept = e2.dept
  AND e1.salary < e2.salary   -- is there someone in same dept with higher salary?
WHERE e2.id IS NULL;          -- no one has higher salary → this is the top earner
-- ← Only works for TOP 1 (max). Becomes complex for top N.

-- Top N using variables (MySQL 5.7 style — unreliable with certain plans):
-- Avoid! Use MySQL 8.0 window functions instead.

-- ============================================
-- TOP N WITH ADDITIONAL FILTER
-- ============================================

-- Top 2 completed orders per user:
SELECT user_id, order_id, amount, status
FROM (
  SELECT
    user_id,
    id AS order_id,
    amount,
    status,
    ROW_NUMBER() OVER (
      PARTITION BY user_id
      ORDER BY created_at DESC
    ) AS rn
  FROM orders
  WHERE status = 'completed'   -- ← filter BEFORE window function
) ranked
WHERE rn <= 2
ORDER BY user_id, rn;

-- Filter inside window (WHERE in inner query) vs outside (HAVING in outer):
-- Inner WHERE filters BEFORE partitioning → affects which rows get rn=1, rn=2
-- Outer WHERE rn <= 2 filters AFTER → just takes top rows per partition

-- ============================================
-- FIRST_VALUE / LAST_VALUE (alternative to row_number for single column)
-- ============================================

-- Get each employee's salary AND their dept's highest salary in one query:
SELECT
  dept,
  name,
  salary,
  FIRST_VALUE(salary) OVER (PARTITION BY dept ORDER BY salary DESC) AS dept_max_salary,
  FIRST_VALUE(name) OVER (PARTITION BY dept ORDER BY salary DESC) AS dept_top_earner
FROM employees
ORDER BY dept, salary DESC;

-- FIRST_VALUE gets value from first row of the window (top salary after ORDER BY DESC)
-- No need for self-join or subquery!
```

PARTITION BY creates independent windows per department — ROW_NUMBER restarts from 1 for each. The outer WHERE filters to top N without collapsing groups like GROUP BY would. DENSE_RANK is preferred when ties should all appear (top 3 salary tiers may return 4+ employees); ROW_NUMBER when you need exactly N rows per group with a deterministic tiebreaker.
हिंदी: PARTITION BY = per-group independent window। ROW_NUMBER restarts हर group में। DENSE_RANK = ties सब आते हैं। ROW_NUMBER = exactly N rows guaranteed।

## [Q076. Median Calculation in MySQL vs PgSQL](../../sql-practice/04-aggregations-window/076-median-mysql-vs-pgsql.md)

**Q.**

Find the median salary overall and per department. PostgreSQL has a built-in; how do you do it in MySQL, which has no MEDIAN function?

**A.**

```sql
-- ============================================
-- SETUP (run this first)
-- ============================================

CREATE TABLE emp_salary (
  id     INT PRIMARY KEY,
  dept   VARCHAR(30),
  salary INT
);

INSERT INTO emp_salary VALUES
 (1,'Eng',50000),(2,'Eng',60000),(3,'Eng',70000),(4,'Eng',100000),   -- 4 rows: even count
 (5,'Sales',40000),(6,'Sales',45000),(7,'Sales',90000);              -- 3 rows: odd count

-- ============================================
-- SOLUTION 1 - PostgreSQL
-- ============================================

SELECT dept,
       PERCENTILE_CONT(0.5) WITHIN GROUP (ORDER BY salary) AS median_salary,  -- interpolates
       PERCENTILE_DISC(0.5) WITHIN GROUP (ORDER BY salary) AS median_disc     -- an actual value
FROM emp_salary GROUP BY dept ORDER BY dept;
-- dept  | median_salary | median_disc
-- Eng   | 65000         | 60000
-- Sales | 45000         | 45000
-- Overall (no GROUP BY): 60000

-- ============================================
-- SOLUTION 2 - MySQL 8.0+ (also works in PostgreSQL with 2.0 caveat below)
-- ============================================

SELECT dept, AVG(salary) AS median_salary
FROM (
  SELECT dept, salary,
         ROW_NUMBER() OVER (PARTITION BY dept ORDER BY salary) AS rn,
         COUNT(*)     OVER (PARTITION BY dept)                 AS cnt
  FROM emp_salary
) t
WHERE rn IN (FLOOR((cnt + 1) / 2), CEIL((cnt + 1) / 2))   -- 1 middle row if odd, 2 if even
GROUP BY dept ORDER BY dept;

-- ============================================
-- EXPECTED OUTPUT (MySQL)
-- ============================================

-- dept  | median_salary
-- Eng   | 65000.0000
-- Sales | 45000.0000
-- Overall median (same query without PARTITION BY / GROUP BY) = 60000.0000
-- Mean for comparison: Eng 70000, Sales 58333.33 -> median is robust to the 100000 / 90000 outliers.
```

For n rows the middle positions are floor((n+1)/2) and ceil((n+1)/2): one row if n is odd, two if even, and AVG of those gives the median. PERCENTILE_CONT does the same interpolation internally.
हिंदी: n rows में बीच की positions floor((n+1)/2) और ceil((n+1)/2) हैं; उनका AVG median है।

## [Q077. Mode (Most Frequent Value)](../../sql-practice/04-aggregations-window/077-mode-most-frequent-value.md)

**Q.**

Find the most frequent ticket category overall and the most frequent agent per category. How do you handle ties?

**A.**

```sql
-- ============================================
-- SETUP (run this first)
-- ============================================

CREATE TABLE support_tickets (
  id       INT PRIMARY KEY,
  category VARCHAR(30),
  agent    VARCHAR(30)
);

INSERT INTO support_tickets VALUES
 (1,'Billing','Asha'),(2,'Billing','Bilal'),(3,'Billing','Asha'),(4,'Billing','Chitra'),
 (5,'Login','Dev'),(6,'Login','Dev'),(7,'Login','Esha'),(8,'Login','Esha'),(9,'Login','Farhan'),
 (10,'Shipping','Gita');

-- ============================================
-- SOLUTION
-- ============================================

-- Overall mode, ties included (RANK keeps all winners)
SELECT category AS mode_category, cnt
FROM (SELECT category, COUNT(*) AS cnt, RANK() OVER (ORDER BY COUNT(*) DESC) AS rnk
      FROM support_tickets GROUP BY category) t
WHERE rnk = 1;
-- mode_category | cnt
-- Login         | 5

-- Mode agent per category, ALL tied winners
SELECT category, agent AS mode_agent, cnt
FROM (SELECT category, agent, COUNT(*) AS cnt,
             RANK() OVER (PARTITION BY category ORDER BY COUNT(*) DESC) AS rnk
      FROM support_tickets GROUP BY category, agent) t
WHERE rnk = 1 ORDER BY category, agent;

-- ============================================
-- EXPECTED OUTPUT
-- ============================================

-- category | mode_agent | cnt
-- ---------+------------+----
-- Billing  | Asha       | 2
-- Login    | Dev        | 2     <- tie: Dev and Esha both have 2
-- Login    | Esha       | 2
-- Shipping | Gita       | 1
```

GROUP BY counts each value, and RANK() over those counts gives every top-count value rank 1, so ties are kept. A window over an aggregate (RANK() OVER (ORDER BY COUNT(*))) is legal because windows run after grouping.
हिंदी: GROUP BY से count, फिर RANK() से top count वाली सारी values (ties सहित) मिलती हैं।

## [Q078. Cumulative Distinct Count (Running Unique Users)](../../sql-practice/04-aggregations-window/078-cumulative-distinct-count.md)

**Q.**

From a `user_logins` table, report for each login date the **cumulative number of distinct users** seen so far (e.g. "total unique users up to and including this day"). Note: `COUNT(DISTINCT user_id) OVER (ORDER BY ...)` is NOT allowed in either database.

**A.**

```sql
-- ============================================
-- SETUP (run this first)
-- ============================================

CREATE TABLE user_logins (
  id         INT PRIMARY KEY,
  user_id    INT NOT NULL,
  login_date DATE NOT NULL
);

INSERT INTO user_logins VALUES
  (1,  101, '2024-03-01'), (2,  102, '2024-03-01'), (3, 101, '2024-03-01'),  -- 101 logs in twice same day
  (4,  101, '2024-03-02'), (5,  103, '2024-03-02'), (6, 102, '2024-03-02'),
  (7,  104, '2024-03-03'), (8,  101, '2024-03-03'),
  (9,  105, '2024-03-05'), (10, 103, '2024-03-05');                          -- note: no logins on 03-04

-- ============================================
-- SOLUTION
-- ============================================

-- Step 1: first_seen = first login date per user (each user appears once)
-- Step 2: daily_new  = how many users appeared for the FIRST time on each date
-- Step 3: running SUM of daily_new = cumulative distinct users

WITH first_seen AS (
  SELECT user_id, MIN(login_date) AS first_date
  FROM user_logins
  GROUP BY user_id
),
daily_new AS (
  SELECT first_date AS login_date, COUNT(*) AS new_users
  FROM first_seen
  GROUP BY first_date
)
SELECT login_date,
       new_users,
       SUM(new_users) OVER (ORDER BY login_date) AS cumulative_distinct_users
FROM daily_new
ORDER BY login_date;

-- ============================================
-- EXPECTED OUTPUT (verified on MySQL 9.1 and PostgreSQL via PGlite)
-- ============================================

-- login_date | new_users | cumulative_distinct_users
-- -----------+-----------+--------------------------
-- 2024-03-01 | 2         | 2
-- 2024-03-02 | 1         | 3
-- 2024-03-03 | 1         | 4
-- 2024-03-05 | 1         | 5
--
-- Dates with zero new users (03-04) are absent. To list every calendar day, join to a calendar table / generate_series (see Q079).
```

Collapsing to first appearance guarantees each user contributes `1` once, so a plain running SUM equals the running distinct count. Duplicate logins (user 101 on 03-01) and returning users (101, 102, 103 later) never add again.
हिंदी: हर user सिर्फ अपनी पहली date पर count होता है, इसलिए running SUM = running distinct count।

## [Q079. Gap and Island Problem](../../sql-practice/04-aggregations-window/079-gap-and-island-problem.md)

**Q.**

Invoice numbers should be sequential, but some are missing. From the `invoices` table: (1) find the **islands** (continuous ranges of existing numbers), and (2) find the **gaps** (ranges of missing numbers).

**A.**

```sql
-- ============================================
-- SETUP (run this first)
-- ============================================

CREATE TABLE invoices (
  invoice_no INT PRIMARY KEY,
  customer   VARCHAR(50)
);

INSERT INTO invoices VALUES
  (1, 'Acme'), (2, 'Acme'), (3, 'Globex'),             -- island 1-3
  (7, 'Initech'), (8, 'Acme'),                          -- island 7-8
  (10, 'Globex'), (11, 'Initech'), (12, 'Acme'), (13, 'Acme'),  -- island 10-13
  (20, 'Globex');                                       -- island 20

-- ============================================
-- SOLUTION 1: ISLANDS
-- ============================================

-- Step 1: ROW_NUMBER over invoice_no (1,2,3,4...)
-- Step 2: invoice_no - rn is the SAME for consecutive numbers (the "island id")
-- Step 3: GROUP BY that id, take MIN / MAX

SELECT MIN(invoice_no) AS island_start,
       MAX(invoice_no) AS island_end,
       COUNT(*)        AS island_size
FROM (
  SELECT invoice_no,
         invoice_no - ROW_NUMBER() OVER (ORDER BY invoice_no) AS grp
  FROM invoices
) t
GROUP BY grp
ORDER BY island_start;

-- Result (verified MySQL 9.1 + PGlite):
-- island_start | island_end | island_size
-- -------------+------------+------------
-- 1            | 3          | 3
-- 7            | 8          | 2
-- 10           | 13         | 4
-- 20           | 20         | 1

-- Intermediate view of how grp is built:
-- invoice_no | rn | grp
-- 1  | 1  | 0
-- 2  | 2  | 0
-- 3  | 3  | 0
-- 7  | 4  | 3     <- jump in invoice_no, rn keeps +1 -> grp changes
-- 8  | 5  | 3
-- 10 | 6  | 4
-- 11 | 7  | 4
-- 12 | 8  | 4
-- 13 | 9  | 4
-- 20 | 10 | 10

-- ============================================
-- SOLUTION 2: GAPS (LEAD)
-- ============================================

SELECT invoice_no + 1            AS gap_start,
       next_no - 1               AS gap_end,
       next_no - invoice_no - 1  AS missing_count
FROM (
  SELECT invoice_no,
         LEAD(invoice_no) OVER (ORDER BY invoice_no) AS next_no   -- next existing number
  FROM invoices
) t
WHERE next_no - invoice_no > 1     -- last row has next_no NULL -> filtered out automatically
ORDER BY gap_start;

-- Result:
-- gap_start | gap_end | missing_count
-- ----------+---------+--------------
-- 4         | 6       | 3
-- 9         | 9       | 1
-- 14        | 19      | 6
```

Inside an island both `invoice_no` and `ROW_NUMBER` grow by 1, so their difference stays fixed; a gap makes `invoice_no` jump while `rn` does not, so the difference changes and starts a new group. LEAD exposes the jump directly for gap detection.
हिंदी: Island के अंदर दोनों +1 बढ़ते हैं, difference fixed रहता है; gap आने पर difference बदल जाता है, नया group शुरू।

## [Q080. Consecutive Days Login Streak](../../sql-practice/04-aggregations-window/080-consecutive-days-login-streak.md)

**Q.**

From `user_logins`, find every user's login **streaks** (runs of consecutive calendar days) with start, end and length. Then get each user's longest streak, and users with a streak of 3+ days. Duplicate logins on the same day must not break or inflate a streak.

**A.**

```sql
-- ============================================
-- SETUP (run this first)
-- ============================================

CREATE TABLE user_logins (
  id         INT PRIMARY KEY,
  user_id    INT NOT NULL,
  login_date DATE NOT NULL
);

INSERT INTO user_logins VALUES
  (1, 1, '2024-05-01'), (2, 1, '2024-05-02'), (3, 1, '2024-05-03'),
  (4, 1, '2024-05-03'),                                   -- duplicate login same day
  (5, 1, '2024-05-05'), (6, 1, '2024-05-06'),             -- 05-04 missed -> streak breaks
  (7, 2, '2024-05-01'),
  (8, 2, '2024-05-03'), (9, 2, '2024-05-04'), (10, 2, '2024-05-05'),
  (11, 2, '2024-05-06'), (12, 2, '2024-05-07'),
  (13, 3, '2024-05-10');

-- ============================================
-- SOLUTION - MySQL 8.0+
-- ============================================

-- Step 1: daily   = DISTINCT user/day (removes duplicate logins)
-- Step 2: numbered = ROW_NUMBER per user ordered by date
-- Step 3: grp     = date minus rn days  (constant within a streak)
-- Step 4: GROUP BY user, grp

WITH daily AS (
  SELECT DISTINCT user_id, login_date FROM user_logins
),
numbered AS (
  SELECT user_id, login_date,
         ROW_NUMBER() OVER (PARTITION BY user_id ORDER BY login_date) AS rn
  FROM daily
),
streaks AS (
  SELECT user_id, login_date,
         DATE_SUB(login_date, INTERVAL rn DAY) AS grp      -- MySQL date arithmetic
  FROM numbered
)
SELECT user_id,
       MIN(login_date) AS streak_start,
       MAX(login_date) AS streak_end,
       COUNT(*)        AS streak_days
FROM streaks
GROUP BY user_id, grp
ORDER BY user_id, streak_start;

-- ============================================
-- SOLUTION - PostgreSQL (only the grp line changes)
-- ============================================
--   login_date - rn::int AS grp        -- DATE minus INTEGER = DATE in PgSQL

-- ============================================
-- EXPECTED OUTPUT (verified on MySQL 9.1 and PGlite)
-- ============================================

-- user_id | streak_start | streak_end | streak_days
-- --------+--------------+------------+------------
-- 1       | 2024-05-01   | 2024-05-03 | 3
-- 1       | 2024-05-05   | 2024-05-06 | 2
-- 2       | 2024-05-01   | 2024-05-01 | 1
-- 2       | 2024-05-03   | 2024-05-07 | 5
-- 3       | 2024-05-10   | 2024-05-10 | 1

-- Longest streak per user (wrap the query above in a CTE `agg`, then MAX):
--   SELECT user_id, MAX(streak_days) AS longest_streak FROM agg GROUP BY user_id;
-- user_id | longest_streak
-- 1       | 3
-- 2       | 5
-- 3       | 1

-- Users with a streak of at least 3 days -> add  HAVING COUNT(*) >= 3  to the GROUP BY query
-- Result: user_id 1 and 2
```

Consecutive dates increase by 1 day and ROW_NUMBER also by 1, so `date - rn` stays the same; any missed day makes the date jump and the group value change. DISTINCT first is essential, otherwise a duplicate day shifts rn.
हिंदी: लगातार दिनों में date और rn दोनों +1 बढ़ते हैं, इसलिए date - rn स्थिर रहता है; दिन छूटा तो वैल्यू बदल जाती है।
