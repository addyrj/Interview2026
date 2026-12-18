# Window Aggregations Q&A

## Important scenario Q&A

**Q. A running total jumps by several rows at ties. Which clause do you inspect?**

**A.** Inspect window order and frame semantics. Use explicit row framing and stable ordering when business meaning requires one row at a time.

## [Q056. ROW_NUMBER, RANK, DENSE_RANK, NTILE](../../sqlserver-practice/04-window-aggregations/056-row-number-rank-dense-rank-ntile.md)

**Q.**

For a `Students(StudentId, Name, Score)` table show each student's ROW_NUMBER, RANK, DENSE_RANK and NTILE(3) side by side, explain how ties behave, and say which function to use for "top 3", "rank with gaps" and "split into quartiles/thirds".

**A.**

```sql
-- ============================================
-- SETUP
-- ============================================

CREATE TABLE Students (
  StudentId INT PRIMARY KEY,
  Name      VARCHAR(100) NOT NULL,
  Score     INT          NOT NULL
);

INSERT INTO Students (StudentId, Name, Score) VALUES
  (1, 'Asha',   95),
  (2, 'Bhavna', 90),
  (3, 'Chetan', 90),   -- tied with Bhavna
  (4, 'Deepak', 85),
  (5, 'Esha',   80),
  (6, 'Farhan', 80),   -- tied with Esha
  (7, 'Gita',   70);

-- ============================================
-- ALL FOUR SIDE BY SIDE
-- ============================================
SELECT Name, Score,
       ROW_NUMBER() OVER (ORDER BY Score DESC, StudentId) AS RowNum,
       RANK()       OVER (ORDER BY Score DESC)            AS Rnk,
       DENSE_RANK() OVER (ORDER BY Score DESC)            AS DenseRnk,
       NTILE(3)     OVER (ORDER BY Score DESC, StudentId) AS Bucket
FROM Students
ORDER BY Score DESC, StudentId;

-- EXPECTED OUTPUT (derived on SQLite; these window functions behave the same in SQL Server):
-- Name   | Score | RowNum | Rnk | DenseRnk | Bucket
-- Asha   | 95    | 1      | 1   | 1        | 1
-- Bhavna | 90    | 2      | 2   | 2        | 1
-- Chetan | 90    | 3      | 2   | 2        | 1
-- Deepak | 85    | 4      | 4   | 3        | 2
-- Esha   | 80    | 5      | 5   | 4        | 2
-- Farhan | 80    | 6      | 5   | 4        | 3
-- Gita   | 70    | 7      | 7   | 5        | 3

-- NTILE(3) on 7 rows: 7 / 3 = 2 remainder 1, so the first bucket gets the extra row (3, 2, 2).
-- Result derived on SQLite; not executed on SQL Server (documented NTILE behaviour matches).

-- ============================================
-- PER-GROUP RANKING (add PARTITION BY)
-- ============================================
-- ROW_NUMBER() OVER (PARTITION BY Class ORDER BY Score DESC)   -- rank restarts per class
-- (Students has no Class column in this demo; see Q047 for a full per-department example.)
```

Each function numbers the rows after sorting by the OVER clause. ROW_NUMBER never repeats (so you must add a tiebreaker for repeatable results), RANK repeats on ties and then jumps by the tie count (1,2,2,4), DENSE_RANK repeats without jumping (1,2,2,3), and NTILE distributes rows into buckets, giving the extra rows to the first buckets.
हिंदी: ROW_NUMBER कभी repeat नहीं होता (tiebreaker लगाओ)। RANK ties के बाद नंबर छोड़ता है (1,2,2,4), DENSE_RANK नहीं छोड़ता (1,2,2,3)। NTILE बचे हुए rows पहले buckets को देता है।

## [Q057. LAG and LEAD](../../sqlserver-practice/04-window-aggregations/057-lag-and-lead.md)

**Q.**

`MonthlySales` has one row per region per month. For each row show the previous month's revenue, the next month's revenue, the month-over-month change and the % change. Use a default of 0 where there is no earlier row, and make sure the first month of each region does not divide by zero.

**A.**

