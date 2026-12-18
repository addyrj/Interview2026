# Joins Q&A

## Important scenario Q&A

**Q. A customer report doubles revenue after joining orders and items. What changed?**

**A.** The join expanded the report grain. Aggregate each many-side at the intended grain before joining and verify an order with multiple items.

## [Q041. INNER JOIN Output Question](../../sql-practice/03-joins/041-inner-join-output-question.md)

**Q.**

Given `employees` (7 rows, one with NULL `dept_id`, one with a `dept_id` that does not exist) and `departments` (4 rows, two with no employees), how many rows and which rows does `employees INNER JOIN departments ON dept_id` return? What changes if you forget the join condition?

**A.**

```sql
-- ============================================
-- SETUP (run this first) — same SQL for MySQL and PostgreSQL
-- ============================================

CREATE TABLE departments (
  dept_id   INT PRIMARY KEY,
  dept_name VARCHAR(50) NOT NULL
);
CREATE TABLE employees (
  emp_id     INT PRIMARY KEY,
  emp_name   VARCHAR(50) NOT NULL,
  dept_id    INT NULL,              -- no FK on purpose, so we can have orphans
  salary     INT NOT NULL,
  manager_id INT NULL
);

INSERT INTO departments VALUES (10,'Engineering'),(20,'Sales'),(30,'HR'),(40,'Legal');
INSERT INTO employees VALUES
  (1,'Asha', 10,150000,NULL),
  (2,'Bilal',10,120000,1),
  (3,'Chen', 20, 90000,1),
  (4,'Divya',20, 85000,3),
  (5,'Emil', NULL,70000,3),   -- NULL dept
  (6,'Farah',99, 65000,2),    -- dept 99 doesn't exist
  (7,'Gopal',10,110000,2);

-- ============================================
-- SOLUTION
-- ============================================

-- Step 1: inner join on the key
SELECT e.emp_name, d.dept_name
FROM employees e
INNER JOIN departments d ON e.dept_id = d.dept_id
ORDER BY e.emp_id;

-- Step 2: counts - inner join vs old comma syntax vs no condition
SELECT COUNT(*) AS cnt FROM employees e INNER JOIN departments d ON e.dept_id = d.dept_id;   -- 5
SELECT COUNT(*) AS cnt FROM employees e, departments d WHERE e.dept_id = d.dept_id;           -- 5 (same, old syntax)
SELECT COUNT(*) AS cross_rows FROM employees e CROSS JOIN departments d;                      -- 7 x 4 = 28

-- Step 3: aggregate over the join
SELECT d.dept_name, COUNT(*) AS headcount, SUM(e.salary) AS payroll
FROM employees e JOIN departments d ON d.dept_id = e.dept_id
GROUP BY d.dept_name ORDER BY d.dept_name;

-- ============================================
-- EXPECTED OUTPUT (identical on MySQL 9.1 and PostgreSQL 18)
-- ============================================

-- Step 1:
-- emp_name | dept_name
-- Asha     | Engineering
-- Bilal    | Engineering
-- Chen     | Sales
-- Divya    | Sales
-- Gopal    | Engineering
--
-- Step 2:  cnt = 5,  cnt = 5,  cross_rows = 28
--
-- Step 3:
-- dept_name   | headcount | payroll
-- Engineering | 3         | 380000
-- Sales       | 2         | 175000
```

Emil (NULL dept) never matches because `NULL = anything` is unknown, and Farah (dept 99) has no partner, so both vanish; HR and Legal vanish for the same reason on the other side. Output rows = number of matching pairs (5).
हिंदी: NULL = कुछ भी हमेशा unknown होता है, इसलिए Emil match नहीं होता; Farah का dept 99 मौजूद ही नहीं।

## [Q042. LEFT JOIN with NULL Detection](../../sql-practice/03-joins/042-left-join-with-null-detection.md)

**Q.**

Find (a) departments that have no employees, (b) employees whose department does not exist (orphans or NULL dept). Explain why a filter in WHERE vs ON changes a LEFT JOIN, and why `NOT IN` can return nothing.

**A.**

```sql
-- ============================================
-- SETUP (run this first) — same SQL for MySQL and PostgreSQL
-- ============================================

CREATE TABLE departments (dept_id INT PRIMARY KEY, dept_name VARCHAR(50) NOT NULL);
CREATE TABLE employees (
  emp_id INT PRIMARY KEY, emp_name VARCHAR(50) NOT NULL,
  dept_id INT NULL, salary INT NOT NULL, manager_id INT NULL
);
INSERT INTO departments VALUES (10,'Engineering'),(20,'Sales'),(30,'HR'),(40,'Legal');
INSERT INTO employees VALUES
  (1,'Asha',10,150000,NULL),(2,'Bilal',10,120000,1),(3,'Chen',20,90000,1),(4,'Divya',20,85000,3),
  (5,'Emil',NULL,70000,3),(6,'Farah',99,65000,2),(7,'Gopal',10,110000,2);

-- ============================================
-- SOLUTION
-- ============================================

-- (a) Departments with no employees (anti-join)
SELECT d.dept_id, d.dept_name
FROM departments d
LEFT JOIN employees e ON e.dept_id = d.dept_id
WHERE e.emp_id IS NULL            -- test the right table's PRIMARY KEY, never a nullable column
ORDER BY d.dept_id;

-- (b) Employees without a valid department
SELECT e.emp_id, e.emp_name, e.dept_id
FROM employees e
LEFT JOIN departments d ON d.dept_id = e.dept_id
WHERE d.dept_id IS NULL
ORDER BY e.emp_id;

-- (c) WHERE vs ON for a right-table filter (salary > 100000)
SELECT d.dept_name, e.emp_name FROM departments d
LEFT JOIN employees e ON e.dept_id = d.dept_id
WHERE e.salary > 100000 ORDER BY 1,2;            -- WHERE: HR/Legal/Sales vanish (becomes inner join)

SELECT d.dept_name, e.emp_name FROM departments d
LEFT JOIN employees e ON e.dept_id = d.dept_id AND e.salary > 100000
ORDER BY 1,2;                                    -- ON: all departments kept

-- ============================================
-- EXPECTED OUTPUT (identical on MySQL 9.1 and PostgreSQL 18)
-- ============================================

-- (a)  dept_id | dept_name       (b)  emp_id | emp_name | dept_id
--      30      | HR                   5      | Emil     | NULL
--      40      | Legal                6      | Farah    | 99
--
-- (c) WHERE version:                (c) ON version:
--      Engineering | Asha                Engineering | Asha
--      Engineering | Bilal               Engineering | Bilal
--      Engineering | Gopal               Engineering | Gopal
--                                          HR          | NULL
--                                          Legal       | NULL
--                                          Sales       | NULL
```

Unmatched left rows survive with all right columns NULL, so a NULL primary key on the right can only mean "no match". A WHERE condition on a right column is evaluated after the join, and NULL fails `> 100000`, so those preserved rows are thrown away; in ON the filter only decides what matches.
हिंदी: Right-table का filter WHERE में डालोगे तो NULL rows हट जाती हैं; ON में डालो तो LEFT JOIN बना रहता है।

## [Q043. RIGHT JOIN — Convert to LEFT JOIN](../../sql-practice/03-joins/043-right-join-convert-to-left-join.md)

**Q.**

Rewrite `employees RIGHT JOIN departments` as a LEFT JOIN that returns the same rows. Why do most teams standardise on LEFT JOIN only, and what traps appear when converting with WHERE filters?

**A.**

```sql
-- ============================================
-- SETUP (run this first) — same SQL for MySQL and PostgreSQL
-- ============================================

CREATE TABLE departments (dept_id INT PRIMARY KEY, dept_name VARCHAR(50) NOT NULL);
CREATE TABLE employees (
  emp_id INT PRIMARY KEY, emp_name VARCHAR(50) NOT NULL,
  dept_id INT NULL, salary INT NOT NULL, manager_id INT NULL
);
INSERT INTO departments VALUES (10,'Engineering'),(20,'Sales'),(30,'HR'),(40,'Legal');
INSERT INTO employees VALUES
  (1,'Asha',10,150000,NULL),(2,'Bilal',10,120000,1),(3,'Chen',20,90000,1),(4,'Divya',20,85000,3),
  (5,'Emil',NULL,70000,3),(6,'Farah',99,65000,2),(7,'Gopal',10,110000,2);

-- ============================================
-- SOLUTION
-- ============================================

-- Step 1: original - keep ALL departments, show employees where present
SELECT d.dept_name, e.emp_name
FROM employees e
RIGHT JOIN departments d ON e.dept_id = d.dept_id
ORDER BY d.dept_id, e.emp_id;

-- Step 2: converted - swap the table order, change RIGHT to LEFT, same ON
SELECT d.dept_name, e.emp_name
FROM departments d
LEFT JOIN employees e ON e.dept_id = d.dept_id
ORDER BY d.dept_id, e.emp_id;

-- Step 3: unmatched-only variant keeps the same trick
SELECT d.dept_name
FROM employees e
RIGHT JOIN departments d ON e.dept_id = d.dept_id
WHERE e.emp_id IS NULL
ORDER BY 1;

-- ============================================
-- EXPECTED OUTPUT (identical for Step 1 and Step 2; verified on MySQL 9.1.0)
-- ============================================

-- dept_name   | emp_name
-- Engineering | Asha
-- Engineering | Bilal
-- Engineering | Gopal
-- Sales       | Chen
-- Sales       | Divya
-- HR          | NULL
-- Legal       | NULL
--
-- Step 3:  HR, Legal
-- (Emil and Farah are absent: they belong to no department, and the left side - departments - drives the result.)
```

The "preserved" table is the one that keeps unmatched rows; RIGHT JOIN preserves the right-hand table, LEFT JOIN the left-hand one. Moving that table to the left and flipping the keyword preserves identical semantics while leaving the ON condition untouched.
हिंदी: जो table पूरी रखनी है उसे बाईं तरफ लाओ और RIGHT की जगह LEFT लिखो।

## [Q044. FULL OUTER JOIN (MySQL Workaround)](../../sql-practice/03-joins/044-full-outer-join-mysql-workaround.md)

**Q.**

