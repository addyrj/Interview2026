# Tsql Fundamentals Q&A

## Important scenario Q&A

**Q. Two pages overlap when many rows have the same timestamp. What does the order need?**

**A.** Add a unique tie-breaker and define whether the report uses a stable snapshot or keyset pagination. Test concurrent inserts.

## [Q001. SELECT, WHERE, ORDER BY and TOP](../../sqlserver-practice/01-tsql-fundamentals/001-select-where-order-by-top.md)

**Q.**

From an `Employees` table, return the 2 highest-paid Engineering employees earning at least 90,000. Then return the top 3 paid employees company-wide. Explain why `TOP` without `ORDER BY` is a bug and when `TOP (n) PERCENT` or `TOP (@n)` is useful.

**A.**

```sql
-- ============================================
-- SETUP
-- ============================================

CREATE TABLE dbo.Employees (
  EmployeeId  INT           NOT NULL PRIMARY KEY,
  FullName    NVARCHAR(100) NOT NULL,
  Department  NVARCHAR(50)  NOT NULL,
  Salary      DECIMAL(10,2) NOT NULL,
  HireDate    DATE          NOT NULL
);

INSERT INTO dbo.Employees (EmployeeId, FullName, Department, Salary, HireDate) VALUES
  (1, N'Alice Rao',    N'Engineering', 120000, '2020-01-15'),
  (2, N'Bob Mehta',    N'Engineering',  95000, '2021-03-20'),
  (3, N'Carol Shah',   N'Engineering',  95000, '2019-07-01'),
  (4, N'Dave Nair',    N'Sales',        85000, '2022-05-10'),
  (5, N'Eve Iyer',     N'Sales',        80000, '2023-01-05'),
  (6, N'Frank Das',    N'Sales',        90000, '2020-02-28'),
  (7, N'Grace Pillai', N'HR',           70000, '2021-08-15'),
  (8, N'Heidi Jain',   N'HR',           70000, '2020-11-30');

-- ============================================
-- SOLUTION 1: Top 2 Engineering earners >= 90000
-- ============================================

SELECT TOP (2) EmployeeId, FullName, Salary
FROM dbo.Employees
WHERE Department = N'Engineering'
  AND Salary >= 90000
ORDER BY Salary DESC, FullName;   -- FullName = deterministic tiebreaker

-- Expected output:
-- EmployeeId | FullName   | Salary
-- 1          | Alice Rao  | 120000.00
-- 2          | Bob Mehta  | 95000.00
-- (Bob and Carol tie at 95000 -> tiebreaker FullName picks Bob)

-- ============================================
-- SOLUTION 2: Top 3 company-wide (variable + percent forms)
-- ============================================

DECLARE @n INT = 3;

SELECT TOP (@n) EmployeeId, FullName, Department, Salary
FROM dbo.Employees
ORDER BY Salary DESC, EmployeeId;

-- Expected output (3 rows):
-- 1 | Alice Rao  | Engineering | 120000.00
-- 2 | Bob Mehta  | Engineering | 95000.00
-- 3 | Carol Shah | Engineering | 95000.00

-- TOP (25) PERCENT -> 25% of 8 rows = 2 rows (rounded UP when fractional)
SELECT TOP (25) PERCENT FullName, Salary
FROM dbo.Employees
ORDER BY Salary DESC;

-- Note: result derived from equivalent query on SQLite (LIMIT 2 / LIMIT 3);
-- not executed on SQL Server. TOP syntax was parsed with sqlglot (tsql).
```

`WHERE` filters rows first, `ORDER BY` sorts the survivors, and `TOP` cuts the sorted set — so the order of clauses in your head must follow logical processing, not typing order. Parentheses in `TOP (n)` are mandatory for variables and for INSERT/UPDATE/DELETE. Adding a unique tiebreaker column makes the result repeatable.
हिंदी: पहले WHERE, फिर ORDER BY, फिर TOP। Tie हो तो extra column से order तय करो।

## [Q002. TOP WITH TIES and OFFSET FETCH Pagination](../../sqlserver-practice/01-tsql-fundamentals/002-top-with-ties-offset-fetch-pagination.md)

**Q.**

Using the `Employees` table, return the top 2 salaries INCLUDING everyone tied with the 2nd place. Then build page 1, 2 and 3 of a 3-rows-per-page listing ordered by salary. What happens if `ORDER BY` is missing or not unique?

**A.**

```sql
-- ============================================
-- SETUP
-- ============================================

CREATE TABLE dbo.Employees (
  EmployeeId  INT           NOT NULL PRIMARY KEY,
  FullName    NVARCHAR(100) NOT NULL,
  Department  NVARCHAR(50)  NOT NULL,
  Salary      DECIMAL(10,2) NOT NULL
);

INSERT INTO dbo.Employees (EmployeeId, FullName, Department, Salary) VALUES
  (1, N'Alice Rao',    N'Engineering', 120000),
  (2, N'Bob Mehta',    N'Engineering',  95000),
  (3, N'Carol Shah',   N'Engineering',  95000),
  (4, N'Dave Nair',    N'Sales',        85000),
  (5, N'Eve Iyer',     N'Sales',        80000),
  (6, N'Frank Das',    N'Sales',        90000),
  (7, N'Grace Pillai', N'HR',           70000),
  (8, N'Heidi Jain',   N'HR',           70000);

-- ============================================
-- SOLUTION 1: TOP 2 WITH TIES
-- ============================================

SELECT TOP (2) WITH TIES EmployeeId, FullName, Salary
FROM dbo.Employees
ORDER BY Salary DESC;

-- Expected output (3 rows, not 2!):
-- EmployeeId | FullName   | Salary
-- 1          | Alice Rao  | 120000.00
-- 2          | Bob Mehta  | 95000.00
-- 3          | Carol Shah | 95000.00
-- (Row order between Bob/Carol is not guaranteed - add EmployeeId to ORDER BY
--  for display order; WITH TIES would still use only the listed columns' ties.)

-- ============================================
-- SOLUTION 2: OFFSET / FETCH pagination (3 rows per page)
-- ============================================

DECLARE @PageNumber INT = 2, @PageSize INT = 3;

SELECT EmployeeId, FullName, Salary
FROM dbo.Employees
ORDER BY Salary DESC, EmployeeId          -- unique, stable order
OFFSET (@PageNumber - 1) * @PageSize ROWS
FETCH NEXT @PageSize ROWS ONLY;

-- Page 1 (@PageNumber = 1): 1 Alice 120000 | 2 Bob 95000 | 3 Carol 95000
-- Page 2 (@PageNumber = 2): 6 Frank 90000  | 4 Dave 85000 | 5 Eve 80000
-- Page 3 (@PageNumber = 3): 7 Grace 70000  | 8 Heidi 70000   (only 2 rows)

-- Note: results derived from equivalent LIMIT/OFFSET queries on SQLite;
-- not executed on SQL Server. TOP ... WITH TIES row count verified via
-- RANK() <= 2 on SQLite (3 rows).
```

WITH TIES compares the last included row to following rows using the ORDER BY columns and keeps those that are equal, so the row count can exceed n. OFFSET skips rows after sorting and FETCH takes the next block, which is why a deterministic unique sort key (salary + id) is needed or rows can repeat/vanish across pages.
हिंदी: Tie-break के लिए unique column ज़रूरी है, वरना page 2 में वही row फिर आ सकती है या कोई row छूट सकती है।

## [Q003. DISTINCT, GROUP BY and HAVING](../../sqlserver-practice/01-tsql-fundamentals/003-distinct-group-by-having.md)

**Q.**

From `Employees`: list the distinct departments; show headcount, total and average salary per department; then show only departments with at least 2 employees hired since 2020. Explain WHERE vs HAVING.

**A.**

