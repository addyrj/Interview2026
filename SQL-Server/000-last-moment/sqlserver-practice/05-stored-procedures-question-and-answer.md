# Stored Procedures Q&A

## Important scenario Q&A

**Q. A procedure rolls back but the API still sends a success result. What contract is missing?**

**A.** Communicate failure through controlled status or error semantics. Verify rollback and caller behavior with a fixture failure after a write.

## [Q068. What Is a Stored Procedure — CREATE, ALTER, EXECUTE](../../sqlserver-practice/05-stored-procedures/068-what-is-a-stored-procedure-create-alter-execute.md)

**Q.**

Create a stored procedure `dbo.usp_GetCustomerOrders` that returns the orders of one customer, newest first. Show how to execute it (positional, named, EXEC vs sp_executesql), how to change it without losing permissions (ALTER vs DROP/CREATE), and why a procedure is better than ad-hoc SQL from the application.

**A.**

```sql
-- ============================================
-- SETUP
-- ============================================
CREATE TABLE dbo.Customers (
    CustomerId INT         NOT NULL PRIMARY KEY,
    Name       VARCHAR(50) NOT NULL,
    City       VARCHAR(50) NOT NULL
);

CREATE TABLE dbo.Orders (
    OrderId    INT           NOT NULL PRIMARY KEY,
    CustomerId INT           NOT NULL REFERENCES dbo.Customers (CustomerId),
    OrderDate  DATE          NOT NULL,
    Amount     DECIMAL(10,2) NOT NULL,
    Status     VARCHAR(20)   NOT NULL
);

INSERT INTO dbo.Customers (CustomerId, Name, City) VALUES
 (101, 'Asha', 'Mumbai'), (102, 'Ravi', 'Delhi'), (103, 'Meena', 'Pune');

INSERT INTO dbo.Orders (OrderId, CustomerId, OrderDate, Amount, Status) VALUES
 (1, 101, '2024-01-10', 500.00, 'Shipped'),
 (2, 101, '2024-02-10', 250.50, 'Pending'),
 (3, 102, '2024-01-15', 100.00, 'Pending');
GO

-- ============================================
-- CREATE
-- ============================================
CREATE PROCEDURE dbo.usp_GetCustomerOrders
    @CustomerId INT
AS
BEGIN
    SET NOCOUNT ON;

    SELECT OrderId, OrderDate, Amount, Status
    FROM dbo.Orders
    WHERE CustomerId = @CustomerId
    ORDER BY OrderDate DESC;
END;
GO

-- ============================================
-- EXECUTE
-- ============================================
EXEC dbo.usp_GetCustomerOrders 101;                    -- positional
EXEC dbo.usp_GetCustomerOrders @CustomerId = 101;      -- named (preferred: survives parameter reordering)

-- EXPECTED OUTPUT (result derived from equivalent SELECT on SQLite; procedure itself not executed on SQL Server):
-- OrderId | OrderDate  | Amount | Status
-- 2       | 2024-02-10 | 250.50 | Pending
-- 1       | 2024-01-10 | 500.00 | Shipped
GO

-- ============================================
-- ALTER (keeps permissions, dependencies, object id) — add an optional status filter
-- ============================================
ALTER PROCEDURE dbo.usp_GetCustomerOrders
    @CustomerId INT,
    @Status     VARCHAR(20) = NULL          -- default makes it optional: old callers keep working
AS
BEGIN
    SET NOCOUNT ON;

    SELECT OrderId, OrderDate, Amount, Status
    FROM dbo.Orders
    WHERE CustomerId = @CustomerId
      AND (@Status IS NULL OR Status = @Status)
    ORDER BY OrderDate DESC;
END;
GO

EXEC dbo.usp_GetCustomerOrders @CustomerId = 101, @Status = 'Pending';
-- 2 | 2024-02-10 | 250.50 | Pending            (equivalent query on SQLite)

-- CREATE OR ALTER (SQL Server 2016 SP1+ / Azure SQL) = idempotent deployment script
-- CREATE OR ALTER PROCEDURE dbo.usp_GetCustomerOrders ... AS ...

-- Inspect the definition
EXEC sp_helptext 'dbo.usp_GetCustomerOrders';
SELECT OBJECT_DEFINITION(OBJECT_ID('dbo.usp_GetCustomerOrders'));
```

CREATE stores the batch as a database object; the first EXEC compiles an execution plan that is cached and reused for later calls with other parameter values. ALTER replaces the body in place, so GRANT EXECUTE permissions and dependencies survive, whereas DROP + CREATE loses them. SET NOCOUNT ON suppresses the "N rows affected" messages that otherwise add round-trip noise.
हिंदी: ALTER करने से permissions बनी रहती हैं, DROP+CREATE में चली जाती हैं। Default parameter से पुराने callers नहीं टूटते।

## [Q069. Input and OUTPUT Parameters](../../sqlserver-practice/05-stored-procedures/069-input-and-output-parameters.md)

**Q.**

Write `dbo.usp_GetCustomerOrderSummary` that takes a `@CustomerId` and returns, through OUTPUT parameters, the number of orders and the total amount. Show how to call it from T-SQL and from Node.js using the `mssql` package, and what happens for a customer with no orders.

**A.**

```sql
-- ============================================
-- SETUP (same tables as Q068)
-- ============================================
CREATE TABLE dbo.Customers (CustomerId INT NOT NULL PRIMARY KEY, Name VARCHAR(50) NOT NULL);
CREATE TABLE dbo.Orders (
    OrderId    INT           NOT NULL PRIMARY KEY,
    CustomerId INT           NOT NULL REFERENCES dbo.Customers (CustomerId),
    OrderDate  DATE          NOT NULL,
    Amount     DECIMAL(10,2) NOT NULL,
    Status     VARCHAR(20)   NOT NULL
);

INSERT INTO dbo.Customers (CustomerId, Name) VALUES (101, 'Asha'), (102, 'Ravi'), (103, 'Meena');
INSERT INTO dbo.Orders (OrderId, CustomerId, OrderDate, Amount, Status) VALUES
 (1, 101, '2024-01-10', 500.00, 'Shipped'),
 (2, 101, '2024-02-10', 250.50, 'Pending'),
 (3, 102, '2024-01-15', 100.00, 'Pending');
GO

-- ============================================
-- PROCEDURE
-- ============================================
CREATE PROCEDURE dbo.usp_GetCustomerOrderSummary
    @CustomerId  INT,
    @OrderCount  INT           OUTPUT,
    @TotalAmount DECIMAL(12,2) OUTPUT
AS
BEGIN
    SET NOCOUNT ON;

    SELECT @OrderCount  = COUNT(*),
           @TotalAmount = ISNULL(SUM(Amount), 0)       -- SUM over no rows is NULL; return 0.00 instead
    FROM dbo.Orders
    WHERE CustomerId = @CustomerId;
END;
GO

-- ============================================
-- CALL FROM T-SQL
-- ============================================
DECLARE @cnt INT, @total DECIMAL(12,2);

EXEC dbo.usp_GetCustomerOrderSummary
     @CustomerId  = 101,
     @OrderCount  = @cnt   OUTPUT,       -- OUTPUT keyword required here too
     @TotalAmount = @total OUTPUT;

SELECT @cnt AS OrderCount, @total AS TotalAmount;

-- EXPECTED OUTPUT (values derived from equivalent aggregate query on SQLite; procedure not executed on SQL Server):
-- customer 101 -> OrderCount = 2, TotalAmount = 750.50
-- customer 102 -> OrderCount = 1, TotalAmount = 100.00
-- customer 103 -> OrderCount = 0, TotalAmount = 0.00   (no orders: COUNT is 0, SUM was NULL -> ISNULL)
```

```js
// ============================================
// NODE.JS (mssql package) — not executed here
// ============================================
const sql = require('mssql');

async function getSummary(pool, customerId) {
  const result = await pool.request()
    .input('CustomerId', sql.Int, customerId)
    .output('OrderCount', sql.Int)
    .output('TotalAmount', sql.Decimal(12, 2))
    .execute('dbo.usp_GetCustomerOrderSummary');

  return result.output;   // { OrderCount: 2, TotalAmount: 750.5 }
}
```

The procedure assigns to the parameters with SELECT @var = ..., and on return SQL Server copies their final values back into the caller's variables, but only for parameters flagged OUTPUT at both ends. ISNULL guards the empty-set case where SUM would return NULL. `mssql` declares the types with `.output()` and exposes the values as `result.output`.
हिंदी: Procedure के अंदर value assign होती है, caller के variable में वापस कॉपी होती है। Empty customer पर SUM = NULL, इसलिए ISNULL।

## [Q070. RETURN Codes vs OUTPUT Params vs Result Sets](../../sqlserver-practice/05-stored-procedures/070-return-codes-vs-output-params-vs-result-sets.md)

**Q.**

A procedure `dbo.usp_CancelOrder` must tell the caller whether the cancel worked (success, not found, already shipped), give back the new status, and optionally return the updated order row. Which of RETURN code, OUTPUT parameter and result set do you use for what, and how does the Node.js `mssql` driver expose each one?

**A.**

