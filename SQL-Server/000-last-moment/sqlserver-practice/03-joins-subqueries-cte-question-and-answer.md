# Joins Subqueries Cte Q&A

## Important scenario Q&A

**Q. A CTE report multiplies rows after joining a history table. What didn't match?**

**A.** Check grain and effective-date predicates before joining. Test a record with multiple history rows and confirm only intended overlaps count.

## [Q036. INNER vs LEFT vs RIGHT vs FULL JOIN](../../sqlserver-practice/03-joins-subqueries-cte/036-inner-left-right-full-join.md)

**Q.**

Given Customers and Orders (one customer with no orders, one order with no customer), show what INNER, LEFT, RIGHT and FULL OUTER JOIN return. Then: find customers with no orders, and explain why a WHERE filter on the right table turns a LEFT JOIN into an INNER JOIN.

**A.**

```sql
-- ============================================
-- SETUP
-- ============================================
CREATE TABLE Customers (CustomerId INT PRIMARY KEY, Name VARCHAR(50), City VARCHAR(50));
CREATE TABLE Orders (
    OrderId INT PRIMARY KEY, CustomerId INT NULL,
    OrderDate DATE, Amount DECIMAL(10,2)
);

INSERT INTO Customers VALUES (1,'Asha','Pune'),(2,'Rohan','Delhi'),(3,'Meera','Mumbai'),(4,'Kabir','Pune');
INSERT INTO Orders VALUES
  (101,1,'2024-01-05',250.00),(102,1,'2024-02-10',120.00),(103,2,'2024-02-11',99.50),
  (104,NULL,'2024-03-01',75.00),            -- order with no customer
  (105,3,'2024-03-15',410.00),(106,2,'2024-04-01',60.00);
-- Kabir (4) has no orders.

-- ============================================
-- SOLUTION
-- ============================================
-- INNER: matches only
SELECT c.Name, o.OrderId, o.Amount
FROM Customers c INNER JOIN Orders o ON o.CustomerId = c.CustomerId
ORDER BY o.OrderId;

-- LEFT: every customer, even Kabir
SELECT c.Name, o.OrderId
FROM Customers c LEFT JOIN Orders o ON o.CustomerId = c.CustomerId
ORDER BY c.CustomerId, o.OrderId;

-- RIGHT: every order, even order 104
SELECT c.Name, o.OrderId
FROM Customers c RIGHT JOIN Orders o ON o.CustomerId = c.CustomerId
ORDER BY o.OrderId;

-- FULL OUTER: everything from both sides
SELECT c.Name, o.OrderId
FROM Customers c FULL OUTER JOIN Orders o ON o.CustomerId = c.CustomerId
ORDER BY o.OrderId, c.CustomerId;

-- Anti-join: customers with no orders
SELECT c.Name
FROM Customers c LEFT JOIN Orders o ON o.CustomerId = c.CustomerId
WHERE o.OrderId IS NULL;

-- ============================================
-- EXPECTED OUTPUT (result derived from equivalent queries on SQLite 3.49; not executed on SQL Server)
-- ============================================
-- INNER (5 rows):  Asha 101 250.00 | Asha 102 120.00 | Rohan 103 99.50 | Meera 105 410.00 | Rohan 106 60.00
-- LEFT  (6 rows):  Asha 101 | Asha 102 | Rohan 103 | Rohan 106 | Meera 105 | Kabir NULL
-- RIGHT (6 rows):  Asha 101 | Asha 102 | Rohan 103 | NULL 104 | Meera 105 | Rohan 106
-- FULL  (7 rows):  Kabir NULL | Asha 101 | Asha 102 | Rohan 103 | NULL 104 | Meera 105 | Rohan 106
-- Anti-join:       Kabir
```

The join builds matching pairs first; outer joins then add the unmatched rows of the preserved side with NULLs for the other side's columns. `WHERE o.OrderId IS NULL` after a LEFT JOIN keeps exactly those added rows, i.e. customers with no match. Keyword OUTER is optional in LEFT/RIGHT/FULL.
हिंदी: पहले matching pairs बनते हैं, फिर unmatched rows NULL के साथ जुड़ती हैं। `IS NULL` filter से सिर्फ़ बिना-match वाली rows बचती हैं।

## [Q037. CROSS JOIN and Self Join](../../sqlserver-practice/03-joins-subqueries-cte/037-cross-join-and-self-join.md)

**Q.**

(a) Generate every Size x Color combination for a product catalog with CROSS JOIN. (b) Show each employee with their manager's name using a self join. (c) Find pairs of employees who share the same manager without listing the same pair twice.

**A.**

```sql
-- ============================================
-- SETUP
-- ============================================
CREATE TABLE Sizes  (Size  VARCHAR(5));
CREATE TABLE Colors (Color VARCHAR(20));
INSERT INTO Sizes  VALUES ('S'), ('M'), ('L');
INSERT INTO Colors VALUES ('Red'), ('Blue');

CREATE TABLE Employees (
    EmpId INT PRIMARY KEY, Name VARCHAR(50), ManagerId INT NULL
);
INSERT INTO Employees VALUES (1,'Priya',NULL),(2,'Arjun',1),(3,'Neha',1),(4,'Vikram',2);

-- ============================================
-- SOLUTION
-- ============================================
-- (a) 3 sizes x 2 colors = 6 rows
SELECT s.Size, c.Color
FROM Sizes s CROSS JOIN Colors c
ORDER BY c.Color DESC, s.Size DESC;   -- deterministic ordering

-- (b) Employee -> Manager (LEFT JOIN keeps the top boss who has no manager)
SELECT e.Name AS Employee, m.Name AS Manager
FROM Employees e
LEFT JOIN Employees m ON m.EmpId = e.ManagerId
ORDER BY e.EmpId;

-- (c) Colleague pairs: a.EmpId < b.EmpId avoids (A,B) and (B,A) and (A,A)
SELECT a.Name AS A, b.Name AS B
FROM Employees a
JOIN Employees b ON a.ManagerId = b.ManagerId AND a.EmpId < b.EmpId;

-- ============================================
-- EXPECTED OUTPUT (result derived from equivalent queries on SQLite; not executed on SQL Server)
-- ============================================
-- (a) Red : S, M, L   then   Blue : S, M, L   (6 rows; Color DESC puts Red before Blue,
--     Size DESC sorts S, M, L alphabetically descending)
-- (b) Employee | Manager
--     Priya    | NULL
--     Arjun    | Priya
--     Neha     | Priya
--     Vikram   | Arjun
-- (c) A     | B
--     Arjun | Neha
```

With no ON clause every row of A pairs with every row of B, so use it only on tiny sets (or with a number table to generate series). A self join needs distinct aliases so each reference to the table is unambiguous; the LEFT join keeps the root of the hierarchy. The `<` condition turns a symmetric pairing into a unique one.
हिंदी: CROSS JOIN में ON नहीं होता, इसलिए rows गुणा होती हैं। Self join में अलग-अलग alias ज़रूरी हैं। `a.EmpId < b.EmpId` से duplicate pairs हटते हैं।

## [Q038. CROSS APPLY and OUTER APPLY](../../sqlserver-practice/03-joins-subqueries-cte/038-cross-apply-and-outer-apply.md)

**Q.**

For each customer return their 2 most recent orders (top-N per group). Customers with no orders must still appear in a second version. Why can't a normal JOIN with TOP do this, and what else is APPLY used for?

**A.**

```sql
-- ============================================
-- SETUP
-- ============================================
CREATE TABLE Customers (CustomerId INT PRIMARY KEY, Name VARCHAR(50));
CREATE TABLE Orders (
    OrderId INT PRIMARY KEY, CustomerId INT, OrderDate DATE, Amount DECIMAL(10,2)
);
CREATE INDEX IX_Orders_Cust_Date ON Orders (CustomerId, OrderDate DESC) INCLUDE (Amount);

INSERT INTO Customers VALUES (1,'Asha'),(2,'Rohan'),(3,'Meera'),(4,'Kabir');
INSERT INTO Orders VALUES
  (101,1,'2024-01-05',250.00),(102,1,'2024-02-10',120.00),(107,1,'2024-03-20',80.00),
  (103,2,'2024-02-11', 99.50),(106,2,'2024-04-01', 60.00),
  (105,3,'2024-03-15',410.00);
-- Kabir has no orders.

-- ============================================
-- SOLUTION
-- ============================================
-- Top 2 most recent orders per customer (customers without orders disappear)
SELECT c.Name, t.OrderId, t.Amount
FROM Customers c
CROSS APPLY (
    SELECT TOP (2) o.OrderId, o.Amount
    FROM Orders o
    WHERE o.CustomerId = c.CustomerId       -- correlation to the outer row
    ORDER BY o.OrderDate DESC
) AS t
ORDER BY c.CustomerId, t.OrderId;

-- Same, but keep customers with no orders
SELECT c.Name, t.OrderId, t.Amount
FROM Customers c
OUTER APPLY (
    SELECT TOP (2) o.OrderId, o.Amount
    FROM Orders o
    WHERE o.CustomerId = c.CustomerId
    ORDER BY o.OrderDate DESC
) AS t
ORDER BY c.CustomerId, t.OrderId;

-- ============================================
-- EXPECTED OUTPUT
-- Result derived from equivalent JOIN LATERAL ... LIMIT 2 on MySQL 9.1; not executed on SQL Server
-- ============================================
-- CROSS APPLY:                         OUTER APPLY adds one more row:
-- Asha  | 102 | 120.00                 Asha  | 102 | 120.00
-- Asha  | 107 |  80.00                 Asha  | 107 |  80.00
-- Rohan | 103 |  99.50                 Rohan | 103 |  99.50
-- Rohan | 106 |  60.00                 Rohan | 106 |  60.00
-- Meera | 105 | 410.00                 Meera | 105 | 410.00
--                                      Kabir | NULL | NULL
-- (Asha's two latest are 107 on 2024-03-20 and 102 on 2024-02-10; 101 is excluded)
```

