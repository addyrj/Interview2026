# Azure Sql Node Integration Q&A

## Important scenario Q&A

**Q. An API connection fails during a failover. When should you retry?**

**A.** Retry transient connection failures within a deadline and rebuild the connection as needed. Reconcile ambiguous writes using a logical operation ID.

## [Q157. Azure SQL Database vs SQL Managed Instance vs SQL Server on VM](../../sqlserver-practice/11-azure-sql-node-integration/157-azure-sql-database-vs-managed-instance-vs-sql-server-on-vm.md)

**Q.**

Your team is migrating an on-prem SQL Server app (some SQL Agent jobs, a cross-database query, a CLR assembly) to Azure. Compare the three options and recommend one. How can you tell at runtime which one you are connected to?

**A.** NOTE: conceptual question; not executed on SQL Server / Azure. Feature support changes over time, so confirm in current Microsoft docs.

```sql
-- ============================================
-- WHICH FLAVOUR AM I ON?  (EngineEdition is documented: 5 = Azure SQL Database,
-- 8 = Azure SQL Managed Instance; on-prem/VM returns other values such as 2/3/4)
-- ============================================
SELECT SERVERPROPERTY('EngineEdition')   AS EngineEdition,
       SERVERPROPERTY('ProductVersion')  AS ProductVersion,
       DB_NAME()                         AS CurrentDb;

-- Instance-level feature check you cannot rely on in Azure SQL Database:
-- cross-database query    -> SELECT * FROM OtherDb.dbo.Orders;   (works on MI/VM; not on SQL Database,
--                            use elastic query or consolidate schemas)
-- SQL Agent jobs          -> MI/VM have SQL Agent; SQL Database uses Elastic Jobs / Azure Automation
```

| Need | SQL Database | Managed Instance | SQL on VM |
|---|---|---|---|
| Admin effort | lowest | low | highest |
| Instance features (Agent, cross-DB, linked server) | limited | broad | full |
| OS access / custom installs / any version | no | no | yes |
| Built-in HA/backups/patching | yes | yes | you build it (or use IaaS extension) |
| Migration effort from on-prem | highest (may need refactor) | lowest PaaS path | lowest overall |

Recommendation for the scenario: Managed Instance (Agent jobs + cross-DB queries kept); CLR support and other items should be validated with Azure Data Migration tooling before committing.

The decision is driven by instance-scoped dependencies (Agent, cross-DB, linked servers, CLR, OS-level access) versus how much administration you want to own. New cloud-native apps with one database per app usually fit SQL Database best.
हिंदी: फैसला इस पर कि कौन-से instance-level features चाहिए। नया app = SQL Database; पुराना app जिसमें Agent/cross-DB है = Managed Instance; OS-level control = VM।

## [Q158. DTU vs vCore Purchasing Models](../../sqlserver-practice/11-azure-sql-node-integration/158-dtu-vs-vcore-purchasing-models.md)

**Q.**

Explain DTU and vCore purchasing models for Azure SQL Database, how to choose, how to scale a database between tiers with T-SQL, and what you monitor to decide it is undersized.

**A.** NOTE: Azure-specific; not executed on SQL Server. Tier names, limits and pricing change - verify in current docs. No result sets are shown.

```sql
-- ============================================
-- CURRENT SIZE / TIER
-- ============================================
SELECT DATABASEPROPERTYEX(DB_NAME(), 'Edition')          AS Edition,
       DATABASEPROPERTYEX(DB_NAME(), 'ServiceObjective') AS ServiceObjective;

-- ============================================
-- SCALE UP / DOWN (online operation; brief connection drop possible at the switch -> retry logic, Q160)
-- ============================================
ALTER DATABASE OrdersDb MODIFY (EDITION = 'Standard', SERVICE_OBJECTIVE = 'S3');       -- DTU model
ALTER DATABASE OrdersDb MODIFY (EDITION = 'GeneralPurpose', SERVICE_OBJECTIVE = 'GP_Gen5_4'); -- vCore model

-- ============================================
-- IS IT UNDERSIZED? recent resource usage (about 1 hour at 15 s granularity, per docs)
-- ============================================
SELECT TOP (20) end_time, avg_cpu_percent, avg_data_io_percent, avg_log_write_percent
FROM sys.dm_db_resource_stats
ORDER BY end_time DESC;
-- Sustained values near 100% in any column = that resource is the limiter.
-- Longer history: sys.resource_stats (master db) or Azure Monitor metrics.
```

| | DTU | vCore |
|---|---|---|
| Unit | blended DTUs | vCores + GB RAM tied to generation + storage |
| Transparency | low | high |
| Serverless / auto-pause | no | yes (General Purpose) |
| Hybrid Benefit, reservations | no | yes |
| Hyperscale | no | yes |
| Good for | small/simple, predictable workloads | most production, cost optimisation |

Both models bill for reserved capacity; the question is how much control and transparency you need. `sys.dm_db_resource_stats` shows which dimension (CPU, data I/O, log) is saturating, which tells you whether to scale up, tune queries, or change tier.
हिंदी: दोनों में reserved capacity का पैसा लगता है। कौन-सा resource 100% छू रहा है यह `sys.dm_db_resource_stats` बताता है, तभी scale करो या query tune करो।

## [Q159. Connecting from Node.js with mssql / tedious](../../sqlserver-practice/11-azure-sql-node-integration/159-connecting-from-nodejs-with-mssql-tedious.md)

**Q.**

Connect an Express app to Azure SQL Database using the `mssql` package, run a query, and explain the key connection options (encrypt, trustServerCertificate, timeouts). How do you verify the connection from SQL?

**A.** NOTE: Node code and Azure connectivity not executed here (no SQL Server/Azure available); API usage per `mssql` docs. The T-SQL check parses with sqlglot (tsql).

