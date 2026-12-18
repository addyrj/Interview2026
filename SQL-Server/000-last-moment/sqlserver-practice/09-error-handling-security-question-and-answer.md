# Error Handling Security Q&A

## Important scenario Q&A

**Q. A procedure logs patient identifiers when a validation error occurs. What should get logged?**

**A.** Use a safe code, operation and correlation ID. Keep sensitive details out of general logs and verify controlled fixtures do not leak.

## [Q132. TRY...CATCH Complete Guide](../../sqlserver-practice/09-error-handling-security/132-try-catch-complete-guide.md)

**Q.**

Explain exactly what TRY...CATCH catches in T-SQL and what it does not. Write a procedure that inserts a payment, uses all the ERROR_* functions, handles `XACT_STATE()` correctly and re-raises the error to the caller.

**A.**

```sql
-- ============================================
-- SETUP
-- ============================================
CREATE TABLE dbo.Payments (
  PaymentId INT IDENTITY(1,1) PRIMARY KEY,
  OrderId   INT NOT NULL,
  Amount    DECIMAL(10,2) NOT NULL CHECK (Amount > 0),
  Method    VARCHAR(20) NOT NULL,
  CONSTRAINT UQ_Payments_Order UNIQUE (OrderId)
);
GO

-- ============================================
-- SOLUTION
-- ============================================
CREATE OR ALTER PROCEDURE dbo.usp_AddPayment
  @OrderId INT, @Amount DECIMAL(10,2), @Method VARCHAR(20)
AS
BEGIN
  SET NOCOUNT ON;
  SET XACT_ABORT ON;     -- makes most errors doom the tran; XACT_STATE() then returns -1
  BEGIN TRY
    BEGIN TRAN;
      INSERT INTO dbo.Payments (OrderId, Amount, Method) VALUES (@OrderId, @Amount, @Method);
    COMMIT;
  END TRY
  BEGIN CATCH
    IF XACT_STATE() <> 0 ROLLBACK;       -- 1 = committable, -1 = uncommittable; both must end here

    SELECT ERROR_NUMBER()    AS ErrNo,
           ERROR_SEVERITY()  AS Severity,
           ERROR_STATE()     AS State,
           ERROR_PROCEDURE() AS ProcName,
           ERROR_LINE()      AS LineNo,
           ERROR_MESSAGE()   AS Msg;

    THROW;                               -- re-raise original error (SQL Server 2012+)
  END CATCH
END;
GO

EXEC dbo.usp_AddPayment 1001, 250.00, 'CARD';   -- ok
EXEC dbo.usp_AddPayment 1001, 250.00, 'CARD';   -- duplicate OrderId -> unique violation
EXEC dbo.usp_AddPayment 1002, -5.00,  'CARD';   -- CHECK violation
```

```sql
-- EXPECTED OUTPUT
-- Not executed on SQL Server; behaviour per Microsoft docs. Unique key violation is error 2627 and
-- CHECK violation is error 547 (both documented, severity 14 and 16 respectively).
-- 2nd call -> ErrNo 2627, ProcName usp_AddPayment, Msg "Violation of UNIQUE KEY constraint 'UQ_Payments_Order'..."
-- 3rd call -> ErrNo 547,  Msg "The INSERT statement conflicted with the CHECK constraint ..."
-- Message text is abbreviated; LineNo/State depend on the server.
-- Constraint logic cross-checked on SQLite: the duplicate and the negative amount are both rejected.
```

**What TRY...CATCH does NOT catch**
- Severity 20+ that terminate the connection; severity 10 or lower (informational)
- Compile errors and name-resolution errors in the SAME batch/scope (e.g. missing table in the same procedure body at first compile; use dynamic SQL or an outer TRY to catch)
- Attentions (client disconnect / timeout)
- Errors in a nested scope where the transaction is already doomed: you may only ROLLBACK

CATCH transfers control on error, ERROR_* functions are only valid there, and XACT_STATE() tells whether COMMIT is still allowed. THROW without arguments rethrows the original number, message and line so callers and the Node driver see the real error.
हिंदी: CATCH में control आता है, ERROR_* सिर्फ़ वहीं काम करते हैं। XACT_STATE() बताता है कि commit हो सकता है या नहीं; THROW; असली error आगे पहुँचाता है।

## [Q133. THROW vs RAISERROR](../../sqlserver-practice/09-error-handling-security/133-throw-vs-raiserror.md)

**Q.**

Raise a custom "insufficient stock" error from a procedure. Compare THROW and RAISERROR: syntax, error numbers, severity, formatting, behaviour on the batch and in CATCH, and which one you use in new code.