```sql
-- ============================================
-- SETUP
-- ============================================

CREATE TABLE dbo.Employees (
  EmployeeId  INT           NOT NULL PRIMARY KEY,
  FullName    NVARCHAR(100) NOT NULL,
  Department  NVARCHAR(50)  NOT NULL,
  Salary      DECIMAL(10,2) NOT NULL,
  HireDate    DATE          NOT NULL
);

INSERT INTO dbo.Employees (EmployeeId, FullName, Department, Salary, HireDate) VALUES
  (1, N'Alice Rao',    N'Engineering', 120000, '2020-01-15'),
  (2, N'Bob Mehta',    N'Engineering',  95000, '2021-03-20'),
  (3, N'Carol Shah',   N'Engineering',  95000, '2019-07-01'),
  (4, N'Dave Nair',    N'Sales',        85000, '2022-05-10'),
  (5, N'Eve Iyer',     N'Sales',        80000, '2023-01-05'),
  (6, N'Frank Das',    N'Sales',        90000, '2020-02-28'),
  (7, N'Grace Pillai', N'HR',           70000, '2021-08-15'),
  (8, N'Heidi Jain',   N'HR',           70000, '2020-11-30');

-- ============================================
-- 1. DISTINCT
-- ============================================

SELECT DISTINCT Department FROM dbo.Employees ORDER BY Department;
-- Engineering
-- HR
-- Sales

-- ============================================
-- 2. GROUP BY with aggregates
-- ============================================

SELECT Department,
       COUNT(*)                              AS Headcount,
       SUM(Salary)                           AS TotalSalary,
       CAST(AVG(Salary) AS DECIMAL(10,2))    AS AvgSalary
FROM dbo.Employees
GROUP BY Department
ORDER BY Department;

-- Department  | Headcount | TotalSalary | AvgSalary
-- Engineering | 3         | 310000.00   | 103333.33
-- HR          | 2         | 140000.00   | 70000.00
-- Sales       | 3         | 255000.00   | 85000.00

-- ============================================
-- 3. WHERE + GROUP BY + HAVING
-- ============================================

SELECT Department,
       COUNT(*)                           AS Headcount,
       CAST(AVG(Salary) AS DECIMAL(10,2)) AS AvgSalary
FROM dbo.Employees
WHERE HireDate >= '2020-01-01'          -- row filter, runs first
GROUP BY Department
HAVING COUNT(*) >= 2                    -- group filter, runs after aggregation
ORDER BY Department;

-- Department  | Headcount | AvgSalary
-- Engineering | 2         | 107500.00
-- HR          | 2         | 70000.00
-- Sales       | 3         | 85000.00
-- (Carol, hired 2019, is removed by WHERE before grouping)

-- COUNT(DISTINCT Salary) over the table = 6 (distinct values: 120000, 95000, 90000, 85000, 80000, 70000)

-- Note: result derived from equivalent query on SQLite (AVG formatted to 2 decimals);
-- not executed on SQL Server. Without the CAST, SQL Server shows AVG of DECIMAL(10,2)
-- with more decimal places.
```

Logical order is FROM → WHERE → GROUP BY → HAVING → SELECT → DISTINCT → ORDER BY, so HAVING can use aggregates but not SELECT aliases, and WHERE cannot use aggregates at all. Every non-aggregated column in SELECT must appear in GROUP BY — SQL Server enforces this (error), unlike old MySQL modes.
हिंदी: SELECT के हर non-aggregate column को GROUP BY में होना चाहिए, वरना SQL Server error देता है।

## [Q004. NULL Handling — ISNULL, COALESCE, NULLIF, IIF](../../sqlserver-practice/01-tsql-fundamentals/004-null-handling-isnull-coalesce-nullif-iif.md)

**Q.**

A `Customers` table has NULL phones, NULL discounts and an empty-string phone. Show a display phone ('N/A' when missing), a discount defaulting to 0, convert empty strings to NULL, avoid divide-by-zero, and find rows with no discount. Explain ISNULL vs COALESCE.

**A.**

```sql
-- ============================================
-- SETUP
-- ============================================

CREATE TABLE dbo.Customers (
  CustomerId  INT           NOT NULL PRIMARY KEY,
  FullName    NVARCHAR(100) NOT NULL,
  Phone       VARCHAR(20)   NULL,
  DiscountPct INT           NULL,
  CreditLimit INT           NULL
);

INSERT INTO dbo.Customers (CustomerId, FullName, Phone, DiscountPct, CreditLimit) VALUES
  (1, N'Anita Rao',    '98100-11111', 10,   5000),
  (2, N'Bikram Sen',   NULL,          NULL, 0),
  (3, N'Chitra Nair',  '',            5,    2000),   -- empty string, NOT NULL
  (4, N'Dev Patel',    NULL,          NULL, NULL);

-- ============================================
-- SOLUTION
-- ============================================

SELECT CustomerId,
       ISNULL(Phone, 'N/A')                    AS PhoneDisplay,
       COALESCE(DiscountPct, 0)                AS Discount,
       NULLIF(Phone, '')                       AS PhoneOrNull,
       IIF(CreditLimit IS NULL OR CreditLimit = 0, 'No credit', 'Has credit') AS Credit,
       100000 / NULLIF(CreditLimit, 0)         AS Ratio       -- no divide-by-zero
FROM dbo.Customers
ORDER BY CustomerId;

-- CustomerId | PhoneDisplay | Discount | PhoneOrNull | Credit     | Ratio
-- 1          | 98100-11111  | 10       | 98100-11111 | Has credit | 20
-- 2          | N/A          | 0        | NULL        | No credit  | NULL
-- 3          | (empty)      | 5        | NULL        | Has credit | 50
-- 4          | N/A          | 0        | NULL        | No credit  | NULL

-- Finding NULL discounts:
SELECT CustomerId FROM dbo.Customers WHERE DiscountPct IS NULL;   -- 2, 4
SELECT CustomerId FROM dbo.Customers WHERE DiscountPct = NULL;    -- 0 rows (UNKNOWN)

-- Aggregates ignore NULL: COUNT(*) = 4, COUNT(DiscountPct) = 2, AVG(DiscountPct) = 7 (INT average: 15/2)
-- (SQLite shows 7.5 because it does not do integer AVG; SQL Server AVG of INT returns INT.)

-- Note: values derived from equivalent query on SQLite (IFNULL for ISNULL, CASE for IIF);
-- not executed on SQL Server. The INT-truncated AVG and the ISNULL/COALESCE
-- typing rules are per Microsoft docs.
```

`NULLIF(x, y)` returns NULL when x = y, which turns a would-be divide-by-zero (or an empty string) into NULL that downstream logic handles. `COALESCE` is shorthand for a CASE over its arguments; `ISNULL` is a function with a fixed output type taken from the first argument, so a short first argument can truncate the replacement value.
हिंदी: NULLIF(x,0) divide-by-zero बचाता है। ISNULL का result type पहले argument जैसा रहता है।

## [Q005. CASE Expressions](../../sqlserver-practice/01-tsql-fundamentals/005-case-expressions.md)

**Q.**

For an `Orders` table: label each order Low/Medium/High by amount, bucket statuses into Done/Open, compute conditional sums (delivered vs cancelled vs open) in one pass, and sort by a custom status order.

**A.**

```sql
-- ============================================
-- SETUP
-- ============================================

CREATE TABLE dbo.Orders (
  OrderId     INT           NOT NULL PRIMARY KEY,
  CustomerId  INT           NOT NULL,
  Amount      DECIMAL(10,2) NOT NULL,
  Status      VARCHAR(20)   NOT NULL
);

INSERT INTO dbo.Orders (OrderId, CustomerId, Amount, Status) VALUES
  (1, 1,   49.99, 'Delivered'),
  (2, 1, 1250.00, 'Shipped'),
  (3, 2,  300.00, 'Cancelled'),
  (4, 3,  899.50, 'Delivered'),
  (5, 4,   15.00, 'Pending'),
  (6, 2, 2500.00, 'Delivered');

-- ============================================
-- 1. Searched CASE: amount tiers
-- ============================================

SELECT OrderId, Amount,
       CASE WHEN Amount >= 1000 THEN 'High'
            WHEN Amount >= 100  THEN 'Medium'
            ELSE 'Low' END AS Tier
FROM dbo.Orders
ORDER BY OrderId;

-- OrderId | Amount  | Tier
-- 1       | 49.99   | Low
-- 2       | 1250.00 | High
-- 3       | 300.00  | Medium
-- 4       | 899.50  | Medium
-- 5       | 15.00   | Low
-- 6       | 2500.00 | High

-- ============================================
-- 2. Simple CASE + GROUP BY the expression
-- ============================================

SELECT CASE Status WHEN 'Delivered' THEN 'Done'
                   WHEN 'Cancelled' THEN 'Done'
                   ELSE 'Open' END AS Bucket,
       COUNT(*) AS Cnt
FROM dbo.Orders
GROUP BY CASE Status WHEN 'Delivered' THEN 'Done'
                     WHEN 'Cancelled' THEN 'Done'
                     ELSE 'Open' END;     -- SQL Server cannot GROUP BY the alias

-- Bucket | Cnt
-- Done   | 4
-- Open   | 2

-- ============================================
-- 3. Conditional aggregation (pivot-style, one scan)
-- ============================================

SELECT SUM(CASE WHEN Status = 'Delivered' THEN Amount ELSE 0 END) AS DeliveredAmt,
       SUM(CASE WHEN Status = 'Cancelled' THEN Amount ELSE 0 END) AS CancelledAmt,
       SUM(CASE WHEN Status NOT IN ('Delivered','Cancelled') THEN Amount END) AS OpenAmt
FROM dbo.Orders;

-- DeliveredAmt | CancelledAmt | OpenAmt
-- 3449.49      | 300.00       | 1265.00

-- ============================================
-- 4. Custom sort order
-- ============================================

SELECT OrderId, Status
FROM dbo.Orders
ORDER BY CASE Status WHEN 'Pending' THEN 1 WHEN 'Shipped' THEN 2 WHEN 'Delivered' THEN 3 ELSE 4 END, OrderId;
-- 5 Pending | 2 Shipped | 1 Delivered | 4 Delivered | 6 Delivered | 3 Cancelled

-- Note: results derived from equivalent queries on SQLite (CASE is engine-neutral);
-- not executed on SQL Server. Decimal display (e.g. 49.99) follows the DECIMAL(10,2) type.
```