A plain JOIN cannot reference the left row inside a derived table, so a per-customer TOP is impossible; APPLY allows that correlation. With the (CustomerId, OrderDate DESC) index each iteration is a cheap index seek returning 2 rows. OUTER APPLY pads NULLs when the inner query returns nothing.
हिंदी: साधारण JOIN में derived table left row को नहीं देख सकती, APPLY में देख सकती है। Index हो तो हर customer के लिए छोटा seek होता है।

## [Q039. Subqueries — Scalar, IN, EXISTS](../../sqlserver-practice/03-joins-subqueries-cte/039-subqueries-scalar-in-exists.md)

**Q.**

Using Customers and Orders: (a) show each order next to the overall average amount (scalar subquery), (b) customers with an order above 100 (IN), (c) customers with any order (EXISTS), (d) customers with no orders — and explain why the NOT IN version returns nothing here.

**A.**

```sql
-- ============================================
-- SETUP
-- ============================================
CREATE TABLE Customers (CustomerId INT PRIMARY KEY, Name VARCHAR(50), City VARCHAR(50));
CREATE TABLE Orders (
    OrderId INT PRIMARY KEY, CustomerId INT NULL, OrderDate DATE, Amount DECIMAL(10,2)
);
INSERT INTO Customers VALUES (1,'Asha','Pune'),(2,'Rohan','Delhi'),(3,'Meera','Mumbai'),(4,'Kabir','Pune');
INSERT INTO Orders VALUES
  (101,1,'2024-01-05',250.00),(102,1,'2024-02-10',120.00),(103,2,'2024-02-11',99.50),
  (104,NULL,'2024-03-01',75.00),(105,3,'2024-03-15',410.00),(106,2,'2024-04-01',60.00);

-- ============================================
-- SOLUTION
-- ============================================
-- (a) Scalar subquery: must return one row, one column
SELECT OrderId, Amount, (SELECT AVG(Amount) FROM Orders) AS AvgAmount
FROM Orders ORDER BY OrderId;

-- (b) IN
SELECT Name FROM Customers
WHERE CustomerId IN (SELECT CustomerId FROM Orders WHERE Amount > 100)
ORDER BY Name;

-- (c) EXISTS
SELECT Name FROM Customers c
WHERE EXISTS (SELECT 1 FROM Orders o WHERE o.CustomerId = c.CustomerId)
ORDER BY Name;

-- (d) customers with NO orders
SELECT Name FROM Customers c
WHERE NOT EXISTS (SELECT 1 FROM Orders o WHERE o.CustomerId = c.CustomerId);   -- correct

SELECT Name FROM Customers
WHERE CustomerId NOT IN (SELECT CustomerId FROM Orders);                       -- returns nothing!

-- ============================================
-- EXPECTED OUTPUT (result derived from equivalent queries on SQLite; not executed on SQL Server)
-- ============================================
-- (a) AvgAmount = 169.083333... on every row (SQL Server shows DECIMAL scale, e.g. 169.083333)
--     101 250.00 | 102 120.00 | 103 99.50 | 104 75.00 | 105 410.00 | 106 60.00
-- (b) Asha, Meera
-- (c) Asha, Meera, Rohan
-- (d) NOT EXISTS -> Kabir
--     NOT IN     -> (0 rows) because order 104 has CustomerId NULL
```

`x NOT IN (1, 2, NULL)` expands to `x<>1 AND x<>2 AND x<>NULL`, and the last term is UNKNOWN, so the whole predicate is never TRUE. EXISTS tests row presence and ignores the select list, so SELECT 1 / SELECT * make no difference. A scalar subquery that returns more than one row fails at runtime with an error.
हिंदी: `NOT IN` में NULL आते ही पूरा predicate UNKNOWN हो जाता है, इसलिए कोई row नहीं मिलती। EXISTS इस जाल से बचाता है।

## [Q040. Correlated Subqueries](../../sqlserver-practice/03-joins-subqueries-cte/040-correlated-subqueries.md)

**Q.**

(a) Find orders larger than that customer's own average order. (b) Show each customer's latest order date as a column. (c) Return each customer's latest order row. When is a correlated subquery slow, and what replaces it?

**A.**

```sql
-- ============================================
-- SETUP
-- ============================================
CREATE TABLE Customers (CustomerId INT PRIMARY KEY, Name VARCHAR(50));
CREATE TABLE Orders (
    OrderId INT PRIMARY KEY, CustomerId INT NULL, OrderDate DATE, Amount DECIMAL(10,2)
);
INSERT INTO Customers VALUES (1,'Asha'),(2,'Rohan'),(3,'Meera'),(4,'Kabir');
INSERT INTO Orders VALUES
  (101,1,'2024-01-05',250.00),(102,1,'2024-02-10',120.00),(103,2,'2024-02-11',99.50),
  (104,NULL,'2024-03-01',75.00),(105,3,'2024-03-15',410.00),(106,2,'2024-04-01',60.00);

-- ============================================
-- SOLUTION
-- ============================================
-- (a) Orders above the customer's own average
SELECT o.OrderId, o.CustomerId, o.Amount
FROM Orders o
WHERE o.Amount > (SELECT AVG(o2.Amount) FROM Orders o2 WHERE o2.CustomerId = o.CustomerId)
ORDER BY o.OrderId;

-- (b) Latest order date per customer, as a column (NULL when none)
SELECT c.Name,
       (SELECT MAX(o.OrderDate) FROM Orders o WHERE o.CustomerId = c.CustomerId) AS LastOrder
FROM Customers c
ORDER BY c.CustomerId;

-- (c) The full latest-order row per customer
SELECT o.CustomerId, o.OrderId, o.Amount
FROM Orders o
WHERE o.OrderDate = (SELECT MAX(x.OrderDate) FROM Orders x WHERE x.CustomerId = o.CustomerId)
ORDER BY o.CustomerId;

-- ============================================
-- EXPECTED OUTPUT (result derived from equivalent queries on SQLite; not executed on SQL Server)
-- ============================================
-- (a) 101 | 1 | 250.00      (Asha avg 185 -> 250 > 185)
--     103 | 2 |  99.50      (Rohan avg 79.75 -> 99.50 > 79.75)
--     (order 104 has NULL CustomerId: AVG of an empty set is NULL -> comparison UNKNOWN -> excluded)
-- (b) Asha  | 2024-02-10
--     Rohan | 2024-04-01
--     Meera | 2024-03-15
--     Kabir | NULL
-- (c) 1 | 102 | 120.00
--     2 | 106 |  60.00
--     3 | 105 | 410.00
```

For each outer row the inner query is parameterized by the outer column (o.CustomerId), so the aggregate is computed within that customer's rows. In (c), ties on the max date would return several rows per customer. With an index on (CustomerId, OrderDate) each inner lookup is a tiny seek, and the optimizer may turn it into an aggregate join anyway.
हिंदी: Outer row की value inner query में जाती है, इसलिए हर customer का अपना aggregate बनता है। Index हो तो हर lookup छोटा seek होता है।

## [Q041. EXISTS vs IN vs JOIN — Performance](../../sqlserver-practice/03-joins-subqueries-cte/041-exists-vs-in-vs-join-performance.md)

**Q.**

"Customers who have placed at least one order" can be written with EXISTS, IN or a JOIN. Do they return the same rows? Which is faster in SQL Server, and which one silently duplicates rows?

**A.**

```sql
-- ============================================
-- SETUP
-- ============================================
CREATE TABLE Customers (CustomerId INT PRIMARY KEY, Name VARCHAR(50), City VARCHAR(50));
CREATE TABLE Orders (
    OrderId INT PRIMARY KEY, CustomerId INT NULL, OrderDate DATE, Amount DECIMAL(10,2)
);
CREATE INDEX IX_Orders_CustomerId ON Orders (CustomerId);   -- supports all three forms

INSERT INTO Customers VALUES (1,'Asha','Pune'),(2,'Rohan','Delhi'),(3,'Meera','Mumbai'),(4,'Kabir','Pune');
INSERT INTO Orders VALUES
  (101,1,'2024-01-05',250.00),(102,1,'2024-02-10',120.00),(103,2,'2024-02-11',99.50),
  (104,NULL,'2024-03-01',75.00),(105,3,'2024-03-15',410.00),(106,2,'2024-04-01',60.00);

-- ============================================
-- SOLUTION: same question, three shapes
-- ============================================
-- 1) EXISTS (semi-join, NULL-safe, my default)
SELECT c.Name FROM Customers c
WHERE EXISTS (SELECT 1 FROM Orders o WHERE o.CustomerId = c.CustomerId)
ORDER BY c.Name;

-- 2) IN (semi-join; fine for positive IN)
SELECT c.Name FROM Customers c
WHERE c.CustomerId IN (SELECT o.CustomerId FROM Orders o)
ORDER BY c.Name;

-- 3) JOIN: duplicates Asha and Rohan (2 orders each)
SELECT c.Name FROM Customers c JOIN Orders o ON o.CustomerId = c.CustomerId
ORDER BY c.CustomerId;

-- 3b) JOIN + DISTINCT fixes the duplicates, but adds a sort/aggregate step
SELECT DISTINCT c.Name FROM Customers c JOIN Orders o ON o.CustomerId = c.CustomerId
ORDER BY c.Name;

-- Measure it yourself (do not guess):
SET STATISTICS IO, TIME ON;
-- run each form, compare logical reads and the plan operator (Left Semi Join vs Hash/Merge Join + Distinct)

-- ============================================
-- EXPECTED OUTPUT (result derived from equivalent queries on SQLite; not executed on SQL Server)
-- ============================================
-- 1) Asha, Meera, Rohan
-- 2) Asha, Meera, Rohan
-- 3) Asha, Asha, Rohan, Rohan, Meera        (5 rows: duplicates!)
-- 3b) Asha, Meera, Rohan
-- Execution plans / reads are NOT shown: they depend on data volume and statistics and
-- were not run on SQL Server.
```