```sql
-- ============================================
-- SETUP
-- ============================================
CREATE TABLE dbo.Orders (
    OrderId    INT           NOT NULL PRIMARY KEY,
    CustomerId INT           NOT NULL,
    Amount     DECIMAL(10,2) NOT NULL,
    Status     VARCHAR(20)   NOT NULL
);

INSERT INTO dbo.Orders (OrderId, CustomerId, Amount, Status) VALUES
 (1, 101, 500.00, 'Shipped'),
 (2, 101, 250.50, 'Pending'),
 (3, 102, 100.00, 'Pending');
GO

-- ============================================
-- PROCEDURE: all three channels
-- ============================================
CREATE PROCEDURE dbo.usp_CancelOrder
    @OrderId   INT,
    @NewStatus VARCHAR(20) OUTPUT          -- channel 2: scalar out
AS
BEGIN
    SET NOCOUNT ON;

    DECLARE @CurrentStatus VARCHAR(20);
    SELECT @CurrentStatus = Status FROM dbo.Orders WHERE OrderId = @OrderId;

    IF @CurrentStatus IS NULL
    BEGIN
        SET @NewStatus = NULL;
        RETURN 1;                          -- channel 1: 1 = order not found
    END;

    IF @CurrentStatus = 'Shipped'
    BEGIN
        SET @NewStatus = @CurrentStatus;
        RETURN 2;                          -- 2 = already shipped, cannot cancel
    END;

    UPDATE dbo.Orders SET Status = 'Cancelled' WHERE OrderId = @OrderId;
    SET @NewStatus = 'Cancelled';

    SELECT OrderId, CustomerId, Amount, Status     -- channel 3: result set
    FROM dbo.Orders WHERE OrderId = @OrderId;

    RETURN 0;                              -- 0 = success (also the default if RETURN is omitted)
END;
GO

-- ============================================
-- CALLING IT
-- ============================================
DECLARE @rc INT, @st VARCHAR(20);

EXEC @rc = dbo.usp_CancelOrder @OrderId = 2,  @NewStatus = @st OUTPUT;
SELECT @rc AS ReturnCode, @st AS NewStatus;     -- 0, Cancelled   (+ one result-set row for order 2)

EXEC @rc = dbo.usp_CancelOrder @OrderId = 1,  @NewStatus = @st OUTPUT;
SELECT @rc AS ReturnCode, @st AS NewStatus;     -- 2, Shipped

EXEC @rc = dbo.usp_CancelOrder @OrderId = 99, @NewStatus = @st OUTPUT;
SELECT @rc AS ReturnCode, @st AS NewStatus;     -- 1, NULL

-- EXPECTED OUTPUT: derived by hand from the procedure logic against the 3 sample rows
-- (order 2 is Pending -> cancelled; order 1 is Shipped -> code 2; order 99 does not exist -> code 1).
-- Not executed on SQL Server; no equivalent engine for T-SQL procedures.
```

```js
// ============================================
// NODE.JS (mssql) — how each channel appears (not executed here)
// ============================================
const result = await pool.request()
  .input('OrderId', sql.Int, 2)
  .output('NewStatus', sql.VarChar(20))
  .execute('dbo.usp_CancelOrder');

result.returnValue;     // 0   <- RETURN code
result.output;          // { NewStatus: 'Cancelled' }   <- OUTPUT params
result.recordset;       // [{ OrderId: 2, CustomerId: 101, Amount: 250.5, Status: 'Cancelled' }]  <- result set

if (result.returnValue === 1) throw new NotFoundError();
if (result.returnValue === 2) throw new ConflictError('already shipped');
```

RETURN ends the procedure immediately and delivers a single INT that the caller captures with `EXEC @rc = ...`; it is meant for status, not data. OUTPUT parameters copy scalar values back, and every SELECT that is not an assignment streams a result set to the client. `mssql` maps these to `returnValue`, `output` and `recordset(s)`, so the API layer can translate codes into HTTP 404/409.
हिंदी: RETURN से procedure तुरंत ख़त्म होता है और INT code मिलता है। Data हमेशा result set से, छोटी values OUTPUT से।

## [Q071. Default Parameters and Optional Filters (Catch-All Query)](../../sqlserver-practice/05-stored-procedures/071-default-parameters-optional-filters.md)

**Q.**

Write `dbo.usp_SearchOrders` with optional filters: `@CustomerId`, `@Status`, `@MinAmount`. If a parameter is not passed (NULL), that filter must be ignored. Make it perform well — the classic `(@p IS NULL OR col = @p)` catch-all has a plan-caching problem. How do you fix it?

**A.**

```sql
-- ============================================
-- SETUP
-- ============================================

CREATE TABLE dbo.Orders (
  OrderId     INT           NOT NULL PRIMARY KEY,
  CustomerId  INT           NOT NULL,
  Status      VARCHAR(20)   NOT NULL,
  Amount      DECIMAL(10,2) NOT NULL,
  OrderDate   DATE          NOT NULL
);
GO

INSERT INTO dbo.Orders (OrderId, CustomerId, Status, Amount, OrderDate) VALUES
  (1, 101, 'Shipped',   250.00,  '2024-01-05'),
  (2, 101, 'Pending',    80.00,  '2024-02-10'),
  (3, 102, 'Shipped',  1200.00,  '2024-02-14'),
  (4, 103, 'Cancelled',  45.50,  '2024-03-01'),
  (5, 102, 'Pending',   310.00,  '2024-03-09'),
  (6, 104, 'Shipped',    99.99,  '2024-03-15'),
  (7, 101, 'Shipped',   560.00,  '2024-04-02');
GO

-- ============================================
-- SOLUTION: catch-all with OPTION (RECOMPILE)
-- ============================================

CREATE OR ALTER PROCEDURE dbo.usp_SearchOrders   -- CREATE OR ALTER: SQL Server 2016 SP1+
    @CustomerId INT           = NULL,
    @Status     VARCHAR(20)   = NULL,
    @MinAmount  DECIMAL(10,2) = NULL
AS
BEGIN
    SET NOCOUNT ON;

    SELECT OrderId, CustomerId, Status, Amount
    FROM dbo.Orders
    WHERE (@CustomerId IS NULL OR CustomerId = @CustomerId)
      AND (@Status     IS NULL OR Status     = @Status)
      AND (@MinAmount  IS NULL OR Amount    >= @MinAmount)
    ORDER BY OrderId
    OPTION (RECOMPILE);   -- optimizer sees actual values, removes the dead "IS NULL" branches
END;
GO

-- ============================================
-- EXEC examples (named params: order does not matter)
-- ============================================

EXEC dbo.usp_SearchOrders @Status = 'Shipped', @MinAmount = 200;
-- Expected output (result derived from equivalent query on SQLite; not executed on SQL Server):
-- OrderId | CustomerId | Status  | Amount
-- 1       | 101        | Shipped | 250.00
-- 3       | 102        | Shipped | 1200.00
-- 7       | 101        | Shipped | 560.00

EXEC dbo.usp_SearchOrders @CustomerId = 101;
-- OrderId | CustomerId | Status  | Amount
-- 1       | 101        | Shipped | 250.00
-- 2       | 101        | Pending | 80.00
-- 7       | 101        | Shipped | 560.00

EXEC dbo.usp_SearchOrders;   -- no params = all 7 rows
```

Note: the plan/RECOMPILE behaviour itself is not executed on SQL Server; it is per Microsoft docs. The filter logic output was verified on SQLite (NULL params bound as NULL).

When a parameter is NULL, `@p IS NULL` is true and the whole OR is true, so the filter is skipped. `OPTION (RECOMPILE)` compiles the statement with the runtime values (parameter embedding), so a NULL branch is folded away and a seek on a useful index becomes possible.
हिंदी: NULL आने पर condition true हो जाती है → filter skip। RECOMPILE से हर call पर नया plan बनता है जो actual values देखता है।

## [Q072. Procedures with Transactions](../../sqlserver-practice/05-stored-procedures/072-procedures-with-transactions.md)

**Q.**

Write `dbo.usp_TransferStock` that moves quantity between two warehouses atomically. It must roll back everything on failure, and it must work correctly whether or not the caller already opened a transaction (nested calls). What are `XACT_ABORT`, `@@TRANCOUNT` and `XACT_STATE()` for?

**A.**