**A.**

```sql
-- ============================================
-- SETUP
-- ============================================
CREATE TABLE dbo.Inventory (
  Sku   VARCHAR(20) PRIMARY KEY,
  Stock INT NOT NULL
);
INSERT INTO dbo.Inventory VALUES ('SKU-A', 5);
GO

-- ============================================
-- SOLUTION: THROW with formatted message via FORMATMESSAGE / CONCAT
-- ============================================
CREATE OR ALTER PROCEDURE dbo.usp_Reserve @Sku VARCHAR(20), @Qty INT
AS
BEGIN
  SET NOCOUNT ON; SET XACT_ABORT ON;
  DECLARE @stock INT = (SELECT Stock FROM dbo.Inventory WHERE Sku = @Sku);

  IF @stock IS NULL
    THROW 50010, 'Unknown SKU.', 1;

  IF @stock < @Qty
  BEGIN
    DECLARE @msg NVARCHAR(2048) = CONCAT('Insufficient stock for ', @Sku, ': have ', @stock, ', need ', @Qty);
    THROW 50011, @msg, 1;                    -- number, message, state
  END

  UPDATE dbo.Inventory SET Stock -= @Qty WHERE Sku = @Sku;
END;
GO

EXEC dbo.usp_Reserve 'SKU-A', 8;
-- Msg 50011, Level 16, State 1: Insufficient stock for SKU-A: have 5, need 8

-- ============================================
-- RAISERROR equivalent (legacy style)
-- ============================================
RAISERROR('Insufficient stock for %s: have %d, need %d', 16, 1, 'SKU-A', 5, 8);   -- error number is 50000

-- Immediate progress message (THROW cannot do this)
RAISERROR('Processed batch %d', 0, 1, 3) WITH NOWAIT;
```

```sql
-- EXPECTED OUTPUT
-- Not executed on SQL Server; behaviour per Microsoft docs.
-- THROW 50011 -> "Msg 50011, Level 16, State 1, Procedure usp_Reserve ... Insufficient stock for SKU-A: have 5, need 8"
-- RAISERROR ad hoc message -> error number 50000 (documented default for ad hoc messages)
-- Message string build checked on SQLite with equivalent concatenation:
--   'Insufficient stock for SKU-A: have 5, need 8'
```

| | THROW | RAISERROR |
|---|---|---|
| Introduced | 2012 | legacy |
| Error number | you choose, >= 50000 | 50000 for ad hoc, or sys.messages id |
| Severity | always 16 | you choose (0-25) |
| Formatting | none (build string yourself) | printf-style %s %d |
| Rethrow in CATCH | `THROW;` keeps original number | creates a NEW error |
| Previous statement | must end with `;` | no such rule |
| Respects XACT_ABORT | yes, aborts batch | does not abort by itself |

THROW produces a real, catchable error with a stable number the application can map, and it terminates the batch so later statements do not run on bad state. RAISERROR is still useful for non-fatal informational output and `WITH NOWAIT`.
हिंदी: THROW असली error देता है जिसका number app पहचान सकता है और batch रुक जाता है। RAISERROR अब सिर्फ़ info messages और NOWAIT के लिए ठीक है।

## [Q134. Error Logging Table Pattern](../../sqlserver-practice/09-error-handling-security/134-error-logging-table-pattern.md)

**Q.**

Build a central `ErrorLog` table and a logging procedure that every CATCH block can call. The log row must survive the rollback of the failed business transaction. Show usage in a procedure.

**A.**