```js
// db.js  (npm i mssql)
const sql = require('mssql');

const config = {
  server: process.env.SQL_SERVER,              // myserver.database.windows.net
  database: process.env.SQL_DB,
  user: process.env.SQL_USER,                  // better: Entra / managed identity, see Q163
  password: process.env.SQL_PASSWORD,          // from Key Vault / env, never in git
  options: {
    encrypt: true,                             // required for Azure SQL
    trustServerCertificate: false              // keep false in production (validate the cert)
  },
  connectionTimeout: 30000,
  requestTimeout: 15000,
  pool: { max: 10, min: 0, idleTimeoutMillis: 30000 }
};

let poolPromise;
function getPool() {                           // singleton: one pool per process
  if (!poolPromise) poolPromise = new sql.ConnectionPool(config).connect();
  return poolPromise;
}
module.exports = { sql, getPool };

// app.js
app.get('/health/db', async (req, res) => {
  try {
    const pool = await getPool();
    const r = await pool.request().query('SELECT DB_NAME() AS db, SYSDATETIMEOFFSET() AS now');
    res.json(r.recordset[0]);
  } catch (e) { res.status(503).json({ error: 'db unavailable' }); }
});
```

```sql
-- Verify from SQL what the app is connected as and whether the connection is encrypted
SELECT session_id, encrypt_option, auth_scheme, client_net_address
FROM sys.dm_exec_connections
WHERE session_id = @@SPID;
-- Expected for Azure SQL: encrypt_option = TRUE (not executed here; per docs)
```

The pool opens TDS connections on demand up to `max` and reuses them, so each request does not pay TCP+TLS+login cost. Encryption is mandatory for Azure SQL, and certificate validation protects against man-in-the-middle.
हिंदी: Pool connections reuse करता है, हर request पर login का खर्च नहीं। Production में `trustServerCertificate: false` रखो ताकि certificate verify हो।

## [Q160. Connection Pooling and Retries with mssql](../../sqlserver-practice/11-azure-sql-node-integration/160-connection-pooling-and-retries-with-mssql.md)

**Q.**

Azure SQL connections occasionally fail with transient errors (failover, scaling, throttling). Configure pooling sensibly and write a retry wrapper in Node.js that retries only transient errors with exponential backoff and jitter.

**A.** NOTE: not executed (no SQL Server/Azure here). Error numbers are Microsoft-documented transient codes; confirm the list in current docs before relying on it. Retry logic itself is plain JavaScript.

```js
const TRANSIENT = new Set([4060, 40197, 40501, 40613, 49918, 49919, 49920, 10928, 10929, 1205]);
// 40613 db unavailable, 40501 throttled, 40197 service error, 10928/10929 resource limits,
// 1205 deadlock victim (safe to retry only if the whole transaction is retried)

const isTransient = (e) =>
  TRANSIENT.has(e?.number) ||
  ['ETIMEOUT', 'ESOCKET', 'ECONNRESET', 'ECONNCLOSED'].includes(e?.code);

async function withRetry(fn, { retries = 4, baseMs = 200 } = {}) {
  for (let attempt = 0; ; attempt++) {
    try { return await fn(); }
    catch (e) {
      if (attempt >= retries || !isTransient(e)) throw e;
      const delay = Math.min(5000, baseMs * 2 ** attempt) * (0.5 + Math.random()); // jitter
      await new Promise(r => setTimeout(r, delay));
    }
  }
}

// usage: retry a read, or a whole transaction function (Q162)
const rows = await withRetry(async () => {
  const pool = await getPool();
  return (await pool.request().input('id', sql.Int, 42)
           .query('SELECT OrderId, Total FROM dbo.Orders WHERE CustomerId = @id')).recordset;
});

// Pool settings (mssql uses tarn.js): keep max * (app instances) below the tier's connection limits
// pool: { max: 10, min: 2, idleTimeoutMillis: 30000, acquireTimeoutMillis: 15000 }
```

```sql
-- Server side: how many sessions are we really using? (DMV; verify columns in docs)
SELECT COUNT(*) AS sessions FROM sys.dm_exec_sessions WHERE is_user_process = 1;
```

Only errors known to be temporary are retried, a limited number of times, with exponential delay plus jitter so many instances do not hammer the server in lockstep. Retrying inside a pool is safe because a broken connection is discarded and a new one is opened.
हिंदी: सिर्फ अस्थायी errors retry होते हैं, limit के साथ। Jitter से सारे instances एक साथ नहीं टकराते।

## [Q161. Parameterized Queries and Stored Procedures from Node](../../sqlserver-practice/11-azure-sql-node-integration/161-parameterized-queries-and-stored-procedures-from-node.md)

**Q.**

From Express, fetch shipped orders for a customer safely (no SQL injection) and call a stored procedure with an input and an OUTPUT parameter. Show the SQL and the `mssql` code, and demonstrate why string concatenation is dangerous.

**A.**

```sql
-- ============================================
-- SETUP
-- ============================================
CREATE TABLE dbo.Orders (
  OrderId    INT PRIMARY KEY,
  CustomerId INT NOT NULL,
  Status     VARCHAR(20) NOT NULL,
  Total      DECIMAL(10,2) NOT NULL
);
INSERT INTO dbo.Orders VALUES
  (1, 42, 'Shipped', 250.00), (2, 42, 'Pending', 99.50),
  (3,  7, 'Shipped', 410.00), (4, 42, 'Shipped',  75.25);
GO

CREATE OR ALTER PROCEDURE dbo.usp_GetCustomerOrders
  @CustomerId INT,
  @Status     VARCHAR(20),
  @OrderCount INT OUTPUT
AS
BEGIN
  SET NOCOUNT ON;
  SELECT OrderId, Total FROM dbo.Orders
  WHERE CustomerId = @CustomerId AND Status = @Status
  ORDER BY OrderId;
  SET @OrderCount = @@ROWCOUNT;
END;
GO

DECLARE @n INT;
EXEC dbo.usp_GetCustomerOrders @CustomerId = 42, @Status = 'Shipped', @OrderCount = @n OUTPUT;
SELECT @n AS OrderCount;

/* EXPECTED OUTPUT (result derived from equivalent query on SQLite; proc/OUTPUT not executed on SQL Server)
OrderId  Total
1        250.00
4        75.25
-- OrderCount = 2
*/
```