List every employee and every department together, matched where possible: employees without a department AND departments without employees must both appear. PostgreSQL has `FULL OUTER JOIN`; how do you do it in MySQL?

**A.**

```sql
-- ============================================
-- SETUP (run this first) — same SQL for MySQL and PostgreSQL
-- ============================================

CREATE TABLE departments (dept_id INT PRIMARY KEY, dept_name VARCHAR(50) NOT NULL);
CREATE TABLE employees (
  emp_id INT PRIMARY KEY, emp_name VARCHAR(50) NOT NULL,
  dept_id INT NULL, salary INT NOT NULL, manager_id INT NULL
);
INSERT INTO departments VALUES (10,'Engineering'),(20,'Sales'),(30,'HR'),(40,'Legal');
INSERT INTO employees VALUES
  (1,'Asha',10,150000,NULL),(2,'Bilal',10,120000,1),(3,'Chen',20,90000,1),(4,'Divya',20,85000,3),
  (5,'Emil',NULL,70000,3),(6,'Farah',99,65000,2),(7,'Gopal',10,110000,2);

-- ============================================
-- SOLUTION — MySQL (works on PostgreSQL too)
-- ============================================

-- Step 1: LEFT JOIN gives all employees; RIGHT JOIN gives all departments; UNION removes the duplicated matches.
-- Wrapped in a subquery so the NULL ordering is explicit and portable.
SELECT * FROM (
  SELECT e.emp_name, d.dept_name
  FROM employees e LEFT JOIN departments d ON e.dept_id = d.dept_id
  UNION
  SELECT e.emp_name, d.dept_name
  FROM employees e RIGHT JOIN departments d ON e.dept_id = d.dept_id
) fo
ORDER BY emp_name IS NULL, emp_name, dept_name;   -- NULLs last on both engines

-- Step 2: lighter variant - UNION ALL + anti-join (no dedupe sort; safe when rows aren't fully identical)
SELECT e.emp_name, d.dept_name
FROM employees e LEFT JOIN departments d ON e.dept_id = d.dept_id
UNION ALL
SELECT NULL, d.dept_name
FROM departments d LEFT JOIN employees e ON e.dept_id = d.dept_id
WHERE e.emp_id IS NULL;

-- ============================================
-- EXPECTED OUTPUT (Step 1; verified on MySQL 9.1.0 and PostgreSQL 18.6)
-- ============================================

-- emp_name | dept_name
-- Asha     | Engineering
-- Bilal    | Engineering
-- Chen     | Sales
-- Divya    | Sales
-- Emil     | NULL          <- employee, no department
-- Farah    | NULL          <- employee, dept 99 doesn't exist
-- Gopal    | Engineering
-- NULL     | HR            <- department, no employees
-- NULL     | Legal
```

LEFT JOIN covers (matched + employee-only), RIGHT JOIN covers (matched + department-only); UNION merges and drops the duplicated "matched" rows. Step 2 avoids UNION's dedupe by adding only department-only rows from a second anti-join.
हिंदी: LEFT और RIGHT का union करने से matched rows एक बार और बाकी दोनों तरफ की unmatched rows आ जाती हैं।

## [Q045. SELF JOIN — Hierarchical Data](../../sql-practice/03-joins/045-self-join-hierarchical-data.md)

**Q.**

In `employees(emp_id, emp_name, salary, manager_id)`, list each employee with their manager, find employees who earn more than their manager, count direct reports per manager, find same-department pairs, and print the full org chart path.

**A.**

```sql
-- ============================================
-- SETUP (run this first) — same SQL for MySQL and PostgreSQL
-- ============================================

CREATE TABLE departments (dept_id INT PRIMARY KEY, dept_name VARCHAR(50) NOT NULL);
CREATE TABLE employees (
  emp_id INT PRIMARY KEY, emp_name VARCHAR(50) NOT NULL,
  dept_id INT NULL, salary INT NOT NULL, manager_id INT NULL
);
INSERT INTO departments VALUES (10,'Engineering'),(20,'Sales'),(30,'HR'),(40,'Legal');
INSERT INTO employees VALUES
  (1,'Asha', 10,150000,NULL),
  (2,'Bilal',10,120000,1),
  (3,'Chen', 20, 90000,1),
  (4,'Divya',20, 85000,3),
  (5,'Emil', NULL,70000,3),
  (6,'Farah',99, 65000,2),
  (7,'Gopal',10,130000,2);     -- earns more than his manager Bilal (120000)

-- ============================================
-- SOLUTION
-- ============================================

-- 1) Employee -> manager (LEFT JOIN keeps Asha, who has no manager)
SELECT e.emp_name AS employee, m.emp_name AS manager
FROM employees e
LEFT JOIN employees m ON e.manager_id = m.emp_id
ORDER BY e.emp_id;

-- 2) Employees who earn more than their manager
SELECT e.emp_name AS employee, e.salary, m.emp_name AS manager, m.salary AS manager_salary
FROM employees e
JOIN employees m ON e.manager_id = m.emp_id
WHERE e.salary > m.salary;

-- 3) Direct reports per manager (COUNT a column of the child side, not *)
SELECT m.emp_name AS manager, COUNT(e.emp_id) AS direct_reports
FROM employees m
LEFT JOIN employees e ON e.manager_id = m.emp_id
GROUP BY m.emp_id, m.emp_name
ORDER BY direct_reports DESC, m.emp_name;

-- 4) Pairs of colleagues in the same department (a.emp_id < b.emp_id removes mirror pairs and self-pairs)
SELECT a.emp_name AS emp_a, b.emp_name AS emp_b, a.dept_id
FROM employees a
JOIN employees b ON a.dept_id = b.dept_id AND a.emp_id < b.emp_id
ORDER BY a.emp_id, b.emp_id;

-- ============================================
-- EXPECTED OUTPUT (identical on MySQL 9.1 and PostgreSQL 18.6)
-- ============================================

-- 1) employee | manager      2) employee | salary | manager | manager_salary
--    Asha     | NULL            Gopal    | 130000 | Bilal   | 120000
--    Bilal    | Asha
--    Chen     | Asha         3) manager | direct_reports      4) emp_a | emp_b | dept_id
--    Divya    | Chen            Asha    | 2                      Asha  | Bilal | 10
--    Emil     | Chen            Bilal   | 2                      Asha  | Gopal | 10
--    Farah    | Bilal           Chen    | 2                      Bilal | Gopal | 10
--    Gopal    | Bilal           Divya, Emil, Farah, Gopal | 0    Chen  | Divya | 20
```

Two aliases make the optimizer treat one table as two row sources: `e` supplies the child row and `m` the parent matched on `manager_id = emp_id`. The `<` in the pair query keeps each unordered pair once and excludes a row paired with itself.
हिंदी: दो alias = एक ही table दो बार; `a.emp_id < b.emp_id` से duplicate और self pairs हट जाते हैं।

## [Q046. CROSS JOIN — Output + Real Use Case](../../sql-practice/03-joins/046-cross-join-output-and-real-use-case.md)

**Q.**

What does CROSS JOIN return and how many rows? Show two real use cases: (1) generate all product variants (size x color), (2) build a "store x month" report skeleton so months with zero sales still appear.

**A.**

```sql
-- ============================================
-- SETUP (run this first)
-- ============================================

CREATE TABLE sizes  (size_code  VARCHAR(5)  PRIMARY KEY);
CREATE TABLE colors (color_name VARCHAR(20) PRIMARY KEY);
CREATE TABLE stores (store_id INT PRIMARY KEY, store_name VARCHAR(50));
CREATE TABLE months (month_start DATE PRIMARY KEY);
CREATE TABLE store_sales (
  sale_id    INT PRIMARY KEY,
  store_id   INT,
  sale_month DATE,
  amount     DECIMAL(10,2)
);

INSERT INTO sizes  VALUES ('S'), ('M'), ('L');
INSERT INTO colors VALUES ('Black'), ('Navy');
INSERT INTO stores VALUES (1, 'Mumbai'), (2, 'Delhi');
INSERT INTO months VALUES ('2024-01-01'), ('2024-02-01'), ('2024-03-01');
INSERT INTO store_sales VALUES
  (1, 1, '2024-01-01', 5000.00),
  (2, 1, '2024-03-01', 7000.00),
  (3, 2, '2024-02-01', 4000.00);   -- Delhi has no Jan/Mar sales, Mumbai has no Feb sales

-- ============================================
-- USE CASE 1: all product variants (3 sizes x 2 colors = 6 rows)
-- ============================================

SELECT s.size_code, c.color_name
FROM sizes s
CROSS JOIN colors c            -- no ON clause: every size pairs with every color
ORDER BY s.size_code, c.color_name;
-- Output:
-- size_code | color_name
-- L         | Black
-- L         | Navy
-- M         | Black
-- M         | Navy
-- S         | Black
-- S         | Navy

-- Row count check: 3 x 2
SELECT COUNT(*) AS variant_count FROM sizes CROSS JOIN colors;
-- Output:
-- variant_count
-- 6

-- ============================================
-- USE CASE 2: report skeleton (store x month) + LEFT JOIN facts
-- ============================================

-- Step 1: CROSS JOIN builds all 2 x 3 = 6 combinations
-- Step 2: LEFT JOIN brings in real sales; missing combos get NULL -> COALESCE to 0
SELECT st.store_name,
       m.month_start,
       COALESCE(SUM(ss.amount), 0.00) AS revenue
FROM stores st
CROSS JOIN months m
LEFT JOIN store_sales ss
       ON ss.store_id   = st.store_id
      AND ss.sale_month = m.month_start
GROUP BY st.store_name, m.month_start
ORDER BY st.store_name, m.month_start;
-- Output:
-- store_name | month_start | revenue
-- Delhi      | 2024-01-01  | 0.00
-- Delhi      | 2024-02-01  | 4000.00
-- Delhi      | 2024-03-01  | 0.00
-- Mumbai     | 2024-01-01  | 5000.00
-- Mumbai     | 2024-02-01  | 0.00
-- Mumbai     | 2024-03-01  | 7000.00

-- Without the skeleton, a plain GROUP BY on store_sales would return only 3 rows
-- (missing months silently disappear from the report/chart).

-- ============================================
-- IMPLICIT CROSS JOIN (old comma syntax) - same result, avoid it
-- ============================================

SELECT COUNT(*) AS same_count FROM sizes, colors;
-- Output:
-- same_count
-- 6
```