```sql
-- ============================================
-- SETUP
-- ============================================
CREATE TABLE dbo.ErrorLog (
  ErrorLogId  INT IDENTITY(1,1) PRIMARY KEY,
  LoggedAtUtc DATETIME2(3)   NOT NULL DEFAULT SYSUTCDATETIME(),
  DbUser      SYSNAME        NOT NULL DEFAULT SUSER_SNAME(),
  ProcName    NVARCHAR(128)  NULL,
  ErrNo       INT            NULL,
  Severity    INT            NULL,
  ErrState    INT            NULL,
  ErrLine     INT            NULL,
  Msg         NVARCHAR(4000) NULL,
  Context     NVARCHAR(4000) NULL            -- e.g. JSON of input params
);
GO

CREATE OR ALTER PROCEDURE dbo.usp_LogError @Context NVARCHAR(4000) = NULL
AS
BEGIN
  SET NOCOUNT ON;
  IF ERROR_NUMBER() IS NULL RETURN;          -- not called from CATCH
  INSERT INTO dbo.ErrorLog (ProcName, ErrNo, Severity, ErrState, ErrLine, Msg, Context)
  VALUES (ERROR_PROCEDURE(), ERROR_NUMBER(), ERROR_SEVERITY(), ERROR_STATE(),
          ERROR_LINE(), ERROR_MESSAGE(), @Context);
END;
GO
-- ERROR_* functions work inside a procedure called from CATCH, so no params are needed for them.

-- ============================================
-- SOLUTION: usage
-- ============================================
CREATE OR ALTER PROCEDURE dbo.usp_PlaceOrder @CustomerId INT, @Total DECIMAL(10,2)
AS
BEGIN
  SET NOCOUNT ON; SET XACT_ABORT ON;
  BEGIN TRY
    BEGIN TRAN;
      INSERT INTO dbo.Orders (CustomerId, Total) VALUES (@CustomerId, @Total);
    COMMIT;
  END TRY
  BEGIN CATCH
    IF XACT_STATE() <> 0 ROLLBACK;                       -- 1) roll back first
    DECLARE @ctx NVARCHAR(4000) =
      CONCAT('{"customerId":', @CustomerId, ',"total":', @Total, '}');
    EXEC dbo.usp_LogError @Context = @ctx;               -- 2) log after, so the row persists
    THROW;                                               -- 3) tell the caller
  END CATCH
END;
GO

SELECT ErrorLogId, ProcName, ErrNo, Msg, Context FROM dbo.ErrorLog;
```

```sql
-- EXPECTED OUTPUT
-- Insert/select logic run on SQLite; ERROR_* values and SUSER_SNAME() cannot be produced there,
-- so the row below uses a hand-supplied example (ErrNo 547). Not executed on SQL Server.
-- ErrorLogId | ProcName       | ErrNo | Msg          | Context
-- 1          | usp_PlaceOrder | 547   | FK conflict  | {"customerId":10,"total":100.00}
-- (Real Msg is the full constraint-conflict text from SQL Server.)
```

Logging after the ROLLBACK means the INSERT into ErrorLog runs outside the failed transaction, so it commits (autocommit) and persists. Capturing procedure, line and input context lets you reproduce failures without guessing.
हिंदी: ROLLBACK के बाद log करने से INSERT अलग से commit होता है और बचा रहता है। Procedure, line और input सब मिलने से bug दोबारा चलाना आसान होता है।

## [Q135. Logins, Users and Roles](../../sqlserver-practice/09-error-handling-security/135-logins-users-roles.md)

**Q.**

Create access for a Node.js API service that must read and write the `Orders` database but never alter schema. Explain server-level login vs database-level user, fixed database roles, contained users (Azure SQL) and orphaned users.

**A.**

```sql
-- ============================================
-- ON-PREM / MANAGED INSTANCE / VM
-- ============================================
USE master;
CREATE LOGIN app_orders_api WITH PASSWORD = N'<<generate-strong-secret>>', CHECK_POLICY = ON;

USE OrdersDb;
CREATE USER app_orders_api FOR LOGIN app_orders_api;

-- custom role instead of db_owner
CREATE ROLE role_orders_rw;
GRANT SELECT, INSERT, UPDATE, DELETE ON SCHEMA::dbo TO role_orders_rw;
ALTER ROLE role_orders_rw ADD MEMBER app_orders_api;

-- ============================================
-- AZURE SQL DATABASE: contained user (no login in master)
-- ============================================
-- run inside the user database:
CREATE USER app_orders_api WITH PASSWORD = N'<<generate-strong-secret>>';
-- better: Microsoft Entra identity / managed identity (no password to store):
CREATE USER [my-orders-api-app] FROM EXTERNAL PROVIDER;
ALTER ROLE role_orders_rw ADD MEMBER [my-orders-api-app];

-- ============================================
-- INSPECT who is in which role
-- ============================================
SELECT r.name AS RoleName, m.name AS MemberName
FROM sys.database_role_members rm
JOIN sys.database_principals r ON r.principal_id = rm.role_principal_id
JOIN sys.database_principals m ON m.principal_id = rm.member_principal_id;

-- ============================================
-- ORPHANED USER after restoring to another server (SID mismatch)
-- ============================================
ALTER USER app_orders_api WITH LOGIN = app_orders_api;   -- remap, preferred over sp_change_users_login
```

```sql
-- EXPECTED OUTPUT
-- Not executed on SQL Server. Expected shape of the role-membership query:
-- RoleName       | MemberName
-- role_orders_rw | app_orders_api
-- (fixed roles such as db_owner also appear if members exist; list depends on the database)
```