```js
const { sql, getPool } = require('./db');

// 1) Parameterized ad-hoc query
app.get('/customers/:id/orders', async (req, res) => {
  const pool = await getPool();
  const r = await pool.request()
    .input('cid', sql.Int, Number(req.params.id))
    .input('status', sql.VarChar(20), req.query.status || 'Shipped')   // match column type -> no implicit conversion
    .query('SELECT OrderId, Total FROM dbo.Orders WHERE CustomerId = @cid AND Status = @status ORDER BY OrderId');
  res.json(r.recordset);
});

// 2) Stored procedure with OUTPUT
const r = await (await getPool()).request()
  .input('CustomerId', sql.Int, 42)
  .input('Status', sql.VarChar(20), 'Shipped')
  .output('OrderCount', sql.Int)
  .execute('dbo.usp_GetCustomerOrders');
// r.recordset -> rows, r.output.OrderCount -> 2, r.returnValue -> RETURN code
```

Parameters travel separately from the statement text, so the server compiles one plan shape and treats values as data only. Declaring the exact type (`VarChar(20)`) avoids implicit conversions that can ruin index seeks (VARCHAR vs NVARCHAR).
हिंदी: Values और query अलग भेजे जाते हैं, इसलिए injection impossible। Column जैसा ही type दो वरना implicit conversion से index seek बेकार हो सकता है।

## [Q162. Transactions from Node.js](../../sqlserver-practice/11-azure-sql-node-integration/162-transactions-from-nodejs.md)

**Q.**

Implement a funds transfer from Express so that both updates commit together or neither does, with proper rollback on error. Show the T-SQL-only version (stored procedure) and the Node `mssql` version.

**A.**

```sql
-- ============================================
-- SETUP
-- ============================================
CREATE TABLE dbo.Accounts (
  AccountId INT PRIMARY KEY,
  Balance   DECIMAL(12,2) NOT NULL CHECK (Balance >= 0)
);
INSERT INTO dbo.Accounts VALUES (1, 1000.00), (2, 500.00);
GO

CREATE OR ALTER PROCEDURE dbo.usp_Transfer @From INT, @To INT, @Amount DECIMAL(12,2)
AS
BEGIN
  SET NOCOUNT ON; SET XACT_ABORT ON;      -- any runtime error rolls the whole txn back
  BEGIN TRAN;
    UPDATE dbo.Accounts SET Balance = Balance - @Amount WHERE AccountId = @From;
    UPDATE dbo.Accounts SET Balance = Balance + @Amount WHERE AccountId = @To;
  COMMIT;
END;
GO

EXEC dbo.usp_Transfer @From = 1, @To = 2, @Amount = 200;
SELECT AccountId, Balance FROM dbo.Accounts ORDER BY AccountId;
/* EXPECTED OUTPUT (result derived from equivalent statements on SQLite; not executed on SQL Server)
AccountId  Balance
1          800.00
2          700.00
*/

EXEC dbo.usp_Transfer @From = 1, @To = 2, @Amount = 5000;   -- CHECK (Balance >= 0) is violated
-- The CHECK failure raises an error and the transaction is rolled back (XACT_ABORT ON);
-- balances stay 800 / 700 (SQLite confirmed the CHECK fails and rollback leaves 800/700).
-- Exact SQL Server error text/number: not verified here.
```

```js
async function transfer(from, to, amount) {
  const pool = await getPool();
  const tx = new sql.Transaction(pool);
  await tx.begin();                                   // optionally: tx.begin(sql.ISOLATION_LEVEL.READ_COMMITTED)
  try {
    await new sql.Request(tx).input('f', sql.Int, from).input('a', sql.Decimal(12, 2), amount)
      .query('UPDATE dbo.Accounts SET Balance = Balance - @a WHERE AccountId = @f');
    await new sql.Request(tx).input('t', sql.Int, to).input('a', sql.Decimal(12, 2), amount)
      .query('UPDATE dbo.Accounts SET Balance = Balance + @a WHERE AccountId = @t');
    await tx.commit();
  } catch (e) {
    try { await tx.rollback(); } catch (_) { /* already rolled back by the server */ }
    throw e;                                          // let withRetry (Q160) decide about retrying
  }
}
```

Requests built from the transaction share its connection, so both UPDATEs are in one atomic unit; the CHECK constraint enforces the business rule inside the database. XACT_ABORT (or catching and rolling back) guarantees no half-applied transfer.
हिंदी: एक ही connection पर दोनों UPDATE = atomic। Error पर rollback; CHECK constraint rule database में enforce करता है।

## [Q163. Azure AD (Entra) Authentication and Managed Identity](../../sqlserver-practice/11-azure-sql-node-integration/163-azure-ad-entra-authentication-and-managed-identity.md)

**Q.**

Your Express API on Azure App Service currently connects to Azure SQL with a SQL login and password stored in app settings. Security wants no passwords anywhere. Show how to (1) set up a Microsoft Entra admin, (2) create a contained database user for the app's managed identity with least privilege, and (3) connect from Node.js with the `mssql` package using a token.

**A.**