The optimizer rewrites EXISTS and IN into a semi-join operator, which emits each left row once. A join has no such guarantee, so DISTINCT must be added and may cost a sort or hash aggregate. The real differences are NULL handling (NOT IN) and the index on the inner join column, not a magic "EXISTS is faster" rule.
हिंदी: Optimizer EXISTS/IN को semi-join में बदलता है। असली फर्क NULL handling और inner column पर index का है, "EXISTS हमेशा तेज़" एक myth है।

## [Q042. CTE Basics](../../sqlserver-practice/03-joins-subqueries-cte/042-cte-basics.md)

**Q.**

Compute each customer's total order amount and count in a named step, then list customers whose total is above the average customer total using two chained CTEs. Is a CTE materialized in SQL Server? Can you UPDATE/DELETE through one?

**A.**

```sql
-- ============================================
-- SETUP
-- ============================================
CREATE TABLE Customers (CustomerId INT PRIMARY KEY, Name VARCHAR(50), City VARCHAR(50));
CREATE TABLE Orders (
    OrderId INT PRIMARY KEY, CustomerId INT NULL, OrderDate DATE, Amount DECIMAL(10,2)
);
INSERT INTO Customers VALUES (1,'Asha','Pune'),(2,'Rohan','Delhi'),(3,'Meera','Mumbai'),(4,'Kabir','Pune');
INSERT INTO Orders VALUES
  (101,1,'2024-01-05',250.00),(102,1,'2024-02-10',120.00),(103,2,'2024-02-11',99.50),
  (104,NULL,'2024-03-01',75.00),(105,3,'2024-03-15',410.00),(106,2,'2024-04-01',60.00);

-- ============================================
-- SOLUTION
-- ============================================
-- Single CTE: totals per customer
;WITH CustTotals AS (
    SELECT CustomerId, SUM(Amount) AS Total, COUNT(*) AS Cnt
    FROM Orders
    WHERE CustomerId IS NOT NULL
    GROUP BY CustomerId
)
SELECT c.Name, t.Total, t.Cnt
FROM CustTotals t
JOIN Customers c ON c.CustomerId = t.CustomerId
ORDER BY t.Total DESC;

-- Chained CTEs: above-average customers
;WITH CustTotals AS (
    SELECT CustomerId, SUM(Amount) AS Total
    FROM Orders
    WHERE CustomerId IS NOT NULL
    GROUP BY CustomerId
),
AvgTotal AS (
    SELECT AVG(Total) AS AvgTotal FROM CustTotals
)
SELECT c.Name, t.Total
FROM CustTotals t
CROSS JOIN AvgTotal a
JOIN Customers c ON c.CustomerId = t.CustomerId
WHERE t.Total > a.AvgTotal
ORDER BY c.Name;

-- Data modification through a CTE (the CTE must be updatable: single base table)
;WITH Old AS (SELECT * FROM Orders WHERE OrderDate < '2024-02-01')
DELETE FROM Old;                                   -- deletes the rows of Orders it selects

-- ============================================
-- EXPECTED OUTPUT (result derived from equivalent queries on SQLite; not executed on SQL Server)
-- Run these before the DELETE statement above.
-- ============================================
-- First query:           Second query (average of totals = 313.1667):
-- Meera | 410.00 | 1     Asha  | 370.00
-- Asha  | 370.00 | 2     Meera | 410.00
-- Rohan | 159.50 | 2
```

The CTE is substituted into the outer query at compile time, so the optimizer sees one big query and can push predicates in. Chained CTEs may reference earlier ones only. The semicolon before WITH is needed because WITH is also used for table hints, so the prior statement must be terminated.
हिंदी: CTE compile के समय outer query में मिल जाता है, इसलिए optimizer पूरी query देखता है। पिछला statement `;` से ख़त्म होना चाहिए वरना WITH error देता है।

## [Q043. Recursive CTE — Hierarchies and Org Chart](../../sqlserver-practice/03-joins-subqueries-cte/043-recursive-cte-hierarchies-org-chart.md)

**Q.**

Table `Employees(EmployeeId, Name, ManagerId, Title)` stores an org chart (CEO has `ManagerId = NULL`). Print the full tree with level and path ("Meera > Rohan > Vikram"), then count all direct + indirect reports of Rohan (id 2). Protect against infinite loops in bad data.

**A.**

```sql
-- ============================================
-- SETUP
-- ============================================

CREATE TABLE Employees (
  EmployeeId INT          NOT NULL PRIMARY KEY,
  Name       VARCHAR(100) NOT NULL,
  ManagerId  INT          NULL REFERENCES Employees(EmployeeId),
  Title      VARCHAR(50)  NOT NULL
);

INSERT INTO Employees (EmployeeId, Name, ManagerId, Title) VALUES
  (1, 'Meera',  NULL, 'CEO'),
  (2, 'Rohan',  1,    'CTO'),
  (3, 'Anita',  1,    'CFO'),
  (4, 'Vikram', 2,    'Eng Manager'),
  (5, 'Sneha',  2,    'Eng Manager'),
  (6, 'Arjun',  4,    'Developer'),
  (7, 'Pooja',  4,    'Developer'),
  (8, 'Karan',  5,    'Developer'),
  (9, 'Divya',  3,    'Accountant');

-- ============================================
-- FULL ORG CHART WITH LEVEL AND PATH
-- ============================================

WITH OrgChart AS (
  -- Anchor: the root(s)
  SELECT EmployeeId, Name, ManagerId, 0 AS Lvl,
         CAST(Name AS VARCHAR(400)) AS Path
  FROM Employees
  WHERE ManagerId IS NULL

  UNION ALL

  -- Recursive member: children of rows found in the previous step
  SELECT e.EmployeeId, e.Name, e.ManagerId, o.Lvl + 1,
         CAST(o.Path + ' > ' + e.Name AS VARCHAR(400))
  FROM Employees AS e
  INNER JOIN OrgChart AS o ON e.ManagerId = o.EmployeeId
)
SELECT EmployeeId, Name, Lvl, Path
FROM OrgChart
ORDER BY Path
OPTION (MAXRECURSION 50);

-- EXPECTED OUTPUT (result derived from equivalent query on SQLite; not executed on SQL Server):
-- EmployeeId | Name   | Lvl | Path
-- 1          | Meera  | 0   | Meera
-- 3          | Anita  | 1   | Meera > Anita
-- 9          | Divya  | 2   | Meera > Anita > Divya
-- 2          | Rohan  | 1   | Meera > Rohan
-- 5          | Sneha  | 2   | Meera > Rohan > Sneha
-- 8          | Karan  | 3   | Meera > Rohan > Sneha > Karan
-- 4          | Vikram | 2   | Meera > Rohan > Vikram
-- 6          | Arjun  | 3   | Meera > Rohan > Vikram > Arjun
-- 7          | Pooja  | 3   | Meera > Rohan > Vikram > Pooja
-- (ORDER BY Path uses the database collation; with a case-insensitive default collation
--  the order of these names is the same.)

-- ============================================
-- ALL REPORTS (DIRECT + INDIRECT) OF ROHAN
-- ============================================

WITH Subtree AS (
  SELECT EmployeeId, Name, 0 AS Lvl FROM Employees WHERE EmployeeId = 2
  UNION ALL
  SELECT e.EmployeeId, e.Name, s.Lvl + 1
  FROM Employees AS e
  INNER JOIN Subtree AS s ON e.ManagerId = s.EmployeeId
)
SELECT COUNT(*) - 1 AS TotalReports   -- minus Rohan himself
FROM Subtree;

-- EXPECTED OUTPUT (derived on SQLite):
-- TotalReports
-- 5          -- Vikram, Sneha, Arjun, Pooja, Karan
```

The anchor runs once and produces level 0; each recursion step joins `Employees` to only the rows produced by the previous step, so the tree is walked level by level. `UNION ALL` is required (no `UNION`) and recursion stops when a step returns zero rows. `Path` and `Lvl` are carried as extra columns, and the path must be CAST in the anchor to a wide enough type or the types will not match.
हिंदी: Anchor level 0 देता है, फिर हर step पिछले step के बच्चों को join करता है। `UNION ALL` ज़रूरी है, और anchor में Path को CAST कर के चौड़ा रखो।