| Fixed database role | Use |
|---|---|
| db_datareader / db_datawriter | read / write all user tables (broad) |
| db_ddladmin | schema changes (avoid for app accounts) |
| db_owner | everything in the database (never for an app) |

The app identity can connect and do DML only through the role, so a stolen credential cannot drop tables or read other databases. Contained users travel with the database in restores and failovers, which is why Azure SQL favours them.
हिंदी: App सिर्फ़ role के ज़रिये DML कर सकता है, इसलिए credential चोरी होने पर भी tables drop नहीं होंगी। Contained user database के साथ ही चलता है।

## [Q136. Least-Privilege Permissions (GRANT / DENY)](../../sqlserver-practice/09-error-handling-security/136-least-privilege-grant-deny.md)

**Q.**

A reporting role should read Orders but never see `Customers.CreditCardLast4` or `Customers.Salary`-like sensitive columns, and the API role should only execute procedures, not touch tables. Show GRANT, DENY, REVOKE, column-level permissions, ownership chaining and how to verify effective permissions.

**A.**

```sql
-- ============================================
-- SETUP
-- ============================================
CREATE TABLE dbo.Customers (
  CustomerId   INT PRIMARY KEY,
  Name         NVARCHAR(100) NOT NULL,
  Email        NVARCHAR(200) NOT NULL,
  CardLast4    CHAR(4) NULL
);
CREATE TABLE dbo.Orders (OrderId INT PRIMARY KEY, CustomerId INT NOT NULL, Total DECIMAL(10,2) NOT NULL);
GO
CREATE ROLE role_reporting;
CREATE ROLE role_api;
GO

-- ============================================
-- SOLUTION
-- ============================================
-- 1) Reporting: table-level SELECT on Orders, column-level SELECT on Customers
GRANT SELECT ON dbo.Orders TO role_reporting;
GRANT SELECT ON dbo.Customers (CustomerId, Name) TO role_reporting;   -- Email and CardLast4 not granted
-- a SELECT of CardLast4 now fails with a permission error

-- 2) API: only procedures (ownership chaining: proc and tables share the owner dbo)
CREATE OR ALTER PROCEDURE dbo.usp_GetOrdersByCustomer @CustomerId INT
AS SELECT OrderId, Total FROM dbo.Orders WHERE CustomerId = @CustomerId;
GO
GRANT EXECUTE ON dbo.usp_GetOrdersByCustomer TO role_api;
-- or the whole schema:  GRANT EXECUTE ON SCHEMA::dbo TO role_api;

-- 3) DENY as a guard rail on a broad grant
GRANT SELECT ON SCHEMA::dbo TO role_reporting;                         -- broad
DENY  SELECT ON dbo.Customers (CardLast4, Email) TO role_reporting;    -- wins over the broad GRANT

-- 4) Undo
REVOKE SELECT ON dbo.Orders FROM role_reporting;     -- REVOKE removes the grant, it does not DENY

-- 5) Verify effective permissions
SELECT * FROM fn_my_permissions(N'dbo.Customers', N'OBJECT');          -- as current user
EXECUTE AS USER = 'reporting_user';
  SELECT HAS_PERMS_BY_NAME(N'dbo.Customers', N'OBJECT', N'SELECT');
REVERT;
```

```sql
-- EXPECTED OUTPUT
-- Not executed on SQL Server; permission evaluation has no equivalent engine here. Per Microsoft docs:
-- reporting_user: SELECT CustomerId, Name FROM dbo.Customers  -> allowed
-- reporting_user: SELECT CardLast4 FROM dbo.Customers         -> error 230 (SELECT denied on column) after the DENY
-- api user:       SELECT * FROM dbo.Orders                    -> permission denied (error 229)
-- api user:       EXEC dbo.usp_GetOrdersByCustomer 10         -> works through ownership chaining
```

Permissions are checked on the object the caller touches; when a procedure and its tables have the same owner, the chain is not re-checked on the tables. So callers need EXECUTE only, shrinking attack surface to a small, reviewed API.
हिंदी: Procedure और table का owner एक हो तो table पर दोबारा permission check नहीं होता। इसलिए caller को सिर्फ़ EXECUTE चाहिए।

## [Q137. SQL Injection and Parameterization](../../sqlserver-practice/09-error-handling-security/137-sql-injection-parameterization.md)

**Q.**

A Node.js endpoint builds `SELECT * FROM Customers WHERE Email = '` + input + `'`. Show the attack, the fix with `mssql` parameters and with `sp_executesql`, and how to safely accept a column name / sort order that cannot be parameterized.