```sql
-- ============================================
-- SETUP
-- ============================================

CREATE TABLE dbo.WarehouseStock (
  WarehouseId INT NOT NULL,
  ProductId   INT NOT NULL,
  Qty         INT NOT NULL CONSTRAINT CK_WarehouseStock_Qty CHECK (Qty >= 0),
  CONSTRAINT PK_WarehouseStock PRIMARY KEY (WarehouseId, ProductId)
);
GO

INSERT INTO dbo.WarehouseStock (WarehouseId, ProductId, Qty) VALUES
  (1, 500, 40),
  (2, 500, 10);
GO

-- ============================================
-- SOLUTION
-- ============================================

CREATE OR ALTER PROCEDURE dbo.usp_TransferStock
    @FromWarehouse INT,
    @ToWarehouse   INT,
    @ProductId     INT,
    @Qty           INT
AS
BEGIN
    SET NOCOUNT ON;
    SET XACT_ABORT ON;                       -- any run-time error -> rollback + abort batch

    DECLARE @startedTran BIT = 0;
    IF @@TRANCOUNT = 0
    BEGIN
        BEGIN TRANSACTION;                   -- only the outermost caller owns the transaction
        SET @startedTran = 1;
    END;

    BEGIN TRY
        UPDATE dbo.WarehouseStock SET Qty = Qty - @Qty
        WHERE WarehouseId = @FromWarehouse AND ProductId = @ProductId;   -- CHECK blocks negative qty

        UPDATE dbo.WarehouseStock SET Qty = Qty + @Qty
        WHERE WarehouseId = @ToWarehouse AND ProductId = @ProductId;

        IF @startedTran = 1 COMMIT TRANSACTION;
    END TRY
    BEGIN CATCH
        IF @startedTran = 1 AND XACT_STATE() <> 0 ROLLBACK TRANSACTION;
        THROW;                               -- re-raise original error to the caller (SQL Server 2012+)
    END CATCH;
END;
GO

EXEC dbo.usp_TransferStock @FromWarehouse = 1, @ToWarehouse = 2, @ProductId = 500, @Qty = 15;
SELECT WarehouseId, Qty FROM dbo.WarehouseStock ORDER BY WarehouseId;
-- Expected (hand-checked arithmetic: 40-15 and 10+15; not executed on SQL Server):
-- WarehouseId | Qty
-- 1           | 25
-- 2           | 25

EXEC dbo.usp_TransferStock 1, 2, 500, 100;
-- Fails: the CHECK constraint (Qty >= 0) rejects 25 - 100. Both updates are rolled back, error is re-thrown.
-- (Exact error number/text not shown here; it is a CHECK constraint violation per Microsoft docs.)
SELECT WarehouseId, Qty FROM dbo.WarehouseStock ORDER BY WarehouseId;
-- WarehouseId | Qty     <- unchanged
-- 1           | 25
-- 2           | 25
```

Note: transaction/rollback behaviour is not executed on SQL Server; behaviour per Microsoft docs. No equivalent-engine run was possible for TRY/CATCH.

Both UPDATEs sit in one transaction, so either both are committed or neither. `XACT_ABORT ON` guarantees rollback even for errors TRY/CATCH would not catch cleanly, and `@startedTran` keeps nested calls safe because only the owner commits or rolls back.
हिंदी: दोनों UPDATE एक transaction में — या दोनों होंगे या कोई नहीं। सिर्फ outermost procedure commit/rollback करता है।

## [Q073. TRY...CATCH Inside Procedures (ERROR_NUMBER, ERROR_MESSAGE, THROW)](../../sqlserver-practice/05-stored-procedures/073-try-catch-inside-procedures.md)

**Q.**

Write a procedure `dbo.usp_AddPayment` that inserts a payment, logs any failure into an `ErrorLog` table (number, severity, message, procedure, line) and then re-raises the error to the caller. What is the difference between `THROW` and `RAISERROR`, and what errors can TRY...CATCH NOT catch?

**A.**

```sql
-- ============================================
-- SETUP
-- ============================================

CREATE TABLE dbo.Payments (
  PaymentId  INT IDENTITY(1,1) PRIMARY KEY,
  OrderId    INT           NOT NULL,
  Amount     DECIMAL(10,2) NOT NULL CONSTRAINT CK_Payments_Amount CHECK (Amount > 0),
  PaidAt     DATETIME2(0)  NOT NULL CONSTRAINT DF_Payments_PaidAt DEFAULT SYSUTCDATETIME()
);
GO

CREATE TABLE dbo.ErrorLog (
  ErrorLogId   INT IDENTITY(1,1) PRIMARY KEY,
  ErrorTime    DATETIME2(0)  NOT NULL DEFAULT SYSUTCDATETIME(),
  ErrorNumber  INT           NULL,
  Severity     INT           NULL,
  ErrorState   INT           NULL,
  ProcName     NVARCHAR(128) NULL,
  ErrorLine    INT           NULL,
  ErrorMessage NVARCHAR(4000) NULL
);
GO

-- ============================================
-- SOLUTION
-- ============================================

CREATE OR ALTER PROCEDURE dbo.usp_AddPayment
    @OrderId INT,
    @Amount  DECIMAL(10,2)
AS
BEGIN
    SET NOCOUNT ON;
    SET XACT_ABORT ON;

    BEGIN TRY
        BEGIN TRANSACTION;
            INSERT INTO dbo.Payments (OrderId, Amount) VALUES (@OrderId, @Amount);
        COMMIT TRANSACTION;
    END TRY
    BEGIN CATCH
        IF XACT_STATE() <> 0 ROLLBACK TRANSACTION;   -- roll back FIRST, otherwise the log insert is rolled back too

        INSERT INTO dbo.ErrorLog (ErrorNumber, Severity, ErrorState, ProcName, ErrorLine, ErrorMessage)
        VALUES (ERROR_NUMBER(), ERROR_SEVERITY(), ERROR_STATE(), ERROR_PROCEDURE(), ERROR_LINE(), ERROR_MESSAGE());

        THROW;   -- re-raise the ORIGINAL error (must be the statement right after a previous one ending with ;)
    END CATCH;
END;
GO

EXEC dbo.usp_AddPayment @OrderId = 1, @Amount = 250.00;   -- succeeds, 1 row in Payments
EXEC dbo.usp_AddPayment @OrderId = 2, @Amount = -5.00;     -- CHECK violation -> logged, re-thrown to caller

SELECT ErrorNumber, ProcName, ErrorMessage FROM dbo.ErrorLog;
-- Expected: one row; ProcName = NULL or the procedure name depending on the error source (an error raised by the
-- INSERT inside the proc reports the proc name). ErrorNumber/message text come from SQL Server's CHECK-violation error.
-- Not executed on SQL Server; I am deliberately not quoting the exact number/text. TRY...CATCH has no equivalent
-- engine here to run.

-- Custom business error with your own number (>= 50000):
-- THROW 50001, 'Payment amount must be positive.', 1;
```

CATCH captures the error context before any other statement resets it, so the log row has the true number/line/procedure. Rolling back before logging keeps the log row, and `THROW;` preserves the original error number and state so the Node.js caller sees the real failure.
हिंदी: पहले rollback, फिर log, फिर `THROW;` — ताकि log बचे और caller को असली error मिले।

## [Q074. SET NOCOUNT ON — Why It Matters](../../sqlserver-practice/05-stored-procedures/074-set-nocount-on-why-it-matters.md)

**Q.**

Why does nearly every SQL Server stored procedure start with `SET NOCOUNT ON`? What exactly does it suppress, how can forgetting it break a Node.js (`mssql`/tedious) or ADO.NET client, and does it affect `@@ROWCOUNT`?

**A.**

```sql
-- ============================================
-- SETUP
-- ============================================

CREATE TABLE dbo.AuditLog (
  AuditId   INT IDENTITY(1,1) PRIMARY KEY,
  Action    VARCHAR(50)  NOT NULL,
  LoggedAt  DATETIME2(0) NOT NULL DEFAULT SYSUTCDATETIME()
);
GO

CREATE TABLE dbo.Orders (
  OrderId INT PRIMARY KEY,
  Status  VARCHAR(20) NOT NULL
);
INSERT INTO dbo.Orders VALUES (1, 'Pending'), (2, 'Pending'), (3, 'Shipped');
GO

-- ============================================
-- SOLUTION
-- ============================================

CREATE OR ALTER PROCEDURE dbo.usp_ShipOrders_NoCount
AS
BEGIN
    SET NOCOUNT ON;                                   -- first line, always

    UPDATE dbo.Orders SET Status = 'Shipped' WHERE Status = 'Pending';
    DECLARE @n INT = @@ROWCOUNT;                      -- @@ROWCOUNT is NOT affected by NOCOUNT

    INSERT INTO dbo.AuditLog (Action) VALUES ('ShipOrders');

    SELECT @n AS RowsShipped;                         -- the only result the client should see
END;
GO

EXEC dbo.usp_ShipOrders_NoCount;
-- Expected: RowsShipped = 2   (hand-checked: two rows have Status = 'Pending'; not executed on SQL Server)
-- Messages tab: no "(2 rows affected)" / "(1 row affected)" lines for the UPDATE and INSERT.

-- Without SET NOCOUNT ON the same call emits additional DONE_IN_PROC messages for the UPDATE and the INSERT
-- before the SELECT result set (per Microsoft docs).
-- Node.js: with mssql, result.rowsAffected is an array with one entry per statement/result when counts are ON;
-- with NOCOUNT ON the array only reflects what the procedure explicitly returns.
```

Each DML statement normally generates a small message packet; in a loop of 10,000 inserts that is 10,000 extra round-trip fragments. Turning it off cuts traffic and removes surprises for drivers that treat the first "done" token as the result. `@@ROWCOUNT` is still set — it is a session value, not a message.
हिंदी: हर statement का message network पर जाता है — बंद करने से performance बेहतर। `@@ROWCOUNT` unaffected रहता है।