CROSS JOIN has no join predicate, so every pair survives: 3 sizes x 2 colors = 6, 2 stores x 3 months = 6. LEFT JOIN of the facts onto that skeleton keeps all 6 pairs and fills gaps with NULL, which COALESCE turns into 0.
हिंदी: CROSS JOIN में condition नहीं होती, सारे pairs बनते हैं। Skeleton पर LEFT JOIN करने से missing months भी 0 के साथ दिखते हैं।

## [Q047. JOIN with Aggregation — COUNT per Group](../../sql-practice/03-joins/047-join-with-aggregation-count-per-group.md)

**Q.**

Show each customer with their number of orders and total spend, including customers with zero orders. Then show only customers with 2+ orders, and explain why `COUNT(*)` gives the wrong answer after a LEFT JOIN.

**A.**

```sql
-- ============================================
-- SETUP (run this first)
-- ============================================

CREATE TABLE customers (
  customer_id INT PRIMARY KEY,
  name        VARCHAR(100),
  city        VARCHAR(50)
);

CREATE TABLE orders (
  order_id    INT PRIMARY KEY,
  customer_id INT,
  amount      DECIMAL(10,2),
  status      VARCHAR(20),
  order_date  DATE
);

INSERT INTO customers VALUES
  (1, 'Asha',   'Mumbai'),
  (2, 'Rohan',  'Delhi'),
  (3, 'Meera',  'Pune'),
  (4, 'Vikram', 'Delhi');       -- Vikram has no orders

INSERT INTO orders VALUES
  (101, 1, 1200.00, 'completed', '2024-01-05'),
  (102, 1,  800.00, 'completed', '2024-01-20'),
  (103, 1,  300.00, 'cancelled', '2024-02-02'),
  (104, 2, 2500.00, 'completed', '2024-01-11'),
  (105, 3,  150.00, 'cancelled', '2024-02-14');

-- ============================================
-- SOLUTION: orders count + total per customer (zero-order customers included)
-- ============================================

-- Step 1: LEFT JOIN keeps every customer (Vikram gets NULL order columns)
-- Step 2: GROUP BY customer key, aggregate the order columns
SELECT c.customer_id,
       c.name,
       COUNT(o.order_id)             AS order_count,   -- NULL not counted -> 0 for Vikram
       COALESCE(SUM(o.amount), 0.00) AS total_spend
FROM customers c
LEFT JOIN orders o ON o.customer_id = c.customer_id
GROUP BY c.customer_id, c.name
ORDER BY c.customer_id;
-- Output:
-- customer_id | name   | order_count | total_spend
-- 1           | Asha   | 3           | 2300.00
-- 2           | Rohan  | 1           | 2500.00
-- 3           | Meera  | 1           | 150.00
-- 4           | Vikram | 0           | 0.00

-- ============================================
-- ONLY CUSTOMERS WITH 2+ ORDERS (HAVING filters groups)
-- ============================================

SELECT c.name, COUNT(o.order_id) AS order_count
FROM customers c
JOIN orders o ON o.customer_id = c.customer_id
GROUP BY c.customer_id, c.name
HAVING COUNT(o.order_id) >= 2;
-- Output:
-- name | order_count
-- Asha | 3

-- ============================================
-- WRONG COUNT: COUNT(*) after LEFT JOIN
-- ============================================

SELECT c.name, COUNT(*) AS wrong_count
FROM customers c
LEFT JOIN orders o ON o.customer_id = c.customer_id
WHERE c.name = 'Vikram'
GROUP BY c.name;
-- Output:
-- name   | wrong_count
-- Vikram | 1
-- ^ Vikram has 0 orders but shows 1 (the NULL-extended row is counted)

-- ============================================
-- FILTER ON CHILD ROWS: completed orders only, but keep all customers
-- ============================================

SELECT c.name,
       COUNT(o.order_id) AS completed_orders
FROM customers c
LEFT JOIN orders o
       ON o.customer_id = c.customer_id
      AND o.status = 'completed'      -- filter in ON, not WHERE, so Meera/Vikram stay with 0
GROUP BY c.customer_id, c.name
ORDER BY c.customer_id;
-- Output:
-- name   | completed_orders
-- Asha   | 2
-- Rohan  | 1
-- Meera  | 0
-- Vikram | 0
```

LEFT JOIN produces one NULL-padded row for customers without orders; `COUNT(column)` skips that NULL but `COUNT(*)` does not. HAVING runs after grouping, so it can filter on aggregates, while a condition on the child table belongs in ON to preserve the outer rows.
हिंदी: Zero-order customer को चाहिए तो LEFT JOIN + COUNT(child column)। Aggregate पर filter = HAVING, child filter = ON clause में।

## [Q048. Multi-Table JOIN (3+ Tables)](../../sql-practice/03-joins/048-multi-table-join-3-plus-tables.md)

**Q.**

Given customers, orders, order_items and products, list for each order the customer name, product names and line totals. Then find revenue per product category, keeping categories that had no sales.

**A.**

```sql
-- ============================================
-- SETUP (run this first)
-- ============================================

CREATE TABLE customers (
  customer_id INT PRIMARY KEY,
  name        VARCHAR(100)
);

CREATE TABLE categories (
  category_id   INT PRIMARY KEY,
  category_name VARCHAR(50)
);

CREATE TABLE products (
  product_id   INT PRIMARY KEY,
  product_name VARCHAR(100),
  category_id  INT,
  unit_price   DECIMAL(10,2)
);

CREATE TABLE orders (
  order_id    INT PRIMARY KEY,
  customer_id INT,
  order_date  DATE
);

CREATE TABLE order_items (
  order_id   INT,
  product_id INT,
  quantity   INT,
  PRIMARY KEY (order_id, product_id)
);

INSERT INTO customers  VALUES (1, 'Asha'), (2, 'Rohan');
INSERT INTO categories VALUES (1, 'Electronics'), (2, 'Books'), (3, 'Toys');   -- Toys: no sales
INSERT INTO products   VALUES
  (10, 'Headphones', 1, 2000.00),
  (11, 'USB Cable',  1,  300.00),
  (12, 'SQL Book',   2,  500.00),
  (13, 'Puzzle',     3,  250.00);
INSERT INTO orders VALUES (1, 1, '2024-03-01'), (2, 1, '2024-03-05'), (3, 2, '2024-03-07');
INSERT INTO order_items VALUES
  (1, 10, 1),
  (1, 11, 2),
  (2, 12, 1),
  (3, 10, 2),
  (3, 12, 3);

-- ============================================
-- SOLUTION 1: order -> customer -> items -> product (4 tables)
-- ============================================

-- Step 1: orders -> customers      (who placed it)
-- Step 2: orders -> order_items    (what lines it has)
-- Step 3: order_items -> products  (name + price)
SELECT o.order_id,
       c.name                      AS customer,
       p.product_name,
       oi.quantity,
       oi.quantity * p.unit_price  AS line_total
FROM orders o
JOIN customers   c  ON c.customer_id = o.customer_id
JOIN order_items oi ON oi.order_id   = o.order_id
JOIN products    p  ON p.product_id  = oi.product_id
ORDER BY o.order_id, p.product_name;
-- Output:
-- order_id | customer | product_name | quantity | line_total
-- 1        | Asha     | Headphones   | 1        | 2000.00
-- 1        | Asha     | USB Cable    | 2        | 600.00
-- 2        | Asha     | SQL Book     | 1        | 500.00
-- 3        | Rohan    | Headphones   | 2        | 4000.00
-- 3        | Rohan    | SQL Book     | 3        | 1500.00

-- ============================================
-- SOLUTION 2: revenue per category, categories with no sales kept
-- ============================================

-- Start from categories (the side we must keep) and LEFT JOIN down the chain.
-- Every later join is LEFT too; an INNER JOIN here would delete 'Toys' again.
SELECT cat.category_name,
       COALESCE(SUM(oi.quantity * p.unit_price), 0.00) AS revenue
FROM categories cat
LEFT JOIN products    p  ON p.category_id = cat.category_id
LEFT JOIN order_items oi ON oi.product_id = p.product_id
GROUP BY cat.category_id, cat.category_name
ORDER BY revenue DESC;
-- Output:
-- category_name | revenue
-- Electronics   | 6600.00
-- Books         | 2000.00
-- Toys          | 0.00

-- ============================================
-- ORDER TOTALS PER CUSTOMER (4 tables, 3 joins)
-- ============================================

SELECT c.name,
       COUNT(DISTINCT o.order_id)        AS orders,       -- DISTINCT: items multiply order rows
       SUM(oi.quantity * p.unit_price)   AS total_spent
FROM customers c
JOIN orders      o  ON o.customer_id = c.customer_id
JOIN order_items oi ON oi.order_id   = o.order_id
JOIN products    p  ON p.product_id  = oi.product_id
GROUP BY c.customer_id, c.name
ORDER BY c.customer_id;
-- Output:
-- name  | orders | total_spent
-- Asha  | 2      | 3100.00
-- Rohan | 1      | 5500.00
```

Each ON clause follows one foreign key, so rows multiply only along one-to-many edges (order -> items). Starting the chain from the table you must preserve (categories) and using LEFT JOIN all the way down keeps unsold categories with a NULL sum that COALESCE turns into 0.
हिंदी: हर JOIN एक foreign key follow करता है। जिस table की सारी rows चाहिए उससे शुरू करो और नीचे तक LEFT JOIN रखो।

## [Q049. JOIN vs Subquery — Performance](../../sql-practice/03-joins/049-join-vs-subquery-performance.md)

**Q.**

Find customers who placed at least one order over 1000, written as JOIN, IN subquery, EXISTS and correlated scalar subquery. Which is faster, and when do the results differ?

**A.**