```sql
-- ============================================
-- NOT EXECUTED ON SQL SERVER / AZURE: there is no Azure SQL instance in the
-- authoring environment. Syntax checked with sqlglot (tsql); behaviour per Microsoft docs.
-- ============================================

-- STEP 1 (portal / CLI, not T-SQL): set a Microsoft Entra admin on the logical server.
--   az sql server ad-admin create --resource-group rg-shop --server-name sql-shop-prod ^
--       --display-name "DBA Group" --object-id <entra-group-object-id>

-- STEP 2: connect to the USER DATABASE (not master) as the Entra admin, then run:
-- (CREATE USER ... FROM EXTERNAL PROVIDER cannot be run while connected with a SQL login)

CREATE USER [app-shop-api] FROM EXTERNAL PROVIDER;
-- [app-shop-api] = name of the App Service (system-assigned identity) or user-assigned identity

-- Least privilege: read/write data, no schema changes
ALTER ROLE db_datareader ADD MEMBER [app-shop-api];
ALTER ROLE db_datawriter ADD MEMBER [app-shop-api];
GRANT EXECUTE ON SCHEMA::dbo TO [app-shop-api];   -- allow calling stored procedures

-- Verify (expected: one row per member, names depend on your server)
SELECT dp.name AS UserName, dp.type_desc, dp.authentication_type_desc
FROM sys.database_principals AS dp
WHERE dp.name = N'app-shop-api';
-- Expected (per docs): type_desc = EXTERNAL_USER

-- Optional: drop the old SQL login user once the app is switched
-- DROP USER [shop_app_sql_user];
```

```javascript
// db.js : Node.js + mssql + @azure/identity (token-based, no password)
const sql = require('mssql');
const { DefaultAzureCredential } = require('@azure/identity');

const credential = new DefaultAzureCredential(); // managed identity in Azure, `az login` on laptop

async function getPool() {
  const token = await credential.getToken('https://database.windows.net/.default');
  return new sql.ConnectionPool({
    server: 'sql-shop-prod.database.windows.net',
    database: 'ShopDb',
    authentication: {
      type: 'azure-active-directory-access-token',
      options: { token: token.token }
    },
    options: { encrypt: true, trustServerCertificate: false }
  }).connect();
}
module.exports = { getPool };
```

The identity gets an Entra token for the audience `https://database.windows.net/`, Azure SQL validates it, and maps its name to the contained user you created, so permissions come from normal database roles. No password exists in config, and tokens expire (about an hour), so a leak has a short blast radius. Tokens expire, so a long-lived pool must re-acquire tokens for new connections.
हिंदी: Token expire होता है, इसलिए leak का नुकसान कम। Permissions DB roles से आते हैं। Long-running pool में नया token लेना याद रखो।

## [Q164. Firewall Rules, Private Endpoints and TLS](../../sqlserver-practice/11-azure-sql-node-integration/164-firewall-rules-private-endpoints-and-tls.md)

**Q.**

Your Node.js API on App Service cannot connect to Azure SQL ("client IP not allowed"), and the security team also wants the database off the public internet. Explain server vs database firewall rules, how Private Endpoint changes the picture, and how to enforce TLS from the app.

**A.**

```sql
-- ============================================
-- NOT EXECUTED ON SQL SERVER / AZURE (no Azure instance available here).
-- Syntax parsed with sqlglot (tsql); behaviour per Microsoft docs.
-- ============================================

-- SERVER-LEVEL rule: run in the master database of the logical server
EXECUTE sp_set_firewall_rule
    @name = N'office-bengaluru',
    @start_ip_address = '203.0.113.10',
    @end_ip_address   = '203.0.113.10';

-- List server-level rules (run in master)
SELECT name, start_ip_address, end_ip_address
FROM sys.firewall_rules;

-- DATABASE-LEVEL rule: run in the user database; travels with the DB (e.g. geo-replication/restore)
EXECUTE sp_set_database_firewall_rule
    @name = N'ci-runner',
    @start_ip_address = '198.51.100.20',
    @end_ip_address   = '198.51.100.20';

SELECT name, start_ip_address, end_ip_address
FROM sys.database_firewall_rules;

-- Remove rules when no longer needed
EXECUTE sp_delete_firewall_rule @name = N'office-bengaluru';
EXECUTE sp_delete_database_firewall_rule @name = N'ci-runner';

-- Expected per docs: sys.firewall_rules returns one row per rule, with the IP range you set.
-- (203.0.113.x and 198.51.100.x are documentation-only example ranges.)

-- Private Endpoint + disabling public network access is configured outside T-SQL:
--   az network private-endpoint create ...   (Private Link, port 1433, private DNS zone
--   privatelink.database.windows.net)
--   az sql server update -g rg-shop -n sql-shop-prod --enable-public-network false
```

```javascript
// Node.js: always encrypt, never blindly trust the certificate
const config = {
  server: 'sql-shop-prod.database.windows.net', // resolves to the private IP inside the VNet via private DNS
  database: 'ShopDb',
  user: process.env.DB_USER,
  password: process.env.DB_PASSWORD,
  options: {
    encrypt: true,                 // TLS on
    trustServerCertificate: false  // validate the certificate chain
  }
};
```

The firewall evaluates database-level rules first, then server-level rules; a Private Endpoint adds a separate private path, and turning off public access makes IP rules irrelevant for that path. The private DNS zone makes the same server name resolve to the private IP inside your VNet, so connection strings do not change. TLS validation stops man-in-the-middle attacks even on a private network.
हिंदी: Private DNS की वजह से connection string वही रहती है। Public access बंद तो IP rules काम के नहीं। Certificate validate करो।

## [Q165. Geo-Replication and Failover Groups](../../sqlserver-practice/11-azure-sql-node-integration/165-geo-replication-and-failover-groups.md)

**Q.**

Your order system runs in Central India and must survive a regional outage. Compare active geo-replication with auto-failover groups, show how to set them up, and show how the Node.js app should connect so a failover does not need a code change.

**A.**