## [Q044. UNION, UNION ALL, INTERSECT, EXCEPT](../../sqlserver-practice/03-joins-subqueries-cte/044-union-union-all-intersect-except.md)

**Q.**

`Buyers2023` and `Buyers2024` list customers who bought in each year (duplicates exist because one customer can buy twice). Find: all customers who bought in either year, every row from both, customers who bought in both years, customers who bought in 2023 but not 2024, and the reverse.

**A.**

```sql
-- ============================================
-- SETUP
-- ============================================

CREATE TABLE Buyers2023 (CustomerId INT NOT NULL, Email VARCHAR(100) NOT NULL);
CREATE TABLE Buyers2024 (CustomerId INT NOT NULL, Email VARCHAR(100) NOT NULL);

INSERT INTO Buyers2023 (CustomerId, Email) VALUES
  (1, 'a@x.com'), (2, 'b@x.com'), (3, 'c@x.com'), (3, 'c@x.com');  -- 3 bought twice
INSERT INTO Buyers2024 (CustomerId, Email) VALUES
  (2, 'b@x.com'), (3, 'c@x.com'), (4, 'd@x.com');

-- ============================================
-- UNION (distinct)
-- ============================================
SELECT CustomerId FROM Buyers2023
UNION
SELECT CustomerId FROM Buyers2024
ORDER BY CustomerId;          -- ORDER BY only once, at the very end
-- EXPECTED OUTPUT (derived on SQLite; engine-neutral set logic):
-- 1, 2, 3, 4

-- ============================================
-- UNION ALL (keeps duplicates)
-- ============================================
SELECT CustomerId FROM Buyers2023
UNION ALL
SELECT CustomerId FROM Buyers2024
ORDER BY CustomerId;
-- EXPECTED OUTPUT: 1, 2, 2, 3, 3, 3, 4   (7 rows)

-- ============================================
-- INTERSECT (in both)
-- ============================================
SELECT CustomerId FROM Buyers2023
INTERSECT
SELECT CustomerId FROM Buyers2024
ORDER BY CustomerId;
-- EXPECTED OUTPUT: 2, 3

-- ============================================
-- EXCEPT (2023 only, then 2024 only)
-- ============================================
SELECT CustomerId FROM Buyers2023
EXCEPT
SELECT CustomerId FROM Buyers2024;
-- EXPECTED OUTPUT: 1

SELECT CustomerId FROM Buyers2024
EXCEPT
SELECT CustomerId FROM Buyers2023;
-- EXPECTED OUTPUT: 4

-- Result sets above derived from equivalent queries on SQLite; not executed on SQL Server.
-- Precedence in T-SQL: INTERSECT binds tighter than UNION / EXCEPT (evaluated first);
-- use parentheses when mixing operators.
```

Set operators compare whole rows, column by column, and need the same number of columns with compatible types in the same order; column names come from the first query. UNION/INTERSECT/EXCEPT add a distinct step, UNION ALL does not. That is why UNION ALL is the right default when you know the inputs cannot overlap.
हिंदी: Set operators पूरी row compare करते हैं; columns की गिनती और type मेल खाने चाहिए। Overlap नहीं है तो UNION ALL use करो — distinct का extra काम नहीं।

## [Q045. Nth Highest Salary — 5 Ways](../../sqlserver-practice/03-joins-subqueries-cte/045-nth-highest-salary-5-ways.md)

**Q.**

Find the 2nd and 3rd highest distinct salary in `Employees`, show how ties are handled, and also find the 2nd highest salary per department. Give 5 approaches and say which you would pick.

**A.**

```sql
-- ============================================
-- SETUP
-- ============================================

CREATE TABLE Employees (
  EmployeeId INT PRIMARY KEY,
  Name       VARCHAR(100) NOT NULL,
  Dept       VARCHAR(50)  NOT NULL,
  Salary     INT          NOT NULL
);

INSERT INTO Employees (EmployeeId, Name, Dept, Salary) VALUES
  (1, 'Asha',   'IT',    90000),
  (2, 'Bhavna', 'IT',    90000),   -- tied with Asha
  (3, 'Chetan', 'HR',    75000),
  (4, 'Deepak', 'IT',    60000),
  (5, 'Esha',   'HR',    60000),
  (6, 'Farhan', 'Sales', 50000),
  (7, 'Gita',   'Sales', 40000);

-- Distinct salaries, high to low: 90000, 75000, 60000, 50000, 40000

-- ============================================
-- WAY 1: DENSE_RANK  (best general answer, N = 2)
-- ============================================
SELECT DISTINCT Salary
FROM (
  SELECT Salary, DENSE_RANK() OVER (ORDER BY Salary DESC) AS dr
  FROM Employees
) AS x
WHERE dr = 2;
-- EXPECTED OUTPUT (derived on SQLite): 75000

-- ============================================
-- WAY 2: OFFSET ... FETCH on DISTINCT  (N = 3 -> skip 2)
-- ============================================
SELECT DISTINCT Salary
FROM Employees
ORDER BY Salary DESC
OFFSET 2 ROWS FETCH NEXT 1 ROWS ONLY;      -- OFFSET FETCH needs ORDER BY; SQL Server 2012+
-- EXPECTED OUTPUT (derived with LIMIT 1 OFFSET 2 on SQLite): 60000

-- ============================================
-- WAY 3: Nested MAX  (2nd highest only)
-- ============================================
SELECT MAX(Salary) AS SecondHighest
FROM Employees
WHERE Salary < (SELECT MAX(Salary) FROM Employees);
-- EXPECTED OUTPUT: 75000

-- ============================================
-- WAY 4: Correlated COUNT(DISTINCT)  (N = 3 -> 2 distinct salaries above it)
-- ============================================
SELECT DISTINCT e1.Salary
FROM Employees AS e1
WHERE 2 = (SELECT COUNT(DISTINCT e2.Salary) FROM Employees AS e2 WHERE e2.Salary > e1.Salary);
-- EXPECTED OUTPUT: 60000       (slow: O(n^2), but a classic)

-- ============================================
-- WAY 5: TOP twice  (N = 2; classic pre-2012 trick)
-- ============================================
SELECT TOP 1 Salary
FROM (SELECT DISTINCT TOP 2 Salary FROM Employees ORDER BY Salary DESC) AS t
ORDER BY Salary ASC;
-- EXPECTED OUTPUT: 75000

-- ============================================
-- BONUS: 2nd highest per department
-- ============================================
SELECT Dept, Name, Salary
FROM (
  SELECT Dept, Name, Salary,
         DENSE_RANK() OVER (PARTITION BY Dept ORDER BY Salary DESC) AS dr
  FROM Employees
) AS x
WHERE dr = 2
ORDER BY Dept, Name;
-- EXPECTED OUTPUT (derived on SQLite):
-- Dept  | Name   | Salary
-- HR    | Esha   | 60000
-- IT    | Deepak | 60000
-- Sales | Gita   | 40000

-- Results derived from equivalent queries on SQLite; not executed on SQL Server.
-- If N is larger than the number of distinct salaries, ways 1, 2 and 4 return zero rows (not NULL).
```

DENSE_RANK gives equal salaries the same rank and never skips numbers, so `dr = N` is exactly the Nth distinct value. OFFSET FETCH works only after DISTINCT has collapsed ties. The correlated version literally counts how many distinct salaries are higher.
हिंदी: DENSE_RANK में ties को same rank मिलता है और gap नहीं आता, इसलिए `dr = N` = Nth distinct salary। OFFSET FETCH से पहले DISTINCT ज़रूरी है।

## [Q046. Find Duplicates and Delete Them Safely](../../sqlserver-practice/03-joins-subqueries-cte/046-find-duplicates-and-delete-safely.md)

**Q.**

`Customers` contains the same email several times. List the duplicated emails, preview exactly which rows would be removed (keep the oldest per email), delete them inside a transaction with a row-count check, and prevent it from happening again.

**A.**