```sql
-- ============================================
-- SETUP
-- ============================================
CREATE TABLE MonthlySales (
    Region     VARCHAR(10)   NOT NULL,
    MonthStart DATE          NOT NULL,
    Revenue    DECIMAL(10,2) NOT NULL,
    CONSTRAINT PK_MonthlySales PRIMARY KEY (Region, MonthStart)
);

INSERT INTO MonthlySales (Region, MonthStart, Revenue) VALUES
 ('North', '2024-01-01', 1000), ('North', '2024-02-01', 1200),
 ('North', '2024-03-01',  900), ('North', '2024-04-01', 1500),
 ('South', '2024-01-01',  800), ('South', '2024-02-01',  800),
 ('South', '2024-03-01', 1100);

-- ============================================
-- SOLUTION
-- ============================================
SELECT
    Region,
    MonthStart,
    Revenue,
    LAG(Revenue)          OVER (PARTITION BY Region ORDER BY MonthStart) AS PrevRev,
    LEAD(Revenue)         OVER (PARTITION BY Region ORDER BY MonthStart) AS NextRev,
    LAG(Revenue, 2, 0)    OVER (PARTITION BY Region ORDER BY MonthStart) AS Prev2OrZero,
    Revenue - LAG(Revenue) OVER (PARTITION BY Region ORDER BY MonthStart) AS Diff,
    CAST(100.0 * (Revenue - LAG(Revenue) OVER (PARTITION BY Region ORDER BY MonthStart))
         / NULLIF(LAG(Revenue) OVER (PARTITION BY Region ORDER BY MonthStart), 0)
         AS DECIMAL(6,1)) AS PctChange
FROM MonthlySales
ORDER BY Region, MonthStart;

-- EXPECTED OUTPUT (result derived from equivalent query on PostgreSQL (PGlite); not executed on SQL Server):
-- Region | MonthStart | Revenue | PrevRev | NextRev | Prev2OrZero | Diff    | PctChange
-- North  | 2024-01-01 | 1000.00 | NULL    | 1200.00 | 0.00        | NULL    | NULL
-- North  | 2024-02-01 | 1200.00 | 1000.00 |  900.00 | 0.00        |  200.00 |  20.0
-- North  | 2024-03-01 |  900.00 | 1200.00 | 1500.00 | 1000.00     | -300.00 | -25.0
-- North  | 2024-04-01 | 1500.00 |  900.00 | NULL    | 1200.00     |  600.00 |  66.7
-- South  | 2024-01-01 |  800.00 | NULL    |  800.00 | 0.00        | NULL    | NULL
-- South  | 2024-02-01 |  800.00 |  800.00 | 1100.00 | 0.00        |    0.00 |   0.0
-- South  | 2024-03-01 | 1100.00 |  800.00 | NULL    | 800.00      |  300.00 |  37.5
-- (PG printed Prev2OrZero as 0; on SQL Server the column keeps the DECIMAL(10,2) type, so 0.00)
```

The window is "rows of the same Region sorted by MonthStart", so LAG/LEAD just move one (or N) rows inside that ordered list, with no self-join. The first row of each partition has no previous row, so LAG returns NULL — NULLIF(prev, 0) also protects the % calculation from divide-by-zero. The third argument is only used for the missing row, not for a NULL stored in the column.
हिंदी: LAG/LEAD self-join की जगह लेते हैं। Default value सिर्फ तब मिलती है जब row exist ही न करे, NULL data पर नहीं।

## [Q058. SUM/AVG OVER with Frames (ROWS vs RANGE)](../../sqlserver-practice/04-window-aggregations/058-sum-avg-over-frames-rows-vs-range.md)

**Q.**

`DailySales` has two sales on 2024-05-02. Compute a running total using `SUM(Amount) OVER (ORDER BY SaleDate)` and explain why the two 2024-05-02 rows show the same total. Then produce a true row-by-row running total and a 2-row moving sum.

**A.**

```sql
-- ============================================
-- SETUP
-- ============================================
CREATE TABLE DailySales (
    SaleId   INT IDENTITY(1,1) PRIMARY KEY,
    SaleDate DATE          NOT NULL,
    Amount   DECIMAL(10,2) NOT NULL
);

SET IDENTITY_INSERT DailySales ON;
INSERT INTO DailySales (SaleId, SaleDate, Amount) VALUES
 (1, '2024-05-01', 100), (2, '2024-05-02', 200), (3, '2024-05-02', 50),
 (4, '2024-05-03', 300), (5, '2024-05-04', 150);
SET IDENTITY_INSERT DailySales OFF;

-- ============================================
-- SOLUTION
-- ============================================
SELECT
    SaleId, SaleDate, Amount,
    SUM(Amount) OVER (ORDER BY SaleDate)                                  AS DefaultRangeTotal,
    SUM(Amount) OVER (ORDER BY SaleDate, SaleId
                      ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW)   AS RowsRunningTotal,
    SUM(Amount) OVER (ORDER BY SaleDate, SaleId
                      ROWS BETWEEN 1 PRECEDING AND CURRENT ROW)           AS Last2RowsSum
FROM DailySales
ORDER BY SaleId;

-- EXPECTED OUTPUT (running totals derived from equivalent query on PostgreSQL (PGlite); Last2RowsSum hand-checked; not executed on SQL Server):
-- SaleId | SaleDate   | Amount | DefaultRangeTotal | RowsRunningTotal | Last2RowsSum
-- 1      | 2024-05-01 | 100.00 | 100.00            | 100.00           | 100.00
-- 2      | 2024-05-02 | 200.00 | 350.00            | 300.00           | 300.00
-- 3      | 2024-05-02 |  50.00 | 350.00            | 350.00           | 250.00
-- 4      | 2024-05-03 | 300.00 | 650.00            | 650.00           | 350.00
-- 5      | 2024-05-04 | 150.00 | 800.00            | 800.00           | 450.00
-- Rows 2 and 3 are peers (same SaleDate) -> RANGE gives both 350.00.
```

RANGE defines the frame by ORDER BY values, so every row with the same SaleDate is a "peer" and enters the frame together. ROWS defines it by physical position; adding SaleId makes the order unique and therefore deterministic. In SQL Server, RANGE only allows UNBOUNDED/CURRENT ROW bounds, while ROWS allows `n PRECEDING / n FOLLOWING`.
हिंदी: RANGE = value के हिसाब से peers साथ, ROWS = गिनती की rows। Unique column ORDER BY में जोड़ो तो result पक्का रहता है।