```sql
-- ============================================
-- NOT EXECUTED ON SQL SERVER / AZURE (no Azure instance available here).
-- Syntax parsed with sqlglot (tsql); behaviour per Microsoft docs.
-- ============================================

-- ACTIVE GEO-REPLICATION: run on the PRIMARY server's master database
ALTER DATABASE ShopDb
  ADD SECONDARY ON SERVER [sql-shop-southindia]
  WITH (ALLOW_CONNECTIONS = ALL);

-- Manual planned failover: run on the SECONDARY database (no data loss when in sync)
ALTER DATABASE ShopDb FAILOVER;

-- Forced failover (disaster; async replication means recent commits CAN be lost)
ALTER DATABASE ShopDb FORCE_FAILOVER_ALLOW_DATA_LOSS;

-- Monitor replication state (run in the primary database)
SELECT * FROM sys.dm_geo_replication_link_status;
-- Expected per docs: one row per replica link, with replication lag and state columns.
-- Exact columns: check your Azure SQL version; not reproduced here.

-- AUTO-FAILOVER GROUP is created via portal / CLI / PowerShell, not T-SQL:
--   az sql failover-group create --name fog-shop --resource-group rg-shop ^
--       --server sql-shop-centralindia --partner-server sql-shop-southindia ^
--       --add-db ShopDb --failover-policy Automatic --grace-period 1
-- Listener endpoints (per docs):
--   fog-shop.database.windows.net            -> always the current PRIMARY (read-write)
--   fog-shop.secondary.database.windows.net  -> always the current SECONDARY (read-only)
```

```javascript
// Node.js: connect to the listener, not to an individual server
const sql = require('mssql');

const writePool = await new sql.ConnectionPool({
  server: 'fog-shop.database.windows.net',
  database: 'ShopDb',
  authentication: { type: 'azure-active-directory-default' },
  options: { encrypt: true }
}).connect();

// Reporting/read-only traffic: secondary listener or ApplicationIntent=ReadOnly
const reportPool = await new sql.ConnectionPool({
  server: 'fog-shop.database.windows.net',
  database: 'ShopDb',
  authentication: { type: 'azure-active-directory-default' },
  options: { encrypt: true, readOnlyIntent: true }   // read-only routing (Business Critical / Premium)
}).connect();
```

Replication is asynchronous, so the primary does not wait for the secondary: low commit latency but a non-zero RPO on forced failover. The failover group repoints its listener DNS names to whichever server is primary, so the app needs no change, only reconnect logic. Logins/users must exist on both sides (contained Entra users replicate with the database; server-level logins do not).
हिंदी: Async copy = commit fast, पर disaster में थोड़ा data loss possible (RPO > 0)। Listener DNS बदलता है, app code नहीं।

## [Q166. Backup, PITR and Long-Term Retention](../../sqlserver-practice/11-azure-sql-node-integration/166-backup-pitr-and-long-term-retention.md)

**Q.**

Someone ran `DELETE FROM Orders` without a WHERE clause at 14:07 in production on Azure SQL Database. How do you recover? Explain automated backups, point-in-time restore (PITR), and long-term retention (LTR), and what you can and cannot do with them.

**A.**

```sql
-- ============================================
-- NOT EXECUTED ON SQL SERVER / AZURE (no Azure instance available here).
-- Syntax parsed with sqlglot (tsql); behaviour per Microsoft docs.
-- ============================================

-- There is no BACKUP DATABASE to schedule in Azure SQL Database: it is managed.
-- Restore is done via portal / CLI / PowerShell, producing a NEW database:
--   az sql db restore --resource-group rg-shop --server sql-shop-prod ^
--       --name ShopDb --dest-name ShopDb_restore_1405 --time "2026-11-14T08:36:00Z"
--   (time is UTC; pick a moment just BEFORE the bad DELETE)

-- Step 1: confirm the damage in production
SELECT COUNT(*) AS OrderRows FROM dbo.Orders;     -- expected: 0 after the bad DELETE

-- Step 2: after restoring to ShopDb_restore_1405, copy rows back (cross-database queries are
-- not allowed in Azure SQL Database; use an external table / bcp / Data Factory / app code,
-- or swap the databases by renaming).
-- Option: rename-swap (needs an outage window; connection string name stays the same)
ALTER DATABASE ShopDb MODIFY NAME = ShopDb_damaged;      -- run in master
ALTER DATABASE ShopDb_restore_1405 MODIFY NAME = ShopDb; -- run in master

-- Check backup/restore history from master (view exists in Azure SQL DB; columns per docs)
SELECT TOP (5) * FROM sys.dm_database_backups;
-- Expected per docs: rows describing available backups; exact output depends on server.

-- LONG-TERM RETENTION policy (CLI; ISO 8601 durations):
--   az sql db ltr-policy set -g rg-shop -s sql-shop-prod -n ShopDb ^
--       --weekly P4W --monthly P12M --yearly P5Y --week-of-year 1
-- Set PITR retention days:
--   az sql db str-policy set -g rg-shop -s sql-shop-prod -n ShopDb --retention-days 14
```

```javascript
// Node.js: protect against the accident in the first place
// Wrap risky manual maintenance in an explicit transaction and verify before committing.
const tx = new sql.Transaction(pool);
await tx.begin();
const r = await new sql.Request(tx).query("DELETE FROM dbo.Orders WHERE Status = 'Cancelled'");
if (r.rowsAffected[0] > 10000) { await tx.rollback(); throw new Error('Unexpected row count'); }
await tx.commit();
```

Full backups plus frequent log backups let the service replay the log to any chosen second, so you restore to just before the DELETE. The restore creates a separate database, which means production is untouched until you decide how to merge or swap. Backups also live in separate storage, so they survive a corrupted database.
हिंदी: Log replay से सही second तक जा सकते हैं। Restore नया DB बनाता है, production को नहीं छूता।

## [Q167. Elastic Pools and Scaling](../../sqlserver-practice/11-azure-sql-node-integration/167-elastic-pools-and-scaling.md)

**Q.**

Your SaaS has 200 tenant databases. Most are idle, a few spike at month-end. Explain when an elastic pool is cheaper than single databases, how to move a database into a pool, how to scale up/down with T-SQL, and what your Node.js app must tolerate while scaling.

**A.**