```sql
-- ============================================
-- SETUP (run this first)
-- ============================================

CREATE TABLE customers (
  customer_id INT PRIMARY KEY,
  name        VARCHAR(100),
  city        VARCHAR(50)
);

CREATE TABLE orders (
  order_id    INT PRIMARY KEY,
  customer_id INT,
  amount      DECIMAL(10,2),
  order_date  DATE
);

CREATE INDEX idx_orders_customer ON orders (customer_id);   -- FK index: critical for all variants

INSERT INTO customers VALUES
  (1, 'Asha',   'Mumbai'),
  (2, 'Rohan',  'Delhi'),
  (3, 'Meera',  'Pune'),
  (4, 'Vikram', 'Delhi');

INSERT INTO orders VALUES
  (101, 1, 1500.00, '2024-01-05'),
  (102, 1, 2200.00, '2024-01-20'),   -- Asha has TWO big orders
  (103, 2,  500.00, '2024-01-11'),
  (104, 3, 1200.00, '2024-02-14');

-- ============================================
-- 1) JOIN  (duplicates the customer once per matching order!)
-- ============================================

SELECT c.name
FROM customers c
JOIN orders o ON o.customer_id = c.customer_id
WHERE o.amount > 1000
ORDER BY c.name;
-- Output:
-- name
-- Asha
-- Asha
-- Meera
-- ^ Asha appears twice -> needs DISTINCT, which adds a dedupe step

-- ============================================
-- 2) IN subquery  (each customer at most once)
-- ============================================

SELECT c.name
FROM customers c
WHERE c.customer_id IN (SELECT o.customer_id FROM orders o WHERE o.amount > 1000)
ORDER BY c.name;
-- Output:
-- name
-- Asha
-- Meera

-- ============================================
-- 3) EXISTS  (stops at first match per customer)
-- ============================================

SELECT c.name
FROM customers c
WHERE EXISTS (
  SELECT 1 FROM orders o
  WHERE o.customer_id = c.customer_id AND o.amount > 1000
)
ORDER BY c.name;
-- Output:
-- name
-- Asha
-- Meera

-- ============================================
-- 4) JOIN + DISTINCT (same rows as IN/EXISTS)
-- ============================================

SELECT DISTINCT c.name
FROM customers c
JOIN orders o ON o.customer_id = c.customer_id
WHERE o.amount > 1000
ORDER BY c.name;
-- Output:
-- name
-- Asha
-- Meera

-- ============================================
-- 5) Correlated scalar subquery in SELECT (runs per outer row - the slow pattern)
-- ============================================

SELECT c.name,
       (SELECT MAX(o.amount) FROM orders o WHERE o.customer_id = c.customer_id) AS biggest_order
FROM customers c
ORDER BY c.name;
-- Output:
-- name   | biggest_order
-- Asha   | 2200.00
-- Meera  | 1200.00
-- Rohan  | 500.00
-- Vikram | NULL
-- ^ Fine with an index on orders(customer_id) and few customers; rewrite as LEFT JOIN + GROUP BY for big scans.

-- ============================================
-- HOW TO COMPARE REAL PLANS
-- ============================================
-- MySQL:       EXPLAIN FORMAT=TREE <query>;      -- look for "Semi-join"/"hash semijoin"/"Nested loop"
-- PostgreSQL:  EXPLAIN (ANALYZE, BUFFERS) <query>;  -- look for "Hash Semi Join" vs "Nested Loop"
-- Always measure on production-sized data; with 4 rows the planner choice is meaningless.
```

IN and EXISTS express a semi-join ("is there a match?") so the planner can stop at the first match; a plain JOIN returns every match and must be de-duplicated if you only want parents. Correlated subqueries in the SELECT list are a per-row lookup, so cost grows with outer row count.
हिंदी: IN/EXISTS = "match है या नहीं" (semi-join)। JOIN हर match return करता है, इसलिए DISTINCT लगता है।

## [Q050. LATERAL JOIN (PgSQL) — What Is It?](../../sql-practice/03-joins/050-lateral-join-pgsql-what-is-it.md)

**Q.**

What is a LATERAL join? Get the 2 most recent orders per customer (keeping customers with no orders) and show why a normal derived table cannot do this.

**A.**

```sql
-- ============================================
-- SETUP (run this first)
-- ============================================

CREATE TABLE customers (
  customer_id INT PRIMARY KEY,
  name        VARCHAR(100)
);

CREATE TABLE orders (
  order_id    INT PRIMARY KEY,
  customer_id INT,
  amount      DECIMAL(10,2),
  order_date  DATE
);

-- The index that makes LATERAL + LIMIT fast: one index seek per customer
CREATE INDEX idx_orders_cust_date ON orders (customer_id, order_date);

INSERT INTO customers VALUES (1, 'Asha'), (2, 'Rohan'), (3, 'Meera'), (4, 'Vikram');
INSERT INTO orders VALUES
  (101, 1, 1500.00, '2024-01-05'),
  (102, 1,  700.00, '2024-02-10'),
  (103, 1, 2200.00, '2024-03-20'),
  (104, 2,  500.00, '2024-01-11'),
  (105, 3, 1200.00, '2024-02-14'),
  (106, 3,   90.00, '2024-03-02');     -- Vikram (4) has no orders

-- ============================================
-- SOLUTION: 2 latest orders per customer
-- ============================================

-- Step 1: for each customer row c, run the inner query with c.customer_id plugged in
-- Step 2: ORDER BY ... LIMIT 2 inside gives top-2 for THAT customer only
SELECT c.name, o.order_id, o.amount, o.order_date
FROM customers c
JOIN LATERAL (
  SELECT order_id, amount, order_date
  FROM orders
  WHERE customer_id = c.customer_id      -- references c: only legal because of LATERAL
  ORDER BY order_date DESC
  LIMIT 2
) o ON true                              -- join condition already inside; ON true is required syntax
ORDER BY c.name, o.order_date DESC;
-- Output:
-- name  | order_id | amount  | order_date
-- Asha  | 103      | 2200.00 | 2024-03-20
-- Asha  | 102      | 700.00  | 2024-02-10
-- Meera | 106      | 90.00   | 2024-03-02
-- Meera | 105      | 1200.00 | 2024-02-14
-- Rohan | 104      | 500.00  | 2024-01-11

-- ============================================
-- KEEP CUSTOMERS WITH NO ORDERS: LEFT JOIN LATERAL
-- ============================================

SELECT c.name, o.order_id, o.order_date
FROM customers c
LEFT JOIN LATERAL (
  SELECT order_id, order_date
  FROM orders
  WHERE customer_id = c.customer_id
  ORDER BY order_date DESC
  LIMIT 1
) o ON true
ORDER BY c.name;
-- Output:
-- name   | order_id | order_date
-- Asha   | 103      | 2024-03-20
-- Meera  | 106      | 2024-03-02
-- Rohan  | 104      | 2024-01-11
-- Vikram | NULL     | NULL
-- ^ Vikram appears with NULLs; plain JOIN LATERAL would drop him (like INNER JOIN)

-- ============================================
-- LATERAL FOR REUSABLE CALCULATIONS (compute once, use many times)
-- ============================================

SELECT o.order_id, o.amount, t.gst, o.amount + t.gst AS total_with_gst
FROM orders o
CROSS JOIN LATERAL (SELECT ROUND(o.amount * 0.18, 2) AS gst) t
WHERE o.customer_id = 3
ORDER BY o.order_id;
-- Output:
-- order_id | amount  | gst    | total_with_gst
-- 105      | 1200.00 | 216.00 | 1416.00
-- 106      | 90.00   | 16.20  | 106.20
```

The inner query is re-evaluated per outer row with that row's values, so ORDER BY + LIMIT apply per customer rather than globally. With an index on (customer_id, order_date) each evaluation is a short index range scan, which beats ranking every order with ROW_NUMBER when customers are few and orders are many.
हिंदी: Inner query हर customer row के लिए चलती है, इसलिए LIMIT per-customer लगता है। (customer_id, order_date) index हो तो बहुत तेज़।

## [Q051. Join Order — Does It Matter for the Optimizer?](../../sql-practice/03-joins/051-join-order-does-it-matter-for-optimizer.md)

**Q.**

Does the order in which you write tables in a multi-table INNER JOIN affect performance? What about LEFT JOIN? Show that the written order does not change INNER JOIN results, but does change LEFT JOIN results.

**A.**

```sql
-- ============================================
-- SETUP (run this first)
-- ============================================

CREATE TABLE customers (customer_id INT PRIMARY KEY, name VARCHAR(100));
CREATE TABLE orders    (order_id INT PRIMARY KEY, customer_id INT, order_date DATE);
CREATE TABLE payments  (payment_id INT PRIMARY KEY, order_id INT, amount DECIMAL(10,2));

CREATE INDEX idx_orders_customer  ON orders (customer_id);
CREATE INDEX idx_payments_order   ON payments (order_id);

INSERT INTO customers VALUES (1, 'Asha'), (2, 'Rohan'), (3, 'Meera');
INSERT INTO orders VALUES
  (101, 1, '2024-01-05'),
  (102, 1, '2024-02-10'),
  (103, 2, '2024-01-11');          -- Meera has no orders; order 102 has no payment
INSERT INTO payments VALUES
  (1, 101, 1500.00),
  (2, 103,  500.00);

-- ============================================
-- INNER JOIN: written order does NOT change the result
-- ============================================

-- Order A: customers -> orders -> payments
SELECT c.name, o.order_id, p.amount
FROM customers c
JOIN orders   o ON o.customer_id = c.customer_id
JOIN payments p ON p.order_id    = o.order_id
ORDER BY o.order_id;
-- Output:
-- name  | order_id | amount
-- Asha  | 101      | 1500.00
-- Rohan | 103      | 500.00

-- Order B: payments -> orders -> customers (reversed)
SELECT c.name, o.order_id, p.amount
FROM payments p
JOIN orders    o ON o.order_id    = p.order_id
JOIN customers c ON c.customer_id = o.customer_id
ORDER BY o.order_id;
-- Output:
-- name  | order_id | amount
-- Asha  | 101      | 1500.00
-- Rohan | 103      | 500.00
-- ^ identical rows; the planner is free to start from whichever table is cheapest

-- ============================================
-- LEFT JOIN: order IS semantic
-- ============================================

-- Keep all customers, attach orders (Meera survives with NULL)
SELECT c.name, o.order_id
FROM customers c
LEFT JOIN orders o ON o.customer_id = c.customer_id
ORDER BY c.name, o.order_id;
-- Output:
-- name  | order_id
-- Asha  | 101
-- Asha  | 102
-- Meera | NULL
-- Rohan | 103

-- Reverse the tables: now ORDERS is the preserved side (every order has a customer, so Meera is gone)
SELECT c.name, o.order_id
FROM orders o
LEFT JOIN customers c ON o.customer_id = c.customer_id
ORDER BY c.name, o.order_id;
-- Output:
-- name  | order_id
-- Asha  | 101
-- Asha  | 102
-- Rohan | 103

-- ============================================
-- HOW TO SEE WHAT THE OPTIMIZER CHOSE
-- ============================================
-- MySQL:       EXPLAIN FORMAT=TREE SELECT ...;   -- rows appear in the order tables are actually joined
-- PostgreSQL:  EXPLAIN SELECT ...;               -- join tree shows Nested Loop / Hash Join / Merge Join order
--
-- Overriding when statistics are wrong:
--   MySQL:       SELECT STRAIGHT_JOIN ... FROM a JOIN b ...      -- forces the written order
--                SELECT /*+ JOIN_ORDER(c, o, p) */ ...           -- optimizer hint (8.0.20+)
--   PostgreSQL:  SET join_collapse_limit = 1;  -- honour written explicit JOIN order (default 8)
--                (from_collapse_limit / geqo_threshold = 12 also limit exhaustive search)
```