CASE is an expression, not a statement, so it can be nested inside aggregates to compute several filtered totals in a single table scan. Branches are tested in order and the first true one wins, so put the most restrictive condition first.
हिंदी: CASE expression है, statement नहीं, इसलिए SUM के अंदर भी चलता है। Order of WHEN मायने रखता है।

## [Q006. String Functions — LEN, SUBSTRING, CHARINDEX, STRING_AGG, STRING_SPLIT](../../sqlserver-practice/01-tsql-fundamentals/006-string-functions-len-substring-charindex-string-agg-string-split.md)

**Q.**

Given user emails and padded names: extract the domain, measure lengths (and explain `LEN` vs `DATALENGTH`), trim spaces, concatenate emails per department with `STRING_AGG` in a defined order, and split a comma-separated tag list into rows.

**A.**

```sql
-- ============================================
-- SETUP
-- ============================================

CREATE TABLE dbo.AppUsers (
  UserId     INT           NOT NULL PRIMARY KEY,
  Department NVARCHAR(30)  NOT NULL,
  FullName   NVARCHAR(100) NOT NULL,
  Email      VARCHAR(100)  NOT NULL
);

INSERT INTO dbo.AppUsers (UserId, Department, FullName, Email) VALUES
  (1, N'Eng',   N'  Aditya Ranjan  ', 'aditya.r@contoso.com'),
  (2, N'Eng',   N'Bob Mehta',         'bob@contoso.com'),
  (3, N'Eng',   N'Carol Shah',        'carol@fabrikam.org'),
  (4, N'Sales', N'Dave Nair',         'dave@contoso.com'),
  (5, N'Sales', N'Eve Iyer',          'eve@fabrikam.org');

-- ============================================
-- 1. CHARINDEX + SUBSTRING (domain), LEN, TRIM
-- ============================================

SELECT UserId,
       Email,
       LEN(Email)                                             AS EmailLen,
       CHARINDEX('@', Email)                                  AS AtPos,
       SUBSTRING(Email, CHARINDEX('@', Email) + 1, LEN(Email)) AS Domain,
       LEN(LTRIM(RTRIM(FullName)))                            AS TrimmedLen
FROM dbo.AppUsers
WHERE UserId IN (1, 3);

-- UserId | Email                | EmailLen | AtPos | Domain       | TrimmedLen
-- 1      | aditya.r@contoso.com | 20       | 9     | contoso.com  | 13
-- 3      | carol@fabrikam.org   | 18       | 6     | fabrikam.org | 10

-- LEN vs DATALENGTH on the padded name (N'  Aditya Ranjan  ', 2+13+2 chars):
--   LEN(FullName)        = 15  (trailing 2 spaces ignored, leading 2 counted)
--   DATALENGTH(FullName) = 34  (17 chars * 2 bytes, NVARCHAR)

-- ============================================
-- 2. STRING_AGG with a defined order (2017+)
-- ============================================

SELECT Department,
       STRING_AGG(Email, ', ') WITHIN GROUP (ORDER BY Email DESC) AS Emails
FROM dbo.AppUsers
GROUP BY Department
ORDER BY Department;

-- Department | Emails
-- Eng        | carol@fabrikam.org, bob@contoso.com, aditya.r@contoso.com
-- Sales      | eve@fabrikam.org, dave@contoso.com

-- ============================================
-- 3. STRING_SPLIT (2016+, db compatibility level >= 130)
-- ============================================

SELECT value AS Tag
FROM STRING_SPLIT('sql,azure,nodejs', ',');
-- sql
-- azure
-- nodejs
-- Order of rows is NOT guaranteed by STRING_SPLIT (an ordinal column was added in
-- SQL Server 2022 / Azure SQL via the optional 3rd argument enable_ordinal).

-- Note: lengths/positions/domains and the ordered aggregation were derived from
-- equivalent queries on SQLite (length/instr/substr/group_concat);
-- not executed on SQL Server. LEN vs DATALENGTH and STRING_SPLIT ordering follow
-- Microsoft docs.
```

Domain extraction = find the `@` with CHARINDEX, then take everything after it; passing LEN(Email) as the length is a safe "to the end" idiom. STRING_AGG replaces the old `FOR XML PATH('')` hack and `WITHIN GROUP` controls the concatenation order; STRING_SPLIT turns a delimited string into a one-column table named `value`.
हिंदी: CHARINDEX से position, SUBSTRING से टुकड़ा। STRING_AGG = एक group की values को एक string में जोड़ता है।

## [Q007. Date Functions — GETDATE, DATEADD, DATEDIFF, EOMONTH, FORMAT](../../sqlserver-practice/01-tsql-fundamentals/007-date-functions-getdate-dateadd-datediff-eomonth-format.md)

**Q.**

Show how to add days/months to a date, count days between two dates, get the first and last day of a month, format a date for display, and explain why `DATEDIFF(year, '2023-12-31', '2024-01-01')` returns 1. Then write a SARGable "orders in March 2024" filter.

**A.**

```sql
-- ============================================
-- SETUP
-- ============================================

CREATE TABLE dbo.Orders (
  OrderId    INT           NOT NULL PRIMARY KEY,
  Amount     DECIMAL(10,2) NOT NULL,
  OrderDate  DATETIME2(0)  NOT NULL
);

INSERT INTO dbo.Orders (OrderId, Amount, OrderDate) VALUES
  (1, 100, '2024-02-29 23:59:59'),
  (2, 250, '2024-03-01 00:00:00'),
  (3, 300, '2024-03-15 10:30:00'),
  (4, 150, '2024-03-31 23:59:59'),
  (5, 400, '2024-04-01 00:00:00');

-- ============================================
-- SOLUTION: the toolbox (fixed dates so output is repeatable)
-- ============================================

SELECT DATEADD(DAY, 10, CAST('2024-03-15' AS DATE))        AS Plus10Days,      -- 2024-03-25
       DATEADD(MONTH, 1, CAST('2024-01-31' AS DATE))       AS Plus1Month,      -- 2024-02-29 (clamped to month end)
       DATEDIFF(DAY, '2024-03-01', '2024-03-15')           AS DaysBetween,     -- 14
       DATEDIFF(YEAR, '2023-12-31', '2024-01-01')          AS YearBoundaries,  -- 1 (only 1 day apart!)
       EOMONTH('2024-02-10')                               AS EndOfFeb,        -- 2024-02-29
       DATEADD(DAY, 1, EOMONTH('2024-02-10', -1))          AS FirstOfFeb,      -- 2024-02-01
       FORMAT(CAST('2024-03-15' AS DATE), 'dd-MMM-yyyy')   AS Display;         -- 15-Mar-2024

-- ============================================
-- SARGable filter: all of March 2024 (half-open range)
-- ============================================

SELECT OrderId, Amount, OrderDate
FROM dbo.Orders
WHERE OrderDate >= '2024-03-01'
  AND OrderDate <  '2024-04-01'
ORDER BY OrderId;

-- OrderId | Amount | OrderDate
-- 2       | 250.00 | 2024-03-01 00:00:00
-- 3       | 300.00 | 2024-03-15 10:30:00
-- 4       | 150.00 | 2024-03-31 23:59:59

-- Note: DATEADD/DATEDIFF/EOMONTH results and the March filter were derived by an
-- equivalent query on SQLite (date() modifiers; julianday difference = 14).
-- FORMAT and the DATEDIFF-year behaviour are NOT executed on any engine here;
-- they follow Microsoft docs. Not executed on SQL Server.
```