```sql
-- ============================================
-- NOT EXECUTED ON SQL SERVER / AZURE (no Azure instance available here).
-- Syntax parsed with sqlglot (tsql); behaviour per Microsoft docs.
-- ============================================

-- Which tier / pool is each database on? (run in master or in a database)
SELECT d.name, dso.edition, dso.service_objective, dso.elastic_pool_name
FROM sys.databases AS d
JOIN sys.database_service_objectives AS dso
  ON dso.database_id = d.database_id;
-- Expected per docs: elastic_pool_name is NULL for single databases and the pool name for pooled ones.

-- Move a single database into an existing pool (run in master)
ALTER DATABASE [tenant_0042]
  MODIFY (SERVICE_OBJECTIVE = ELASTIC_POOL(name = [pool-tenants]));

-- Move it back out to a standalone size
ALTER DATABASE [tenant_0042]
  MODIFY (SERVICE_OBJECTIVE = 'S3');

-- Scale a single DB up before a known peak (DTU model example; vCore uses names like 'GP_Gen5_4')
ALTER DATABASE [ShopDb] MODIFY (SERVICE_OBJECTIVE = 'S4');

-- Scaling is asynchronous: check progress/result
SELECT TOP (3) * FROM sys.dm_operation_status ORDER BY start_time DESC;
-- Expected per docs: rows showing operation, state_desc and percent_complete (values vary).

-- Pool size / per-database min-max settings are changed via portal/CLI:
--   az sql elastic-pool update -g rg-saas -s sql-saas-prod -n pool-tenants ^
--       --capacity 200 --db-min-capacity 0 --db-max-capacity 50
```

```javascript
// Node.js: scale-up causes a short connection drop -> retry transient errors with backoff
async function withRetry(fn, attempts = 5) {
  for (let i = 1; ; i++) {
    try { return await fn(); }
    catch (err) {
      if (i >= attempts || !['ECONNCLOSED', 'ESOCKET', 'ETIMEOUT'].includes(err.code)) throw err;
      await new Promise(r => setTimeout(r, 2 ** i * 200));   // 400ms, 800ms, ...
    }
  }
}
```

Pools win when the sum of individual peaks is much higher than the pool's peak, because tenants rarely spike together. Per-database min/max settings stop one noisy tenant from starving others or being starved. Scale operations copy/attach underneath, so the switchover is quick but not zero, hence the retry logic.
हिंदी: Sab tenants एक साथ peak नहीं करते, इसलिए pool सस्ता। Per-DB max noisy neighbour को रोकता है। Scale के बाद retry ज़रूरी।

## [Q168. Azure SQL Monitoring and Query Performance Insight](../../sqlserver-practice/11-azure-sql-node-integration/168-azure-sql-monitoring-and-query-performance-insight.md)

**Q.**

Users say the checkout API became slow around 11:00. With only Azure SQL Database and Azure Monitor, how do you find out whether the database is the bottleneck and which queries are responsible?

**A.**

```sql
-- ============================================
-- NOT EXECUTED ON SQL SERVER / AZURE (no Azure instance available here).
-- Syntax parsed with sqlglot (tsql); behaviour per Microsoft docs. Row values depend on your database.
-- ============================================

-- 1) Resource pressure in roughly 15-second samples, kept about an hour (run in the user database)
SELECT TOP (20)
       end_time,
       avg_cpu_percent,
       avg_data_io_percent,
       avg_log_write_percent,
       avg_memory_usage_percent
FROM sys.dm_db_resource_stats
ORDER BY end_time DESC;
-- Expected per docs: percentages of your service tier limit. Sustained values near 100 = tier too small
-- or a bad query. For longer history use sys.resource_stats (run in master) or Azure Monitor metrics.

-- 2) Is Query Store on? (it feeds Query Performance Insight)
SELECT actual_state_desc, desired_state_desc
FROM sys.database_query_store_options;
-- Expected per docs: READ_WRITE for both on a default Azure SQL Database.

-- 3) Top CPU queries in the last day from Query Store (the data QPI charts)
SELECT TOP (5)
       q.query_id,
       LEFT(qt.query_sql_text, 80)                          AS QueryText,
       SUM(rs.count_executions)                              AS Executions,
       SUM(rs.avg_cpu_time * rs.count_executions) / 1000.0   AS TotalCpuMs
FROM sys.query_store_query_text        AS qt
JOIN sys.query_store_query             AS q   ON q.query_text_id = qt.query_text_id
JOIN sys.query_store_plan              AS p   ON p.query_id = q.query_id
JOIN sys.query_store_runtime_stats     AS rs  ON rs.plan_id = p.plan_id
JOIN sys.query_store_runtime_stats_interval AS i ON i.runtime_stats_interval_id = rs.runtime_stats_interval_id
WHERE i.start_time > DATEADD(DAY, -1, SYSUTCDATETIME())
GROUP BY q.query_id, LEFT(qt.query_sql_text, 80)
ORDER BY TotalCpuMs DESC;

-- 4) Who is running / waiting right now
SELECT r.session_id, r.status, r.wait_type, r.total_elapsed_time, r.blocking_session_id
FROM sys.dm_exec_requests AS r
WHERE r.session_id <> @@SPID;
-- Expected per docs: a row per active request; wait_type is NULL when it is running on CPU.
-- Interpreting wait types is a topic of its own (Q148); not listed here.
```

```javascript
// Node.js: tag your connections so you can find your own app in DMVs and logs
const config = {
  server: 'sql-shop-prod.database.windows.net',
  database: 'ShopDb',
  options: { encrypt: true, appName: 'shop-api-checkout' }   // shows up as program_name in sys.dm_exec_sessions
};
```

`sys.dm_db_resource_stats` tells you whether the database is out of a resource at all, which separates an app problem from a database one. Query Store persists plans and runtime stats per interval, so you can compare 11:00 against yesterday instead of guessing. Query Performance Insight in the portal is just a friendly view over that data.
हिंदी: पहले पूछो: DB सच में busy है? Query Store पुराने data से compare करने देता है। QPI उसी का UI है।

## [Q169. ORM Options — Prisma, TypeORM, Sequelize with SQL Server](../../sqlserver-practice/11-azure-sql-node-integration/169-orm-options-prisma-typeorm-sequelize.md)