INNER JOIN is commutative and associative, so the planner enumerates orders using row estimates and index availability and picks the cheapest. LEFT JOIN is not commutative (it fixes which side is preserved), so it limits reordering and swapping the tables changes the result set, not just the plan.
हिंदी: INNER JOIN commutative है, इसलिए optimizer cost देखकर order बदल देता है। LEFT JOIN commutative नहीं, order बदला तो result बदलता है।

## [Q052. Find Records in Table A Not in Table B (3 Ways)](../../sql-practice/03-joins/052-find-records-in-a-not-in-b-3-ways.md)

**Q.**

Find customers who have never placed an order (rows in customers with no match in orders). Show LEFT JOIN ... IS NULL, NOT EXISTS and NOT IN, and explain which one is unsafe.

**A.**

```sql
-- ============================================
-- SETUP (run this first)
-- ============================================

CREATE TABLE customers (
  customer_id INT PRIMARY KEY,
  name        VARCHAR(100),
  signup_date DATE
);

CREATE TABLE orders (
  order_id    INT PRIMARY KEY,
  customer_id INT,                -- nullable: guest checkout has no customer
  amount      DECIMAL(10,2)
);

CREATE INDEX idx_orders_customer ON orders (customer_id);

INSERT INTO customers VALUES
  (1, 'Asha',   '2024-01-01'),
  (2, 'Rohan',  '2024-01-15'),
  (3, 'Meera',  '2024-02-01'),
  (4, 'Vikram', '2024-02-10');

INSERT INTO orders VALUES
  (101, 1, 1500.00),
  (102, 1,  700.00),
  (103, 3,  500.00);              -- Rohan (2) and Vikram (4) never ordered

-- ============================================
-- WAY 1: LEFT JOIN ... IS NULL
-- ============================================

SELECT c.customer_id, c.name
FROM customers c
LEFT JOIN orders o ON o.customer_id = c.customer_id
WHERE o.order_id IS NULL          -- test the child's PRIMARY KEY: NULL only when no match
ORDER BY c.customer_id;
-- Output:
-- customer_id | name
-- 2           | Rohan
-- 4           | Vikram

-- ============================================
-- WAY 2: NOT EXISTS  (usually the clearest and safest)
-- ============================================

SELECT c.customer_id, c.name
FROM customers c
WHERE NOT EXISTS (
  SELECT 1 FROM orders o WHERE o.customer_id = c.customer_id
)
ORDER BY c.customer_id;
-- Output:
-- customer_id | name
-- 2           | Rohan
-- 4           | Vikram

-- ============================================
-- WAY 3: NOT IN  (works only while the subquery has no NULLs)
-- ============================================

SELECT c.customer_id, c.name
FROM customers c
WHERE c.customer_id NOT IN (SELECT customer_id FROM orders)
ORDER BY c.customer_id;
-- Output:
-- customer_id | name
-- 2           | Rohan
-- 4           | Vikram

-- Now add a guest order with customer_id NULL and run WAY 3 again:
INSERT INTO orders VALUES (104, NULL, 99.00);

SELECT c.customer_id, c.name
FROM customers c
WHERE c.customer_id NOT IN (SELECT customer_id FROM orders)
ORDER BY c.customer_id;
-- Output:
-- (0 rows)
-- ^ EMPTY! x NOT IN (1, 3, NULL) evaluates to UNKNOWN for every x that is not 1 or 3

-- Ways 1 and 2 are unaffected by the NULL row:
SELECT COUNT(*) AS never_ordered
FROM customers c
WHERE NOT EXISTS (SELECT 1 FROM orders o WHERE o.customer_id = c.customer_id);
-- Output:
-- never_ordered
-- 2
```

LEFT JOIN keeps every customer and leaves the order columns NULL when nothing matched, so IS NULL on the child's primary key isolates the non-matches. NOT EXISTS asks "is there no matching row?" per customer and never compares against NULL; NOT IN uses three-valued logic, so a single NULL poisons it.
हिंदी: LEFT JOIN में match न हो तो child columns NULL आते हैं, वही filter करो। NOT EXISTS NULL-safe है; NOT IN नहीं।

## [Q053. Employees With No Manager (Self Join)](../../sql-practice/03-joins/053-employees-with-no-manager-self-join.md)

**Q.**

In an employees table where manager_id points to another employee, list employees who have no manager (top of the org). Also list employees whose manager_id points to a row that does not exist (orphans), and show each employee with their manager's name.

**A.**

```sql
-- ============================================
-- SETUP (run this first)
-- ============================================

CREATE TABLE employees (
  employee_id INT PRIMARY KEY,
  name        VARCHAR(100),
  title       VARCHAR(50),
  manager_id  INT,                       -- NULL = top of the hierarchy
  FOREIGN KEY (manager_id) REFERENCES employees (employee_id)
);

INSERT INTO employees VALUES (1, 'Neha',   'CEO',          NULL);   -- no manager
INSERT INTO employees VALUES (2, 'Arjun',  'VP Eng',       1);
INSERT INTO employees VALUES (3, 'Kavya',  'Eng Manager',  2);
INSERT INTO employees VALUES (4, 'Dev',    'Engineer',     3);
INSERT INTO employees VALUES (5, 'Isha',   'Engineer',     3);
INSERT INTO employees VALUES (6, 'Sameer', 'Contractor',   NULL);   -- also no manager

-- ============================================
-- SOLUTION 1: employees with no manager
-- ============================================

SELECT employee_id, name, title
FROM employees
WHERE manager_id IS NULL        -- use IS NULL, never = NULL
ORDER BY employee_id;
-- Output:
-- employee_id | name   | title
-- 1           | Neha   | CEO
-- 6           | Sameer | Contractor

-- ============================================
-- SOLUTION 2: every employee with manager name (LEFT self join keeps the top people)
-- ============================================

SELECT e.name       AS employee,
       e.title,
       m.name       AS manager        -- NULL for Neha and Sameer
FROM employees e
LEFT JOIN employees m ON m.employee_id = e.manager_id
ORDER BY e.employee_id;
-- Output:
-- employee | title       | manager
-- Neha     | CEO         | NULL
-- Arjun    | VP Eng      | Neha
-- Kavya    | Eng Manager | Arjun
-- Dev      | Engineer    | Kavya
-- Isha     | Engineer    | Kavya
-- Sameer   | Contractor  | NULL

-- ============================================
-- SOLUTION 3: the same "no manager" via the join (works for any data shape)
-- ============================================

SELECT e.name
FROM employees e
LEFT JOIN employees m ON m.employee_id = e.manager_id
WHERE m.employee_id IS NULL            -- true for NULL manager_id AND for orphaned ids
ORDER BY e.employee_id;
-- Output:
-- name
-- Neha
-- Sameer

-- ============================================
-- MANAGERS ONLY: employees who have at least one report
-- ============================================

SELECT m.name AS manager, COUNT(e.employee_id) AS direct_reports
FROM employees m
JOIN employees e ON e.manager_id = m.employee_id
GROUP BY m.employee_id, m.name
ORDER BY m.name;
-- Output:
-- manager | direct_reports
-- Arjun   | 1
-- Kavya   | 2
-- Neha    | 1

-- ============================================
-- LEAF EMPLOYEES: nobody reports to them
-- ============================================

SELECT e.name
FROM employees e
WHERE NOT EXISTS (SELECT 1 FROM employees r WHERE r.manager_id = e.employee_id)
ORDER BY e.employee_id;
-- Output:
-- name
-- Dev
-- Isha
-- Sameer
```

Aliasing the table twice lets one row play "employee" and another play "manager". Because the top-level rows have no manager, the join must be LEFT or they vanish; with the FK in place, `manager_id IS NULL` is the simplest root test, while `m.employee_id IS NULL` after the LEFT JOIN also catches dangling ids.
हिंदी: एक table दो बार alias करके employee और manager बनते हैं। Top लोगों के लिए LEFT JOIN ज़रूरी, वरना वे result से गायब।

## [Q054. Most Recent Record Per Group (JOIN Pattern)](../../sql-practice/03-joins/054-most-recent-record-per-group-join-pattern.md)

**Q.**

Get each customer's most recent order (full row, not just the date) using JOIN-based patterns, and show what goes wrong with ties on the date.

**A.**