A half-open range (`>= start AND < next_start`) is correct for DATE, DATETIME and DATETIME2 alike and lets the optimizer seek an index on OrderDate. `DATEDIFF(YEAR, ...)` simply subtracts the year numbers (2024 - 2023), so use DAY/MONTH diffs or compare dates for real elapsed time and ages.
हिंदी: Range हमेशा `>= start AND < next_start` लिखो। DATEDIFF(year) सिर्फ साल की संख्या घटाता है।

## [Q008. CAST vs CONVERT vs TRY_CAST](../../sqlserver-practice/01-tsql-fundamentals/008-cast-vs-convert-vs-try-cast.md)

**Q.**

Explain the difference between `CAST`, `CONVERT` (with style codes) and `TRY_CAST`/`TRY_CONVERT`. Show integer division pitfalls, how decimals truncate when cast to INT, how to safely clean a dirty import column, and what implicit conversion does to performance.

**A.**

```sql
-- ============================================
-- SETUP: a dirty staging table from a CSV import
-- ============================================

CREATE TABLE dbo.StagingPayments (
  RowId      INT          NOT NULL PRIMARY KEY,
  AmountText VARCHAR(20)  NOT NULL,
  PaidOnText VARCHAR(20)  NOT NULL
);

INSERT INTO dbo.StagingPayments (RowId, AmountText, PaidOnText) VALUES
  (1, '120.50',  '2024-03-15'),
  (2, 'abc',     '2024-03-16'),
  (3, '99',      '2024-13-45'),     -- invalid date
  (4, '1,250.00','2024-03-17');     -- thousands separator

-- ============================================
-- SOLUTION: clean load with TRY_CAST
-- ============================================

SELECT RowId,
       TRY_CAST(AmountText AS DECIMAL(10,2)) AS Amount,
       TRY_CAST(PaidOnText AS DATE)          AS PaidOn
FROM dbo.StagingPayments
ORDER BY RowId;

-- RowId | Amount | PaidOn
-- 1     | 120.50 | 2024-03-15
-- 2     | NULL   | 2024-03-16
-- 3     | 99.00  | NULL
-- 4     | NULL   | 2024-03-17     (assumed: '1,250.00' with a comma does not convert to DECIMAL)

-- Rows with problems for a reject table:
SELECT RowId FROM dbo.StagingPayments
WHERE TRY_CAST(AmountText AS DECIMAL(10,2)) IS NULL
   OR TRY_CAST(PaidOnText AS DATE) IS NULL;    -- 2, 3, 4

-- ============================================
-- Numeric behaviour
-- ============================================

SELECT 10 / 4                      AS IntDivision,     -- 2   (INT / INT)
       10 / 4.0                    AS DecimalDivision, -- 2.5 (shown with extra scale, e.g. 2.500000)
       CAST(19.99 AS INT)          AS Truncated,       -- 19  (truncates, never rounds)
       CAST(ROUND(19.99, 0) AS INT) AS Rounded;        -- 20

-- CONVERT with style: date <-> string
SELECT CONVERT(VARCHAR(10), CAST('2024-03-15' AS DATE), 103) AS BritishStyle,  -- 15/03/2024
       CONVERT(VARCHAR(10), CAST('2024-03-15' AS DATE), 112) AS Iso8601Basic;  -- 20240315

-- Note: the integer/decimal arithmetic and the 'abc' -> failure case were checked on SQLite
-- (CAST semantics differ there: SQLite never raises an error and returns 0 for CAST('abc' AS INTEGER),
-- which is why the TRY_CAST NULL results and the comma-separated '1,250.00' case are per Microsoft docs
-- and my expectation, not an executed result). Not executed on SQL Server.
```

TRY_CAST catches the conversion failure and returns NULL, so a set-based `INSERT ... SELECT` doesn't abort the whole batch on one bad row. CONVERT's style parameter controls string formatting for dates (e.g. 112 = yyyymmdd, 103 = dd/mm/yyyy), which CAST cannot do.
हिंदी: TRY_CAST = error की जगह NULL। Style code सिर्फ CONVERT में मिलता है।

## [Q009. Operators, LIKE and Wildcard Pitfalls](../../sqlserver-practice/01-tsql-fundamentals/009-operators-like-wildcard-pitfalls.md)

**Q.**

In a `Products` table, find names starting with A, starting with A-C, and NOT starting with A-C; match the literal underscore in SKUs like `AK_100` and the literal percent sign in notes like `50% off`. Explain why `LIKE '%text'` is slow and what happens with NULL and `NOT LIKE`.

**A.**

```sql
-- ============================================
-- SETUP
-- ============================================

CREATE TABLE dbo.Products (
  ProductId   INT           NOT NULL PRIMARY KEY,
  ProductName NVARCHAR(100) NOT NULL,
  Sku         VARCHAR(20)   NOT NULL,
  Notes       NVARCHAR(200) NULL
);

INSERT INTO dbo.Products (ProductId, ProductName, Sku, Notes) VALUES
  (1, N'Apple Keyboard', 'AK_100', N'50% off'),
  (2, N'Acer Laptop',    'AC-200', NULL),
  (3, N'Bose Speaker',   'BS_300', N'Fragile'),
  (4, N'Canon Camera',   'CN-400', N'100% genuine'),
  (5, N'Dell Monitor',   'DL_500', NULL);

-- ============================================
-- SOLUTION
-- ============================================

SELECT ProductName FROM dbo.Products WHERE ProductName LIKE 'A%';        -- Acer Laptop, Apple Keyboard
SELECT ProductName FROM dbo.Products WHERE ProductName LIKE '[A-C]%';    -- Acer, Apple, Bose, Canon
SELECT ProductName FROM dbo.Products WHERE ProductName LIKE '[^A-C]%';   -- Dell Monitor

-- Literal underscore: the bare '_' matches ANY single char
SELECT Sku FROM dbo.Products WHERE Sku LIKE '%[_]%';         -- AK_100, BS_300, DL_500
SELECT Sku FROM dbo.Products WHERE Sku LIKE '%\_%' ESCAPE '\'; -- same result

SELECT Sku FROM dbo.Products WHERE Sku LIKE '%_%';           -- ALL 5 rows (every SKU has >= 1 char)

-- Literal percent sign
SELECT ProductId FROM dbo.Products WHERE Notes LIKE '%[%]%'; -- 1, 4

-- NOT LIKE and NULL
SELECT ProductId FROM dbo.Products WHERE Notes NOT LIKE '%Fragile%';  -- 1, 4 (NULL notes 2 and 5 are dropped)
SELECT ProductId FROM dbo.Products WHERE Notes IS NULL OR Notes NOT LIKE '%Fragile%';  -- 1, 2, 4, 5

-- Note: results derived from equivalent queries on SQLite (GLOB for [A-C] classes,
-- LIKE ... ESCAPE for the literal _ and %); default SQL Server collations are
-- case-insensitive, like SQLite LIKE for ASCII. Not executed on SQL Server.
```

A character class in brackets matches exactly one character, and the caret negates it, which gives you cheap pattern matching without regex. `LIKE 'A%'` is a prefix search and can use an index seek; a leading wildcard (`'%A'` or `'%A%'`) forces a scan because the index is ordered from the first character.
हिंदी: Prefix search (`'A%'`) index use कर सकता है, `'%A'` पूरा scan करता है।

## [Q010. INSERT, UPDATE, DELETE and the OUTPUT Clause](../../sqlserver-practice/01-tsql-fundamentals/010-insert-update-delete-output-clause.md)

**Q.**

Insert a new employee and get the generated id back, give Sales a 10% raise while capturing old and new salaries, and delete the HR employee while saving the deleted row to an archive. Use the `OUTPUT` clause. How does it differ from `SCOPE_IDENTITY()`?

**A.**