## [Q075. Calling a Procedure from Node.js (mssql)](../../sqlserver-practice/05-stored-procedures/075-calling-a-procedure-from-nodejs-mssql.md)

**Q.**

From an Express route, call `dbo.usp_GetCustomerOrders @CustomerId, @MinAmount, @TotalRows OUTPUT`, read both the result set and the OUTPUT parameter and the RETURN value, use a shared connection pool, and handle SQL errors safely.

**A.**

```sql
-- ============================================
-- SETUP (T-SQL side)
-- ============================================

CREATE TABLE dbo.Orders (
  OrderId    INT           NOT NULL PRIMARY KEY,
  CustomerId INT           NOT NULL,
  Amount     DECIMAL(10,2) NOT NULL
);
INSERT INTO dbo.Orders VALUES (1, 101, 250.00), (2, 101, 80.00), (3, 102, 1200.00), (7, 101, 560.00);
GO

CREATE OR ALTER PROCEDURE dbo.usp_GetCustomerOrders
    @CustomerId INT,
    @MinAmount  DECIMAL(10,2) = 0,
    @TotalRows  INT OUTPUT
AS
BEGIN
    SET NOCOUNT ON;

    SELECT @TotalRows = COUNT(*) FROM dbo.Orders WHERE CustomerId = @CustomerId AND Amount >= @MinAmount;

    SELECT OrderId, Amount FROM dbo.Orders
    WHERE CustomerId = @CustomerId AND Amount >= @MinAmount
    ORDER BY OrderId;

    RETURN 0;   -- status code (0 = success by convention)
END;
GO

-- T-SQL equivalent of what Node does:
DECLARE @total INT, @rc INT;
EXEC @rc = dbo.usp_GetCustomerOrders @CustomerId = 101, @MinAmount = 100, @TotalRows = @total OUTPUT;
SELECT @rc AS ReturnCode, @total AS TotalRows;
-- Expected (hand-checked on the 4 sample rows; not executed on SQL Server):
-- result set: (1, 250.00), (7, 560.00)
-- ReturnCode = 0, TotalRows = 2
```

```javascript
// ============================================
// db.js  -- ONE pool for the whole process
// ============================================
const sql = require('mssql');

const config = {
  server: process.env.DB_SERVER,            // e.g. myserver.database.windows.net (Azure SQL)
  database: process.env.DB_NAME,
  user: process.env.DB_USER,
  password: process.env.DB_PASSWORD,
  options: { encrypt: true, trustServerCertificate: false },  // encrypt required for Azure SQL
  pool: { max: 10, min: 0, idleTimeoutMillis: 30000 },
};

const poolPromise = new sql.ConnectionPool(config).connect();   // reuse everywhere
module.exports = { sql, poolPromise };

// ============================================
// route.js
// ============================================
const { sql, poolPromise } = require('./db');

app.get('/customers/:id/orders', async (req, res, next) => {
  try {
    const pool = await poolPromise;
    const result = await pool.request()
      .input('CustomerId', sql.Int, Number(req.params.id))
      .input('MinAmount', sql.Decimal(10, 2), Number(req.query.min ?? 0))
      .output('TotalRows', sql.Int)
      .execute('dbo.usp_GetCustomerOrders');

    res.json({
      rows: result.recordset,                // first result set
      total: result.output.TotalRows,        // OUTPUT parameter
      status: result.returnValue,            // RETURN code
    });
  } catch (err) {
    // err.number = SQL Server error number, err.message, err.procName, err.lineNumber (tedious RequestError)
    next(err);
  }
});
// Node code is illustrative, not executed here (no SQL Server available).
```

`execute()` uses the RPC protocol with typed parameters, so values never get concatenated into SQL text. A single pool avoids the cost of opening a connection per request (and exhausting Azure SQL connection limits), and OUTPUT/RETURN values come back on the same result object.
हिंदी: `execute()` = typed RPC call, injection नहीं। एक pool reuse करो; OUTPUT और RETURN उसी result में आते हैं।

## [Q076. Table-Valued Parameters](../../sqlserver-practice/05-stored-procedures/076-table-valued-parameters.md)

**Q.**

A Node.js service needs to fetch 500 orders by id (or bulk-update their status) in ONE procedure call. How do you pass a list of ids/rows into a stored procedure? Show a user-defined table type, a procedure with a `READONLY` table-valued parameter, and the `mssql` call.

**A.**

```sql
-- ============================================
-- SETUP
-- ============================================

CREATE TABLE dbo.Orders (
  OrderId INT PRIMARY KEY,
  Status  VARCHAR(20) NOT NULL
);
INSERT INTO dbo.Orders VALUES (1,'Shipped'),(2,'Pending'),(3,'Shipped'),(4,'Cancelled'),(5,'Pending'),(6,'Shipped'),(7,'Shipped');
GO

CREATE TYPE dbo.OrderIdList AS TABLE (
  OrderId INT NOT NULL PRIMARY KEY      -- PK gives uniqueness + an index for the join
);
GO

-- ============================================
-- SOLUTION
-- ============================================

CREATE OR ALTER PROCEDURE dbo.usp_GetOrdersByIds
    @Ids dbo.OrderIdList READONLY       -- READONLY is mandatory; you cannot INSERT/UPDATE into @Ids
AS
BEGIN
    SET NOCOUNT ON;

    SELECT o.OrderId, o.Status
    FROM dbo.Orders AS o
    INNER JOIN @Ids AS i ON i.OrderId = o.OrderId
    ORDER BY o.OrderId;
END;
GO

DECLARE @list dbo.OrderIdList;
INSERT INTO @list (OrderId) VALUES (1), (4), (6);
EXEC dbo.usp_GetOrdersByIds @Ids = @list;
-- Expected (result derived from equivalent JOIN on SQLite; not executed on SQL Server):
-- OrderId | Status
-- 1       | Shipped
-- 4       | Cancelled
-- 6       | Shipped
```

```javascript
// Node.js (mssql): build the TVP and pass it
const { sql, poolPromise } = require('./db');

const tvp = new sql.Table('dbo.OrderIdList');          // must match the type name
tvp.columns.add('OrderId', sql.Int, { nullable: false });
[1, 4, 6].forEach(id => tvp.rows.add(id));

const pool = await poolPromise;
const result = await pool.request()
  .input('Ids', tvp)                                    // type inferred as TVP from the Table object
  .execute('dbo.usp_GetOrdersByIds');
console.log(result.recordset);
// Illustrative; not executed here.
```

The table type defines a schema, so the client sends rows in a binary, typed stream and SQL Server materializes them as a table variable. Joining to it gives the optimizer a real row source instead of a parsed string, and one call replaces N round trips.
हिंदी: Rows typed होकर एक call में जाते हैं, और procedure उन्हें normal table की तरह JOIN करता है।

## [Q077. INSERT...EXEC and Capturing Results](../../sqlserver-practice/05-stored-procedures/077-insert-exec-and-capturing-results.md)

**Q.**

You have a procedure `dbo.usp_CustomerTotals` that returns a result set. How do you capture that result into a table to filter/join it further? What are the limitations (nesting, column match), and what are cleaner alternatives?

**A.**

```sql
-- ============================================
-- SETUP
-- ============================================

CREATE TABLE dbo.Orders (
  OrderId    INT PRIMARY KEY,
  CustomerId INT NOT NULL,
  Status     VARCHAR(20) NOT NULL,
  Amount     DECIMAL(10,2) NOT NULL
);
INSERT INTO dbo.Orders VALUES
  (1,101,'Shipped',250.00),(2,101,'Pending',80.00),(3,102,'Shipped',1200.00),
  (4,103,'Cancelled',45.50),(5,102,'Pending',310.00),(6,104,'Shipped',99.99),(7,101,'Shipped',560.00);
GO

CREATE OR ALTER PROCEDURE dbo.usp_CustomerTotals
    @Status VARCHAR(20)
AS
BEGIN
    SET NOCOUNT ON;
    SELECT CustomerId, SUM(Amount) AS Total
    FROM dbo.Orders
    WHERE Status = @Status
    GROUP BY CustomerId;
END;
GO

-- ============================================
-- SOLUTION
-- ============================================

CREATE TABLE #Totals (CustomerId INT, Total DECIMAL(12,2));

INSERT INTO #Totals (CustomerId, Total)
EXEC dbo.usp_CustomerTotals @Status = 'Shipped';

SELECT CustomerId, Total FROM #Totals WHERE Total > 100 ORDER BY CustomerId;
-- Full #Totals content (derived from equivalent INSERT...SELECT ... GROUP BY on SQLite; not executed on SQL Server):
-- CustomerId | Total
-- 101        | 810.00
-- 102        | 1200.00
-- 104        | 99.99
-- After the Total > 100 filter: rows 101 and 102 only.

DROP TABLE #Totals;
```

The procedure's first result set is streamed into the target table, and from then on it is ordinary data you can filter, join or index. Column positions (not names) are matched, so the target must have the same number of columns with implicitly convertible types.
हिंदी: Result set position के हिसाब से columns में जाता है — इसलिए count और type मिलना ज़रूरी है।