```sql
-- ============================================
-- SETUP (run this first)
-- ============================================

CREATE TABLE orders (
  order_id    INT PRIMARY KEY,
  customer_id INT,
  amount      DECIMAL(10,2),
  status      VARCHAR(20),
  order_date  DATE
);

CREATE INDEX idx_orders_cust_date ON orders (customer_id, order_date);

INSERT INTO orders VALUES
  (1, 101,  49.99, 'completed', '2024-01-10'),
  (2, 101, 149.99, 'completed', '2024-02-15'),
  (3, 101,  29.99, 'pending',   '2024-03-01'),   -- latest for 101
  (4, 102,  99.99, 'completed', '2024-01-20'),
  (5, 102, 199.99, 'refunded',  '2024-02-28'),   -- tie on date with order 6
  (6, 102,  19.99, 'completed', '2024-02-28'),   -- tie! two "latest" orders
  (7, 103,  59.99, 'completed', '2024-03-05');   -- only order

-- ============================================
-- PATTERN 1: JOIN to a MAX(date) derived table
-- ============================================

-- Step 1: derived table finds the latest date per customer
-- Step 2: join back on (customer_id, date) to fetch the full row
SELECT o.customer_id, o.order_id, o.amount, o.status, o.order_date
FROM orders o
JOIN (
  SELECT customer_id, MAX(order_date) AS max_date
  FROM orders
  GROUP BY customer_id
) latest
  ON latest.customer_id = o.customer_id
 AND latest.max_date    = o.order_date
ORDER BY o.customer_id, o.order_id;
-- Output:
-- customer_id | order_id | amount | status    | order_date
-- 101         | 3        | 29.99  | pending   | 2024-03-01
-- 102         | 5        | 199.99 | refunded  | 2024-02-28
-- 102         | 6        | 19.99  | completed | 2024-02-28
-- 103         | 7        | 59.99  | completed | 2024-03-05
-- ^ customer 102 returns BOTH orders 5 and 6 (date tie)

-- ============================================
-- PATTERN 2: anti-join "no newer row exists" with deterministic tie-break
-- ============================================

SELECT o.customer_id, o.order_id, o.amount, o.status, o.order_date
FROM orders o
LEFT JOIN orders newer
       ON newer.customer_id = o.customer_id
      AND (newer.order_date > o.order_date
           OR (newer.order_date = o.order_date AND newer.order_id > o.order_id))  -- tie-break on id
WHERE newer.order_id IS NULL          -- nobody is newer -> this row is the latest
ORDER BY o.customer_id;
-- Output:
-- customer_id | order_id | amount | status    | order_date
-- 101         | 3        | 29.99  | pending   | 2024-03-01
-- 102         | 6        | 19.99  | completed | 2024-02-28
-- 103         | 7        | 59.99  | completed | 2024-03-05
-- ^ exactly one row per customer: ties resolved by the higher order_id

-- ============================================
-- PATTERN 3: tuple comparison against the max id per date (compact but harder to read; prefer ROW_NUMBER)
-- ============================================

SELECT o.customer_id, o.order_id, o.order_date
FROM orders o
WHERE (o.customer_id, o.order_date, o.order_id) IN (
  SELECT customer_id, order_date, MAX(order_id)
  FROM orders
  WHERE (customer_id, order_date) IN (SELECT customer_id, MAX(order_date) FROM orders GROUP BY customer_id)
  GROUP BY customer_id, order_date
)
ORDER BY o.customer_id;
-- Output:
-- customer_id | order_id | order_date
-- 101         | 3        | 2024-03-01
-- 102         | 6        | 2024-02-28
-- 103         | 7        | 2024-03-05
```

Pattern 1 reduces each group to its max date and joins back to recover the other columns that GROUP BY cannot return. Pattern 2 says "keep the row only if no newer row exists in the same group"; adding the order_id comparison makes the ordering total, so ties cannot produce two winners.
हिंदी: GROUP BY से बाकी columns नहीं मिलते, इसलिए MAX निकालकर वापस JOIN करते हैं। Tie-break (order_id) जोड़ो तो हर group से सिर्फ एक row।

## [Q055. Nth Highest Salary — Classic Interview Problem](../../sql-practice/03-joins/055-nth-highest-salary.md)

**Q.**

Write a query to find the Nth highest salary from an employees table. Handle the case where N exceeds the number of distinct salaries. Show 4 different approaches.

**A.**

```sql
-- ============================================
-- SETUP
-- ============================================

CREATE TABLE employees (
  id     INT PRIMARY KEY,
  name   VARCHAR(50),
  salary DECIMAL(10,2)
);

INSERT INTO employees VALUES
  (1, 'Alice', 90000),
  (2, 'Bob',   85000),
  (3, 'Carol', 85000),  -- tied with Bob!
  (4, 'Dave',  80000),
  (5, 'Eve',   75000);

-- Target: 2nd highest salary = 85000 (Bob AND Carol)

-- ============================================
-- APPROACH 1: DENSE_RANK (BEST — handles ties, scalable)
-- ============================================

-- Find 2nd highest:
SELECT DISTINCT salary
FROM (
  SELECT salary,
    DENSE_RANK() OVER (ORDER BY salary DESC) AS dr
  FROM employees
) ranked
WHERE dr = 2;

-- Output: 85000 ✅ (returns the value, not the row count)

-- Get the employees with that salary:
SELECT name, salary
FROM (
  SELECT name, salary,
    DENSE_RANK() OVER (ORDER BY salary DESC) AS dr
  FROM employees
) ranked
WHERE dr = 2;

-- Output:
-- Bob   | 85000
-- Carol | 85000
-- ← BOTH employees with 2nd highest salary returned! ✅

-- Generic N (use variable or parameter):
-- MySQL:
SET @N = 2;
SELECT name, salary
FROM (
  SELECT name, salary,
    DENSE_RANK() OVER (ORDER BY salary DESC) AS dr
  FROM employees
) ranked
WHERE dr = @N;

-- PgSQL:
SELECT name, salary
FROM (
  SELECT name, salary,
    DENSE_RANK() OVER (ORDER BY salary DESC) AS dr
  FROM employees
) ranked
WHERE dr = 2;  -- replace 2 with $1 for parameterized query

-- ============================================
-- APPROACH 2: LIMIT + OFFSET (SIMPLE, fragile with ties)
-- ============================================

-- 2nd highest distinct salary:
SELECT DISTINCT salary
FROM employees
ORDER BY salary DESC
LIMIT 1 OFFSET 1;   -- OFFSET N-1 for Nth highest

-- ⚠️ Problem: returns only one salary value
-- Bob and Carol both earn 85000 — this misses Carol!
-- Use only when you need the VALUE, not all employees with that salary:
SELECT name, salary
FROM employees
WHERE salary = (
  SELECT DISTINCT salary FROM employees ORDER BY salary DESC LIMIT 1 OFFSET 1
);
-- This correctly returns Bob AND Carol

-- Handle NULL (when N > distinct salaries):
SELECT IFNULL(
  (SELECT DISTINCT salary FROM employees ORDER BY salary DESC LIMIT 1 OFFSET 1),
  NULL
) AS second_highest;
-- Returns NULL if only 1 distinct salary exists

-- PgSQL equivalent:
SELECT salary FROM employees ORDER BY salary DESC LIMIT 1 OFFSET 1;

-- ============================================
-- APPROACH 3: CORRELATED SUBQUERY (Classic Interview Answer)
-- ============================================

-- 2nd highest (find salary where exactly 1 higher distinct salary exists):
SELECT MAX(salary) AS second_highest
FROM employees
WHERE salary < (SELECT MAX(salary) FROM employees);
-- Explanation:
-- Inner: MAX(salary) = 90000 (Alice)
-- Outer: MAX of salaries < 90000 = 85000 ✅

-- For Nth highest (correlated subquery approach):
SELECT MAX(salary) AS nth_highest
FROM employees
WHERE salary < ALL (
  SELECT DISTINCT salary
  FROM employees
  ORDER BY salary DESC
  LIMIT 1  -- replace 1 with N-1 for Nth highest
);
-- This is tricky to generalize to arbitrary N

-- Better generalization using COUNT:
-- Nth highest = salary where exactly (N-1) salaries are higher
SELECT DISTINCT salary
FROM employees e1
WHERE (N-1) = (
  SELECT COUNT(DISTINCT salary)
  FROM employees e2
  WHERE e2.salary > e1.salary
);
-- Replace (N-1) with the actual value, e.g., for N=2: WHERE 1 = COUNT(...)
-- O(n²) — slow on large tables! Use window function approach for production

-- Example for 2nd highest:
SELECT DISTINCT salary
FROM employees e1
WHERE 1 = (
  SELECT COUNT(DISTINCT salary)
  FROM employees e2
  WHERE e2.salary > e1.salary
);
-- Output: 85000 ✅

-- ============================================
-- APPROACH 4: EXCEPT / MINUS (Advanced)
-- ============================================

-- PgSQL (using EXCEPT):
-- Remove the top N-1 salaries, then take MAX
SELECT MAX(salary)
FROM employees
WHERE salary NOT IN (
  SELECT DISTINCT salary FROM employees ORDER BY salary DESC LIMIT 1
);
-- Removes Alice's 90000, then MAX of remaining = 85000 ✅

-- MySQL using subquery:
SELECT MAX(salary)
FROM employees
WHERE salary NOT IN (
  SELECT DISTINCT salary FROM (
    SELECT DISTINCT salary FROM employees ORDER BY salary DESC LIMIT 1  -- top N-1
  ) sub
);

-- ============================================
-- HANDLING EDGE CASES
-- ============================================

-- Edge case 1: N > distinct salaries → return NULL
SELECT salary
FROM (
  SELECT salary,
    DENSE_RANK() OVER (ORDER BY salary DESC) AS dr
  FROM employees
) r
WHERE dr = 10;  -- only 5 employees → returns empty result set (not NULL!)

-- Wrap to return NULL explicitly:
SELECT COALESCE(
  (SELECT DISTINCT salary FROM (
    SELECT salary, DENSE_RANK() OVER (ORDER BY salary DESC) AS dr
    FROM employees
  ) r WHERE dr = 10),
  NULL
) AS nth_highest;

-- Edge case 2: All employees same salary → 2nd highest doesn't exist
INSERT INTO employees VALUES (6, 'Frank', 90000);
-- Only distinct salary: 90000 → no 2nd highest → query returns empty/NULL ✅

-- Edge case 3: Negative or zero N → validate in application layer before query
```