**A.**

```sql
-- ============================================
-- SETUP
-- ============================================
CREATE TABLE dbo.Customers (
  CustomerId INT PRIMARY KEY,
  Email      NVARCHAR(200) NOT NULL,
  Name       NVARCHAR(100) NOT NULL
);
INSERT INTO dbo.Customers VALUES (1, N'a@x.com', N'Asha'), (2, N'b@x.com', N'Ben'), (3, N'c@x.com', N'Chen');
GO

-- ============================================
-- THE ATTACK: input = ' OR '1'='1
-- ============================================
DECLARE @in NVARCHAR(200) = N'''' + N' OR ''1''=''1';
DECLARE @bad NVARCHAR(MAX) = N'SELECT * FROM dbo.Customers WHERE Email = ''' + @in + N'''';
-- @bad = SELECT * FROM dbo.Customers WHERE Email = '' OR '1'='1'   -> returns every customer
EXEC (@bad);

-- ============================================
-- SOLUTION 1: sp_executesql with parameters
-- ============================================
DECLARE @email NVARCHAR(200) = N''' OR ''1''=''1';
EXEC sp_executesql
  N'SELECT CustomerId, Email, Name FROM dbo.Customers WHERE Email = @Email',
  N'@Email NVARCHAR(200)',
  @Email = @email;                          -- treated as one literal string; no match -> 0 rows

-- ============================================
-- SOLUTION 2: dynamic ORDER BY via whitelist + QUOTENAME
-- ============================================
CREATE OR ALTER PROCEDURE dbo.usp_SearchCustomers
  @Name NVARCHAR(100) = NULL, @SortCol SYSNAME = N'Name', @SortDir VARCHAR(4) = 'ASC'
AS
BEGIN
  SET NOCOUNT ON;
  IF @SortCol NOT IN (N'Name', N'Email', N'CustomerId') THROW 50100, 'Invalid sort column.', 1;
  IF UPPER(@SortDir) NOT IN ('ASC', 'DESC')            THROW 50101, 'Invalid sort direction.', 1;

  DECLARE @sql NVARCHAR(MAX) =
    N'SELECT CustomerId, Email, Name FROM dbo.Customers
      WHERE (@Name IS NULL OR Name LIKE @Name + N''%'')
      ORDER BY ' + QUOTENAME(@SortCol) + N' ' + UPPER(@SortDir);

  EXEC sp_executesql @sql, N'@Name NVARCHAR(100)', @Name = @Name;
END;
GO
```

```js
// Node.js (mssql): ALWAYS use .input(); never template strings
const r = await pool.request()
  .input('Email', sql.NVarChar(200), req.query.email)    // explicit type + length
  .query('SELECT CustomerId, Email, Name FROM dbo.Customers WHERE Email = @Email');
// Template-literal query(`... '${email}'`) is the vulnerable version.
```

```sql
-- EXPECTED OUTPUT
-- Result derived from equivalent query on SQLite (string-concatenated vs bound parameter); not executed on SQL Server.
-- Concatenated input  ' OR '1'='1  -> 3 rows: (1,a@x.com,Asha), (2,b@x.com,Ben), (3,c@x.com,Chen)   <- data leak
-- Parameterized same input        -> 0 rows
-- usp_SearchCustomers behaviour (whitelist, QUOTENAME) is per Microsoft docs; not executed.
```

With parameters the statement is compiled with a placeholder, and the value is passed in a separate typed slot, so quote characters can never end the string literal. It also lets the plan be cached and reused.
हिंदी: Parameter में value अलग typed slot में जाती है, इसलिए quote लगाकर string तोड़ना असंभव है। Plan cache भी reuse होता है।

## [Q138. Row-Level Security](../../sqlserver-practice/09-error-handling-security/138-row-level-security.md)

**Q.**

Sales reps should see only their own rows in `Sales`, managers see all. The app uses one shared database login (a connection pool), so the filter must use `SESSION_CONTEXT`. Implement a security policy with filter and block predicates.

**A.**