## [Q059. FIRST_VALUE, LAST_VALUE and the Default Frame Trap](../../sqlserver-practice/04-window-aggregations/059-first-value-last-value-default-frame-trap.md)

**Q.**

For each employee show the top earner of their department and the lowest earner of their department. A first attempt with `LAST_VALUE(EmpName) OVER (PARTITION BY Dept ORDER BY Salary DESC)` returns each employee's own name instead of the lowest earner. Why, and how do you fix it?

**A.**

```sql
-- ============================================
-- SETUP
-- ============================================
CREATE TABLE Employees (
    EmpId   INT PRIMARY KEY,
    EmpName VARCHAR(20) NOT NULL,
    Dept    VARCHAR(20) NOT NULL,
    Salary  INT         NOT NULL
);

INSERT INTO Employees (EmpId, EmpName, Dept, Salary) VALUES
 (1, 'Asha',  'IT',      90000), (2, 'Ravi',  'IT',      70000),
 (3, 'Meena', 'IT',      80000), (4, 'Karan', 'HR',      50000),
 (5, 'Divya', 'HR',      65000), (6, 'Sam',   'Finance', 72000);

-- ============================================
-- SOLUTION
-- ============================================
SELECT
    Dept, EmpName, Salary,
    FIRST_VALUE(EmpName) OVER (PARTITION BY Dept ORDER BY Salary DESC) AS TopEarner,
    LAST_VALUE(EmpName)  OVER (PARTITION BY Dept ORDER BY Salary DESC) AS LastDefaultFrame,   -- the trap
    LAST_VALUE(EmpName)  OVER (PARTITION BY Dept ORDER BY Salary DESC
                               ROWS BETWEEN UNBOUNDED PRECEDING AND UNBOUNDED FOLLOWING) AS LowestEarner
FROM Employees
ORDER BY Dept, Salary DESC;

-- EXPECTED OUTPUT (result derived from equivalent query on PostgreSQL (PGlite); not executed on SQL Server):
-- Dept    | EmpName | Salary | TopEarner | LastDefaultFrame | LowestEarner
-- Finance | Sam     | 72000  | Sam       | Sam              | Sam
-- HR      | Divya   | 65000  | Divya     | Divya            | Karan
-- HR      | Karan   | 50000  | Divya     | Karan            | Karan
-- IT      | Asha    | 90000  | Asha      | Asha             | Ravi
-- IT      | Meena   | 80000  | Asha      | Meena            | Ravi
-- IT      | Ravi    | 70000  | Asha      | Ravi             | Ravi
```

The implicit frame is RANGE BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW, so the "last" row inside the frame is the current row (or its last peer). Writing ROWS BETWEEN UNBOUNDED PRECEDING AND UNBOUNDED FOLLOWING makes the frame the entire partition, so LAST_VALUE sees the real last row. FIRST_VALUE never breaks because the frame always begins at the partition start.
हिंदी: Frame = जितनी rows function को "दिखती" हैं। Whole partition दिखाओ तो LAST_VALUE सही आता है।

## [Q060. PERCENT_RANK, CUME_DIST, PERCENTILE_CONT](../../sqlserver-practice/04-window-aggregations/060-percent-rank-cume-dist-percentile-cont.md)

**Q.**

Given exam scores, show each student's PERCENT_RANK and CUME_DIST, the median score using PERCENTILE_CONT and PERCENTILE_DISC, and the 90th percentile. Explain how the functions differ when there are ties.

**A.**

```sql
-- ============================================
-- SETUP
-- ============================================
CREATE TABLE ExamScores (
    Student VARCHAR(10) NOT NULL PRIMARY KEY,
    Score   INT         NOT NULL
);

INSERT INTO ExamScores (Student, Score) VALUES
 ('Aman', 50), ('Bela', 60), ('Chirag', 60), ('Dev', 80), ('Esha', 95);

-- ============================================
-- SOLUTION (T-SQL: PERCENTILE_* are WINDOW functions -> need OVER, no ORDER BY inside OVER)
-- ============================================
SELECT
    Student, Score,
    PERCENT_RANK() OVER (ORDER BY Score) AS PctRank,
    CUME_DIST()    OVER (ORDER BY Score) AS CumeDist,
    PERCENTILE_CONT(0.5) WITHIN GROUP (ORDER BY Score) OVER () AS MedianCont,
    PERCENTILE_DISC(0.5) WITHIN GROUP (ORDER BY Score) OVER () AS MedianDisc,
    PERCENTILE_CONT(0.9) WITHIN GROUP (ORDER BY Score) OVER () AS P90
FROM ExamScores
ORDER BY Score, Student;

-- EXPECTED OUTPUT (result derived from equivalent query on PostgreSQL (PGlite) using scalar subqueries for the percentiles; not executed on SQL Server):
-- Student | Score | PctRank | CumeDist | MedianCont | MedianDisc | P90
-- Aman    | 50    | 0       | 0.2      | 60         | 60         | 89
-- Bela    | 60    | 0.25    | 0.6      | 60         | 60         | 89
-- Chirag  | 60    | 0.25    | 0.6      | 60         | 60         | 89
-- Dev     | 80    | 0.75    | 0.8      | 60         | 60         | 89
-- Esha    | 95    | 1       | 1        | 60         | 60         | 89
-- (SQL Server returns these as FLOAT; display formatting of trailing digits may differ)
-- P90 by hand: position = 0.9 * (5-1) = 3.6 -> between 80 (index 3) and 95 (index 4): 80 + 0.6*15 = 89
```