DENSE_RANK assigns consecutive ranks to distinct salary values — two employees with salary 85000 both get rank 2, and rank 3 is 80000 (not skipped). Filtering `WHERE dr = N` correctly returns all employees at that salary tier. For the classic interview question asking just the salary value, `LIMIT 1 OFFSET N-1` on `SELECT DISTINCT salary` is simpler but doesn't handle the "all employees at that salary" variant.
हिंदी: DENSE_RANK ties को same rank देता है, gaps नहीं होते। WHERE dr = N सभी employees उस salary tier पर return करता है।

## [Q056. Running Total With JOIN](../../sql-practice/03-joins/056-running-total-with-join.md)

**Q.**

Compute a running (cumulative) total of daily sales using a self join, then show the modern window-function equivalent and the per-group version.

**A.**

```sql
-- ============================================
-- SETUP (run this first)
-- ============================================

CREATE TABLE daily_sales (
  sale_date DATE PRIMARY KEY,
  store_id  INT,
  revenue   DECIMAL(10,2)
);

INSERT INTO daily_sales VALUES
  ('2024-03-01', 1, 1000.00),
  ('2024-03-02', 1,  500.00),
  ('2024-03-03', 1,  750.00),
  ('2024-03-04', 1,  250.00),
  ('2024-03-05', 1, 1500.00);

-- ============================================
-- SOLUTION: running total via self join
-- ============================================

-- Step 1: for each day a, join all days b that are on or before a
-- Step 2: SUM(b.revenue) per a = cumulative revenue up to a
SELECT a.sale_date,
       a.revenue,
       SUM(b.revenue) AS running_total
FROM daily_sales a
JOIN daily_sales b
  ON b.sale_date <= a.sale_date          -- non-equi join: the "triangle"
GROUP BY a.sale_date, a.revenue
ORDER BY a.sale_date;
-- Output:
-- sale_date  | revenue | running_total
-- 2024-03-01 | 1000.00 | 1000.00
-- 2024-03-02 | 500.00  | 1500.00
-- 2024-03-03 | 750.00  | 2250.00
-- 2024-03-04 | 250.00  | 2500.00
-- 2024-03-05 | 1500.00 | 4000.00

-- ============================================
-- PER-STORE RUNNING TOTAL (join on store, then date)
-- ============================================

CREATE TABLE store_sales (
  store_id  INT,
  sale_date DATE,
  revenue   DECIMAL(10,2),
  PRIMARY KEY (store_id, sale_date)
);

INSERT INTO store_sales VALUES
  (1, '2024-03-01', 100.00), (1, '2024-03-02', 200.00), (1, '2024-03-03', 300.00),
  (2, '2024-03-01',  50.00), (2, '2024-03-02',  50.00), (2, '2024-03-03', 400.00);

SELECT a.store_id, a.sale_date, a.revenue, SUM(b.revenue) AS running_total
FROM store_sales a
JOIN store_sales b
  ON b.store_id  = a.store_id            -- stay inside the same store
 AND b.sale_date <= a.sale_date
GROUP BY a.store_id, a.sale_date, a.revenue
ORDER BY a.store_id, a.sale_date;
-- Output:
-- store_id | sale_date  | revenue | running_total
-- 1        | 2024-03-01 | 100.00  | 100.00
-- 1        | 2024-03-02 | 200.00  | 300.00
-- 1        | 2024-03-03 | 300.00  | 600.00
-- 2        | 2024-03-01 | 50.00   | 50.00
-- 2        | 2024-03-02 | 50.00   | 100.00
-- 2        | 2024-03-03 | 400.00  | 500.00

-- ============================================
-- THE WINDOW FUNCTION VERSION (MySQL 8+, PostgreSQL) - prefer this
-- ============================================

SELECT sale_date,
       revenue,
       SUM(revenue) OVER (ORDER BY sale_date) AS running_total
FROM daily_sales
ORDER BY sale_date;
-- Output:
-- sale_date  | revenue | running_total
-- 2024-03-01 | 1000.00 | 1000.00
-- 2024-03-02 | 500.00  | 1500.00
-- 2024-03-03 | 750.00  | 2250.00
-- 2024-03-04 | 250.00  | 2500.00
-- 2024-03-05 | 1500.00 | 4000.00

SELECT store_id, sale_date, revenue,
       SUM(revenue) OVER (PARTITION BY store_id ORDER BY sale_date) AS running_total
FROM store_sales
ORDER BY store_id, sale_date;
-- Output:
-- store_id | sale_date  | revenue | running_total
-- 1        | 2024-03-01 | 100.00  | 100.00
-- 1        | 2024-03-02 | 200.00  | 300.00
-- 1        | 2024-03-03 | 300.00  | 600.00
-- 2        | 2024-03-01 | 50.00   | 50.00
-- 2        | 2024-03-02 | 50.00   | 100.00
-- 2        | 2024-03-03 | 400.00  | 500.00
```

The non-equi join `b.sale_date <= a.sale_date` gives row N exactly N partner rows, so grouping by a and summing b.revenue yields the cumulative sum (5 rows -> 15 joined rows, 1M rows -> 500 billion). The window version sorts once and carries a running accumulator, so it is linear.
हिंदी: `b.date <= a.date` से row N को N partners मिलते हैं, SUM = cumulative total। Window function एक pass में करता है, join O(n^2) है।

## [Q057. Find Duplicate Rows](../../sql-practice/03-joins/057-find-duplicate-rows.md)

**Q.**

Find duplicate emails in a users table, list the full duplicated rows, and find rows that are duplicates on several columns. Show GROUP BY/HAVING, self join and window-function approaches.

**A.**

```sql
-- ============================================
-- SETUP (run this first)
-- ============================================

CREATE TABLE users (
  user_id    INT PRIMARY KEY,
  name       VARCHAR(100),
  email      VARCHAR(255),
  phone      VARCHAR(20),
  created_at DATE
);

INSERT INTO users VALUES
  (1, 'Asha',   'asha@example.com',  '9000000001', '2024-01-01'),
  (2, 'Asha K', 'asha@example.com',  '9000000001', '2024-01-05'),   -- same email + phone
  (3, 'Rohan',  'rohan@example.com', '9000000002', '2024-01-07'),
  (4, 'Meera',  'meera@example.com', '9000000003', '2024-01-09'),
  (5, 'Meera2', 'meera@example.com', '9000000099', '2024-01-12'),   -- same email, other phone
  (6, 'Asha 3', 'asha@example.com',  '9000000005', '2024-01-15');   -- third asha

-- ============================================
-- STEP 1: which emails are duplicated, and how many times
-- ============================================

SELECT email, COUNT(*) AS occurrences
FROM users
GROUP BY email
HAVING COUNT(*) > 1                    -- HAVING filters groups; WHERE cannot
ORDER BY occurrences DESC, email;
-- Output:
-- email             | occurrences
-- asha@example.com  | 3
-- meera@example.com | 2

-- ============================================
-- STEP 2: the full rows behind those emails (join back)
-- ============================================

SELECT u.*
FROM users u
JOIN (
  SELECT email FROM users GROUP BY email HAVING COUNT(*) > 1
) d ON d.email = u.email
ORDER BY u.email, u.user_id;
-- Output:
-- user_id | name   | email             | phone      | created_at
-- 1       | Asha   | asha@example.com  | 9000000001 | 2024-01-01
-- 2       | Asha K | asha@example.com  | 9000000001 | 2024-01-05
-- 6       | Asha 3 | asha@example.com  | 9000000005 | 2024-01-15
-- 4       | Meera  | meera@example.com | 9000000003 | 2024-01-09
-- 5       | Meera2 | meera@example.com | 9000000099 | 2024-01-12

-- ============================================
-- STEP 3: duplicates on a combination of columns (email AND phone)
-- ============================================

SELECT email, phone, COUNT(*) AS occurrences, MIN(user_id) AS first_id
FROM users
GROUP BY email, phone
HAVING COUNT(*) > 1;
-- Output:
-- email            | phone      | occurrences | first_id
-- asha@example.com | 9000000001 | 2           | 1

-- ============================================
-- SELF JOIN: pairs of duplicate rows (a.user_id < b.user_id avoids mirrored pairs)
-- ============================================

SELECT a.user_id AS id_1, b.user_id AS id_2, a.email
FROM users a
JOIN users b
  ON a.email = b.email
 AND a.user_id < b.user_id
ORDER BY a.email, id_1, id_2;
-- Output:
-- id_1 | id_2 | email
-- 1    | 2    | asha@example.com
-- 1    | 6    | asha@example.com
-- 2    | 6    | asha@example.com
-- 4    | 5    | meera@example.com

-- ============================================
-- WINDOW FUNCTION: flag every row that is NOT the first occurrence
-- ============================================

SELECT user_id, email,
       ROW_NUMBER() OVER (PARTITION BY email ORDER BY user_id) AS occurrence_no
FROM users
ORDER BY email, user_id;
-- Output:
-- user_id | email             | occurrence_no
-- 1       | asha@example.com  | 1
-- 2       | asha@example.com  | 2
-- 6       | asha@example.com  | 3
-- 4       | meera@example.com | 1
-- 5       | meera@example.com | 2
-- 3       | rohan@example.com | 1
-- occurrence_no > 1 marks the extra copies (these are the delete candidates in Q058)
```

GROUP BY collapses rows with the same key and COUNT(*) measures the group size, so HAVING COUNT(*) > 1 isolates repeated keys. The self join with `a.user_id < b.user_id` pairs each duplicate once; ROW_NUMBER numbers copies inside each key so you can keep number 1 and treat the rest as extras.
हिंदी: GROUP BY + HAVING COUNT(*) > 1 = repeated keys। Self join में a.id < b.id से हर pair एक ही बार। ROW_NUMBER > 1 = extra copies।

## [Q058. Delete Duplicate Rows Keeping One](../../sql-practice/03-joins/058-delete-duplicate-rows-keeping-one.md)

**Q.**

Delete duplicate emails from a users table, keeping only the row with the lowest user_id per email. Show the portable subquery version, the MySQL DELETE ... JOIN, the PostgreSQL DELETE ... USING, and a ROW_NUMBER version.

**A.**