```sql
-- ============================================
-- SETUP
-- ============================================
CREATE TABLE dbo.Sales (
  SaleId   INT IDENTITY(1,1) PRIMARY KEY,
  SalesRep NVARCHAR(50) NOT NULL,
  Amount   INT NOT NULL
);
INSERT INTO dbo.Sales (SalesRep, Amount)
VALUES (N'Amy', 100), (N'Amy', 250), (N'Raj', 400), (N'Raj', 50);
GO
CREATE SCHEMA Security;
GO

-- ============================================
-- SOLUTION
-- ============================================
-- 1) Predicate function: must be inline TVF with SCHEMABINDING
CREATE FUNCTION Security.fn_SalesFilter (@SalesRep AS NVARCHAR(50))
RETURNS TABLE
WITH SCHEMABINDING
AS
RETURN
  SELECT 1 AS allowed
  WHERE  @SalesRep = CAST(SESSION_CONTEXT(N'RepName') AS NVARCHAR(50))   -- set by the app per request
     OR  CAST(SESSION_CONTEXT(N'IsManager') AS INT) = 1
     OR  USER_NAME() = N'dbo';                                           -- admins/migrations
GO

-- 2) Security policy
CREATE SECURITY POLICY Security.SalesPolicy
  ADD FILTER PREDICATE Security.fn_SalesFilter(SalesRep) ON dbo.Sales,   -- SELECT/UPDATE/DELETE visibility
  ADD BLOCK  PREDICATE Security.fn_SalesFilter(SalesRep) ON dbo.Sales AFTER INSERT   -- cannot insert for others
WITH (STATE = ON);
GO

-- 3) Per-request usage (the pooled login is not dbo)
EXEC sp_set_session_context @key = N'RepName', @value = N'Amy', @read_only = 1;
SELECT * FROM dbo.Sales;      -- only Amy's rows
```

```js
// Node.js (mssql): set the context on the SAME connection that runs the query
const tx = new sql.Transaction(pool); await tx.begin();
await new sql.Request(tx)
  .input('rep', sql.NVarChar(50), user.repName)
  .query("EXEC sp_set_session_context @key = N'RepName', @value = @rep, @read_only = 1");
const rows = await new sql.Request(tx).query('SELECT * FROM dbo.Sales');
await tx.commit();   // pooled connections are reused; @read_only = 1 prevents later overwriting on that session
```

```sql
-- EXPECTED OUTPUT
-- Policy objects and SESSION_CONTEXT are not executed on SQL Server. The filter result was derived from
-- an equivalent WHERE SalesRep = 'Amy' on SQLite:
-- SaleId | SalesRep | Amount
-- 1      | Amy      | 100
-- 2      | Amy      | 250
-- Raj's rows (400, 50) are hidden. Inserting (N'Raj', 10) as Amy is rejected by the BLOCK predicate.
```

The engine rewrites every query on `dbo.Sales` to include the predicate, so access paths like direct SELECT, views and procedures are all covered. Block predicates stop a user writing rows they could not see.
हिंदी: Engine हर query में predicate अपने-आप जोड़ देता है, इसलिए कोई भी रास्ता हो filter बच नहीं सकता। BLOCK predicate ग़लत writes रोकता है।

## [Q139. Dynamic Data Masking](../../sqlserver-practice/09-error-handling-security/139-dynamic-data-masking.md)

**Q.**

Support agents may look up customers but must see email as `aXXX@XXXX.com`, phone as `XXXX-XXXX-1234` and card numbers fully hidden. Implement dynamic data masking (DDM), show who sees unmasked data, and explain its limits.

**A.**

```sql
-- ============================================
-- SETUP
-- ============================================
CREATE TABLE dbo.Customers (
  CustomerId INT IDENTITY(1,1) PRIMARY KEY,
  Name       NVARCHAR(100) NOT NULL,
  Email      NVARCHAR(200) MASKED WITH (FUNCTION = 'email()') NOT NULL,
  Phone      VARCHAR(20)   MASKED WITH (FUNCTION = 'partial(0,"XXXX-XXXX-",4)') NULL,
  CardNo     VARCHAR(19)   MASKED WITH (FUNCTION = 'default()') NULL,
  Score      INT           MASKED WITH (FUNCTION = 'random(1,100)') NULL
);
INSERT INTO dbo.Customers (Name, Email, Phone, CardNo, Score)
VALUES (N'Asha', N'asha@contoso.com', '9876543210', '4111111111111111', 720);
GO

-- ============================================
-- SOLUTION: who sees what
-- ============================================
CREATE USER support_agent WITHOUT LOGIN;
GRANT SELECT ON dbo.Customers TO support_agent;

EXECUTE AS USER = 'support_agent';
  SELECT Name, Email, Phone, CardNo, Score FROM dbo.Customers;     -- masked
REVERT;

GRANT UNMASK TO support_agent;                 -- 2022+: granular on column/table/schema too
-- 2016-2019: UNMASK is database-level only (GRANT UNMASK TO ...)
REVOKE UNMASK FROM support_agent;

-- Add / drop on an existing column
ALTER TABLE dbo.Customers ALTER COLUMN Name ADD MASKED WITH (FUNCTION = 'partial(1,"XXXXX",0)');
ALTER TABLE dbo.Customers ALTER COLUMN Name DROP MASKED;

-- List masked columns
SELECT OBJECT_NAME(object_id) AS TableName, name AS ColumnName, masking_function
FROM sys.masked_columns;
```