```sql
-- ============================================
-- SETUP
-- ============================================

CREATE TABLE dbo.Employees (
  EmployeeId  INT IDENTITY(1,1) PRIMARY KEY,
  FullName    NVARCHAR(100) NOT NULL,
  Department  NVARCHAR(50)  NOT NULL,
  Salary      DECIMAL(10,2) NOT NULL
);

CREATE TABLE dbo.EmployeesArchive (
  EmployeeId  INT NOT NULL,
  FullName    NVARCHAR(100) NOT NULL,
  Salary      DECIMAL(10,2) NOT NULL,
  ArchivedAt  DATETIME2(0)  NOT NULL DEFAULT SYSUTCDATETIME()
);

INSERT INTO dbo.Employees (FullName, Department, Salary) VALUES
  (N'Alice Rao',  N'Engineering', 100000),
  (N'Bob Mehta',  N'Sales',        80000),
  (N'Carol Shah', N'Sales',        75000);

-- ============================================
-- 1. INSERT ... OUTPUT inserted (works for multi-row inserts, unlike SCOPE_IDENTITY)
-- ============================================

INSERT INTO dbo.Employees (FullName, Department, Salary)
OUTPUT inserted.EmployeeId, inserted.FullName, inserted.Salary
VALUES (N'Dave Nair', N'HR', 70000);

-- EmployeeId | FullName  | Salary
-- 4          | Dave Nair | 70000.00

-- ============================================
-- 2. UPDATE ... OUTPUT deleted (old) and inserted (new)
-- ============================================

UPDATE dbo.Employees
SET Salary = Salary * 1.10
OUTPUT inserted.EmployeeId,
       deleted.Salary  AS OldSalary,
       inserted.Salary AS NewSalary
WHERE Department = N'Sales';

-- EmployeeId | OldSalary | NewSalary
-- 2          | 80000.00  | 88000.00
-- 3          | 75000.00  | 82500.00

-- ============================================
-- 3. DELETE ... OUTPUT INTO an archive table (atomic move)
-- ============================================

DELETE FROM dbo.Employees
OUTPUT deleted.EmployeeId, deleted.FullName, deleted.Salary, SYSUTCDATETIME()
  INTO dbo.EmployeesArchive (EmployeeId, FullName, Salary, ArchivedAt)
WHERE Department = N'HR';

SELECT EmployeeId, FullName, Salary FROM dbo.EmployeesArchive;   -- 4 | Dave Nair | 70000.00

-- Note: new/old values derived from equivalent INSERT/UPDATE/DELETE ... RETURNING on SQLite;
-- the OUTPUT clause itself, OUTPUT INTO and the IDENTITY value (assumed 4 for the next row)
-- are per Microsoft docs; not executed on SQL Server.
```

OUTPUT reads from the same internal rowset the DML statement modified, so you get exactly the rows that changed with no second query and no race window. `OUTPUT INTO` writes them to a table in the same statement, which makes "archive while deleting" or audit capture atomic.
हिंदी: एक ही statement में बदलाव + उसका record, बीच में कोई दूसरी query नहीं।

## [Q011. MERGE Statement (and Its Gotchas)](../../sqlserver-practice/01-tsql-fundamentals/011-merge-statement-and-its-gotchas.md)

**Q.**

Apply an `Incoming` stock feed to `ProductStock`: add quantity when the product exists, insert when it is new, and report what happened. Why do many senior engineers avoid MERGE for plain upserts?

**A.**

```sql
-- ============================================
-- SETUP
-- ============================================

CREATE TABLE dbo.ProductStock (
  ProductId INT NOT NULL PRIMARY KEY,
  Qty       INT NOT NULL
);

CREATE TABLE dbo.Incoming (
  ProductId INT NOT NULL,
  Qty       INT NOT NULL
);

INSERT INTO dbo.ProductStock (ProductId, Qty) VALUES (1, 10), (2, 5), (3, 0);
INSERT INTO dbo.Incoming     (ProductId, Qty) VALUES (2, 20), (3, 0), (4, 7);

-- ============================================
-- SOLUTION: MERGE with OUTPUT $action
-- ============================================

BEGIN TRANSACTION;

MERGE dbo.ProductStock WITH (HOLDLOCK) AS t
USING dbo.Incoming AS s
   ON t.ProductId = s.ProductId
WHEN MATCHED THEN
  UPDATE SET t.Qty = t.Qty + s.Qty
WHEN NOT MATCHED BY TARGET THEN
  INSERT (ProductId, Qty) VALUES (s.ProductId, s.Qty)
OUTPUT $action AS Action, inserted.ProductId, inserted.Qty;   -- the statement ends with ;

COMMIT TRANSACTION;

-- Action | ProductId | Qty
-- UPDATE | 2         | 25
-- UPDATE | 3         | 0
-- INSERT | 4         | 7
-- (row order of OUTPUT is not guaranteed)

-- Final table:
-- ProductId | Qty
-- 1         | 10     (not in feed, untouched)
-- 2         | 25
-- 3         | 0
-- 4         | 7

-- Note: final table and per-row quantities derived from an equivalent
-- INSERT ... ON CONFLICT DO UPDATE ... RETURNING on SQLite; the MERGE statement, HOLDLOCK
-- and $action are not executable there. Not executed on SQL Server; behaviour per Microsoft docs.
```

The source is joined to the target on the key; matched rows follow the UPDATE branch, unmatched source rows follow the INSERT branch, and OUTPUT `$action` reports which branch fired. HOLDLOCK (serializable range lock) stops two sessions from both deciding "not matched" and inserting the same key.
हिंदी: HOLDLOCK नहीं लगाया तो दो sessions एक साथ same key insert करने की कोशिश करके duplicate key error दे सकते हैं।

## [Q012. TRUNCATE vs DELETE vs DROP](../../sqlserver-practice/01-tsql-fundamentals/012-truncate-vs-delete-vs-drop.md)

**Q.**

Compare `DELETE`, `TRUNCATE TABLE` and `DROP TABLE` on an `AuditLog` table: logging, identity reset, WHERE support, triggers, foreign keys, locking and rollback. Show a safe way to empty a table that is referenced by a foreign key.

**A.**

```sql
-- ============================================
-- SETUP
-- ============================================

CREATE TABLE dbo.AuditLog (
  LogId     INT IDENTITY(1,1) PRIMARY KEY,
  Message   NVARCHAR(200) NOT NULL,
  CreatedAt DATETIME2(0)  NOT NULL DEFAULT SYSUTCDATETIME()
);

INSERT INTO dbo.AuditLog (Message) VALUES (N'a'), (N'b'), (N'c');   -- LogId 1,2,3

-- ============================================
-- 1. DELETE: identity keeps counting
-- ============================================

DELETE FROM dbo.AuditLog;                             -- removes 3 rows, fully logged
INSERT INTO dbo.AuditLog (Message) VALUES (N'd');
SELECT LogId, Message FROM dbo.AuditLog;              -- LogId = 4  | d

-- ============================================
-- 2. TRUNCATE: identity resets to the seed (1)
-- ============================================

TRUNCATE TABLE dbo.AuditLog;
INSERT INTO dbo.AuditLog (Message) VALUES (N'e');
SELECT LogId, Message FROM dbo.AuditLog;              -- LogId = 1  | e

-- ============================================
-- 3. TRUNCATE inside a transaction can be rolled back (SQL Server)
-- ============================================

BEGIN TRANSACTION;
  TRUNCATE TABLE dbo.AuditLog;
  SELECT COUNT(*) AS RowsInside FROM dbo.AuditLog;    -- 0
ROLLBACK TRANSACTION;
SELECT COUNT(*) AS RowsAfterRollback FROM dbo.AuditLog;  -- 1

-- ============================================
-- 4. DROP: the table is gone
-- ============================================

DROP TABLE IF EXISTS dbo.AuditLog;                    -- IF EXISTS: SQL Server 2016+

-- Summary
-- Feature        | DELETE        | TRUNCATE            | DROP
-- WHERE clause   | yes           | no                  | no
-- Logging        | full, per row | page deallocations  | metadata
-- Identity       | keeps counter | reset to seed       | gone
-- Triggers       | DELETE fires  | not fired           | n/a
-- Referenced FK  | allowed       | blocked             | blocked
-- Permission     | DELETE        | ALTER on table      | ALTER on schema

-- Note: the DELETE identity-continues behaviour was verified on SQLite (AUTOINCREMENT
-- gave LogId 4 after DELETE; SQLite has no TRUNCATE). The TRUNCATE reset, rollback and the
-- summary table follow Microsoft docs; not executed on SQL Server.
```

DELETE logs every row so it can be rolled back and fires triggers, but is slow and can escalate locks on big tables. TRUNCATE logs only page deallocation, takes a schema-modification lock and resets the identity seed, which makes it fast but unavailable when a foreign key references the table.
हिंदी: Big table खाली करनी हो तो TRUNCATE तेज़ है, पर FK reference हो तो पहले constraint हटाओ।

## [Q013. IDENTITY, SCOPE_IDENTITY, @@IDENTITY and SEQUENCE](../../sqlserver-practice/01-tsql-fundamentals/013-identity-scope-identity-at-at-identity-and-sequence.md)

**Q.**

An `Orders` table uses `IDENTITY(1000,1)`. How do you safely read the new id after an INSERT, why is `@@IDENTITY` dangerous, why do gaps appear, how do you insert an explicit id, and when would you choose a `SEQUENCE` instead?

**A.**