Ties share one rank, so Bela and Chirag both get PercentRank (2-1)/(5-1) = 0.25, and CUME_DIST counts both of them (3 of 5 = 0.6). PERCENTILE_CONT finds the fractional position (n-1)*p in the sorted list and interpolates; with an even row count the median would be the average of the two middle rows. In T-SQL the PERCENTILE functions repeat the same value on every row, so use DISTINCT or TOP 1 to collapse it.
हिंदी: Ties को same rank मिलती है। PERCENTILE_CONT बीच की value interpolate करता है, DISC data की असली value देता है।

## [Q061. GROUP BY ROLLUP, CUBE, GROUPING SETS](../../sqlserver-practice/04-window-aggregations/061-group-by-rollup-cube-grouping-sets.md)

**Q.**

From a `Sales` table (Region, Product, Amount) produce, in one query: totals per Region+Product, subtotals per Region, and a grand total. Then show CUBE (every combination) and GROUPING SETS (only the combinations you choose). Label the NULL subtotal rows properly.

**A.**

```sql
-- ============================================
-- SETUP
-- ============================================
CREATE TABLE Sales (
    SaleId  INT IDENTITY(1,1) PRIMARY KEY,
    Region  VARCHAR(10) NOT NULL,
    Product VARCHAR(10) NOT NULL,
    Amount  INT         NOT NULL
);

INSERT INTO Sales (Region, Product, Amount) VALUES
 ('North', 'Laptop', 1000), ('North', 'Laptop', 500), ('North', 'Phone', 300),
 ('South', 'Laptop',  700), ('South', 'Phone',  200), ('South', 'Phone', 100);

-- ============================================
-- SOLUTION 1: ROLLUP with readable labels
-- ============================================
SELECT
    CASE WHEN GROUPING(Region)  = 1 THEN 'ALL REGIONS'  ELSE Region  END AS RegionLabel,
    CASE WHEN GROUPING(Product) = 1 THEN 'ALL PRODUCTS' ELSE Product END AS ProductLabel,
    SUM(Amount) AS Total
FROM Sales
GROUP BY ROLLUP (Region, Product)
ORDER BY GROUPING(Region), Region, GROUPING(Product), Product;

-- EXPECTED OUTPUT (result derived from equivalent query on PostgreSQL (PGlite); not executed on SQL Server):
-- RegionLabel | ProductLabel | Total
-- North       | Laptop       | 1500
-- North       | Phone        | 300
-- North       | ALL PRODUCTS | 1800
-- South       | Laptop       | 700
-- South       | Phone        | 300
-- South       | ALL PRODUCTS | 1000
-- ALL REGIONS | ALL PRODUCTS | 2800

-- ============================================
-- SOLUTION 2: CUBE adds the per-Product subtotals
-- ============================================
SELECT Region, Product, SUM(Amount) AS Total
FROM Sales
GROUP BY CUBE (Region, Product)
ORDER BY GROUPING(Region), Region, GROUPING(Product), Product;

-- EXPECTED OUTPUT (PostgreSQL (PGlite); not executed on SQL Server):
-- North | Laptop | 1500      South | Phone | 300      NULL  | Laptop | 2200
-- North | Phone  | 300       South | NULL  | 1000     NULL  | Phone  | 600
-- North | NULL   | 1800                              NULL  | NULL   | 2800   (9 rows total)

-- ============================================
-- SOLUTION 3: GROUPING SETS — only what you ask for
-- ============================================
SELECT Region, Product, SUM(Amount) AS Total
FROM Sales
GROUP BY GROUPING SETS ((Region), (Product), ());

-- EXPECTED OUTPUT (same engine; row order not guaranteed without ORDER BY):
-- North | NULL   | 1800
-- South | NULL   | 1000
-- NULL  | Laptop | 2200
-- NULL  | Phone  | 600
-- NULL  | NULL   | 2800
```

One scan of the table computes several GROUP BY levels at once; the engine emits a NULL in each column that is "rolled up" in that row. GROUPING(col) returns 1 for those generated NULLs and 0 for real values, so a genuine NULL region is not confused with a subtotal. ROLLUP produces n+1 groupings, CUBE 2^n, and GROUPING SETS exactly the list you give.
हिंदी: एक ही scan में कई levels के totals। GROUPING() = 1 मतलब ये NULL subtotal का है, data का नहीं।

## [Q062. Aggregate Functions with NULL](../../sqlserver-practice/04-window-aggregations/062-aggregate-functions-with-null.md)

**Q.**

`Payments` has some NULL amounts and discounts. Predict the result of COUNT(*), COUNT(col), SUM, AVG, MAX on these columns, SUM over an empty set, and why `SUM(Amount - Discount)` differs from `SUM(Amount) - SUM(Discount)`.

**A.**