```sql
-- EXPECTED OUTPUT
-- Masking is a SQL Server feature with no equivalent engine; not executed on SQL Server. Per Microsoft docs
-- the masked row seen by support_agent is:
-- Name  | Email         | Phone          | CardNo | Score
-- Asha  | aXXX@XXXX.com | XXXX-XXXX-3210 | xxxx   | (random 1-100 each query)
-- Documented formats: email() -> first letter + XXX@XXXX.com ; default() on strings -> XXXX (length rules vary by type);
-- default() on numbers -> 0. Exact CardNo rendering depends on column length; verify in your instance.
```

The engine applies the mask function as the last step of the result set, based on the caller's permissions, with no application change. Table contents and storage are untouched, so jobs and privileged logins still see real data.
हिंदी: Mask result बनने के आख़िर में लगता है और caller की permission देखता है। App बदलने की ज़रूरत नहीं, पर data disk पर असली ही रहता है।

## [Q140. Always Encrypted and TDE Concepts](../../sqlserver-practice/09-error-handling-security/140-always-encrypted-tde-concepts.md)

**Q.**

Compare Transparent Data Encryption (TDE), Always Encrypted, column-level encryption and TLS: what each protects against, who holds the keys, what queries still work, and which you would pick for card numbers and national IDs in an Azure SQL backed Node.js app.

**A.**

```sql
-- ============================================
-- TDE (at rest) : on-prem / VM / MI
-- ============================================
USE master;
CREATE MASTER KEY ENCRYPTION BY PASSWORD = N'<<strong-secret>>';
CREATE CERTIFICATE TdeCert WITH SUBJECT = N'TDE certificate';
-- BACK UP the certificate and private key NOW; without them the backups cannot be restored elsewhere.
USE OrdersDb;
CREATE DATABASE ENCRYPTION KEY WITH ALGORITHM = AES_256 ENCRYPTION BY SERVER CERTIFICATE TdeCert;
ALTER DATABASE OrdersDb SET ENCRYPTION ON;

SELECT DB_NAME(database_id) AS DbName, encryption_state, percent_complete
FROM sys.dm_database_encryption_keys;        -- encryption_state 3 = encrypted (documented)

-- Azure SQL Database: TDE is on by default with a service-managed key; optionally customer-managed key in Key Vault (BYOK).

-- ============================================
-- ALWAYS ENCRYPTED (in use / in transit / at rest)
-- ============================================
-- Keys (created via SSMS wizard or PowerShell): Column Master Key (in Key Vault / cert store, client side)
-- and Column Encryption Key. The table column definition looks like:
CREATE TABLE dbo.Patients (
  PatientId INT IDENTITY(1,1) PRIMARY KEY,
  Name      NVARCHAR(100) NOT NULL,
  NationalId CHAR(11) COLLATE Latin1_General_BIN2
    ENCRYPTED WITH (
      COLUMN_ENCRYPTION_KEY = CEK_Auto1,
      ENCRYPTION_TYPE = DETERMINISTIC,                       -- equality lookups, joins, GROUP BY possible
      ALGORITHM = 'AEAD_AES_256_CBC_HMAC_SHA_256') NOT NULL,
  Notes     NVARCHAR(400)
    ENCRYPTED WITH (COLUMN_ENCRYPTION_KEY = CEK_Auto1,
                    ENCRYPTION_TYPE = RANDOMIZED,            -- stronger, no server-side comparison
                    ALGORITHM = 'AEAD_AES_256_CBC_HMAC_SHA_256') NULL
);
```

```js
// Node.js (mssql/tedious): column encryption support in tedious is limited/version-dependent,
// so verify it for your driver version. The usual pattern: encrypt in the application (e.g. AES-GCM with a key
// from Azure Key Vault) or use .NET/ODBC drivers with "Column Encryption Setting=Enabled".
```

```sql
-- EXPECTED OUTPUT
-- Not executed on SQL Server; behaviour per Microsoft docs.
-- Without driver support, SELECT NationalId returns varbinary ciphertext; WHERE NationalId = @p only works with
-- a parameter that the driver encrypts (DETERMINISTIC). RANDOMIZED columns cannot be compared at all on the server.
-- sys.dm_database_encryption_keys: encryption_state = 3 once TDE completes (documented).
```