```sql
-- ============================================
-- SETUP
-- ============================================

CREATE TABLE dbo.Orders (
  OrderId    INT IDENTITY(1000, 1) PRIMARY KEY,
  CustomerId INT           NOT NULL,
  Note       NVARCHAR(100) NULL
);

-- ============================================
-- 1. Read the generated id
-- ============================================

INSERT INTO dbo.Orders (CustomerId, Note) VALUES (1, N'first');
SELECT SCOPE_IDENTITY() AS NewOrderId;           -- 1000

INSERT INTO dbo.Orders (CustomerId, Note) VALUES (2, N'second');
SELECT SCOPE_IDENTITY() AS NewOrderId;           -- 1001

-- Best for APIs: one round trip, works for multi-row inserts too
INSERT INTO dbo.Orders (CustomerId, Note)
OUTPUT inserted.OrderId
VALUES (3, N'third');                             -- 1002

-- ============================================
-- 2. Gaps: a rolled-back insert still consumes an identity value
-- ============================================

BEGIN TRANSACTION;
  INSERT INTO dbo.Orders (CustomerId, Note) VALUES (4, N'will rollback');   -- takes 1003
ROLLBACK TRANSACTION;

INSERT INTO dbo.Orders (CustomerId, Note) OUTPUT inserted.OrderId VALUES (5, N'after rollback');  -- 1004 (gap at 1003)

-- ============================================
-- 3. Explicit id insert + reseed
-- ============================================

SET IDENTITY_INSERT dbo.Orders ON;
INSERT INTO dbo.Orders (OrderId, CustomerId, Note) VALUES (500, 9, N'imported');   -- column list is required
SET IDENTITY_INSERT dbo.Orders OFF;

DBCC CHECKIDENT ('dbo.Orders', NORESEED);        -- reports current identity and max column value

-- ============================================
-- 4. SEQUENCE (SQL Server 2012+): shared, can be fetched before the INSERT
-- ============================================

CREATE SEQUENCE dbo.InvoiceNo AS INT START WITH 5000 INCREMENT BY 1 CACHE 50;

SELECT NEXT VALUE FOR dbo.InvoiceNo AS InvoiceNo;   -- 5000
SELECT NEXT VALUE FOR dbo.InvoiceNo AS InvoiceNo;   -- 5001

CREATE TABLE dbo.Invoices (
  InvoiceNo INT NOT NULL PRIMARY KEY DEFAULT (NEXT VALUE FOR dbo.InvoiceNo),
  OrderId   INT NOT NULL
);

-- Note: ids 1000/1001 and the post-rollback id are the documented behaviour of IDENTITY;
-- only the "ids keep counting after DELETE" part was checked on SQLite (AUTOINCREMENT gave 1,2).
-- SCOPE_IDENTITY, OUTPUT, IDENTITY_INSERT, DBCC CHECKIDENT and SEQUENCE are not
-- executed on SQL Server; behaviour per Microsoft docs.
```

Identity values are allocated outside the transaction for concurrency, so a rollback never gives the number back and gaps are normal. Scope matters because triggers run in their own scope: a trigger that inserts into an audit table with an identity changes `@@IDENTITY` but not `SCOPE_IDENTITY()`.
हिंदी: Identity में gaps normal हैं (rollback, crash, cache)। Gap-free numbering identity से नहीं मिलती।

## [Q014. Variables, SET vs SELECT and Batches (GO)](../../sqlserver-practice/01-tsql-fundamentals/014-variables-set-vs-select-and-batches-go.md)

**Q.**

Declare and use variables, explain the difference between `SET @v = ...` and `SELECT @v = ...` (no rows, many rows), what a batch is, why `GO` is not T-SQL, and why a variable declared before `GO` disappears after it.

**A.**

```sql
-- ============================================
-- SETUP
-- ============================================

CREATE TABLE dbo.Payments (
  PaymentId  INT           NOT NULL PRIMARY KEY,
  CustomerId INT           NOT NULL,
  Amount     DECIMAL(10,2) NOT NULL
);

INSERT INTO dbo.Payments (PaymentId, CustomerId, Amount) VALUES
  (1, 10, 100.00), (2, 10, 250.00), (3, 20, 75.50);
GO

-- ============================================
-- 1. Declare, assign, use (one batch)
-- ============================================

DECLARE @CustomerId INT = 10,
        @Total      DECIMAL(10,2),
        @Cnt        INT;

SET @Total = (SELECT SUM(Amount) FROM dbo.Payments WHERE CustomerId = @CustomerId);
SELECT @Cnt = COUNT(*) FROM dbo.Payments WHERE CustomerId = @CustomerId;   -- assign several at once with SELECT

SELECT @CustomerId AS CustomerId, @Total AS Total, @Cnt AS Cnt;
-- CustomerId | Total  | Cnt
-- 10         | 350.00 | 2
GO

-- ============================================
-- 2. SET vs SELECT when no row matches
-- ============================================

DECLARE @a DECIMAL(10,2) = -1, @b DECIMAL(10,2) = -1;

SET    @a = (SELECT Amount FROM dbo.Payments WHERE CustomerId = 999);   -- scalar subquery -> NULL
SELECT @b = Amount FROM dbo.Payments WHERE CustomerId = 999;            -- no rows -> @b NOT touched

SELECT @a AS FromSet, @b AS FromSelect;
-- FromSet | FromSelect
-- NULL    | -1.00

-- ============================================
-- 3. SELECT with many rows keeps the last one read (non-deterministic without ORDER BY)
-- ============================================

DECLARE @amt DECIMAL(10,2);
SELECT @amt = Amount FROM dbo.Payments WHERE CustomerId = 10 ORDER BY PaymentId;
SELECT @amt AS LastRowWins;      -- 250.00 (PaymentId 2 is processed last)

-- SET with a multi-row subquery raises an error instead:
--   SET @amt = (SELECT Amount FROM dbo.Payments WHERE CustomerId = 10);
--   -> "Subquery returned more than 1 value ..."

-- ============================================
-- 4. Variable scope ends at GO
-- ============================================
GO
PRINT @CustomerId;   -- error: Must declare the scalar variable "@CustomerId" (new batch)

-- Note: the sums/counts were checked on SQLite; the SET-vs-SELECT, batch-scope and error
-- behaviour is per Microsoft docs and not executed on any engine here. Not executed on SQL Server.
```

The server compiles and executes one batch at a time, and variables belong to that batch's scope, so `GO` (which only tells SSMS/sqlcmd where to cut) resets them. `SELECT @v = ...` is a row-by-row assignment so it silently survives no-row and many-row results, while `SET` follows strict scalar rules.
हिंदी: SET सख्त है (NULL / error), SELECT चुपचाप आख़िरी row रख लेता है या कुछ नहीं बदलता।

## [Q015. Control Flow — IF, WHILE, BEGIN...END](../../sqlserver-practice/01-tsql-fundamentals/015-control-flow-if-while-begin-end.md)

**Q.**

Orders has many `Pending` rows older than 1 Feb 2024. Write a T-SQL batch that (1) checks with IF EXISTS whether any such rows exist, (2) expires them in batches of 2 rows using WHILE, so the transaction log and locks stay small, and (3) prints how many batches ran. Explain why BEGIN...END is required for multi-statement branches and why there is no `ELSE IF` keyword-pair problem.

**A.**

```sql
-- ============================================
-- SETUP
-- ============================================

CREATE TABLE Orders (
  OrderId    INT PRIMARY KEY,
  CustomerId INT NOT NULL,
  Status     VARCHAR(20) NOT NULL,
  Amount     DECIMAL(10,2) NOT NULL,
  OrderDate  DATE NOT NULL
);

INSERT INTO Orders (OrderId, CustomerId, Status, Amount, OrderDate) VALUES
  (1, 101, 'Pending',   500.00, '2024-01-05'),
  (2, 101, 'Shipped',  1200.00, '2024-02-10'),
  (3, 102, 'Pending',   300.00, '2024-01-20'),
  (4, 103, 'Pending',   750.00, '2024-01-25'),
  (5, 104, 'Pending',    90.00, '2024-03-01'),
  (6, 102, 'Delivered',2000.00, '2024-02-01'),
  (7, 105, 'Pending',   640.00, '2024-01-15');
GO

-- ============================================
-- SOLUTION: IF EXISTS + WHILE batching
-- ============================================

DECLARE @BatchSize INT = 2;
DECLARE @Batches   INT = 0;
DECLARE @Rows      INT = 1;

IF EXISTS (SELECT 1 FROM Orders WHERE Status = 'Pending' AND OrderDate < '2024-02-01')
BEGIN
    WHILE @Rows > 0
    BEGIN
        UPDATE TOP (@BatchSize) Orders
        SET Status = 'Expired'
        WHERE Status = 'Pending' AND OrderDate < '2024-02-01';

        SET @Rows = @@ROWCOUNT;          -- read it IMMEDIATELY after the UPDATE
        IF @Rows > 0 SET @Batches += 1;  -- single statement: no BEGIN...END needed
    END
    PRINT 'Batches run: ' + CAST(@Batches AS VARCHAR(10));
END
ELSE
    PRINT 'Nothing to expire';

SELECT Status, COUNT(*) AS Cnt FROM Orders GROUP BY Status ORDER BY Status;

-- Output (PRINT goes to the Messages tab):
-- Batches run: 2
--
-- Status    | Cnt
-- Delivered | 1
-- Expired   | 4
-- Pending   | 1
-- Shipped   | 1

-- Result derived from an equivalent loop (UPDATE ... LIMIT 2 repeated until 0 rows) on SQLite
-- 3.49 driven from Python; the T-SQL batch itself was not executed on SQL Server.
-- Batch 1 touches 2 rows, batch 2 touches 2 rows, batch 3 touches 0 rows -> loop ends.
```