```sql
-- ============================================
-- SETUP
-- ============================================

CREATE TABLE Customers (
  CustomerId INT IDENTITY(1,1) PRIMARY KEY,
  Name       VARCHAR(100) NOT NULL,
  Email      VARCHAR(255) NOT NULL,
  CreatedAt  DATE         NOT NULL
);

INSERT INTO Customers (Name, Email, CreatedAt) VALUES
  ('Alice',     'alice@example.com', '2024-01-01'),
  ('Alice R',   'alice@example.com', '2024-02-01'),
  ('Alice Rao', 'alice@example.com', '2024-03-01'),
  ('Bob',       'bob@example.com',   '2024-01-05'),
  ('Carol',     'carol@example.com', '2024-01-07'),
  ('Carol S',   'carol@example.com', '2024-02-07');

-- ============================================
-- STEP 1: FIND DUPLICATED EMAILS
-- ============================================
SELECT Email, COUNT(*) AS Occurrences
FROM Customers
GROUP BY Email
HAVING COUNT(*) > 1
ORDER BY Email;
-- EXPECTED OUTPUT (derived on SQLite):
-- Email             | Occurrences
-- alice@example.com | 3
-- carol@example.com | 2

-- ============================================
-- STEP 2: PREVIEW WHAT WOULD BE DELETED (always SELECT first)
-- ============================================
WITH Ranked AS (
  SELECT CustomerId, Email,
         ROW_NUMBER() OVER (PARTITION BY Email ORDER BY CreatedAt, CustomerId) AS rn
  FROM Customers
)
SELECT CustomerId, Email, rn
FROM Ranked
WHERE rn > 1;
-- EXPECTED OUTPUT (derived on SQLite):
-- CustomerId | Email             | rn
-- 2          | alice@example.com | 2
-- 3          | alice@example.com | 3
-- 6          | carol@example.com | 2

-- ============================================
-- STEP 3: DELETE INSIDE A TRANSACTION (CTE delete, T-SQL only)
-- ============================================
BEGIN TRANSACTION;

WITH Ranked AS (
  SELECT ROW_NUMBER() OVER (PARTITION BY Email ORDER BY CreatedAt, CustomerId) AS rn
  FROM Customers
)
DELETE FROM Ranked WHERE rn > 1;       -- deletes the underlying Customers rows

SELECT @@ROWCOUNT AS DeletedRows;      -- NOTE: read it immediately; any statement resets it
-- Expected: 3 deleted rows (ids 2, 3, 6) -- count taken from the preview above.

-- If the number is what you expected:
COMMIT TRANSACTION;
-- otherwise: ROLLBACK TRANSACTION;

-- Remaining rows afterwards (derived on SQLite by running the equivalent delete):
-- CustomerId | Name  | Email
-- 1          | Alice | alice@example.com
-- 4          | Bob   | bob@example.com
-- 5          | Carol | carol@example.com

-- ============================================
-- STEP 4: PREVENT RE-OCCURRENCE
-- ============================================
ALTER TABLE Customers ADD CONSTRAINT UQ_Customers_Email UNIQUE (Email);
-- The CTE-DELETE, @@ROWCOUNT and the constraint are T-SQL behaviour per Microsoft docs;
-- not executed on SQL Server (outputs above come from SQLite equivalents).
```

ROW_NUMBER numbers the rows inside each email group in the order you choose, so `rn = 1` is the survivor and everything else is a duplicate. A CTE over a single table is an updatable/deletable view, so `DELETE FROM Ranked` removes real rows. Wrapping it in a transaction with a row-count check turns a risky delete into a reversible one.
हिंदी: ROW_NUMBER हर email group में क्रम देता है, rn = 1 रखो, बाकी delete। CTE से DELETE असली table की rows हटाता है। Transaction में check करके ही COMMIT करो।

## [Q047. Top N Per Group](../../sqlserver-practice/03-joins-subqueries-cte/047-top-n-per-group.md)

**Q.**

From `Employees(EmployeeId, Name, Dept, Salary)` return the top 2 earners per department. Handle ties two ways: exactly 2 rows per department, or "top 2 salary levels" where ties are all included. Also show the CROSS APPLY version.

**A.**

```sql
-- ============================================
-- SETUP
-- ============================================

CREATE TABLE Employees (
  EmployeeId INT PRIMARY KEY,
  Name       VARCHAR(100) NOT NULL,
  Dept       VARCHAR(50)  NOT NULL,
  Salary     INT          NOT NULL
);

INSERT INTO Employees (EmployeeId, Name, Dept, Salary) VALUES
  (1, 'Asha',   'IT',    120000),
  (2, 'Bhavna', 'IT',     95000),
  (3, 'Chetan', 'IT',     95000),   -- tied with Bhavna
  (4, 'Deepak', 'IT',     85000),
  (5, 'Esha',   'HR',     90000),
  (6, 'Farhan', 'HR',     75000),
  (7, 'Gita',   'HR',     75000),   -- tied with Farhan
  (8, 'Harsh',  'Sales',  60000),
  (9, 'Isha',   'Sales',  55000);

-- ============================================
-- EXACTLY 2 PER DEPARTMENT: ROW_NUMBER with a tiebreaker
-- ============================================
WITH Ranked AS (
  SELECT Dept, Name, Salary,
         ROW_NUMBER() OVER (PARTITION BY Dept ORDER BY Salary DESC, EmployeeId) AS rn
  FROM Employees
)
SELECT Dept, Name, Salary, rn
FROM Ranked
WHERE rn <= 2
ORDER BY Dept, rn;
-- EXPECTED OUTPUT (derived on SQLite):
-- Dept  | Name   | Salary | rn
-- HR    | Esha   | 90000  | 1
-- HR    | Farhan | 75000  | 2
-- IT    | Asha   | 120000 | 1
-- IT    | Bhavna | 95000  | 2
-- Sales | Harsh  | 60000  | 1
-- Sales | Isha   | 55000  | 2

-- ============================================
-- TOP 2 SALARY LEVELS: DENSE_RANK (ties all included)
-- ============================================
WITH Ranked AS (
  SELECT Dept, Name, Salary,
         DENSE_RANK() OVER (PARTITION BY Dept ORDER BY Salary DESC) AS dr
  FROM Employees
)
SELECT Dept, Name, Salary, dr
FROM Ranked
WHERE dr <= 2
ORDER BY Dept, dr, Name;
-- EXPECTED OUTPUT (derived on SQLite; note 3 rows for HR and IT):
-- HR    | Esha   | 90000  | 1
-- HR    | Farhan | 75000  | 2
-- HR    | Gita   | 75000  | 2
-- IT    | Asha   | 120000 | 1
-- IT    | Bhavna | 95000  | 2
-- IT    | Chetan | 95000  | 2
-- Sales | Harsh  | 60000  | 1
-- Sales | Isha   | 55000  | 2

-- ============================================
-- CROSS APPLY VERSION (T-SQL)
-- ============================================
SELECT d.Dept, t.Name, t.Salary
FROM (SELECT DISTINCT Dept FROM Employees) AS d
CROSS APPLY (
  SELECT TOP (2) e.Name, e.Salary
  FROM Employees AS e
  WHERE e.Dept = d.Dept
  ORDER BY e.Salary DESC, e.EmployeeId
) AS t
ORDER BY d.Dept, t.Salary DESC;
-- Same 6 rows as the ROW_NUMBER version. CROSS APPLY itself has no equivalent engine here:
-- the result was checked using an equivalent join on SQLite; not executed on SQL Server.
-- (SELECT TOP (2) ... WITH TIES would return the tied rows, like DENSE_RANK on the last level.)
```

PARTITION BY makes each department its own window, so numbering restarts at 1 per group, and the outer WHERE keeps only the first N without collapsing rows like GROUP BY. The tiebreaker (`EmployeeId`) makes ROW_NUMBER deterministic. CROSS APPLY runs the TOP (N) subquery once per department, which is very fast when an index on (Dept, Salary DESC) exists.
हिंदी: हर department अलग window है, इसलिए numbering फिर से 1 से शुरू। Tiebreaker से result fix रहता है। CROSS APPLY हर group के लिए TOP (N) चलाता है।

## [Q048. Running Totals](../../sqlserver-practice/03-joins-subqueries-cte/048-running-totals.md)

**Q.**

For `Payments(PaymentId, CustomerId, PaidOn, Amount)` show a running total of amounts per customer ordered by payment date. Explain what happens when two payments share a date, and how this was done before SQL Server 2012.

**A.**

```sql
-- ============================================
-- SETUP
-- ============================================

CREATE TABLE Payments (
  PaymentId  INT PRIMARY KEY,
  CustomerId INT           NOT NULL,
  PaidOn     DATE          NOT NULL,
  Amount     DECIMAL(10,2) NOT NULL
);

INSERT INTO Payments (PaymentId, CustomerId, PaidOn, Amount) VALUES
  (1, 101, '2024-01-05', 100),
  (2, 101, '2024-01-12', 250),
  (3, 101, '2024-01-12',  50),     -- same date as payment 2
  (4, 101, '2024-02-01', 200),
  (5, 102, '2024-01-08', 500),
  (6, 102, '2024-01-20', 300);

-- ============================================
-- RUNNING TOTAL PER CUSTOMER (explicit ROWS frame + unique tiebreaker)
-- ============================================
SELECT CustomerId, PaymentId, PaidOn, Amount,
       SUM(Amount) OVER (
         PARTITION BY CustomerId
         ORDER BY PaidOn, PaymentId
         ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
       ) AS RunningTotal
FROM Payments
ORDER BY CustomerId, PaidOn, PaymentId;

-- EXPECTED OUTPUT (derived on SQLite; Amount shown without decimals):
-- CustomerId | PaymentId | PaidOn     | Amount | RunningTotal
-- 101        | 1         | 2024-01-05 | 100    | 100
-- 101        | 2         | 2024-01-12 | 250    | 350
-- 101        | 3         | 2024-01-12 | 50     | 400
-- 101        | 4         | 2024-02-01 | 200    | 600
-- 102        | 5         | 2024-01-08 | 500    | 500
-- 102        | 6         | 2024-01-20 | 300    | 800

-- ============================================
-- THE DEFAULT-FRAME SURPRISE (ORDER BY PaidOn only, no ROWS)
-- ============================================
SELECT PaymentId, PaidOn, Amount,
       SUM(Amount) OVER (PARTITION BY CustomerId ORDER BY PaidOn) AS RunDefault
FROM Payments
WHERE CustomerId = 101
ORDER BY PaidOn, PaymentId;

-- EXPECTED OUTPUT (derived on SQLite, same default RANGE semantics as SQL Server):
-- PaymentId | PaidOn     | Amount | RunDefault
-- 1         | 2024-01-05 | 100    | 100
-- 2         | 2024-01-12 | 250    | 400    <- both 12-Jan rows get 400 (peers are included)
-- 3         | 2024-01-12 | 50     | 400
-- 4         | 2024-02-01 | 200    | 600

-- Results derived from equivalent queries on SQLite; not executed on SQL Server.
-- Performance note (per Microsoft docs / common tuning guidance): RANGE frames use an on-disk
-- worktable in SQL Server, ROWS frames use an in-memory spool. No timings are claimed here.
```