```sql
-- ============================================
-- SETUP
-- ============================================
CREATE TABLE Payments (
    PaymentId INT PRIMARY KEY,
    Customer  VARCHAR(10)   NOT NULL,
    Amount    DECIMAL(10,2) NULL,
    Discount  DECIMAL(10,2) NULL
);

INSERT INTO Payments (PaymentId, Customer, Amount, Discount) VALUES
 (1, 'Asha',  100, 10),
 (2, 'Asha',  200, NULL),
 (3, 'Ravi',  300, 20),
 (4, 'Meena', NULL, NULL);

-- ============================================
-- SOLUTION
-- ============================================
SELECT
    COUNT(*)                   AS CntStar,
    COUNT(Amount)              AS CntAmount,
    COUNT(Discount)            AS CntDiscount,
    SUM(Discount)              AS SumDiscount,
    AVG(Amount)                AS AvgAmount,
    AVG(COALESCE(Amount, 0))   AS AvgAmountNullAsZero,
    MAX(Discount)              AS MaxDiscount
FROM Payments;

-- EXPECTED OUTPUT (result derived from equivalent query on PostgreSQL (PGlite); not executed on SQL Server):
-- CntStar | CntAmount | CntDiscount | SumDiscount | AvgAmount | AvgAmountNullAsZero | MaxDiscount
-- 4       | 3         | 2           | 30.00       | 200.00    | 150.00              | 20.00
-- (PostgreSQL printed more decimal places for AVG; SQL Server keeps a DECIMAL result type)
-- T-SQL also raises the informational message: "Warning: Null value is eliminated by an aggregate or other SET operation."

-- Per-group and empty-set behaviour
SELECT Customer, SUM(Discount) AS SumDiscount FROM Payments GROUP BY Customer ORDER BY Customer;
-- Asha | 10.00 ;  Meena | NULL ;  Ravi | 20.00        (Meena has only NULLs -> SUM is NULL, not 0)

SELECT SUM(Discount) AS S, COUNT(Discount) AS C FROM Payments WHERE 1 = 0;
-- S = NULL, C = 0

-- Row-wise vs column-wise arithmetic
SELECT SUM(Amount - Discount) AS SumOfDiff, SUM(Amount) - SUM(Discount) AS DiffOfSums FROM Payments;
-- SumOfDiff = 370.00 (rows 2 and 4 become NULL and vanish), DiffOfSums = 570.00 (600 - 30)

-- NULL in comparisons
SELECT COUNT(*) FROM Payments WHERE Discount <> 10;                       -- 1  (NULL rows are dropped)
SELECT COUNT(*) FROM Payments WHERE Discount <> 10 OR Discount IS NULL;   -- 3
```

NULL means "unknown", so aggregates skip it rather than guess; COUNT(*) is the only form that counts rows regardless of content. Arithmetic with NULL yields NULL (200 - NULL = NULL), so the row-wise subtraction loses whole rows while the column-wise version only skips the NULL cells. The 3-valued logic of `<>` makes NULL rows neither true nor false, so WHERE discards them.
हिंदी: NULL = unknown। 200 - NULL = NULL, इसलिए पूरी row का result गायब हो जाता है। Comparison में भी NULL row बाहर हो जाती है।

## [Q063. STRING_AGG and Ordering](../../sqlserver-practice/04-window-aggregations/063-string-agg-and-ordering.md)

**Q.**

Return one row per department with a comma-separated list of employee names in alphabetical order. Then show how to remove duplicates (STRING_AGG has no DISTINCT) and how to avoid the 8000-byte limit.

**A.**

```sql
-- ============================================
-- SETUP
-- ============================================
CREATE TABLE DeptEmployees (
    RowId   INT IDENTITY(1,1) PRIMARY KEY,
    Dept    VARCHAR(20) NOT NULL,
    EmpName VARCHAR(20) NOT NULL
);

INSERT INTO DeptEmployees (Dept, EmpName) VALUES
 ('IT', 'Ravi'), ('IT', 'Asha'), ('IT', 'Meena'),
 ('HR', 'Karan'), ('HR', 'Divya'), ('IT', 'Asha');   -- Asha appears twice (duplicate)

-- ============================================
-- SOLUTION 1: ordered list per department
-- ============================================
SELECT
    Dept,
    STRING_AGG(EmpName, ', ') WITHIN GROUP (ORDER BY EmpName) AS Names,
    COUNT(*) AS N
FROM DeptEmployees
GROUP BY Dept
ORDER BY Dept;

-- EXPECTED OUTPUT (result derived from equivalent STRING_AGG ... ORDER BY on PostgreSQL (PGlite); not executed on SQL Server):
-- Dept | Names                    | N
-- HR   | Divya, Karan             | 2
-- IT   | Asha, Asha, Meena, Ravi  | 4

-- ============================================
-- SOLUTION 2: DISTINCT names (T-SQL has no STRING_AGG(DISTINCT ...))
-- ============================================
SELECT Dept, STRING_AGG(EmpName, ', ') WITHIN GROUP (ORDER BY EmpName) AS DistinctNames
FROM (SELECT DISTINCT Dept, EmpName FROM DeptEmployees) AS d
GROUP BY Dept
ORDER BY Dept;

-- EXPECTED OUTPUT (PostgreSQL (PGlite) with STRING_AGG(DISTINCT ...); not executed on SQL Server):
-- HR | Divya, Karan
-- IT | Asha, Meena, Ravi

-- ============================================
-- SOLUTION 3: avoid the 8000-byte limit
-- ============================================
SELECT Dept,
       STRING_AGG(CAST(EmpName AS VARCHAR(MAX)), ', ') WITHIN GROUP (ORDER BY EmpName) AS Names
FROM DeptEmployees
GROUP BY Dept;
-- Without the CAST, a VARCHAR/NVARCHAR(n<=8000) input produces a VARCHAR(8000) / NVARCHAR(4000) result;
-- exceeding it raises an error. Behaviour per Microsoft docs; not executed on SQL Server.
```