`UPDATE TOP (n)` touches at most n rows per iteration, so each loop commits a small unit of work; `@@ROWCOUNT` becomes 0 once no qualifying rows remain and WHILE exits. Without BEGIN...END only the first statement after IF/WHILE belongs to it, the rest always runs. The ELSE branch is a single PRINT, so it needs no block.
हिंदी: UPDATE TOP (n) हर loop में छोटा batch बदलता है; @@ROWCOUNT = 0 होते ही WHILE रुक जाता है। BEGIN...END के बिना सिर्फ पहला statement IF का हिस्सा होता है।

## [Q016. Temp Tables (#temp) vs Table Variables (@t) vs CTEs](../../sqlserver-practice/01-tsql-fundamentals/016-temp-tables-vs-table-variables-vs-ctes.md)

**Q.**

Find customers whose total order value exceeds 1000, and reuse that intermediate result three ways: a CTE, a `#temp` table, and a `@table` variable. When do you pick each one?

**A.**

```sql
-- ============================================
-- SETUP
-- ============================================

CREATE TABLE Orders (
  OrderId    INT PRIMARY KEY,
  CustomerId INT NOT NULL,
  Amount     DECIMAL(10,2) NOT NULL
);

INSERT INTO Orders (OrderId, CustomerId, Amount) VALUES
  (1, 101,  500.00),
  (2, 101, 1200.00),
  (3, 102,  300.00),
  (4, 103,  750.00),
  (5, 104,   90.00),
  (6, 102, 2000.00),
  (7, 101,  640.00);
GO

-- ============================================
-- 1) CTE - one statement only, re-evaluated per reference
-- ============================================

WITH CustomerTotals AS (
    SELECT CustomerId, SUM(Amount) AS Total, COUNT(*) AS Cnt
    FROM Orders
    GROUP BY CustomerId
)
SELECT CustomerId, Total, Cnt
FROM CustomerTotals
WHERE Total > 1000
ORDER BY Total DESC;

-- ============================================
-- 2) #temp table - materialized once, can be indexed, reusable in the session
-- ============================================

SELECT CustomerId, SUM(Amount) AS Total, COUNT(*) AS Cnt
INTO #CustomerTotals
FROM Orders
GROUP BY CustomerId;

CREATE INDEX IX_CustomerTotals_Total ON #CustomerTotals (Total);

SELECT CustomerId, Total, Cnt FROM #CustomerTotals WHERE Total > 1000 ORDER BY Total DESC;
SELECT COUNT(*) AS BigSpenders FROM #CustomerTotals WHERE Total > 1000;  -- second use: no recompute

DROP TABLE #CustomerTotals;   -- optional; auto-dropped when the session ends

-- ============================================
-- 3) @table variable - batch scoped, no statistics, not affected by ROLLBACK
-- ============================================

DECLARE @CustomerTotals TABLE (
    CustomerId INT PRIMARY KEY,
    Total      DECIMAL(12,2),
    Cnt        INT
);

INSERT INTO @CustomerTotals (CustomerId, Total, Cnt)
SELECT CustomerId, SUM(Amount), COUNT(*) FROM Orders GROUP BY CustomerId;

SELECT CustomerId, Total, Cnt FROM @CustomerTotals WHERE Total > 1000 ORDER BY Total DESC;

-- Output (identical for all three):
-- CustomerId | Total   | Cnt
-- 101        | 2340.00 | 3
-- 102        | 2300.00 | 2

-- Result derived from an equivalent GROUP BY query on SQLite 3.49 (SQLite prints 2340.0 for
-- REAL; T-SQL shows DECIMAL(10,2) sums as 2340.00); not executed on SQL Server.
```

All three hold the same aggregate; they differ in lifetime and optimizer support. The CTE is expanded into the outer query each time it is referenced, `#temp` is materialized once and gets real statistics so the optimizer estimates well, and `@t` is cheap for tiny row counts but historically estimated as 1 row (deferred compilation in 2019+ / compat level 150 improves this).
हिंदी: CTE हर reference पर दोबारा चलता है; #temp एक बार बनकर stats के साथ reuse होता है; @t छोटे data के लिए ठीक है पर stats नहीं (2019+ में थोड़ा बेहतर)।

## [Q017. Dynamic SQL with sp_executesql](../../sqlserver-practice/01-tsql-fundamentals/017-dynamic-sql-sp-executesql.md)

**Q.**

Build an order search where the status and minimum amount are optional filters, using dynamic SQL. Show the safe version with `sp_executesql` and parameters, the unsafe `EXEC(@sql)` string-concatenation version, and how table/column names are handled safely.

**A.**

```sql
-- ============================================
-- SETUP
-- ============================================

CREATE TABLE Orders (
  OrderId    INT PRIMARY KEY,
  CustomerId INT NOT NULL,
  Status     VARCHAR(20) NOT NULL,
  Amount     DECIMAL(10,2) NOT NULL
);

INSERT INTO Orders (OrderId, CustomerId, Status, Amount) VALUES
  (1, 101, 'Shipped',  500.00),
  (2, 101, 'Pending', 1200.00),
  (3, 102, 'Shipped',  300.00),
  (4, 103, 'Pending',  750.00),
  (5, 104, 'Shipped',   90.00),
  (6, 102, 'Shipped', 2000.00);
GO

-- ============================================
-- SOLUTION: parameterized dynamic SQL
-- ============================================

DECLARE @Status    VARCHAR(20)   = 'Shipped';
DECLARE @MinAmount DECIMAL(10,2) = 300;
DECLARE @sql       NVARCHAR(MAX);

SET @sql = N'SELECT OrderId, CustomerId, Amount FROM dbo.Orders WHERE 1 = 1';

IF @Status IS NOT NULL
    SET @sql += N' AND Status = @pStatus';
IF @MinAmount IS NOT NULL
    SET @sql += N' AND Amount >= @pMinAmount';

SET @sql += N' ORDER BY OrderId;';

EXEC sys.sp_executesql
     @sql,
     N'@pStatus VARCHAR(20), @pMinAmount DECIMAL(10,2)',   -- parameter definitions
     @pStatus    = @Status,
     @pMinAmount = @MinAmount;

-- Output:
-- OrderId | CustomerId | Amount
-- 1       | 101        | 500.00
-- 3       | 102        | 300.00
-- 6       | 102        | 2000.00

-- Result derived from the equivalent parameterized query on SQLite 3.49; not executed on SQL Server.
-- (SQLite shows 500.0 instead of 500.00.)

-- ============================================
-- OUTPUT parameter from dynamic SQL
-- ============================================

DECLARE @Cnt INT;
EXEC sys.sp_executesql
     N'SELECT @c = COUNT(*) FROM dbo.Orders WHERE Status = @s',
     N'@s VARCHAR(20), @c INT OUTPUT',
     @s = 'Shipped',
     @c = @Cnt OUTPUT;
SELECT @Cnt AS ShippedCount;   -- 4 (rows 1, 3, 5, 6; hand-checked)

-- ============================================
-- Identifiers: whitelist + QUOTENAME
-- ============================================

DECLARE @SortCol SYSNAME = 'Amount';
IF @SortCol NOT IN ('OrderId', 'Amount', 'CustomerId')
    THROW 50001, 'Invalid sort column', 1;
SET @sql = N'SELECT OrderId, Amount FROM dbo.Orders ORDER BY ' + QUOTENAME(@SortCol) + N' DESC;';
EXEC sys.sp_executesql @sql;
```