The window sums all rows from the partition start up to the current row in the ORDER BY order, restarting per customer. With `ROWS`, "current row" means this physical row; with the default `RANGE`, it means every row that ties on the ORDER BY value. A unique tiebreaker (`PaymentId`) makes the running order deterministic.
हिंदी: Window partition की शुरुआत से current row तक जोड़ता है। ROWS = सिर्फ यही row, RANGE = same value वाली सारी rows। Tiebreaker से क्रम पक्का रहता है।

## [Q049. Gaps and Islands](../../sqlserver-practice/03-joins-subqueries-cte/049-gaps-and-islands.md)

**Q.**

Invoice numbers are supposed to be consecutive but some are missing. From `Invoices(InvoiceNo)` list (a) the islands — unbroken runs of numbers with start, end and count, and (b) the gaps — the missing ranges.

**A.**

```sql
-- ============================================
-- SETUP
-- ============================================

CREATE TABLE Invoices (InvoiceNo INT NOT NULL PRIMARY KEY);

INSERT INTO Invoices (InvoiceNo) VALUES
  (1), (2), (3), (7), (8), (10), (15), (16), (17);

-- ============================================
-- ISLANDS: runs of consecutive numbers
-- ============================================
SELECT MIN(InvoiceNo) AS StartNo,
       MAX(InvoiceNo) AS EndNo,
       COUNT(*)       AS Cnt
FROM (
  SELECT InvoiceNo,
         InvoiceNo - ROW_NUMBER() OVER (ORDER BY InvoiceNo) AS grp
  FROM Invoices
) AS x
GROUP BY grp
ORDER BY StartNo;

-- EXPECTED OUTPUT (derived on SQLite):
-- StartNo | EndNo | Cnt
-- 1       | 3     | 3
-- 7       | 8     | 2
-- 10      | 10    | 1
-- 15      | 17    | 3
-- (grp values: 1-1=0, 2-2=0, 3-3=0, 7-4=3, 8-5=3, 10-6=4, 15-7=8, 16-8=8, 17-9=8)

-- ============================================
-- GAPS: missing ranges
-- ============================================
SELECT InvoiceNo + 1 AS GapStart,
       NextNo - 1    AS GapEnd
FROM (
  SELECT InvoiceNo,
         LEAD(InvoiceNo) OVER (ORDER BY InvoiceNo) AS NextNo
  FROM Invoices
) AS x
WHERE NextNo - InvoiceNo > 1
ORDER BY GapStart;

-- EXPECTED OUTPUT (derived on SQLite):
-- GapStart | GapEnd
-- 4        | 6
-- 9        | 9
-- 11       | 14

-- Results derived from equivalent queries on SQLite; not executed on SQL Server.
-- LEAD needs SQL Server 2012+. Gaps before the first or after the last number are not reported.
```

In a perfectly consecutive run both the value and the row number go up by 1, so their difference stays the same; when a gap appears the value jumps but the row number does not, so the difference changes and a new group starts. LEAD looks at the next value in sorted order, and a difference above 1 means numbers are missing in between.
हिंदी: लगातार run में value और row number दोनों +1 बढ़ते हैं, इसलिए फर्क same रहता है। Gap आते ही फर्क बदल जाता है = नया group।

## [Q050. PIVOT and UNPIVOT](../../sqlserver-practice/03-joins-subqueries-cte/050-pivot-and-unpivot.md)

**Q.**

`Sales(Product, Quarter, Amount)` is in long format. Turn it into one row per product with columns Q1..Q4 (PIVOT), then turn a wide quarterly table back into rows (UNPIVOT). Show the portable conditional-aggregation alternative and how to pivot with a dynamic list of columns.

**A.**

```sql
-- ============================================
-- SETUP
-- ============================================

CREATE TABLE Sales (
  Product VARCHAR(50) NOT NULL,
  Quarter CHAR(2)     NOT NULL,
  Amount  INT         NOT NULL
);

INSERT INTO Sales (Product, Quarter, Amount) VALUES
  ('Laptop', 'Q1', 100), ('Laptop', 'Q1', 50),   -- two Q1 rows: PIVOT aggregates them
  ('Laptop', 'Q2', 150), ('Laptop', 'Q3', 120),
  ('Mouse',  'Q1',  20), ('Mouse',  'Q2',  25), ('Mouse', 'Q4', 30);

-- ============================================
-- PIVOT
-- ============================================
SELECT Product, [Q1], [Q2], [Q3], [Q4]
FROM (SELECT Product, Quarter, Amount FROM Sales) AS src
PIVOT (
  SUM(Amount) FOR Quarter IN ([Q1], [Q2], [Q3], [Q4])
) AS p
ORDER BY Product;

-- EXPECTED OUTPUT (derived from the equivalent CASE-based query on SQLite; not executed on SQL Server):
-- Product | Q1  | Q2  | Q3   | Q4
-- Laptop  | 150 | 150 | 120  | NULL
-- Mouse   | 20  | 25  | NULL | 30

-- ============================================
-- UNPIVOT (wide table -> rows)
-- ============================================
CREATE TABLE SalesWide (Product VARCHAR(50), Q1 INT NULL, Q2 INT NULL, Q3 INT NULL, Q4 INT NULL);
INSERT INTO SalesWide VALUES ('Laptop', 150, 150, 120, NULL), ('Mouse', 20, 25, NULL, 30);

SELECT Product, Quarter, Amount
FROM SalesWide
UNPIVOT (Amount FOR Quarter IN (Q1, Q2, Q3, Q4)) AS u
ORDER BY Product, Quarter;

-- EXPECTED OUTPUT (derived from an equivalent UNION ALL query on SQLite; NULLs are dropped):
-- Product | Quarter | Amount
-- Laptop  | Q1      | 150
-- Laptop  | Q2      | 150
-- Laptop  | Q3      | 120
-- Mouse   | Q1      | 20
-- Mouse   | Q2      | 25
-- Mouse   | Q4      | 30

-- ============================================
-- DYNAMIC PIVOT (column list not known at design time)
-- ============================================
DECLARE @cols NVARCHAR(MAX), @sql NVARCHAR(MAX);

SELECT @cols = STRING_AGG(QUOTENAME(Quarter), ',') WITHIN GROUP (ORDER BY Quarter)   -- 2017+
FROM (SELECT DISTINCT Quarter FROM Sales) AS q;

SET @sql = N'SELECT Product, ' + @cols + N'
FROM (SELECT Product, Quarter, Amount FROM Sales) AS src
PIVOT (SUM(Amount) FOR Quarter IN (' + @cols + N')) AS p
ORDER BY Product;';

EXEC sys.sp_executesql @sql;
-- QUOTENAME protects against injection through the column values. Not executed on SQL Server here.
```

PIVOT groups by every column not named in the aggregate or in `FOR`, applies the aggregate per listed value and puts each result in its own column (missing combinations become NULL). UNPIVOT generates one row per listed column and removes NULL values. Dynamic SQL is needed because the IN list must be static text at parse time.
हिंदी: PIVOT बाकी सब columns पर GROUP BY करता है और listed values को columns बनाता है। IN list static होती है, इसलिए dynamic columns के लिए dynamic SQL चाहिए।

## [Q051. Hierarchies with hierarchyid](../../sqlserver-practice/03-joins-subqueries-cte/051-hierarchies-with-hierarchyid.md)

**Q.**

Store an org chart with the `hierarchyid` data type instead of a ManagerId column. Insert the root and children, list the whole tree with its level and path, find all descendants of a manager, and explain when hierarchyid is better or worse than a ManagerId + recursive CTE.

**A.** NOTE: hierarchyid cannot be run on SQLite, MySQL or PGlite. Nothing below was executed on SQL Server; behaviour is per Microsoft docs, and the outputs are only the paths implied by the values inserted.