| Control | Protects against | Key holder | Server can query/index it |
|---|---|---|---|
| TLS | network sniffing | server cert | n/a |
| TDE | stolen files/backups | server (cert / Key Vault) | yes, fully |
| Always Encrypted | DBA, cloud operator, server compromise | client / Key Vault | limited: equality (deterministic), or secure enclaves for richer ops |
| Column-level (ENCRYPTBYKEY) | casual access | server | no |
| Dynamic masking | accidental viewing | n/a | yes (not security) |

TDE encrypts pages as they hit disk and decrypts in memory, so nothing changes for queries. Always Encrypted moves encryption to the driver, so keys never reach the server and even sysadmins read only ciphertext; the price is restricted server-side operations.
हिंदी: TDE में query पर कोई असर नहीं पड़ता, पर server key रखता है। Always Encrypted में key client पर रहती है, इसलिए DBA भी सिर्फ़ ciphertext देखता है, बदले में server-side operations सीमित हो जाते हैं।

## [Q141. Backup and Restore Basics — Full, Differential, Log](../../sqlserver-practice/09-error-handling-security/141-backup-and-restore-basics.md)

**Q.**

Database `ShopDB` (FULL recovery model) must survive a crash at 14:37 with at most a few minutes of data loss. Design the backup schedule and show the restore sequence to recover to 14:30:00. Why does the transaction log keep growing if no log backups are taken?

**A.**

```sql
-- ============================================
-- SETUP (not executed on SQL Server; behaviour per Microsoft docs)
-- ============================================
-- Recovery model must be FULL (or BULK_LOGGED) for log backups / PITR
ALTER DATABASE ShopDB SET RECOVERY FULL;

-- ============================================
-- BACKUP SCHEDULE (typical)
--   Sunday 01:00  FULL
--   Daily  01:00  DIFFERENTIAL
--   Every 5 min   LOG   -> RPO ~ 5 minutes
-- ============================================

BACKUP DATABASE ShopDB
  TO DISK = N'D:\backup\ShopDB_full.bak'
  WITH COMPRESSION, CHECKSUM, INIT, STATS = 10;

BACKUP DATABASE ShopDB
  TO DISK = N'D:\backup\ShopDB_diff.bak'
  WITH DIFFERENTIAL, COMPRESSION, CHECKSUM, INIT;

BACKUP LOG ShopDB
  TO DISK = N'D:\backup\ShopDB_log_1430.trn'
  WITH COMPRESSION, CHECKSUM;

-- Always verify (does not prove restorability, only readability)
RESTORE VERIFYONLY FROM DISK = N'D:\backup\ShopDB_full.bak' WITH CHECKSUM;

-- ============================================
-- RESTORE to 14:30:00 (on the same or another server)
-- ============================================

RESTORE DATABASE ShopDB_Restored
  FROM DISK = N'D:\backup\ShopDB_full.bak'
  WITH NORECOVERY, REPLACE,
       MOVE N'ShopDB'     TO N'E:\data\ShopDB_Restored.mdf',
       MOVE N'ShopDB_log' TO N'F:\log\ShopDB_Restored.ldf';

RESTORE DATABASE ShopDB_Restored
  FROM DISK = N'D:\backup\ShopDB_diff.bak'
  WITH NORECOVERY;

-- Restore every log backup in order; STOPAT on the last needed one
RESTORE LOG ShopDB_Restored
  FROM DISK = N'D:\backup\ShopDB_log_1430.trn'
  WITH STOPAT = N'2024-06-10T14:30:00', RECOVERY;

-- EXPECTED OUTPUT (conceptual, not executed):
--   RESTORE ... WITH NORECOVERY -> database shows "Restoring..." state
--   Final RESTORE LOG ... WITH RECOVERY -> database ONLINE, data as of 14:30:00

-- Check backup history
SELECT TOP 5 database_name, type, backup_start_date
FROM msdb.dbo.backupset
ORDER BY backup_start_date DESC;
-- type: D = full, I = differential, L = log
```

The differential shortens the chain (you skip many logs), and each log backup continues the LSN chain, so the server can replay up to STOPAT. In FULL recovery the log is only truncated after a log backup, which is why a missing log-backup job makes the .ldf grow until the disk is full.
हिंदी: Log backup के बिना FULL recovery में log file बढ़ती रहती है। Chain टूटी तो point-in-time restore नहीं होगा।