STRING_AGG is an aggregate, so the GROUP BY collapses each Dept to one row, and WITHIN GROUP (ORDER BY ...) sorts the values before they are glued together. Deduplicating in a derived table first is the standard replacement for DISTINCT. The result type follows the input type, which is why casting to VARCHAR(MAX) removes the length cap.
हिंदी: Duplicate हटाने के लिए पहले DISTINCT subquery, फिर STRING_AGG। लम्बी list के लिए VARCHAR(MAX) cast करो।

## [Q064. Median Calculation](../../sqlserver-practice/04-window-aggregations/064-median-calculation.md)

**Q.**

Find the median salary per department. Departments have an odd (Finance: 1) and even (IT, HR: 4) number of employees, so the median must average the two middle rows when the count is even. Show two ways: PERCENTILE_CONT and a ROW_NUMBER approach that works everywhere.

**A.**

```sql
-- ============================================
-- SETUP
-- ============================================
CREATE TABLE Employees (
    EmpId   INT PRIMARY KEY,
    EmpName VARCHAR(20) NOT NULL,
    Dept    VARCHAR(20) NOT NULL,
    Salary  INT         NOT NULL
);

INSERT INTO Employees (EmpId, EmpName, Dept, Salary) VALUES
 (1, 'Asha',  'IT',      90000), (2, 'Ravi',  'IT',      70000),
 (3, 'Meena', 'IT',      80000), (7, 'Tara',  'IT',      60000),
 (4, 'Karan', 'HR',      50000), (5, 'Divya', 'HR',      65000),
 (8, 'Neel',  'HR',      58000), (9, 'Isha',  'HR',      61000),
 (6, 'Sam',   'Finance', 72000);

-- ============================================
-- SOLUTION 1: PERCENTILE_CONT (window form, then DISTINCT to get one row per Dept)
-- ============================================
SELECT DISTINCT
    Dept,
    PERCENTILE_CONT(0.5) WITHIN GROUP (ORDER BY Salary) OVER (PARTITION BY Dept) AS MedianSalary
FROM Employees
ORDER BY Dept;

-- ============================================
-- SOLUTION 2: ROW_NUMBER + COUNT (portable)
-- ============================================
WITH Ranked AS (
    SELECT Dept, Salary,
           ROW_NUMBER() OVER (PARTITION BY Dept ORDER BY Salary) AS rn,
           COUNT(*)     OVER (PARTITION BY Dept)                 AS cnt
    FROM Employees
)
SELECT Dept, CAST(AVG(Salary * 1.0) AS DECIMAL(10,1)) AS MedianSalary
FROM Ranked
WHERE rn IN ((cnt + 1) / 2, (cnt + 2) / 2)    -- integer division: odd cnt -> same row twice, even cnt -> two middle rows
GROUP BY Dept
ORDER BY Dept;

-- EXPECTED OUTPUT (result derived from equivalent queries on PostgreSQL (PGlite); Solution 1 is not executed on SQL Server):
-- Dept    | MedianSalary
-- Finance | 72000.0
-- HR      | 59500.0       -- sorted 50000, 58000, 61000, 65000 -> (58000 + 61000) / 2
-- IT      | 75000.0       -- sorted 60000, 70000, 80000, 90000 -> (70000 + 80000) / 2
-- (Solution 1 returns the value as FLOAT: 72000, 59500, 75000)
-- Note the AVG salary of HR is 58500, so mean != median.
```

PERCENTILE_CONT(0.5) interpolates at position 0.5*(n-1) in the sorted partition, which is exactly the median for both odd and even counts. In the manual method `(cnt+1)/2` and `(cnt+2)/2` use integer division to pick one row when cnt is odd (e.g. 3 -> 2 and 2) and the two middle rows when cnt is even (e.g. 4 -> 2 and 3), and AVG merges them. DISTINCT is needed because the window form returns the median on every row.
हिंदी: Odd count पर बीच की एक row, even पर दो rows का average। Integer division (cnt+1)/2 और (cnt+2)/2 यही काम करता है।

## [Q065. Moving Average and Year-over-Year Growth](../../sqlserver-practice/04-window-aggregations/065-moving-average-and-year-over-year-growth.md)

**Q.**

`QuarterlyRevenue` has 8 quarters. Return a 3-quarter moving average (fewer rows at the start are fine, but show how many rows were averaged) and the year-over-year % growth versus the same quarter of the previous year.

**A.**