```sql
-- ============================================
-- SETUP
-- ============================================

CREATE TABLE OrgNodes (
  NodeId   HIERARCHYID   NOT NULL PRIMARY KEY,
  Name     VARCHAR(100)  NOT NULL,
  Title    VARCHAR(50)   NOT NULL,
  Lvl      AS NodeId.GetLevel()          -- computed column, handy for a breadth-first index
);

-- Root
INSERT INTO OrgNodes (NodeId, Name, Title)
VALUES (hierarchyid::GetRoot(), 'Meera', 'CEO');            -- path '/'

-- Children: use explicit paths (simple and deterministic for a demo)
INSERT INTO OrgNodes (NodeId, Name, Title) VALUES
  (hierarchyid::Parse('/1/'),   'Rohan',  'CTO'),
  (hierarchyid::Parse('/2/'),   'Anita',  'CFO'),
  (hierarchyid::Parse('/1/1/'), 'Vikram', 'Eng Manager'),
  (hierarchyid::Parse('/1/2/'), 'Sneha',  'Eng Manager'),
  (hierarchyid::Parse('/1/1/1/'), 'Arjun', 'Developer');

-- Adding a new child under a given parent without hard-coding the number:
DECLARE @parent HIERARCHYID = hierarchyid::Parse('/1/1/');
DECLARE @lastChild HIERARCHYID;

BEGIN TRANSACTION;
  SELECT @lastChild = MAX(NodeId)
  FROM OrgNodes WITH (UPDLOCK, HOLDLOCK)        -- serialize concurrent inserts under the same parent
  WHERE NodeId.GetAncestor(1) = @parent;

  INSERT INTO OrgNodes (NodeId, Name, Title)
  VALUES (@parent.GetDescendant(@lastChild, NULL), 'Pooja', 'Developer');   -- becomes /1/1/2/
COMMIT TRANSACTION;

-- ============================================
-- WHOLE TREE WITH LEVEL AND PATH
-- ============================================
SELECT NodeId.ToString() AS Path, NodeId.GetLevel() AS Lvl, Name, Title
FROM OrgNodes
ORDER BY NodeId;                                  -- sorts in depth-first order

-- EXPECTED OUTPUT (paths and levels follow from the inserted values; not executed on SQL Server):
-- Path     | Lvl | Name   | Title
-- /        | 0   | Meera  | CEO
-- /1/      | 1   | Rohan  | CTO
-- /1/1/    | 2   | Vikram | Eng Manager
-- /1/1/1/  | 3   | Arjun  | Developer
-- /1/1/2/  | 3   | Pooja  | Developer
-- /1/2/    | 2   | Sneha  | Eng Manager
-- /2/      | 1   | Anita  | CFO

-- ============================================
-- ALL DESCENDANTS OF ROHAN (/1/)
-- ============================================
DECLARE @rohan HIERARCHYID = hierarchyid::Parse('/1/');

SELECT Name, NodeId.ToString() AS Path
FROM OrgNodes
WHERE NodeId.IsDescendantOf(@rohan) = 1
  AND NodeId <> @rohan                            -- IsDescendantOf returns 1 for the node itself
ORDER BY NodeId;
-- Expected rows: Vikram, Arjun, Pooja, Sneha (everything under /1/ except Rohan).
```

hierarchyid encodes the full path in the key, so "all descendants" is a range on the clustered key (depth-first order) instead of a recursive join per level. `GetDescendant(a, b)` generates a new child value between two siblings, and `IsDescendantOf` tests path containment. The cost: moving a subtree means rewriting every path below it (`GetReparentedValue`).
हिंदी: Path key में ही है, इसलिए descendants = एक range scan, recursion नहीं। Subtree move करना महंगा है क्योंकि नीचे के सारे paths बदलते हैं।

## [Q052. Join Order and Join Hints](../../sqlserver-practice/03-joins-subqueries-cte/052-join-order-and-join-hints.md)

**Q.**

Does the order in which you write tables in a `FROM` clause change the SQL Server execution? Explain the three physical join algorithms (nested loops, hash, merge), show how to force one with a join hint or `OPTION (FORCE ORDER)`, and say when you should NOT do it.

**A.** NOTE: execution plans, join algorithms and hint behaviour cannot be run without SQL Server. This file does not show plan output. Only the logical result was checked on SQLite (hints never change the logical result, only how it is computed).

```sql
-- ============================================
-- SETUP
-- ============================================

CREATE TABLE Customers (CustomerId INT PRIMARY KEY, Name VARCHAR(100) NOT NULL);
CREATE TABLE Orders (
  OrderId    INT PRIMARY KEY,
  CustomerId INT NOT NULL REFERENCES Customers(CustomerId),
  Total      DECIMAL(10,2) NOT NULL
);
CREATE INDEX IX_Orders_CustomerId ON Orders (CustomerId) INCLUDE (Total);

INSERT INTO Customers (CustomerId, Name) VALUES (1, 'Asha'), (2, 'Bhavna'), (3, 'Chetan');
INSERT INTO Orders (OrderId, CustomerId, Total) VALUES (10, 1, 500), (11, 1, 300), (12, 2, 700);

-- ============================================
-- THE LOGICAL QUERY (optimizer chooses order + algorithm)
-- ============================================
SELECT c.Name, SUM(o.Total) AS TotalSpent
FROM Customers AS c
INNER JOIN Orders AS o ON o.CustomerId = c.CustomerId
GROUP BY c.Name
ORDER BY c.Name;

-- EXPECTED OUTPUT (derived on SQLite; same logical result whatever the physical join):
-- Name   | TotalSpent
-- Asha   | 800
-- Bhavna | 700

-- ============================================
-- FORCING AN ALGORITHM (for diagnosis; not executed on SQL Server)
-- ============================================

-- Per-join hint (also forces the join ORDER for the whole query):
SELECT c.Name, o.OrderId
FROM Customers AS c
INNER HASH JOIN Orders AS o ON o.CustomerId = c.CustomerId;    -- HASH | LOOP | MERGE

-- Query-level hints:
SELECT c.Name, o.OrderId
FROM Customers AS c
INNER JOIN Orders AS o ON o.CustomerId = c.CustomerId
OPTION (HASH JOIN);                  -- allow only hash joins in this query

SELECT c.Name, o.OrderId
FROM Orders AS o
INNER JOIN Customers AS c ON c.CustomerId = o.CustomerId
OPTION (FORCE ORDER);                -- join tables in the order written: Orders first

-- Rule of thumb (per Microsoft docs):
--  Nested loops : small outer input + index seek on the inner. Good for selective OLTP lookups.
--  Merge join   : both inputs sorted on the join key (e.g. indexes). Efficient for large sorted sets.
--  Hash join    : large, unsorted, un-indexed inputs. Needs memory (a memory grant) and can spill to tempdb.
```

The optimizer estimates row counts from statistics and costs different join orders and algorithms; with INNER JOINs the written order is only a starting point. A join hint removes that freedom (and as a side effect fixes the order), so it can only be as good as the data that existed when you chose it. Wrong estimates (stale statistics, skew, parameter sniffing) are the usual real cause of a bad join choice.
हिंदी: Optimizer statistics से cost निकाल कर order और algorithm चुनता है। Hint यह आज़ादी छीन लेता है। असली वजह अक्सर पुराने statistics या गलत estimates होती है।

## [Q053. Anti-Joins — NOT EXISTS vs LEFT JOIN IS NULL vs the NOT IN Trap](../../sqlserver-practice/03-joins-subqueries-cte/053-anti-joins-not-exists-left-join-not-in-trap.md)

**Q.**

Find customers who have never placed an order. `Orders.CustomerId` is nullable and one order has a NULL customer (guest checkout). Show the three ways to write an anti-join and explain why `NOT IN` silently returns nothing.

**A.**

```sql
-- ============================================
-- SETUP
-- ============================================

CREATE TABLE Customers (CustomerId INT PRIMARY KEY, Name VARCHAR(100) NOT NULL);
CREATE TABLE Orders    (OrderId INT PRIMARY KEY, CustomerId INT NULL);   -- NULL = guest order

INSERT INTO Customers (CustomerId, Name) VALUES
  (1, 'Asha'), (2, 'Bhavna'), (3, 'Chetan'), (4, 'Divya');

INSERT INTO Orders (OrderId, CustomerId) VALUES
  (10, 1), (11, 1), (12, 2), (13, NULL);      -- guest order with NULL customer

-- ============================================
-- 1) NOT EXISTS  (recommended)
-- ============================================
SELECT c.Name
FROM Customers AS c
WHERE NOT EXISTS (SELECT 1 FROM Orders AS o WHERE o.CustomerId = c.CustomerId)
ORDER BY c.Name;
-- EXPECTED OUTPUT (derived on SQLite): Chetan, Divya

-- ============================================
-- 2) LEFT JOIN ... IS NULL
-- ============================================
SELECT c.Name
FROM Customers AS c
LEFT JOIN Orders AS o ON o.CustomerId = c.CustomerId
WHERE o.OrderId IS NULL            -- test a NOT NULL column of the right table (the PK)
ORDER BY c.Name;
-- EXPECTED OUTPUT (derived on SQLite): Chetan, Divya

-- ============================================
-- 3) NOT IN  (the trap)
-- ============================================
SELECT Name
FROM Customers
WHERE CustomerId NOT IN (SELECT CustomerId FROM Orders);
-- EXPECTED OUTPUT (derived on SQLite, three-valued logic is standard SQL): ZERO ROWS
-- Why: 3 NOT IN (1, 1, 2, NULL)  ->  3<>1 AND 3<>1 AND 3<>2 AND 3<>NULL  ->  ... AND UNKNOWN  -> UNKNOWN -> row rejected

-- Fixed NOT IN: remove NULLs from the subquery
SELECT Name
FROM Customers
WHERE CustomerId NOT IN (SELECT CustomerId FROM Orders WHERE CustomerId IS NOT NULL)
ORDER BY Name;
-- EXPECTED OUTPUT (derived on SQLite): Chetan, Divya

-- Results derived from equivalent queries on SQLite; not executed on SQL Server.
-- Execution plans for these in SQL Server are often identical (anti semi join) when the columns
-- are NOT NULL; with nullable columns NOT IN needs extra NULL-handling work. No plan output is claimed here.
```