## [Q078. Dynamic SQL in Procedures + SQL Injection Safety](../../sqlserver-practice/05-stored-procedures/078-dynamic-sql-in-procedures-injection-safety.md)

**Q.**

A procedure must sort by a user-chosen column and direction and optionally filter by status. Table and column names cannot be parameters. Write it with `sp_executesql` so it is injection-safe: parameterize values, whitelist/QUOTENAME identifiers. Show an attack against the unsafe version.

**A.**

```sql
-- ============================================
-- SETUP
-- ============================================

CREATE TABLE dbo.Orders (
  OrderId    INT PRIMARY KEY,
  CustomerId INT NOT NULL,
  Status     VARCHAR(20) NOT NULL,
  Amount     DECIMAL(10,2) NOT NULL
);
INSERT INTO dbo.Orders VALUES (1,101,'Shipped',250.00),(2,101,'Pending',80.00),(3,102,'Shipped',1200.00);
GO

-- ============================================
-- SOLUTION (safe)
-- ============================================

CREATE OR ALTER PROCEDURE dbo.usp_ListOrders
    @Status    VARCHAR(20) = NULL,
    @SortCol   SYSNAME     = N'OrderId',
    @SortDir   VARCHAR(4)  = 'ASC'
AS
BEGIN
    SET NOCOUNT ON;

    -- 1) whitelist identifiers: column must exist on the table, direction must be ASC/DESC
    IF NOT EXISTS (SELECT 1 FROM sys.columns
                   WHERE object_id = OBJECT_ID(N'dbo.Orders') AND name = @SortCol)
        THROW 50001, 'Invalid sort column.', 1;
    IF @SortDir NOT IN ('ASC', 'DESC')
        THROW 50002, 'Invalid sort direction.', 1;

    -- 2) build SQL: identifiers via QUOTENAME, values stay as parameters
    DECLARE @sql NVARCHAR(MAX) =
        N'SELECT OrderId, CustomerId, Status, Amount FROM dbo.Orders WHERE 1 = 1'
      + CASE WHEN @Status IS NOT NULL THEN N' AND Status = @pStatus' ELSE N'' END
      + N' ORDER BY ' + QUOTENAME(@SortCol) + N' ' + @SortDir;

    -- 3) execute parameterized
    EXEC sys.sp_executesql @sql, N'@pStatus VARCHAR(20)', @pStatus = @Status;
END;
GO

EXEC dbo.usp_ListOrders @Status = 'Shipped', @SortCol = N'Amount', @SortDir = 'DESC';
-- Expected (equivalent ORDER BY Amount DESC on SQLite; not executed on SQL Server):
-- OrderId | CustomerId | Status  | Amount
-- 3       | 102        | Shipped | 1200.00
-- 1       | 101        | Shipped | 250.00

EXEC dbo.usp_ListOrders @SortCol = N'Amount; DROP TABLE dbo.Orders;--';
-- Rejected by the whitelist: no column with that name exists -> THROW 50001 'Invalid sort column.'
```

Parameter values are sent separately from the SQL text, so they can never change the statement structure. Identifiers cannot be parameters, so we only accept names that exist in `sys.columns` and bracket-quote them with `QUOTENAME`, which also escapes a closing bracket.
हिंदी: Values अलग से जाती हैं इसलिए query structure नहीं बदलती। Column नाम whitelist से check होता है और `QUOTENAME` से सुरक्षित बनता है।

## [Q079. Procedure vs Function vs View](../../sqlserver-practice/05-stored-procedures/079-procedure-vs-function-vs-view.md)

**Q.**

When do you use a stored procedure, a user-defined function (scalar / inline TVF) or a view in SQL Server? Show the same "shipped order totals per customer" logic as all three and the key restrictions of each.

**A.**

```sql
-- ============================================
-- SETUP
-- ============================================

CREATE TABLE dbo.Orders (
  OrderId    INT PRIMARY KEY,
  CustomerId INT NOT NULL,
  Status     VARCHAR(20) NOT NULL,
  Amount     DECIMAL(10,2) NOT NULL
);
INSERT INTO dbo.Orders VALUES
  (1,101,'Shipped',250.00),(2,101,'Pending',80.00),(3,102,'Shipped',1200.00),
  (4,103,'Cancelled',45.50),(5,102,'Pending',310.00),(6,104,'Shipped',99.99),(7,101,'Shipped',560.00);
GO

-- ============================================
-- 1) VIEW  (no parameters)
-- ============================================
CREATE OR ALTER VIEW dbo.vw_ShippedTotals
AS
SELECT CustomerId, SUM(Amount) AS Total
FROM dbo.Orders
WHERE Status = 'Shipped'
GROUP BY CustomerId;
GO

-- ============================================
-- 2) INLINE TABLE-VALUED FUNCTION (parameterized, composable)
-- ============================================
CREATE OR ALTER FUNCTION dbo.fn_TotalsByStatus (@Status VARCHAR(20))
RETURNS TABLE
AS
RETURN
(
    SELECT CustomerId, SUM(Amount) AS Total
    FROM dbo.Orders
    WHERE Status = @Status
    GROUP BY CustomerId
);
GO

-- ============================================
-- 3) PROCEDURE (can write data, transaction, OUTPUT, several result sets)
-- ============================================
CREATE OR ALTER PROCEDURE dbo.usp_TotalsByStatus
    @Status VARCHAR(20)
AS
BEGIN
    SET NOCOUNT ON;
    SELECT CustomerId, SUM(Amount) AS Total
    FROM dbo.Orders
    WHERE Status = @Status
    GROUP BY CustomerId;
END;
GO

SELECT CustomerId, Total FROM dbo.vw_ShippedTotals ORDER BY CustomerId;
SELECT CustomerId, Total FROM dbo.fn_TotalsByStatus('Shipped') ORDER BY CustomerId;
EXEC dbo.usp_TotalsByStatus @Status = 'Shipped';
-- All three return (result derived from equivalent GROUP BY query on SQLite; not executed on SQL Server):
-- CustomerId | Total
-- 101        | 810.00
-- 102        | 1200.00
-- 104        | 99.99

-- Composability test: only view and TVF can be joined/filtered directly
SELECT c.CustomerId, c.Total FROM dbo.fn_TotalsByStatus('Shipped') AS c WHERE c.Total > 500;  -- OK
-- SELECT * FROM dbo.usp_TotalsByStatus 'Shipped';   -- NOT valid: procedures cannot be used in FROM
```

Views and inline TVFs are expanded into the calling query, so the optimizer can push predicates and use indexes across them. Procedures are separate execution units with their own plan, which is why they can do DML, transactions and error handling but cannot be composed in a SELECT.
हिंदी: View/Inline TVF query में expand होते हैं (optimizer-friendly)। Procedure अलग program है — DML, transaction और error handling के लिए।

## [Q080. Recompile, Plan Caching and Parameter Sniffing](../../sqlserver-practice/05-stored-procedures/080-recompile-plan-caching-parameter-sniffing.md)

**Q.**

A procedure `dbo.usp_OrdersByStatus @Status` is fast for `'Cancelled'` (few rows) but very slow for `'Shipped'` (most rows) — only after the cache was cleared by a deployment. Explain parameter sniffing, how plan caching works for procedures, and list the fixes with their trade-offs.

**A.**

```sql
-- ============================================
-- SETUP (skewed data: most rows 'Shipped', very few 'Cancelled')
-- ============================================

CREATE TABLE dbo.Orders (
  OrderId    INT IDENTITY(1,1) PRIMARY KEY,
  CustomerId INT         NOT NULL,
  Status     VARCHAR(20) NOT NULL,
  Amount     DECIMAL(10,2) NOT NULL
);
CREATE INDEX IX_Orders_Status ON dbo.Orders (Status) INCLUDE (CustomerId, Amount);
GO
-- (load e.g. 1,000,000 'Shipped' rows and 50 'Cancelled' rows)

CREATE OR ALTER PROCEDURE dbo.usp_OrdersByStatus
    @Status VARCHAR(20)
AS
BEGIN
    SET NOCOUNT ON;
    SELECT OrderId, CustomerId, Amount FROM dbo.Orders WHERE Status = @Status;
END;
GO

-- Scenario (described per Microsoft docs; plan shapes NOT executed here, no SQL Server available):
EXEC dbo.usp_OrdersByStatus 'Cancelled';  -- compiled first -> plan tuned for ~50 rows (index seek + lookups) is cached
EXEC dbo.usp_OrdersByStatus 'Shipped';    -- reuses that plan for ~1M rows -> can be much slower than a scan plan

-- ============================================
-- FIXES
-- ============================================

-- 1) Recompile every time (fresh plan per call; costs CPU; best for rarely-run/skew-heavy procs)
CREATE OR ALTER PROCEDURE dbo.usp_OrdersByStatus_Rc @Status VARCHAR(20)
AS
BEGIN
    SET NOCOUNT ON;
    SELECT OrderId, CustomerId, Amount FROM dbo.Orders WHERE Status = @Status
    OPTION (RECOMPILE);
END;
GO

-- 2) Plan for "average" distribution instead of the sniffed value
CREATE OR ALTER PROCEDURE dbo.usp_OrdersByStatus_Unk @Status VARCHAR(20)
AS
BEGIN
    SET NOCOUNT ON;
    SELECT OrderId, CustomerId, Amount FROM dbo.Orders WHERE Status = @Status
    OPTION (OPTIMIZE FOR UNKNOWN);
END;
GO

-- 3) Plan for a representative value
CREATE OR ALTER PROCEDURE dbo.usp_OrdersByStatus_Hint @Status VARCHAR(20)
AS
BEGIN
    SET NOCOUNT ON;
    SELECT OrderId, CustomerId, Amount FROM dbo.Orders WHERE Status = @Status
    OPTION (OPTIMIZE FOR (@Status = 'Shipped'));
END;
GO

-- Housekeeping commands
EXEC sys.sp_recompile N'dbo.usp_OrdersByStatus';          -- mark procedure for recompile on next run
-- ALTER DATABASE SCOPED CONFIGURATION CLEAR PROCEDURE_CACHE;   -- clears plan cache of the current database (2016+/Azure)
-- Query Store (2016+/Azure SQL): find the regressed query and "force plan" for the good plan -- see Q113/Q114.
```