```sql
-- ============================================
-- SETUP (run this first)
-- ============================================

CREATE TABLE users (
  user_id INT PRIMARY KEY,
  name    VARCHAR(100),
  email   VARCHAR(255)
);

INSERT INTO users VALUES
  (1, 'Asha',   'asha@example.com'),
  (2, 'Asha K', 'asha@example.com'),    -- duplicate
  (3, 'Rohan',  'rohan@example.com'),
  (4, 'Meera',  'meera@example.com'),
  (5, 'Meera2', 'meera@example.com'),   -- duplicate
  (6, 'Asha 3', 'asha@example.com');    -- duplicate

-- ============================================
-- ALWAYS PREVIEW FIRST: what WOULD be deleted?
-- ============================================

SELECT user_id, email
FROM users
WHERE user_id NOT IN (
  SELECT keep_id FROM (SELECT MIN(user_id) AS keep_id FROM users GROUP BY email) k
)
ORDER BY user_id;
-- Output:
-- user_id | email
-- 2       | asha@example.com
-- 5       | meera@example.com
-- 6       | asha@example.com

-- ============================================
-- SOLUTION (portable: MySQL + PostgreSQL)
-- ============================================

-- Step 1: inner query = one survivor id per email
-- Step 2: derived-table wrapper `k` satisfies MySQL's "can't specify target table" rule
-- Step 3: delete every id that is not a survivor
DELETE FROM users
WHERE user_id NOT IN (
  SELECT keep_id FROM (
    SELECT MIN(user_id) AS keep_id
    FROM users
    GROUP BY email
  ) k
);

SELECT user_id, name, email FROM users ORDER BY user_id;
-- Output:
-- user_id | name  | email
-- 1       | Asha  | asha@example.com
-- 3       | Rohan | rohan@example.com
-- 4       | Meera | meera@example.com
-- ^ survivors: 1, 3, 4

-- Lock it in so duplicates cannot come back:
ALTER TABLE users ADD CONSTRAINT uq_users_email UNIQUE (email);
```

`MIN(user_id) GROUP BY email` yields exactly one id to keep per email, so `NOT IN` that set targets only the extra copies. MIN is never NULL here (primary key), so NOT IN is safe; the derived table forces MySQL to materialise the keep-list before the delete starts.
हिंदी: हर email का MIN(user_id) = survivor, बाकी NOT IN से delete। MIN कभी NULL नहीं, इसलिए NOT IN safe। MySQL में derived table ज़रूरी।

## [Q059. Customers Who Placed an Order in Jan but Not Feb](../../sql-practice/03-joins/059-customers-who-ordered-in-jan-but-not-feb.md)

**Q.**

Find customers who ordered in January 2024 but did not order in February 2024. Show NOT EXISTS, LEFT JOIN anti-join, and conditional aggregation.

**A.**

```sql
-- ============================================
-- SETUP (run this first)
-- ============================================

CREATE TABLE customers (
  customer_id INT PRIMARY KEY,
  name        VARCHAR(100)
);

CREATE TABLE orders (
  order_id    INT PRIMARY KEY,
  customer_id INT,
  amount      DECIMAL(10,2),
  order_date  DATE
);

CREATE INDEX idx_orders_date_cust ON orders (order_date, customer_id);

INSERT INTO customers VALUES (1, 'Asha'), (2, 'Rohan'), (3, 'Meera'), (4, 'Vikram'), (5, 'Isha');
INSERT INTO orders VALUES
  (101, 1, 500.00, '2024-01-05'),   -- Asha: Jan only        -> expected
  (102, 2, 300.00, '2024-01-20'),   -- Rohan: Jan AND Feb    -> excluded
  (103, 2, 450.00, '2024-02-03'),
  (104, 3, 200.00, '2024-02-14'),   -- Meera: Feb only       -> excluded
  (105, 4, 100.00, '2024-01-31'),   -- Vikram: Jan only      -> expected
  (106, 4, 250.00, '2024-03-10'),   -- (March does not matter)
  (107, 1, 150.00, '2024-01-25');   -- Asha has 2 Jan orders -> must appear once

-- ============================================
-- SOLUTION 1: EXISTS + NOT EXISTS
-- ============================================

-- Step 1: customer has at least one order in [2024-01-01, 2024-02-01)
-- Step 2: and has no order in [2024-02-01, 2024-03-01)
SELECT c.customer_id, c.name
FROM customers c
WHERE EXISTS (
        SELECT 1 FROM orders o
        WHERE o.customer_id = c.customer_id
          AND o.order_date >= '2024-01-01' AND o.order_date < '2024-02-01')
  AND NOT EXISTS (
        SELECT 1 FROM orders o
        WHERE o.customer_id = c.customer_id
          AND o.order_date >= '2024-02-01' AND o.order_date < '2024-03-01')
ORDER BY c.customer_id;
-- Output:
-- customer_id | name
-- 1           | Asha
-- 4           | Vikram

-- ============================================
-- SOLUTION 2: LEFT JOIN anti-join (Feb orders joined in the ON clause)
-- ============================================

SELECT DISTINCT c.customer_id, c.name           -- DISTINCT: Asha has two Jan rows
FROM customers c
JOIN orders jan
  ON jan.customer_id = c.customer_id
 AND jan.order_date >= '2024-01-01' AND jan.order_date < '2024-02-01'
LEFT JOIN orders feb
  ON feb.customer_id = c.customer_id
 AND feb.order_date >= '2024-02-01' AND feb.order_date < '2024-03-01'
WHERE feb.order_id IS NULL                       -- no February match
ORDER BY c.customer_id;
-- Output:
-- customer_id | name
-- 1           | Asha
-- 4           | Vikram

-- ============================================
-- SOLUTION 3: one scan with conditional aggregation
-- ============================================

SELECT c.customer_id, c.name
FROM customers c
JOIN orders o ON o.customer_id = c.customer_id
GROUP BY c.customer_id, c.name
HAVING SUM(CASE WHEN o.order_date >= '2024-01-01' AND o.order_date < '2024-02-01' THEN 1 ELSE 0 END) > 0
   AND SUM(CASE WHEN o.order_date >= '2024-02-01' AND o.order_date < '2024-03-01' THEN 1 ELSE 0 END) = 0
ORDER BY c.customer_id;
-- Output:
-- customer_id | name
-- 1           | Asha
-- 4           | Vikram
```

EXISTS proves January activity, NOT EXISTS proves February absence, and both can use an index on (order_date, customer_id) as range lookups. Conditional aggregation reaches the same answer in a single pass by counting orders per month per customer and filtering in HAVING.
हिंदी: EXISTS = Jan में order, NOT EXISTS = Feb में नहीं। Conditional aggregation एक ही scan में दोनों शर्तें जाँच लेता है।

## [Q060. Common Rows Between Two Tables](../../sql-practice/03-joins/060-common-rows-between-two-tables.md)

**Q.**

Find rows that exist in both tables: customers who appear in both the newsletter_subscribers and app_users tables. Show INNER JOIN, INTERSECT, IN/EXISTS, and what happens with duplicates and NULLs.

**A.**

```sql
-- ============================================
-- SETUP (run this first)
-- ============================================

CREATE TABLE newsletter_subscribers (
  subscriber_id INT PRIMARY KEY,
  email         VARCHAR(255),
  subscribed_on DATE
);

CREATE TABLE app_users (
  user_id    INT PRIMARY KEY,
  email      VARCHAR(255),
  signup_on  DATE
);

INSERT INTO newsletter_subscribers VALUES
  (1, 'asha@example.com',  '2024-01-01'),
  (2, 'rohan@example.com', '2024-01-02'),
  (3, 'meera@example.com', '2024-01-03'),
  (4, 'meera@example.com', '2024-02-03'),    -- subscribed twice
  (5, NULL,                '2024-02-10');    -- missing email

INSERT INTO app_users VALUES
  (10, 'asha@example.com',  '2024-03-01'),
  (11, 'meera@example.com', '2024-03-02'),
  (12, 'vikram@example.com','2024-03-03'),
  (13, NULL,                '2024-03-04');   -- missing email

-- ============================================
-- WAY 1: INNER JOIN (returns one row per matching PAIR)
-- ============================================

SELECT s.email, s.subscriber_id, u.user_id
FROM newsletter_subscribers s
JOIN app_users u ON u.email = s.email         -- NULL = NULL is not true, so NULL emails never match
ORDER BY s.email, s.subscriber_id;
-- Output:
-- email             | subscriber_id | user_id
-- asha@example.com  | 1             | 10
-- meera@example.com | 3             | 11
-- meera@example.com | 4             | 11
-- ^ meera appears twice (two subscriber rows x one user row)

-- ============================================
-- WAY 2: INTERSECT (distinct values; NULLs compare as equal)
-- ============================================

SELECT email FROM (
  SELECT email FROM newsletter_subscribers
  INTERSECT
  SELECT email FROM app_users
) common
ORDER BY email IS NULL, email;    -- portable NULLs-last (MySQL sorts NULL first, PostgreSQL last)
-- (PostgreSQL cannot ORDER BY an expression directly on a set operation, hence the wrapper)
-- Output:
-- email
-- asha@example.com
-- meera@example.com
-- NULL
-- ^ NULL is returned too: set operators treat NULLs as "not distinct"

-- ============================================
-- WAY 3: EXISTS (one row per LEFT row, no multiplication from the right side)
-- ============================================

SELECT s.subscriber_id, s.email
FROM newsletter_subscribers s
WHERE EXISTS (SELECT 1 FROM app_users u WHERE u.email = s.email)
ORDER BY s.subscriber_id;
-- Output:
-- subscriber_id | email
-- 1             | asha@example.com
-- 3             | meera@example.com
-- 4             | meera@example.com

-- ============================================
-- WAY 4: INNER JOIN + DISTINCT on the key
-- ============================================

SELECT DISTINCT s.email
FROM newsletter_subscribers s
JOIN app_users u ON u.email = s.email
ORDER BY s.email;
-- Output:
-- email
-- asha@example.com
-- meera@example.com
```

JOIN pairs matching rows, so duplicates on either side multiply the result; INTERSECT works on whole-row sets, removing duplicates and treating two NULLs as the same value, while the join and EXISTS predicates use `=`, which is never true for NULL. EXISTS keeps one output row per left row.
हिंदी: JOIN pairs बनाता है (duplicates multiply)। INTERSECT distinct देता है और NULL को बराबर मानता है; `=` वाले join/EXISTS में NULL match नहीं होता।