```sql
-- ============================================
-- SETUP
-- ============================================
CREATE TABLE QuarterlyRevenue (
    Yr      INT NOT NULL,
    Qtr     INT NOT NULL CHECK (Qtr BETWEEN 1 AND 4),
    Revenue INT NOT NULL,
    CONSTRAINT PK_QuarterlyRevenue PRIMARY KEY (Yr, Qtr)
);

INSERT INTO QuarterlyRevenue (Yr, Qtr, Revenue) VALUES
 (2023, 1, 100), (2023, 2, 120), (2023, 3,  90), (2023, 4, 150),
 (2024, 1, 110), (2024, 2, 150), (2024, 3,  99), (2024, 4, 180);

-- ============================================
-- SOLUTION
-- ============================================
SELECT
    Yr, Qtr, Revenue,
    CAST(AVG(Revenue * 1.0) OVER (ORDER BY Yr, Qtr
                                  ROWS BETWEEN 2 PRECEDING AND CURRENT ROW) AS DECIMAL(10,2)) AS MovingAvg3Q,
    COUNT(*) OVER (ORDER BY Yr, Qtr
                   ROWS BETWEEN 2 PRECEDING AND CURRENT ROW)                                   AS RowsInWindow,
    LAG(Revenue, 4) OVER (ORDER BY Yr, Qtr)                                                    AS SameQtrLastYear,
    CAST(100.0 * (Revenue - LAG(Revenue, 4) OVER (ORDER BY Yr, Qtr))
         / NULLIF(LAG(Revenue, 4) OVER (ORDER BY Yr, Qtr), 0) AS DECIMAL(6,1))                 AS YoYPct
FROM QuarterlyRevenue
ORDER BY Yr, Qtr;

-- EXPECTED OUTPUT (result derived from equivalent query on PostgreSQL (PGlite); not executed on SQL Server):
-- Yr   | Qtr | Revenue | MovingAvg3Q | RowsInWindow | SameQtrLastYear | YoYPct
-- 2023 | 1   | 100     | 100.00      | 1            | NULL            | NULL
-- 2023 | 2   | 120     | 110.00      | 2            | NULL            | NULL
-- 2023 | 3   |  90     | 103.33      | 3            | NULL            | NULL
-- 2023 | 4   | 150     | 120.00      | 3            | NULL            | NULL
-- 2024 | 1   | 110     | 116.67      | 3            | 100             | 10.0
-- 2024 | 2   | 150     | 136.67      | 3            | 120             | 25.0
-- 2024 | 3   |  99     | 119.67      | 3            | 90              | 10.0
-- 2024 | 4   | 180     | 143.00      | 3            | 150             | 20.0
```

The ROWS frame slides over the current row and the two before it, so the average uses up to three quarters; COUNT over the same frame exposes the partial windows at the start. LAG(Revenue, 4) jumps four quarterly rows back, which is the same quarter last year as long as the series has no missing quarters. Multiplying by 1.0 forces decimal math so AVG and the % are not truncated as integers.
हिंदी: ROWS frame = मौजूदा row + पिछली 2 rows। LAG(.., 4) = पिछले साल की वही quarter। 1.0 से गुणा करो वरना integer division।

## [Q066. Deduplicate with ROW_NUMBER](../../sqlserver-practice/04-window-aggregations/066-deduplicate-with-row-number.md)

**Q.**

`Customers` contains duplicate rows for the same email (the same person signed up three times). Keep only the most recent record per email and delete the others. First show which rows would be removed, then delete them and report what was deleted.

**A.**

```sql
-- ============================================
-- SETUP
-- ============================================
CREATE TABLE Customers (
    CustomerId INT PRIMARY KEY,
    Email      VARCHAR(50) NOT NULL,
    FullName   VARCHAR(30) NOT NULL,
    CreatedAt  DATE        NOT NULL
);

INSERT INTO Customers (CustomerId, Email, FullName, CreatedAt) VALUES
 (1, 'asha@x.com',  'Asha',       '2024-01-01'),
 (2, 'ravi@x.com',  'Ravi',       '2024-01-02'),
 (3, 'asha@x.com',  'Asha K',     '2024-02-01'),
 (4, 'asha@x.com',  'Asha Kumar', '2024-03-01'),
 (5, 'meena@x.com', 'Meena',      '2024-01-05');

-- ============================================
-- STEP 1: PREVIEW (always look before you delete)
-- ============================================
WITH Dups AS (
    SELECT CustomerId, Email, FullName,
           ROW_NUMBER() OVER (PARTITION BY LOWER(Email)
                              ORDER BY CreatedAt DESC, CustomerId DESC) AS rn
    FROM Customers
)
SELECT CustomerId, Email, FullName, rn FROM Dups ORDER BY Email, rn;

-- EXPECTED OUTPUT (result derived from equivalent query on PostgreSQL (PGlite); not executed on SQL Server):
-- CustomerId | Email       | FullName   | rn
-- 4          | asha@x.com  | Asha Kumar | 1     <- keep
-- 3          | asha@x.com  | Asha K     | 2     <- delete
-- 1          | asha@x.com  | Asha       | 3     <- delete
-- 5          | meena@x.com | Meena      | 1
-- 2          | ravi@x.com  | Ravi       | 1

-- ============================================
-- STEP 2: DELETE through the CTE, report with OUTPUT
-- ============================================
BEGIN TRANSACTION;

WITH Dups AS (
    SELECT CustomerId,
           ROW_NUMBER() OVER (PARTITION BY LOWER(Email)
                              ORDER BY CreatedAt DESC, CustomerId DESC) AS rn
    FROM Customers
)
DELETE FROM Dups
OUTPUT deleted.CustomerId, deleted.Email
WHERE rn > 1;

-- Check the OUTPUT / row count, then COMMIT TRANSACTION; (or ROLLBACK TRANSACTION;)

-- EXPECTED: OUTPUT lists CustomerId 3 and 1; 2 rows affected; rows 2, 4, 5 remain.
-- Delete result derived from an equivalent DELETE ... WHERE id IN (...) RETURNING on PostgreSQL (PGlite);
-- the DELETE-through-CTE and OUTPUT clause are not executed on SQL Server; behaviour per Microsoft docs.
```