The optimizer chooses seek-plus-lookup for a selective value and scan for a non-selective one, and the choice is frozen in the cached plan. RECOMPILE re-chooses per call, OPTIMIZE FOR UNKNOWN uses density averages (a "middle" plan), and OPTIMIZE FOR (value) picks the plan you trust for the heavy case.
हिंदी: Optimizer selective value पर seek और heavy value पर scan चुनता है — पर plan cache में फंस जाता है। RECOMPILE हर बार नया plan बनाता है।

## [Q081. WITH EXECUTE AS and Security](../../sqlserver-practice/05-stored-procedures/081-with-execute-as-and-security.md)

**Q.**

Your Node.js app logs in as `app_user` that must NOT have direct SELECT/UPDATE rights on `dbo.Salaries`, yet must be able to call `dbo.usp_GiveRaise`. How do you grant this safely with stored procedures? Explain ownership chaining, `EXECUTE AS`, and when each applies.

**A.**

```sql
-- ============================================
-- SETUP
-- ============================================

CREATE TABLE dbo.Salaries (
  EmployeeId INT PRIMARY KEY,
  Salary     DECIMAL(10,2) NOT NULL
);
INSERT INTO dbo.Salaries VALUES (1, 90000), (2, 75000);
GO

-- Least-privilege login-less user for the app (Azure SQL / contained database style)
CREATE USER app_user WITHOUT LOGIN;      -- in a real deployment: CREATE USER app_user FOR LOGIN ... or FROM EXTERNAL PROVIDER (Entra ID)
GO

-- ============================================
-- SOLUTION 1: ownership chaining (no EXECUTE AS needed)
-- ============================================

CREATE OR ALTER PROCEDURE dbo.usp_GiveRaise
    @EmployeeId INT,
    @Percent    DECIMAL(5,2)
AS
BEGIN
    SET NOCOUNT ON;
    UPDATE dbo.Salaries
    SET Salary = Salary * (1 + @Percent / 100.0)
    WHERE EmployeeId = @EmployeeId;
END;
GO

GRANT EXECUTE ON dbo.usp_GiveRaise TO app_user;      -- only this; NO grant on dbo.Salaries
-- DENY SELECT ON dbo.Salaries TO app_user;          -- optional explicit lock

-- Test as the app user:
EXECUTE AS USER = 'app_user';
    EXEC dbo.usp_GiveRaise @EmployeeId = 1, @Percent = 10;   -- works through the ownership chain
    -- SELECT * FROM dbo.Salaries;                           -- would fail: no SELECT permission on the table
REVERT;
-- Result (hand-calculated, not executed on SQL Server): employee 1 salary 90000 -> 99000.00
-- Permission behaviour per Microsoft docs; not executed on SQL Server.

-- ============================================
-- SOLUTION 2: EXECUTE AS OWNER (needed for dynamic SQL, where chaining does not apply)
-- ============================================

CREATE OR ALTER PROCEDURE dbo.usp_GetSalaryDyn
    @EmployeeId INT
WITH EXECUTE AS OWNER                          -- body runs as the procedure owner (dbo)
AS
BEGIN
    SET NOCOUNT ON;
    DECLARE @sql NVARCHAR(MAX) = N'SELECT EmployeeId, Salary FROM dbo.Salaries WHERE EmployeeId = @id';
    EXEC sys.sp_executesql @sql, N'@id INT', @id = @EmployeeId;
END;
GO
GRANT EXECUTE ON dbo.usp_GetSalaryDyn TO app_user;
```

With an unbroken ownership chain SQL Server checks permissions only on the procedure, so the app can change data only through the audited code path. `EXECUTE AS` explicitly impersonates another principal for the procedure body, which also covers dynamic SQL where ownership chaining does not carry over.
हिंदी: Chain unbroken है तो सिर्फ procedure की permission check होती है। Dynamic SQL में chain नहीं चलता, इसलिए `EXECUTE AS`।

## [Q082. Procedure Versioning and Deployment](../../sqlserver-practice/05-stored-procedures/082-procedure-versioning-and-deployment.md)

**Q.**

How do you version and deploy stored procedures safely across dev/stage/prod without losing permissions or breaking the running Node.js app? Compare `CREATE OR ALTER`, `DROP/CREATE`, `ALTER`, a migration tool and a versioned-name approach (`usp_X_v2`).

**A.**

```sql
-- ============================================
-- SETUP
-- ============================================

CREATE TABLE dbo.Orders (
  OrderId    INT PRIMARY KEY,
  CustomerId INT NOT NULL,
  Status     VARCHAR(20) NOT NULL,
  Amount     DECIMAL(10,2) NOT NULL
);
GO

CREATE TABLE dbo.SchemaVersion (
  VersionId   INT IDENTITY(1,1) PRIMARY KEY,
  ScriptName  VARCHAR(200) NOT NULL UNIQUE,
  AppliedAt   DATETIME2(0) NOT NULL DEFAULT SYSUTCDATETIME()
);
GO

-- ============================================
-- SOLUTION: idempotent, re-runnable deployment script (V003__usp_GetOrders.sql)
-- ============================================

CREATE OR ALTER PROCEDURE dbo.usp_GetOrders
    @CustomerId INT,
    @Status     VARCHAR(20) = NULL        -- v2: new OPTIONAL parameter = backward compatible with old callers
AS
BEGIN
    SET NOCOUNT ON;
    -- Version: 2 | Changed: optional @Status filter | Ticket: ORD-1234
    SELECT OrderId, CustomerId, Status, Amount
    FROM dbo.Orders
    WHERE CustomerId = @CustomerId
      AND (@Status IS NULL OR Status = @Status);
END;
GO

GRANT EXECUTE ON dbo.usp_GetOrders TO public;   -- explicit grants are part of the script (still harmless to repeat)
GO

-- Track what ran (migration-style)
IF NOT EXISTS (SELECT 1 FROM dbo.SchemaVersion WHERE ScriptName = 'V003__usp_GetOrders.sql')
    INSERT INTO dbo.SchemaVersion (ScriptName) VALUES ('V003__usp_GetOrders.sql');
GO

SELECT ScriptName FROM dbo.SchemaVersion;
-- Expected: one row 'V003__usp_GetOrders.sql' (AppliedAt = deploy time). Not executed on SQL Server; trivial by inspection.
```

`CREATE OR ALTER` makes the script safe to run on any environment regardless of whether the procedure exists, and it preserves existing GRANTs. Adding only optional parameters (with defaults) and keeping result-set columns stable means old Node.js code keeps working during a rolling deploy.
हिंदी: `CREATE OR ALTER` हर environment पर safe है और permissions बचाता है। नया parameter optional रखो ताकि पुराना app न टूटे।

## [Q083. Pagination Procedure with Total Count](../../sqlserver-practice/05-stored-procedures/083-pagination-procedure-with-total-count.md)

**Q.**

Write `dbo.usp_GetOrdersPage @PageNumber, @PageSize` for a grid in a Node.js/React app that returns the page rows AND the total row count (to draw page numbers). Use `OFFSET ... FETCH`, a deterministic order and one pass over the data. Mention keyset pagination for deep pages.

**A.**