The SQL text stays constant for a given filter combination, so SQL Server caches one plan and reuses it for different parameter values. Values never become part of the statement text, so `'; DROP TABLE ...` is just data. QUOTENAME wraps an identifier in brackets and doubles any `]`, and the whitelist is the real defence.
हिंदी: Query text वही रहता है तो एक ही plan cache होता है। Values text का हिस्सा नहीं बनतीं, इसलिए injection नहीं चलता। Identifier के लिए whitelist + QUOTENAME।

## [Q018. Collation and Case Sensitivity](../../sqlserver-practice/01-tsql-fundamentals/018-collation-and-case-sensitivity.md)

**Q.**

A login lookup `WHERE Name = 'ravi'` returns rows `Ravi`, `RAVI` and `ravi`. Why? How do you make one query case-sensitive without changing the column, how do you set a column's collation, and what is a collation conflict?

**A.**

```sql
-- ============================================
-- SETUP
-- ============================================

CREATE TABLE Customers (
  CustomerId INT PRIMARY KEY,
  Name       VARCHAR(50) NOT NULL
);

INSERT INTO Customers (CustomerId, Name) VALUES
  (1, 'Ravi'),
  (2, 'RAVI'),
  (3, 'ravi'),
  (4, 'Ravi Kumar');
GO

-- ============================================
-- SOLUTION
-- ============================================

-- 1) Default (case-insensitive) collation: all three spellings match
SELECT CustomerId, Name FROM Customers WHERE Name = 'ravi';

-- Output (with a *_CI_* database collation):
-- CustomerId | Name
-- 1          | Ravi
-- 2          | RAVI
-- 3          | ravi

-- 2) Force case-sensitive comparison for this query only
SELECT CustomerId, Name
FROM Customers
WHERE Name = 'ravi' COLLATE SQL_Latin1_General_CP1_CS_AS;

-- Output:
-- CustomerId | Name
-- 3          | ravi

-- Results derived from SQLite 3.49 using COLLATE NOCASE and COLLATE BINARY as stand-ins for
-- CI and CS; not executed on SQL Server (assumes a case-insensitive database collation).

-- 3) Set a collation on a column at creation time or later
ALTER TABLE Customers
  ALTER COLUMN Name VARCHAR(50) COLLATE Latin1_General_100_CS_AS NOT NULL;

-- 4) Inspect collations
SELECT name, collation_name FROM sys.databases WHERE name = DB_NAME();
SELECT name, collation_name FROM sys.columns
WHERE object_id = OBJECT_ID('dbo.Customers') AND collation_name IS NOT NULL;
-- (Values depend on your server; not shown.)
```

Comparison uses the collation of the operands: column collation if the column is involved, else the database default. `COLLATE` on the literal makes the explicit collation win, so the compare becomes case-sensitive for that predicate. Note it can make the predicate non-SARGable on an index built with a different collation.
हिंदी: Column का collation compare तय करता है; literal पर COLLATE लगाने से वही चलता है। पर index का collation अलग हो तो seek नहीं मिलता।

## [Q019. Schemas and Object Naming](../../sqlserver-practice/01-tsql-fundamentals/019-schemas-and-object-naming.md)

**Q.**

Organize an app into `sales` and `hr` schemas, create tables in them, grant a role access to one schema only, and explain the 4-part name, the default `dbo` schema, and why you should always schema-qualify object names.

**A.**

```sql
-- ============================================
-- SETUP
-- ============================================

CREATE SCHEMA sales AUTHORIZATION dbo;
GO
CREATE SCHEMA hr AUTHORIZATION dbo;
GO

CREATE TABLE sales.Orders (
  OrderId INT PRIMARY KEY,
  Amount  DECIMAL(10,2) NOT NULL
);

CREATE TABLE hr.Employees (
  EmployeeId INT PRIMARY KEY,
  Name       VARCHAR(100) NOT NULL
);

INSERT INTO sales.Orders (OrderId, Amount) VALUES (1, 500.00), (2, 300.00);
INSERT INTO hr.Employees (EmployeeId, Name) VALUES (1, 'Asha');
GO

-- ============================================
-- SOLUTION
-- ============================================

-- Always schema-qualify
SELECT o.OrderId, o.Amount FROM sales.Orders AS o;

-- Output:
-- OrderId | Amount
-- 1       | 500.00
-- 2       | 300.00

-- List objects per schema
SELECT s.name AS SchemaName, t.name AS TableName
FROM sys.tables AS t
JOIN sys.schemas AS s ON s.schema_id = t.schema_id
WHERE s.name IN ('sales', 'hr')
ORDER BY s.name;

-- Output:
-- SchemaName | TableName
-- hr         | Employees
-- sales      | Orders

-- Security at schema level: reporting role may read sales only
CREATE ROLE ReportingReader;
GRANT SELECT ON SCHEMA::sales TO ReportingReader;
DENY  SELECT ON SCHEMA::hr    TO ReportingReader;

-- Move an object to another schema
ALTER SCHEMA hr TRANSFER sales.Orders;   -- (just shows syntax; permissions on the object are reset)

-- Result of the first SELECT derived from SQLite 3.49 with ATTACH DATABASE as stand-in schemas;
-- sys.* catalog views, roles and GRANT are not available there: not executed on SQL Server.
```

Objects belong to a schema, not to a user, so ownership changes do not break code. Granting on `SCHEMA::sales` covers every current and future table, view and procedure in it. Qualified names let the engine reuse one plan per object instead of resolving per-user.
हिंदी: Object schema का होता है, user का नहीं। GRANT ON SCHEMA से उस schema की सारी present/future objects पर permission मिलती है।

## [Q020. @@ROWCOUNT, @@ERROR and System Functions](../../sqlserver-practice/01-tsql-fundamentals/020-rowcount-error-and-system-functions.md)

**Q.**

After an UPDATE, how do you know how many rows changed? Show why `@@ROWCOUNT` and `@@ERROR` must be captured immediately, when to use `ROWCOUNT_BIG()`, and name the system functions an interviewer expects you to know (`@@TRANCOUNT`, `SCOPE_IDENTITY()`, `@@VERSION`, `DB_NAME()`, `SYSDATETIME()`).

**A.**

```sql
-- ============================================
-- SETUP
-- ============================================

CREATE TABLE Orders (
  OrderId INT PRIMARY KEY,
  Status  VARCHAR(20) NOT NULL,
  Amount  DECIMAL(10,2) NOT NULL
);

INSERT INTO Orders (OrderId, Status, Amount) VALUES
  (1, 'Pending', 500.00),
  (2, 'Pending', 300.00),
  (3, 'Shipped', 750.00);
GO

-- ============================================
-- SOLUTION: capture both in ONE statement
-- ============================================

DECLARE @Rows INT, @Err INT;

UPDATE Orders SET Status = 'Cancelled' WHERE Status = 'Pending';

SELECT @Rows = @@ROWCOUNT, @Err = @@ERROR;     -- one SELECT reads both before either is reset

IF @Rows = 0
    PRINT 'No rows matched';
ELSE
    PRINT CONCAT(@Rows, ' rows cancelled, error = ', @Err);

-- Output (Messages tab):
-- 2 rows cancelled, error = 0

-- Zero-row UPDATE
UPDATE Orders SET Status = 'X' WHERE OrderId = 999;
SELECT @@ROWCOUNT AS RowsAffected;
-- Output:
-- RowsAffected
-- 0

-- Counts (2 and 0) derived from the equivalent UPDATEs on SQLite 3.49 (cursor.rowcount);
-- @@ERROR / @@ROWCOUNT semantics are per Microsoft docs; not executed on SQL Server.

-- ============================================
-- Other system functions worth knowing
-- ============================================

SELECT
    @@TRANCOUNT      AS OpenTransactions,   -- 0 outside a transaction
    DB_NAME()        AS CurrentDb,
    SUSER_SNAME()    AS LoginName,
    SYSDATETIME()    AS ServerTimeHighPrecision,
    ROWCOUNT_BIG()   AS BigRowCount;        -- bigint version, for statements touching > 2 billion rows
-- (Values depend on the server and session; not shown.)
```

`SELECT @Rows = @@ROWCOUNT, @Err = @@ERROR` runs as one statement, so both globals still describe the UPDATE when they are read. Later statements overwrite them (SET options, BEGIN TRAN, COMMIT and an IF test all reset @@ROWCOUNT to 0 per docs), so the safe habit is capture-first. `@@ROWCOUNT` is an INT and overflows past 2,147,483,647 rows, hence `ROWCOUNT_BIG()`.
हिंदी: दोनों को एक ही SELECT में पढ़ो ताकि UPDATE की value बची रहे। IF के बाद @@ROWCOUNT 0 हो जाता है। बहुत बड़ी tables के लिए ROWCOUNT_BIG()।