PARTITION BY puts each email in its own numbered list; ORDER BY decides who gets rn = 1 (newest CreatedAt, CustomerId as tiebreaker), so everything else is a duplicate. A CTE over a single table is updatable, so DELETE FROM Dups removes the underlying rows. Wrapping it in a transaction with OUTPUT gives an audit trail and a chance to roll back.
हिंदी: ORDER BY तय करता है कौन रहेगा (rn=1)। CTE पर सीधे DELETE चलता है, और OUTPUT से पता चलता है क्या हटा।

## [Q067. Top-N per Group with Window Functions](../../sqlserver-practice/04-window-aggregations/067-top-n-per-group-with-window-functions.md)

**Q.**

From `Orders`, return each customer's top 2 orders by amount, then: (a) behave correctly when amounts tie, (b) return the latest order per customer (1 row per group), and (c) write the CROSS APPLY version.

**A.**

```sql
-- ============================================
-- SETUP
-- ============================================
CREATE TABLE Orders (
    OrderId    INT PRIMARY KEY,
    CustomerId INT           NOT NULL,
    Amount     DECIMAL(10,2) NOT NULL,
    OrderDate  DATE          NOT NULL
);

INSERT INTO Orders (OrderId, CustomerId, Amount, OrderDate) VALUES
 (1, 101, 500, '2024-01-10'), (2, 101, 900, '2024-02-10'),
 (3, 101, 900, '2024-03-10'), (4, 101, 200, '2024-04-10'),
 (5, 102, 300, '2024-01-15'), (6, 102, 700, '2024-02-15'),
 (7, 103, 400, '2024-03-20');

-- ============================================
-- (1) Exactly top 2 per customer — ROW_NUMBER with deterministic tiebreaker
-- ============================================
SELECT CustomerId, OrderId, Amount, rn
FROM (
    SELECT CustomerId, OrderId, Amount,
           ROW_NUMBER() OVER (PARTITION BY CustomerId ORDER BY Amount DESC, OrderId) AS rn
    FROM Orders
) AS t
WHERE rn <= 2
ORDER BY CustomerId, rn;

-- EXPECTED OUTPUT (result derived from equivalent query on PostgreSQL (PGlite); not executed on SQL Server):
-- CustomerId | OrderId | Amount | rn
-- 101        | 2       | 900.00 | 1
-- 101        | 3       | 900.00 | 2
-- 102        | 6       | 700.00 | 1
-- 102        | 5       | 300.00 | 2
-- 103        | 7       | 400.00 | 1

-- ============================================
-- (2) Ties kept — RANK (here customer 101 has a tie for 1st, so rank 2 does not exist)
-- ============================================
SELECT CustomerId, OrderId, Amount, rk
FROM (
    SELECT CustomerId, OrderId, Amount,
           RANK() OVER (PARTITION BY CustomerId ORDER BY Amount DESC) AS rk
    FROM Orders
) AS t
WHERE rk <= 1
ORDER BY CustomerId, OrderId;
-- 101 | 2 | 900.00 | 1   and   101 | 3 | 900.00 | 1   <- both tied orders returned
-- 102 | 6 | 700.00 | 1
-- 103 | 7 | 400.00 | 1
-- (hand-checked against the PostgreSQL RANK output; the same result is obtained with TOP (1) WITH TIES ... ORDER BY)

-- ============================================
-- (3) Latest order per customer
-- ============================================
SELECT CustomerId, OrderId, OrderDate
FROM (
    SELECT CustomerId, OrderId, OrderDate,
           ROW_NUMBER() OVER (PARTITION BY CustomerId ORDER BY OrderDate DESC) AS rn
    FROM Orders
) AS t
WHERE rn = 1;
-- 101 | 4 | 2024-04-10 ;  102 | 6 | 2024-02-15 ;  103 | 7 | 2024-03-20   (PostgreSQL (PGlite))
```

Window functions are evaluated after WHERE and before the outer query, so the rank must be computed in a derived table/CTE and filtered outside. ROW_NUMBER never repeats a number, giving exactly N rows; RANK repeats on ties and skips numbers, so `rk <= 2` can return fewer or more rows than expected. Adding OrderId to ORDER BY removes non-determinism.
हिंदी: Window function का alias उसी SELECT में filter नहीं होता, इसलिए subquery/CTE चाहिए। Tie-break column ज़रूर जोड़ो।