```sql
-- ============================================
-- SETUP
-- ============================================

CREATE TABLE dbo.Orders (
  OrderId    INT           NOT NULL PRIMARY KEY,
  CustomerId INT           NOT NULL,
  Amount     DECIMAL(10,2) NOT NULL,
  OrderDate  DATE          NOT NULL
);
INSERT INTO dbo.Orders (OrderId, CustomerId, Amount, OrderDate) VALUES
  (1,101, 250.00,'2024-01-05'),(2,101,  80.00,'2024-02-10'),(3,102,1200.00,'2024-02-14'),
  (4,103,  45.50,'2024-03-01'),(5,102, 310.00,'2024-03-09'),(6,104,  99.99,'2024-03-15'),
  (7,101, 560.00,'2024-04-02');
GO
CREATE INDEX IX_Orders_OrderDate ON dbo.Orders (OrderDate DESC, OrderId DESC);
GO

-- ============================================
-- SOLUTION
-- ============================================

CREATE OR ALTER PROCEDURE dbo.usp_GetOrdersPage
    @PageNumber INT = 1,
    @PageSize   INT = 20
AS
BEGIN
    SET NOCOUNT ON;

    IF @PageNumber < 1 SET @PageNumber = 1;
    IF @PageSize NOT BETWEEN 1 AND 100 SET @PageSize = 20;      -- cap: protect the server from huge pages

    SELECT
        OrderId, CustomerId, Amount,
        COUNT(*) OVER () AS TotalRows                           -- total matching rows, repeated on each row
    FROM dbo.Orders
    ORDER BY OrderDate DESC, OrderId DESC                       -- deterministic: unique tiebreaker
    OFFSET (@PageNumber - 1) * @PageSize ROWS
    FETCH NEXT @PageSize ROWS ONLY;
END;
GO

EXEC dbo.usp_GetOrdersPage @PageNumber = 2, @PageSize = 3;
-- Expected (result derived from equivalent LIMIT 3 OFFSET 3 query on SQLite; not executed on SQL Server):
-- OrderId | CustomerId | Amount  | TotalRows
-- 4       | 103        | 45.50   | 7
-- 3       | 102        | 1200.00 | 7
-- 2       | 101        | 80.00   | 7

EXEC dbo.usp_GetOrdersPage @PageNumber = 1, @PageSize = 3;
-- 7 | 101 | 560.00 | 7
-- 6 | 104 | 99.99  | 7
-- 5 | 102 | 310.00 | 7
-- Page 3 would return 1 row (OrderId 1). TotalPages = CEILING(7 / 3.0) = 3 is computed in the app.
```

The window `COUNT(*) OVER ()` is evaluated before OFFSET/FETCH trims the rows, so one query returns both the page and the full count without a second scan. The ORDER BY on date plus unique id makes page boundaries stable between calls.
हिंदी: Window count OFFSET से पहले चलता है इसलिए एक ही query में total मिल जाता है। Order stable रखने के लिए id जोड़ो।

## [Q084. Upsert Procedure (MERGE vs UPDATE/INSERT)](../../sqlserver-practice/05-stored-procedures/084-upsert-procedure-merge-vs-update-insert.md)

**Q.**

Write `dbo.usp_UpsertInventory @ProductId, @Name, @QtyDelta` that adds stock if the product exists, otherwise inserts it — correctly under concurrent calls from many Node.js workers. Compare `MERGE` with the UPDATE-then-INSERT pattern. Which would you pick and why?

**A.**

```sql
-- ============================================
-- SETUP
-- ============================================

CREATE TABLE dbo.Inventory (
  ProductId INT          NOT NULL PRIMARY KEY,
  Name      VARCHAR(100) NOT NULL,
  Qty       INT          NOT NULL
);
INSERT INTO dbo.Inventory (ProductId, Name, Qty) VALUES (1, 'Keyboard', 10), (2, 'Mouse', 5);
GO

-- ============================================
-- SOLUTION A: UPDATE then INSERT (my default)
-- ============================================

CREATE OR ALTER PROCEDURE dbo.usp_UpsertInventory
    @ProductId INT,
    @Name      VARCHAR(100),
    @QtyDelta  INT
AS
BEGIN
    SET NOCOUNT ON;
    SET XACT_ABORT ON;

    BEGIN TRANSACTION;

        UPDATE dbo.Inventory WITH (UPDLOCK, SERIALIZABLE)       -- locks the key RANGE, so a concurrent insert waits
        SET    Qty = Qty + @QtyDelta
        WHERE  ProductId = @ProductId;

        IF @@ROWCOUNT = 0
            INSERT INTO dbo.Inventory (ProductId, Name, Qty)
            VALUES (@ProductId, @Name, @QtyDelta);

    COMMIT TRANSACTION;
END;
GO

EXEC dbo.usp_UpsertInventory @ProductId = 2, @Name = 'Mouse',   @QtyDelta = 7;    -- exists -> Qty 5 + 7
EXEC dbo.usp_UpsertInventory @ProductId = 3, @Name = 'Monitor', @QtyDelta = 20;   -- new -> insert
SELECT ProductId, Name, Qty FROM dbo.Inventory ORDER BY ProductId;
-- Expected (same logic run as UPDATE + conditional INSERT on SQLite; not executed on SQL Server,
-- the locking hints have no equivalent there):
-- ProductId | Name     | Qty
-- 1         | Keyboard | 10
-- 2         | Mouse    | 12
-- 3         | Monitor  | 20
```

UPDATE touches the row if it exists; `@@ROWCOUNT = 0` tells us it did not, so we INSERT. `UPDLOCK, SERIALIZABLE` takes a range lock on the key even when no row exists, so two concurrent callers cannot both decide "missing" and both insert (which would raise a primary key violation).
हिंदी: पहले UPDATE, 0 rows हुईं तो INSERT। Range lock की वजह से दो sessions एक साथ same key insert नहीं कर पाते।

## [Q085. Soft Delete and Audit Logging Procedure](../../sqlserver-practice/05-stored-procedures/085-soft-delete-and-audit-logging-procedure.md)

**Q.**

Customers must never be physically deleted. Write `usp_SoftDeleteCustomer` that marks a customer as deleted (IsDeleted, DeletedAt, DeletedBy), writes a row to AuditLog, and does both atomically. Re-deleting an already deleted customer must not create a second audit row. Also: a deleted customer's email must be reusable by a new customer.

**A.**

```sql
-- ============================================
-- SETUP
-- ============================================

CREATE TABLE dbo.Customers (
  CustomerId INT IDENTITY(1,1) PRIMARY KEY,
  Name       NVARCHAR(100) NOT NULL,
  Email      NVARCHAR(200) NOT NULL,
  IsDeleted  BIT NOT NULL DEFAULT 0,
  DeletedAt  DATETIME2(0) NULL,
  DeletedBy  NVARCHAR(100) NULL
);

-- Unique email only among NON-deleted rows (filtered index, SQL Server 2008+)
CREATE UNIQUE INDEX UX_Customers_Email_Live
  ON dbo.Customers (Email) WHERE IsDeleted = 0;

CREATE TABLE dbo.AuditLog (
  AuditId   INT IDENTITY(1,1) PRIMARY KEY,
  TableName SYSNAME NOT NULL,
  RecordId  INT NOT NULL,
  Action    VARCHAR(20) NOT NULL,
  ChangedBy NVARCHAR(100) NOT NULL,
  ChangedAt DATETIME2(0) NOT NULL DEFAULT SYSUTCDATETIME()
);

INSERT INTO dbo.Customers (Name, Email) VALUES
  (N'Asha Rao',     N'asha@example.com'),
  (N'Vikram Shah',  N'vikram@example.com'),
  (N'Meera Iyer',   N'meera@example.com');
GO

-- ============================================
-- SOLUTION
-- ============================================

CREATE OR ALTER PROCEDURE dbo.usp_SoftDeleteCustomer   -- CREATE OR ALTER: SQL Server 2016 SP1+
  @CustomerId INT,
  @DeletedBy  NVARCHAR(100)
AS
BEGIN
  SET NOCOUNT ON;
  SET XACT_ABORT ON;

  BEGIN TRY
    BEGIN TRANSACTION;

    UPDATE dbo.Customers
    SET IsDeleted = 1, DeletedAt = SYSUTCDATETIME(), DeletedBy = @DeletedBy
    WHERE CustomerId = @CustomerId AND IsDeleted = 0;   -- guard = idempotent

    IF @@ROWCOUNT = 1                                    -- audit only if something changed
      INSERT INTO dbo.AuditLog (TableName, RecordId, Action, ChangedBy)
      VALUES ('Customers', @CustomerId, 'SOFT_DELETE', @DeletedBy);

    COMMIT TRANSACTION;
  END TRY
  BEGIN CATCH
    IF @@TRANCOUNT > 0 ROLLBACK TRANSACTION;
    THROW;                                               -- re-raise original error
  END CATCH
END;
GO

EXEC dbo.usp_SoftDeleteCustomer @CustomerId = 2, @DeletedBy = N'admin';
EXEC dbo.usp_SoftDeleteCustomer @CustomerId = 2, @DeletedBy = N'admin';  -- no-op, no 2nd audit row

-- Email of customer 2 is free again:
INSERT INTO dbo.Customers (Name, Email) VALUES (N'Vikram S', N'vikram@example.com');

SELECT CustomerId, Name, Email FROM dbo.Customers WHERE IsDeleted = 0 ORDER BY CustomerId;
SELECT AuditId, TableName, RecordId, Action, ChangedBy FROM dbo.AuditLog;

-- EXPECTED OUTPUT (result derived from equivalent statements on SQLite (partial unique index
-- + UPDATE + INSERT); the procedure itself is not executed on SQL Server):
-- CustomerId | Name      | Email
-- 1          | Asha Rao  | asha@example.com
-- 3          | Meera Iyer| meera@example.com
-- 4          | Vikram S  | vikram@example.com
--
-- AuditId | TableName | RecordId | Action      | ChangedBy
-- 1       | Customers | 2        | SOFT_DELETE | admin
```