`NOT EXISTS` only asks "is there a matching row?" and never compares against NULL, so NULLs in Orders cannot poison it. `LEFT JOIN` keeps every customer and fills the right side with NULLs when nothing matches, so `OrderId IS NULL` identifies the non-matches. `NOT IN` expands to a chain of `<>` comparisons joined by AND; one UNKNOWN makes the whole chain UNKNOWN.
हिंदी: NOT EXISTS सिर्फ "match है या नहीं" देखता है, NULL से फर्क नहीं पड़ता। NOT IN एक `<>` की chain है — एक UNKNOWN आया तो पूरी chain UNKNOWN।

## [Q054. Date-Range Overlap Queries](../../sqlserver-practice/03-joins-subqueries-cte/054-date-range-overlap-queries.md)

**Q.**

`Bookings(BookingId, RoomId, StartDate, EndDate)` stores hotel bookings where the end date is the checkout day (a booking ending 5-Mar and another starting 5-Mar do NOT clash). (a) Find existing bookings that overlap each other, (b) check whether a new request can be accepted, (c) prevent double booking safely from a stored procedure.

**A.**

```sql
-- ============================================
-- SETUP
-- ============================================

CREATE TABLE Bookings (
  BookingId INT PRIMARY KEY,
  RoomId    INT  NOT NULL,
  StartDate DATE NOT NULL,      -- check-in
  EndDate   DATE NOT NULL,      -- check-out (exclusive: the room is free again that day)
  CONSTRAINT CK_Bookings_Dates CHECK (EndDate > StartDate)
);

INSERT INTO Bookings (BookingId, RoomId, StartDate, EndDate) VALUES
  (1, 101, '2024-03-01', '2024-03-05'),
  (2, 101, '2024-03-05', '2024-03-08'),   -- starts the day booking 1 ends: NOT a clash
  (3, 101, '2024-03-07', '2024-03-10'),   -- overlaps booking 2
  (4, 102, '2024-03-01', '2024-03-04'),
  (5, 102, '2024-03-10', '2024-03-12');

-- ============================================
-- (a) EXISTING OVERLAPS (each pair once)
-- ============================================
SELECT a.BookingId AS BookingA, b.BookingId AS BookingB, a.RoomId
FROM Bookings AS a
INNER JOIN Bookings AS b
  ON  a.RoomId    = b.RoomId
  AND a.BookingId < b.BookingId         -- removes self-pairs and mirrored pairs
  AND a.StartDate < b.EndDate
  AND a.EndDate   > b.StartDate
ORDER BY a.BookingId, b.BookingId;

-- EXPECTED OUTPUT (derived on SQLite):
-- BookingA | BookingB | RoomId
-- 2        | 3        | 101

-- ============================================
-- (b) CAN A NEW REQUEST BE ACCEPTED?
-- ============================================
DECLARE @RoomId INT = 101, @NewStart DATE = '2024-03-10', @NewEnd DATE = '2024-03-12';

SELECT CASE WHEN EXISTS (
         SELECT 1 FROM Bookings
         WHERE RoomId = @RoomId AND StartDate < @NewEnd AND EndDate > @NewStart)
       THEN 'CONFLICT' ELSE 'FREE' END AS Result;
-- Room 101, 10-Mar to 12-Mar: booking 3 ends 10-Mar, so no clash.
-- EXPECTED OUTPUT (derived by running the same predicate on SQLite, 0 matching rows): FREE
-- Try @NewStart = '2024-03-08', @NewEnd = '2024-03-09' instead: it overlaps booking 3
-- (07-Mar..10-Mar), SQLite matched 1 row -> CONFLICT.

-- ============================================
-- (c) SAFE INSERT FROM A PROCEDURE (race-condition aware)
-- ============================================
GO
CREATE PROCEDURE dbo.usp_BookRoom
  @RoomId INT, @StartDate DATE, @EndDate DATE
AS
BEGIN
  SET NOCOUNT ON;
  SET XACT_ABORT ON;

  BEGIN TRANSACTION;

  IF EXISTS (SELECT 1 FROM dbo.Bookings WITH (UPDLOCK, HOLDLOCK)   -- range lock: blocks concurrent inserts for the same room
             WHERE RoomId = @RoomId AND StartDate < @EndDate AND EndDate > @StartDate)
  BEGIN
    ROLLBACK TRANSACTION;
    THROW 50001, 'Room is already booked for that period.', 1;      -- custom error number >= 50000
  END;

  INSERT INTO dbo.Bookings (BookingId, RoomId, StartDate, EndDate)
  SELECT ISNULL(MAX(BookingId), 0) + 1, @RoomId, @StartDate, @EndDate FROM dbo.Bookings;   -- demo only: use IDENTITY/SEQUENCE in real tables

  COMMIT TRANSACTION;
END;
GO

EXEC dbo.usp_BookRoom @RoomId = 102, @StartDate = '2024-03-04', @EndDate = '2024-03-09';
-- The procedure is not executed on SQL Server here; locking behaviour is per Microsoft docs.
-- The conflict predicate itself was verified on SQLite.
```

Two half-open ranges [s1, e1) and [s2, e2) are disjoint only if one ends before or when the other starts: `e1 <= s2 OR e2 <= s1`. Negating that gives `s1 < e2 AND e1 > s2`, which covers every overlap case including one range completely inside the other. The strict `<` / `>` makes "ends the day the next one starts" a non-overlap.
हिंदी: Disjoint होने की शर्त `e1 <= s2 OR e2 <= s1` है; उसका उल्टा = overlap। Strict `<`/`>` से checkout वाले दिन की नई booking clash नहीं मानी जाती।

## [Q055. Consecutive Login Days](../../sqlserver-practice/03-joins-subqueries-cte/055-consecutive-login-days.md)

**Q.**

`Logins(UserId, LoginDate)` may contain several logins on one day. For every user, list each streak of consecutive days (start, end, length) and then return each user's longest streak. Optionally: users with a streak of at least 3 days.

**A.**

```sql
-- ============================================
-- SETUP
-- ============================================

CREATE TABLE Logins (
  UserId    INT  NOT NULL,
  LoginDate DATE NOT NULL
);

INSERT INTO Logins (UserId, LoginDate) VALUES
  (1, '2024-05-01'), (1, '2024-05-02'), (1, '2024-05-03'),
  (1, '2024-05-05'), (1, '2024-05-06'), (1, '2024-05-06'),   -- two logins on 6-May
  (2, '2024-05-01'), (2, '2024-05-03'), (2, '2024-05-04');

-- ============================================
-- ALL STREAKS PER USER
-- ============================================
WITH Days AS (
  SELECT DISTINCT UserId, LoginDate FROM Logins          -- 1 row per user per day
),
Numbered AS (
  SELECT UserId, LoginDate,
         DATEADD(DAY, -ROW_NUMBER() OVER (PARTITION BY UserId ORDER BY LoginDate), LoginDate) AS Anchor
  FROM Days
)
SELECT UserId,
       MIN(LoginDate) AS StreakStart,
       MAX(LoginDate) AS StreakEnd,
       COUNT(*)       AS Days
FROM Numbered
GROUP BY UserId, Anchor
ORDER BY UserId, StreakStart;

-- EXPECTED OUTPUT (derived on SQLite using date(LoginDate, '-N day') in place of DATEADD):
-- UserId | StreakStart | StreakEnd  | Days
-- 1      | 2024-05-01  | 2024-05-03 | 3
-- 1      | 2024-05-05  | 2024-05-06 | 2
-- 2      | 2024-05-01  | 2024-05-01 | 1
-- 2      | 2024-05-03  | 2024-05-04 | 2

-- ============================================
-- LONGEST STREAK PER USER
-- ============================================
WITH Days AS (
  SELECT DISTINCT UserId, LoginDate FROM Logins
),
Numbered AS (
  SELECT UserId, LoginDate,
         DATEADD(DAY, -ROW_NUMBER() OVER (PARTITION BY UserId ORDER BY LoginDate), LoginDate) AS Anchor
  FROM Days
),
Streaks AS (
  SELECT UserId, Anchor, COUNT(*) AS Days
  FROM Numbered
  GROUP BY UserId, Anchor
)
SELECT UserId, MAX(Days) AS LongestStreak
FROM Streaks
GROUP BY UserId
ORDER BY UserId;

-- EXPECTED OUTPUT (derived on SQLite):
-- UserId | LongestStreak
-- 1      | 3
-- 2      | 2

-- Users with a streak of at least 3 days: add  HAVING COUNT(*) >= 3  to the first query
-- (only user 1 qualifies on this data). Not executed on SQL Server; DATEADD semantics per Microsoft docs.
```

After de-duplicating, each user's distinct dates are numbered 1, 2, 3...; consecutive calendar days move forward by 1 day exactly like the row number, so `date - rn days` stays constant for the whole streak and changes after a missed day. Grouping by (UserId, Anchor) therefore yields one row per streak. DISTINCT matters: two logins on one day would otherwise break the arithmetic.
हिंदी: Distinct दिनों को 1,2,3 गिनो; लगातार दिन भी हर बार +1 बढ़ते हैं, इसलिए `date - rn` constant रहता है। दिन छूटते ही बदल जाता है। पहले DISTINCT ज़रूरी है।