**Q.**

Your Express API talks to Azure SQL. The team debates Prisma vs TypeORM vs Sequelize vs raw `mssql`. Show how each connects, how a paginated query looks, and how you still call a stored procedure when the ORM cannot express the query. Which would you pick and why?

**A.**

```sql
-- ============================================
-- SETUP (the table all three ORMs map to)
-- Verified by sqlglot (tsql) parse only; not executed on SQL Server
-- ============================================

CREATE TABLE dbo.Customers (
    CustomerId INT IDENTITY(1,1) PRIMARY KEY,
    Name       NVARCHAR(100) NOT NULL,
    Email      NVARCHAR(255) NOT NULL UNIQUE,
    CreatedAt  DATETIME2(0)  NOT NULL DEFAULT SYSUTCDATETIME()
);

CREATE TABLE dbo.Orders (
    OrderId    INT IDENTITY(1,1) PRIMARY KEY,
    CustomerId INT NOT NULL REFERENCES dbo.Customers(CustomerId),
    Amount     DECIMAL(10,2) NOT NULL,
    Status     VARCHAR(20)   NOT NULL DEFAULT 'Pending',
    CreatedAt  DATETIME2(0)  NOT NULL DEFAULT SYSUTCDATETIME()
);
GO

-- Stored procedure for the escape-hatch case
CREATE PROCEDURE dbo.usp_GetCustomerOrders
    @CustomerId INT,
    @PageSize   INT = 20,
    @PageNo     INT = 1
AS
BEGIN
    SET NOCOUNT ON;
    SELECT OrderId, Amount, Status, CreatedAt
    FROM dbo.Orders
    WHERE CustomerId = @CustomerId
    ORDER BY CreatedAt DESC, OrderId DESC
    OFFSET (@PageNo - 1) * @PageSize ROWS FETCH NEXT @PageSize ROWS ONLY;
END;
GO
```

```javascript
// ===== 1) Prisma (provider "sqlserver") =====
// schema.prisma:
//   datasource db { provider = "sqlserver"  url = env("DATABASE_URL") }
//   DATABASE_URL="sqlserver://myserver.database.windows.net:1433;database=shop;user=app;password=***;encrypt=true"
const { PrismaClient } = require('@prisma/client');
const prisma = new PrismaClient();

const orders = await prisma.orders.findMany({
  where: { CustomerId: 42 },
  orderBy: { CreatedAt: 'desc' },
  take: 20, skip: 0,
});
// Raw escape hatch (tagged template = parameterized, safe):
const rows = await prisma.$queryRaw`EXEC dbo.usp_GetCustomerOrders @CustomerId = ${42}`;

// ===== 2) TypeORM (type: 'mssql', uses tedious/mssql) =====
const ds = new DataSource({
  type: 'mssql', host: 'myserver.database.windows.net', port: 1433,
  username: 'app', password: process.env.DB_PWD, database: 'shop',
  options: { encrypt: true }, synchronize: false,       // never true in prod
  entities: [Order], migrations: ['dist/migrations/*.js'],
});
const rows2 = await ds.query('EXEC dbo.usp_GetCustomerOrders @0', [42]);

// ===== 3) Sequelize (dialect 'mssql') =====
const sequelize = new Sequelize('shop', 'app', process.env.DB_PWD, {
  dialect: 'mssql', host: 'myserver.database.windows.net',
  dialectOptions: { options: { encrypt: true } },
  pool: { max: 10, min: 0, idle: 10000 },
});
const [res] = await sequelize.query(
  'EXEC dbo.usp_GetCustomerOrders @CustomerId = :id',
  { replacements: { id: 42 } });
```

```text
-- Comparison (my summary; verify against current docs before quoting versions)
-- Prisma     : best typed client / DX; schema-first (prisma db pull for existing DB);
--              no stored-proc mapping, no TVP, limited T-SQL features -> use $queryRaw
-- TypeORM    : decorators, QueryBuilder, migrations; mssql driver is mature
-- Sequelize  : oldest; callback/promise API, weaker TypeScript story
-- Raw mssql  : full control (TVPs, bulk insert, output params), you write all SQL
```

All three emit parameterized `sp_executesql` calls, so SQL injection is handled for normal queries. Anything beyond CRUD (TVPs, MERGE, OUTPUT, hints, bulk copy) falls out of ORM reach, which is why a raw path is mandatory. The pool settings still matter: each ORM wraps its own driver pool.
हिंदी: ORM CRUD के लिए अच्छा है; TVP/MERGE/bulk के लिए raw `mssql` चाहिए। Pool settings हर ORM में अलग देखो।

## [Q170. Migrations with Flyway / EF / dbmate](../../sqlserver-practice/11-azure-sql-node-integration/170-migrations-flyway-ef-dbmate.md)

**Q.**

How do you version-control schema changes for an Azure SQL database used by a Node.js service? Show a Flyway-style versioned migration, the EF Core and dbmate equivalents, and how to make a migration safe to re-run and safe on a live table.

**A.**