Node.js (`mssql`):

```javascript
const result = await pool.request()
  .input('CustomerId', sql.Int, 2)
  .input('DeletedBy', sql.NVarChar(100), req.user.email)
  .execute('dbo.usp_SoftDeleteCustomer');
```

The `AND IsDeleted = 0` guard makes the proc idempotent, and `@@ROWCOUNT = 1` (read immediately after the UPDATE) means audit rows appear only for real changes. XACT_ABORT ON plus TRY...CATCH guarantees update and audit commit or roll back together. The filtered unique index enforces uniqueness only on live rows.
हिंदी: Guard (`IsDeleted = 0`) से दोबारा delete safe। `@@ROWCOUNT` UPDATE के तुरंत बाद पढ़ो। Dono statements एक साथ commit या rollback।

## [Q086. Bulk Insert and Batching Procedure](../../sqlserver-practice/05-stored-procedures/086-bulk-insert-and-batching-procedure.md)

**Q.**

You must archive and purge old orders (millions of rows) without blocking the system or blowing up the transaction log. Write a procedure that deletes orders older than a cutoff date in batches of N rows, one short transaction per batch, and returns the total deleted. Also: how do you bulk-load rows from Node.js efficiently?

**A.**

```sql
-- ============================================
-- SETUP
-- ============================================

CREATE TABLE dbo.Orders (
  OrderId    INT IDENTITY(1,1) PRIMARY KEY,
  CustomerId INT NOT NULL,
  OrderDate  DATE NOT NULL
);
CREATE INDEX IX_Orders_OrderDate ON dbo.Orders (OrderDate);   -- batch seeks by date

INSERT INTO dbo.Orders (CustomerId, OrderDate) VALUES
  (101,'2022-02-15'),(102,'2022-03-15'),(100,'2022-04-15'),(101,'2022-05-15'),
  (102,'2022-06-15'),(100,'2022-07-15'),(101,'2022-08-15'),
  (102,'2024-05-01'),(100,'2024-05-01'),(101,'2024-05-01');
GO

-- ============================================
-- SOLUTION
-- ============================================

CREATE OR ALTER PROCEDURE dbo.usp_PurgeOldOrders
  @CutoffDate DATE,
  @BatchSize  INT = 5000,
  @TotalDeleted INT OUTPUT
AS
BEGIN
  SET NOCOUNT ON;
  SET XACT_ABORT ON;

  DECLARE @Rows INT = 1;
  SET @TotalDeleted = 0;

  WHILE @Rows > 0
  BEGIN
    BEGIN TRANSACTION;

    DELETE TOP (@BatchSize) FROM dbo.Orders
    WHERE OrderDate < @CutoffDate;

    SET @Rows = @@ROWCOUNT;                 -- capture immediately
    SET @TotalDeleted = @TotalDeleted + @Rows;

    COMMIT TRANSACTION;                     -- short transaction per batch

    IF @Rows > 0 WAITFOR DELAY '00:00:00.100';  -- optional breathing room for log/replicas
  END
END;
GO

DECLARE @n INT;
EXEC dbo.usp_PurgeOldOrders @CutoffDate = '2023-01-01', @BatchSize = 3, @TotalDeleted = @n OUTPUT;
SELECT @n AS TotalDeleted;
SELECT COUNT(*) AS remaining FROM dbo.Orders;

-- EXPECTED OUTPUT (batch loop reproduced on SQLite with DELETE ... WHERE id IN (SELECT ... LIMIT 3);
-- not executed on SQL Server):
-- batches deleted: 3, 3, 1, then 0 -> loop stops
-- TotalDeleted
-- 7
-- remaining
-- 3
```

Bulk load from Node.js (`mssql`, uses the TDS bulk-copy protocol, far faster than looped INSERTs):

```javascript
const table = new sql.Table('dbo.Orders');
table.create = false;
table.columns.add('CustomerId', sql.Int, { nullable: false });
table.columns.add('OrderDate', sql.Date, { nullable: false });
rows.forEach(r => table.rows.add(r.customerId, r.orderDate));
await pool.request().bulk(table);          // chunk to e.g. 10k-50k rows per call
```

Each batch is a short transaction, so locks stay below the escalation threshold (about 5,000 locks per statement) and the log can be reused between batches in SIMPLE recovery or after log backups in FULL. The date index lets each iteration seek instead of scanning. `@@ROWCOUNT = 0` ends the loop naturally.
हिंदी: Chhote transactions = कम locks, log reuse हो पाता है। Date पर index ज़रूरी है वरना हर batch scan करेगा।

## [Q087. Search Procedure with Dynamic Filters and Sorting](../../sqlserver-practice/05-stored-procedures/087-search-procedure-with-dynamic-filters-and-sorting.md)

**Q.**

Build `usp_SearchProducts` for a product listing page: optional filters (category, min price), a user-chosen sort column and direction, and paging. It must be fast for every filter combination and safe from SQL injection (the sort column comes from the query string).

**A.**

```sql
-- ============================================
-- SETUP
-- ============================================

CREATE TABLE dbo.Products (
  ProductId INT PRIMARY KEY,
  Name      NVARCHAR(100) NOT NULL,
  Category  NVARCHAR(50)  NOT NULL,
  Price     DECIMAL(10,2) NOT NULL
);

INSERT INTO dbo.Products VALUES
  (1, N'Laptop Pro',   N'Electronics', 1200),
  (2, N'Desk Lamp',    N'Home',          35),
  (3, N'Phone X',      N'Electronics',  800),
  (4, N'Office Chair', N'Home',         150),
  (5, N'Headphones',   N'Electronics',  150),
  (6, N'Tablet',       N'Electronics',  450);
GO

-- ============================================
-- SOLUTION
-- ============================================

CREATE OR ALTER PROCEDURE dbo.usp_SearchProducts
  @Category NVARCHAR(50) = NULL,
  @MinPrice DECIMAL(10,2) = NULL,
  @SortBy   VARCHAR(20)  = 'Name',
  @SortDir  VARCHAR(4)   = 'ASC',
  @PageNo   INT = 1,
  @PageSize INT = 20
AS
BEGIN
  SET NOCOUNT ON;

  -- whitelist: user input never reaches the SQL text
  DECLARE @OrderCol SYSNAME = CASE @SortBy
        WHEN 'Name'  THEN N'Name'
        WHEN 'Price' THEN N'Price'
        ELSE N'ProductId' END;
  DECLARE @Dir VARCHAR(4) = CASE WHEN UPPER(@SortDir) = 'DESC' THEN 'DESC' ELSE 'ASC' END;

  DECLARE @sql NVARCHAR(MAX) = N'
    SELECT ProductId, Name, Price
    FROM dbo.Products
    WHERE 1 = 1';

  IF @Category IS NOT NULL SET @sql = @sql + N' AND Category = @Category';
  IF @MinPrice IS NOT NULL SET @sql = @sql + N' AND Price >= @MinPrice';

  SET @sql = @sql + N' ORDER BY ' + QUOTENAME(@OrderCol) + N' ' + @Dir + N', ProductId'  -- tiebreaker
            + N' OFFSET (@PageNo - 1) * @PageSize ROWS FETCH NEXT @PageSize ROWS ONLY;';

  EXEC sys.sp_executesql @sql,
       N'@Category NVARCHAR(50), @MinPrice DECIMAL(10,2), @PageNo INT, @PageSize INT',
       @Category, @MinPrice, @PageNo, @PageSize;
END;
GO

EXEC dbo.usp_SearchProducts @Category = N'Electronics', @MinPrice = 100,
                            @SortBy = 'Price', @SortDir = 'DESC', @PageSize = 2;
EXEC dbo.usp_SearchProducts @SortBy = 'Name', @PageSize = 3;

-- EXPECTED OUTPUT (generated statements reproduced on SQLite with LIMIT/OFFSET; the
-- dynamic SQL/sp_executesql path is not executed on SQL Server):
-- ProductId | Name       | Price
-- 1         | Laptop Pro | 1200.00
-- 3         | Phone X    | 800.00
--
-- ProductId | Name       | Price
-- 2         | Desk Lamp  | 35.00
-- 5         | Headphones | 150.00
-- 1         | Laptop Pro | 1200.00
```

Node.js (`mssql`):

```javascript
const r = await pool.request()
  .input('Category', sql.NVarChar(50), req.query.category ?? null)
  .input('MinPrice', sql.Decimal(10, 2), req.query.minPrice ?? null)
  .input('SortBy', sql.VarChar(20), req.query.sortBy ?? 'Name')
  .input('SortDir', sql.VarChar(4), req.query.dir ?? 'ASC')
  .execute('dbo.usp_SearchProducts');
```

Filter values travel as typed parameters, so there is no injection path and plans are reused per shape. The sort column is chosen from a fixed list and wrapped in QUOTENAME as a second defence. Adding only the needed predicates avoids the one-plan-fits-all problem of catch-all queries.
हिंदी: Values parameter से, sort column whitelist + QUOTENAME से। जितने filter चाहिए बस उतने जोड़ो, हर shape का अलग cached plan।