```sql
-- ============================================
-- File: sql/V1__create_orders.sql   (Flyway naming: V<version>__<desc>.sql)
-- Verified by sqlglot (tsql) parse only; not executed on SQL Server
-- ============================================

CREATE TABLE dbo.Orders (
    OrderId    INT IDENTITY(1,1) PRIMARY KEY,
    CustomerId INT NOT NULL,
    Amount     DECIMAL(10,2) NOT NULL,
    Status     VARCHAR(20) NOT NULL DEFAULT 'Pending'
);
GO

-- ============================================
-- File: sql/V2__add_orders_shipped_at.sql
-- Additive + nullable = metadata-only, safe on a live table
-- ============================================

ALTER TABLE dbo.Orders ADD ShippedAt DATETIME2(0) NULL;
GO

-- ============================================
-- File: sql/V3__index_orders_customer.sql
-- ONLINE = ON is supported on Azure SQL / Enterprise-class editions;
-- on editions without it the statement errors, so check your tier.
-- ============================================

CREATE NONCLUSTERED INDEX IX_Orders_CustomerId
    ON dbo.Orders (CustomerId) INCLUDE (Amount, Status)
    WITH (ONLINE = ON);
GO

-- ============================================
-- Idempotent guard (useful for dbmate / repeatable scripts)
-- ============================================

IF COL_LENGTH('dbo.Orders', 'ShippedAt') IS NULL
    ALTER TABLE dbo.Orders ADD ShippedAt DATETIME2(0) NULL;
GO

-- Repeatable-style object (Flyway R__ prefix: re-applied when checksum changes)
CREATE OR ALTER PROCEDURE dbo.usp_GetOrder @OrderId INT
AS
BEGIN
    SET NOCOUNT ON;
    SELECT OrderId, CustomerId, Amount, Status, ShippedAt
    FROM dbo.Orders WHERE OrderId = @OrderId;
END;
GO
-- CREATE OR ALTER requires SQL Server 2016 SP1+ (and Azure SQL).
-- Result: not executed on SQL Server; behaviour per Microsoft docs and Flyway docs.
```

```bash
# ----- Flyway (CLI / Docker) -----
flyway -url="jdbc:sqlserver://myserver.database.windows.net:1433;database=shop;encrypt=true" \
       -user=deployer -password="$DB_PWD" -locations=filesystem:sql migrate
flyway info       # shows pending/applied; flyway validate catches edited scripts (checksum)

# ----- EF Core migrations (.NET) -----
dotnet ef migrations add AddShippedAt
dotnet ef migrations script --idempotent -o deploy.sql   # reviewable script for the pipeline
dotnet ef database update

# ----- dbmate (single binary, plain SQL, good fit for Node teams) -----
export DATABASE_URL="sqlserver://deployer:***@myserver.database.windows.net:1433?database=shop"
dbmate new add_shipped_at       # creates db/migrations/<timestamp>_add_shipped_at.sql
dbmate up                       # file has "-- migrate:up" and "-- migrate:down" sections
```

Each tool compares the scripts on disk with its history table and runs only the missing ones, in order, usually in a transaction per script (DDL transactionality in SQL Server is good, but some statements such as `CREATE INDEX ... ONLINE` or `ALTER DATABASE` have their own rules). Checksums detect someone editing history. Idempotent guards make a half-failed deploy re-runnable.
हिंदी: Tool history table से pending scripts चलाता है। Checksum edited script पकड़ता है। Idempotent guards से re-run safe।

## [Q171. CI/CD for Database Changes](../../sqlserver-practice/11-azure-sql-node-integration/171-cicd-for-database-changes.md)

**Q.**

Design a CI/CD pipeline that ships schema changes for an Azure SQL database together with a Node.js/Express app, without downtime and without a human running scripts in production. Show the pipeline, a safe migration, and a smoke test.

**A.**

```yaml
# .github/workflows/db-deploy.yml  (GitHub Actions; Azure DevOps has the same stages)
name: db-deploy
on:
  pull_request:
    paths: ['sql/**']
  push:
    branches: [main]
    paths: ['sql/**']

jobs:
  validate:                       # runs on every PR
    runs-on: ubuntu-latest
    services:
      mssql:
        image: mcr.microsoft.com/mssql/server:2022-latest
        env: { ACCEPT_EULA: 'Y', MSSQL_SA_PASSWORD: '${{ secrets.CI_SA_PWD }}' }
        ports: ['1433:1433']
    steps:
      - uses: actions/checkout@v4
      - name: Apply all migrations to empty DB
        run: flyway -url="jdbc:sqlserver://localhost:1433;trustServerCertificate=true" -user=sa -password="${{ secrets.CI_SA_PWD }}" -locations=filesystem:sql migrate
      - name: Validate checksums
        run: flyway -url=... -locations=filesystem:sql validate
      - name: Run integration tests
        run: npm ci && npm test

  deploy-staging:
    needs: validate
    if: github.ref == 'refs/heads/main'
    environment: staging
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - run: flyway -url="${{ secrets.STAGING_JDBC }}" -locations=filesystem:sql migrate

  deploy-prod:
    needs: deploy-staging
    environment: production        # required reviewers = manual approval gate
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - run: flyway -url="${{ secrets.PROD_JDBC }}" -locations=filesystem:sql migrate
      # then deploy the Node app (App Service / container) AFTER the schema step
```

```sql
-- ============================================
-- Expand step (deploys BEFORE the new app version) - backward compatible
-- Verified by sqlglot (tsql) parse only; not executed on SQL Server
-- ============================================

ALTER TABLE dbo.Customers ADD FullName NVARCHAR(200) NULL;   -- new column, nullable
GO

-- Backfill in small batches (see Q145) so the log and locks stay small
DECLARE @Rows INT = 1;
WHILE @Rows > 0
BEGIN
    UPDATE TOP (5000) dbo.Customers
    SET FullName = CONCAT(FirstName, N' ', LastName)
    WHERE FullName IS NULL;
    SET @Rows = @@ROWCOUNT;
END;
GO

-- ============================================
-- Contract step (a LATER release, after no app version reads the old columns)
-- ============================================

ALTER TABLE dbo.Customers DROP COLUMN FirstName;
GO

-- ============================================
-- Post-deploy smoke test the pipeline can run (fails the job on error)
-- ============================================

IF OBJECT_ID('dbo.Customers') IS NULL
    THROW 50001, 'Smoke test failed: dbo.Customers missing', 1;
GO
-- Result: not executed on SQL Server; behaviour per Microsoft docs.
```

CI applies every migration to an empty database, so broken or out-of-order scripts fail on the PR, not in production. Expand/contract means at every moment both the old and new app versions run correctly against the current schema. A protected environment adds approval and keeps the prod credentials out of developer hands.
हिंदी: CI में empty DB पर सब migrations चलते हैं। Expand/contract से old+new app दोनों चलते हैं। Prod approval gate के पीछे।
