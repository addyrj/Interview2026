# Database Q&A

## Start here for a five-year interview

**Q. A MERN API slows down under load. Where do you start?**

**A.** Measure route p95, database duration, pool wait and Node event-loop lag. If database time dominates, inspect MongoDB's plan for the exact filter, projection and sort. Check the fix under concurrency and monitor errors.

**Q. When does a MERN feature need a MongoDB transaction?**

**A.** Use a transaction when the invariant spans documents and partial writes are unacceptable. Propagate the same session and account for retry behavior. Use a conditional atomic update when one document owns the invariant.

## Important scenario Q&A

**Q. Database execution is fast but route latency is high. What does pool wait tell you?**

**A.** A request can spend time waiting for a connection before the query runs. Check connection lifetime and transaction duration, then verify throughput without overloading the database.

## [143. Connecting MySQL with Node.js](../06-database/143-connecting-mysql-with-nodejs.md)

**Q1. What's the difference between the `mysql` and `mysql2` npm packages?**

**A.** `mysql2` is a modern, actively maintained successor offering: built-in Promise support (`mysql2/promise`) without needing extra wrapper libraries, significantly better performance (especially for prepared statements), support for newer MySQL authentication methods (`caching_sha2_password`, MySQL 8's default), and support for binary protocol / prepared statements. The older `mysql` package is callback-based by default and lacks some newer MySQL 8 features. `mysql2` is the recommended choice for new projects.

**Q2. What happens if you don't close a MySQL connection when your Node.js process exits?**

**A.** If using a single raw connection, the TCP socket may linger open until the OS/MySQL server times it out (MySQL has a `wait_timeout` setting, default 8 hours) — this ties up a connection slot on the MySQL server unnecessarily. For graceful shutdowns (deployments, container restarts), always explicitly call `connection.end()` in a `SIGTERM`/`SIGINT` handler so the server doesn't accumulate stale connections, especially important since MySQL has a hard LIMIT on total concurrent connections (`max_connections`).

**Q3. Why might `connection.execute()` be preferred over `connection.query()` in mysql2?**

**A.** `.execute()` uses MySQL's PREPARED STATEMENT protocol — the query structure is sent once, compiled by the server, and can be reused with different parameter values efficiently (also inherently parameterized, preventing SQL injection). `.query()` sends the full SQL text as-is each time (can still be parameterized with `?` placeholders via client-side escaping, but doesn't use server-side prepared statements). For queries executed repeatedly with different parameters, `.execute()` is both safer by default and can be more performant due to statement caching on the server.

**Q4. What does `connection.ping()` do, and why is it useful in a health check endpoint?**

**A.** `ping()` sends a lightweight MySQL protocol command to verify the connection is still alive and the server is responsive, without running an actual data query. It's ideal for `/health` endpoints (used by load balancers/orchestrators to decide if an instance should receive traffic) because it's cheap and directly confirms DB connectivity — more meaningful than just "the Node process is running" which says nothing about whether it can actually serve requests that depend on the database.

**Q5. What is `ECONNRESET` or `PROTOCOL_CONNECTION_LOST` and how should an app handle it?**

**A.** These errors mean the TCP connection to MySQL was unexpectedly closed (server restart, network blip, idle timeout exceeded, MySQL killing a long-idle connection). A single long-lived connection object becomes permanently unusable after this — the app must detect the error code and either reconnect (create a fresh connection) or, in production, rely on a connection POOL (topic 145) which automatically handles replacing dead connections transparently, making this a non-issue for most well-architected apps.

**Q. Tricky interview question**

```javascript
const mysql = require('mysql2/promise');
const connection = await mysql.createConnection(config);

const result1 = connection.execute('SELECT * FROM products');  // no await!
const result2 = await connection.execute('SELECT * FROM orders');

console.log(result1);  // ?
```

**A.** `result1` is a **pending Promise object**, NOT the query results — because `await` was forgotten on the first call. `console.log(result1)` prints something like `Promise { <pending> }` (or possibly already resolved by the time it logs, depending on timing, but you'd still be logging the Promise wrapper, not `[rows, fields]`). This is a common async/await mistake: with `mysql2/promise`, EVERY `.execute()`/`.query()` call returns a Promise that MUST be awaited (or `.then()`-chained) to get actual data — forgetting `await` silently produces a Promise object instead of throwing an obvious error, making this bug easy to miss in code review.

## [144. mysql2 Package](../06-database/144-mysql2-package.md)

**Q1. What is the practical difference between `connection.query()` and `connection.execute()` in mysql2?**

**A.** `.execute()` uses MySQL's binary PREPARED STATEMENT protocol: the SQL text (with `?` placeholders) is sent once and compiled/cached on the server, then the SAME prepared statement can be reused with different parameter values — faster for repeated queries, and inherently protected against SQL injection for the parameterized values. `.query()` sends the query as plain text (client-side escaping handles placeholders) — simpler, supports some syntax `.execute()` doesn't (like the `VALUES ?` bulk-insert shorthand), but doesn't benefit from server-side statement caching.

**Q2. How does mysql2 handle MySQL 8's default authentication plugin, and why did the old `mysql` package struggle with it?**

**A.** MySQL 8 changed its default authentication plugin to `caching_sha2_password` (more secure than the older `mysql_native_password`). The original `mysql` npm package was built before this change and didn't support the new plugin's handshake out of the box, causing `ER_NOT_SUPPORTED_AUTH_MODE` errors when connecting to fresh MySQL 8 installations. `mysql2` was built with native support for `caching_sha2_password` from early on, making it compatible with modern MySQL 8 servers without needing to downgrade the server's auth plugin as a workaround.

**Q3. What does `FOR UPDATE` do in a `SELECT ... FOR UPDATE` query within a transaction?**

**A.** It places a row-level lock on the selected rows for the duration of the transaction, preventing other transactions from modifying (or sometimes even reading, depending on isolation level) those same rows until the current transaction commits or rolls back. This is essential for patterns like "check stock, then deduct stock" to avoid a RACE CONDITION where two concurrent requests both read the same stock value before either updates it, potentially overselling inventory.

**Q4. Why might you configure `dateStrings: true` in mysql2's connection options?**

**A.** By default, mysql2 converts MySQL `DATETIME`/`DATE` columns into JavaScript `Date` objects, which apply the Node process's LOCAL TIMEZONE during conversion — this can cause subtle bugs/surprises if your server's timezone differs from what you expect, or if you need the EXACT string as stored in MySQL without any timezone interpretation. Setting `dateStrings: true` returns these columns as raw strings (e.g., `'2024-03-15 10:30:00'`) exactly as MySQL stores them, giving you explicit control over how/when to parse them into Date objects (if at all), avoiding implicit timezone conversion bugs.

**Q5. What's a practical use case for `multipleStatements: true`, and why is it generally discouraged?**

**A.** It allows sending multiple semicolon-separated SQL statements in a SINGLE `.query()` call (e.g., running a multi-step migration script). It's discouraged for regular application query code because it SIGNIFICANTLY increases SQL injection risk — if ANY user input ever reaches a query string with this option enabled, an attacker could potentially inject an entirely SECOND statement (`'; DROP TABLE users; --`) that would actually execute, since the driver is explicitly configured to allow multiple statements per call. It's typically reserved for controlled, non-user-facing contexts like running migration files.

**Q. Tricky interview question**

```javascript
const [rows1] = await connection.execute('SELECT * FROM products WHERE id = ?', [1]);
const [rows2] = await connection.execute('SELECT * FROM products WHERE id = ?', ['1']);
// id column is INT. Do both queries return the same result?
```

**A.** Yes, both return the same result.** mysql2's prepared statement protocol handles type coercion at the protocol level — when a string `'1'` is bound to a parameter being compared against an INT column, MySQL's server-side query execution performs the same numeric comparison it would for the actual integer `1`. This is different from the earlier `process.env` gotcha (topic 140) where JS-level string concatenation caused issues — here, the comparison happens INSIDE MySQL's query engine, which applies its own type coercion rules for `WHERE` clause comparisons, not JavaScript's. This flexibility is convenient but can mask bugs (e.g., unexpectedly matching `'1abc'` depending on MySQL's strict mode settings) — defensive code often still validates/converts types before binding, especially in SQL mode considerations.

## [145. Connection Pooling in Node](../06-database/145-connection-pooling-in-node.md)

**Q1. What's the difference between `pool.execute()` and `pool.getConnection()` + `connection.execute()`?**

**A.** `pool.execute(sql, params)` is a convenience method: internally it checks out a connection, runs the query, and releases the connection back automatically — ideal for single, standalone queries with no cross-query state needed. `pool.getConnection()` explicitly checks out ONE specific connection object that you hold onto and reuse across MULTIPLE queries — required for transactions (BEGIN/COMMIT need to run on the SAME connection) or any scenario needing session-level state (like `SET @variable` or temporary tables scoped to a session). You MUST manually call `.release()` when done with a connection obtained via `getConnection()`.

**Q2. What happens if a query fails to release its connection back to the pool — what's the symptom under load?**

**A.** The pool's available connections gradually shrink as "leaked" connections stay checked out forever (never released), even though they're not actually doing anything anymore. Under sustained load, eventually ALL connections in the pool become checked-out/leaked, and new requests calling `pool.getConnection()` queue indefinitely (or time out, if a connection timeout is configured) — manifesting as the app appearing to "hang" or become unresponsive even though the database itself is healthy. This is a classic production incident pattern: "connection pool exhaustion" from a missing `finally { connection.release() }`.

**Q3. How do you decide the right `connectionLimit` for a connection pool?**

**A.** Consider: (1) the database server's own `max_connections` limit, divided by the number of app instances that will each have their own pool (leaving headroom for other services/admin connections); (2) your app's actual concurrency needs — CPU-bound Node apps rarely need huge pools since Node itself processes requests somewhat serially per event loop tick for non-I/O work; (3) empirically test under realistic load — too small causes queuing/latency, too large wastes DB server resources and can even DEGRADE performance (context-switching overhead on the DB server with too many simultaneous connections). A common starting point is 10-20 per instance, tuned based on load testing.

**Q4. Does a connection pool help with database CPU/disk bottlenecks?**

**A.** No — pooling only reduces the OVERHEAD of connection establishment (TCP handshake, auth) and allows CONCURRENT query execution instead of serializing on one connection. If the database itself is CPU-bound (complex queries, missing indexes) or disk I/O-bound, adding more pooled connections won't help and can actually make it WORSE (more concurrent queries competing for the same limited DB server resources, increasing contention/lock waits). Pooling solves a connection-overhead and concurrency problem, not a query-performance or database-capacity problem — those need query optimization, indexing, or scaling the DB itself.

**Q5. What's `queueLimit` and why would you set it to a non-zero, bounded value in production?**

**A.** `queueLimit` caps how many pending `getConnection()` requests can queue once all pool connections are busy; `0` means unlimited queuing. In production, an UNBOUNDED queue under a traffic spike can cause memory to grow unboundedly (holding thousands of pending Promise objects and their associated request contexts) and users experience ever-increasing latency with no fast failure. Setting a bounded `queueLimit` (e.g., 50-100) makes the pool FAIL FAST once truly overwhelmed (clients get an immediate error to retry/backoff) rather than degrading into unbounded memory growth and silent, ever-growing latency.

**Q. Tricky interview question**

```javascript
const pool = mysql.createPool({ connectionLimit: 2, waitForConnections: true });

async function slowQuery() {
  const conn = await pool.getConnection();
  await new Promise((r) => setTimeout(r, 5000));  // simulate a slow query, 5 seconds
  conn.release();
}

slowQuery();
slowQuery();
slowQuery();  // third call — what happens?
console.log('All three calls issued');
```

**A.** The pool has `connectionLimit: 2`. The first two `slowQuery()` calls each immediately grab one of the 2 available connections and start their 5-second "query." The THIRD call's `pool.getConnection()` call does NOT throw or fail immediately — because `waitForConnections: true` (the default), it instead QUEUES, waiting for one of the first two connections to be released. `console.log('All three calls issued')` prints right away (synchronously, since none of these are awaited at the top level) — but the third `slowQuery()`'s internal `await pool.getConnection()` won't resolve until ~5 seconds later when one of the first two connections releases. This demonstrates the pool's queuing behavior: it gracefully backpressures excess demand rather than failing outright, as long as `queueLimit` isn't exceeded.

## [146. Raw Queries vs ORM](../06-database/146-raw-queries-vs-orm.md)

**Q1. What are the main productivity benefits of using an ORM over raw SQL?**

**A.** (1) Less boilerplate — CRUD operations become one-line method calls instead of hand-written SQL + result mapping for every table. (2) Declarative relationships — `include`/`populate` auto-generates JOINs and hydrates nested objects. (3) Migrations — versioned, trackable schema changes applied consistently across environments. (4) Built-in protection against SQL injection by default (parameterization handled automatically). (5) Some database portability — switching from MySQL to Postgres often requires minimal code changes since the ORM abstracts dialect differences (though not always perfectly).

**Q2. What are the main downsides or risks of relying heavily on an ORM?**

**A.** (1) Performance overhead — ORMs can generate inefficient SQL (e.g., N+1 query problems when relationships aren't eagerly loaded correctly, or over-fetching columns). (2) Abstraction leakage — complex queries (window functions, specific index hints, recursive CTEs) are often awkward or impossible to express cleanly, forcing raw SQL escape hatches anyway. (3) Learning curve and "magic" — debugging what SQL an ORM actually generates requires enabling query logging, adding a layer of indirection when troubleshooting. (4) Over-abstraction can hide important database-specific optimizations a hand-tuned query would exploit.

**Q3. What is the "N+1 query problem" and how does it relate to ORM usage?**

**A.** It occurs when fetching a list of N parent records, then making ONE ADDITIONAL query PER record to fetch related child data (e.g., fetching 100 orders, then running 100 separate queries to get each order's customer) — resulting in 101 total queries instead of 1-2 efficient JOINed queries. ORMs make this mistake easy to fall into accidentally (lazy-loading relationships by default) unless you explicitly use eager loading (`include: [Customer]` in Sequelize, `.populate()` in Mongoose) to fetch related data in the SAME query via JOIN or a single batched follow-up query.

**Q4. Is raw SQL through an ORM's `.query()` method still protected against SQL injection?**

**A.** It CAN be, but it's not automatic the way model-based ORM methods are — you must still explicitly use parameterized placeholders (`replacements`/`bind` in Sequelize) rather than string-concatenating user input into the raw SQL text. The ORM's escape hatch gives you the SAME raw-SQL responsibility as using the underlying driver directly; the ORM doesn't magically sanitize string-concatenated raw SQL just because it's called through `sequelize.query()`.

**Q5. In what scenario would a team deliberately choose raw SQL over an ORM for an ENTIRE project, not just specific queries?**

**A.** When the team has deep SQL expertise and performance is the top priority for a data-intensive, query-heavy application (e.g., a high-frequency trading system, a complex reporting/BI platform with heavy aggregation needs) where ORM abstraction overhead and potential inefficiency in generated SQL are unacceptable. Also when the database schema is extremely complex with many specialized queries (recursive CTEs, custom window functions, database-specific features) that an ORM would constantly fight against, making the ORM's productivity benefit net-negative for that specific codebase's query patterns.

**Q. Tricky interview question**

```javascript
// Using Sequelize:
const products = await Product.findAll({ where: { price: 500 } });
console.log(products[0] instanceof Product);  // ?
console.log(products[0].price);                // ?
console.log(typeof products[0].price);         // ?
```

**A.** `products[0] instanceof Product` is **`true`** — Sequelize returns hydrated MODEL INSTANCES, not plain objects, giving you instance methods (`.save()`, `.destroy()`, `.toJSON()`). `products[0].price` returns the price value, but `typeof products[0].price` is typically **`'string'`**, NOT `'number'` — because Sequelize (like mysql2 directly) returns `DECIMAL` columns as STRINGS by default to avoid floating-point precision loss (critical for money values). This surprises many developers expecting a JS number; the fix is either configuring the model field as `DataTypes.DECIMAL` with explicit getter/casting, or converting with `Number()` when doing arithmetic — the same underlying decimal-precision consideration that applies at the raw mysql2 driver level (topic 144) surfaces through the ORM too, since the ORM doesn't change the fundamental DB type-mapping behavior.

## [147. Sequelize ORM — Complete Guide](../06-database/147-sequelize-orm-complete-guide.md)

**Q1. What's the difference between `sequelize.sync()` and migrations, and why are migrations preferred for production?**

**A.** `sync()` inspects your current model definitions and creates/alters tables to MATCH them directly — convenient for rapid prototyping, but destructive and unpredictable for production (it can't safely reconcile complex schema changes like renaming columns, and `force: true` drops tables entirely). Migrations are explicit, ordered, VERSIONED scripts (`up`/`down` functions) that describe INCREMENTAL schema changes, trackable in a `SequelizeMeta` table recording which migrations have run — allowing safe, auditable, repeatable schema evolution across dev/staging/production environments, and the ability to roll back a specific change if needed.

**Q2. How do `hasMany`/`belongsTo` associations differ from `belongsToMany`?**

**A.** `hasMany`/`belongsTo` describe a ONE-TO-MANY relationship (one Restaurant has many MenuItems; each MenuItem belongs to one Restaurant) — implemented via a foreign key column on the "many" side's table. `belongsToMany` describes a MANY-TO-MANY relationship (an Order can have many MenuItems, and a MenuItem can appear in many Orders) — implemented via a JUNCTION/through table (e.g., `OrderItem`) holding foreign keys to both sides, often with extra columns of its own (like `quantity`).

**Q3. What happens if you don't wrap related operations in a transaction in Sequelize?**

**A.** Each individual Sequelize call (`.create()`, `.update()`, etc.) runs as its own independent, auto-committed operation. If you perform multiple related writes WITHOUT a transaction (e.g., deduct stock, THEN create an order) and the second operation fails, the FIRST operation's change has already been permanently committed — leaving your data in an inconsistent state (stock deducted, but no corresponding order exists). Wrapping both in `sequelize.transaction()` ensures they either BOTH succeed (commit) or BOTH fail (rollback), maintaining consistency.

**Q4. What's the purpose of `required: false` when using `include` for an association?**

**A.** By default, Sequelize's `include` generates an INNER JOIN — meaning parent records with NO matching related records are EXCLUDED from results entirely (e.g., a restaurant with zero pending orders wouldn't appear if filtering orders by `status: 'pending'` inside the include). Setting `required: false` changes this to a LEFT JOIN, including the parent record even if the association has no matches (the associated field would just be `null`/empty array) — important when you want "all restaurants, with their pending orders IF any exist" rather than "only restaurants that happen to have pending orders."

**Q5. Why might you choose Sequelize over Prisma or TypeORM for a Node.js project?**

**A.** Sequelize has the LONGEST track record and widest community/plugin ecosystem among Node.js ORMs, broad multi-dialect support (MySQL, Postgres, SQLite, MSSQL, MariaDB) with mature dialect-specific feature support, and a flexible (if sometimes verbose) query API that handles complex associations well. Prisma offers a more modern DX with auto-generated type-safe client code and a declarative schema file (often preferred for TypeScript-first projects), while TypeORM leans more toward a Java/Spring-style decorator-based entity approach. Choice often comes down to team familiarity, TypeScript needs (Prisma's generated types are a strong draw), and existing codebase conventions.

**Q. Tricky interview question**

```javascript
const order = await Order.create({ total: -500 });  // beforeCreate hook checks total >= 0
console.log('Reached here?');
```

**A.** "Reached here?" is NEVER logged**, because the `beforeCreate` hook (defined in the advanced example) explicitly `throw`s an Error when `order.total < 0`. Sequelize hooks that throw PREVENT the operation from completing — `Order.create()` itself REJECTS (throws) rather than returning a created order, propagating the hook's error up to the caller. This is a classic interview trap: hooks aren't just "side-effect callbacks" — a throwing hook can abort the entire operation, acting as a enforcement layer similar to model-level `validate` rules, and the calling code's `await Order.create(...)` line itself throws, meaning any code AFTER it in a non-try-catch context never executes.

## [148. Sequelize Models + Migrations](../06-database/148-sequelize-models-and-migrations.md)

**Q1. Why should migrations never be edited after they've been applied to any shared environment (staging/production)?**

**A.** Sequelize tracks which migrations have run via the `SequelizeMeta` table, keyed by migration FILENAME/timestamp — once recorded as "applied," running `db:migrate` again SKIPS that file entirely, regardless of its current content. If you edit an already-applied migration's code, environments where it was already run will NEVER see the edit (they already have the OLD version's effects), while a FRESH environment running migrations from scratch would apply the NEW edited version — causing silent schema drift between environments that's extremely hard to debug. Always create a new migration for further changes instead.

**Q2. What's the difference between a migration and a seeder in Sequelize?**

**A.** A MIGRATION changes the SCHEMA (structure) of the database — creating/altering/dropping tables, columns, indexes. A SEEDER inserts/removes actual DATA (often sample/test data, or essential reference data like a list of valid categories) — it doesn't change structure, just populates rows. Both use similar `up`/`down` file conventions and CLI commands (`db:seed`, `db:seed:undo`), but conceptually they solve different problems: "what does the table look like" vs. "what data is in it."

**Q3. Why is it important for a migration's `down()` function to correctly reverse its `up()` function?**

**A.** `down()` enables safe ROLLBACK if a migration causes problems in production (a bad deploy, unexpected data issue) — without a correct `down()`, you can't cleanly revert to the previous schema state, potentially leaving the database in a broken or inconsistent state during an incident. It also supports local development workflows (undoing/redoing migrations while iterating on schema design) and testing (spinning up a clean DB, migrating up, running tests, migrating back down).

**Q4. How do you handle a migration that needs to run DATA transformation logic, not just schema changes (e.g., splitting a `fullName` column into `firstName`/`lastName`)?**

**A.** Write the migration's `up()` to: (1) add the new columns (`firstName`, `lastName`) as nullable, (2) run a data-transformation query/loop (`UPDATE` statements, or fetching rows in batches and processing in JS if logic is too complex for pure SQL) to populate them FROM the existing `fullName` data, (3) optionally make them NOT NULL after backfill, (4) optionally drop the old `fullName` column in the SAME or a LATER migration (often safer to drop in a separate, later migration after confirming the new columns work correctly in production). `down()` would need to reverse this — recombining `firstName`/`lastName` back into `fullName` if truly needed for rollback.

**Q5. In a CI/CD pipeline, at what point should `db:migrate` run relative to deploying new application code?**

**A.** Generally, migrations should run BEFORE the new application code version starts receiving traffic — but with care for BACKWARD COMPATIBILITY during the transition: if old and new app code versions might run SIMULTANEOUSLY during a rolling deployment, the migration shouldn't break the OLD code (e.g., don't drop a column the old code still reads from). A common safe pattern: split breaking changes into multiple deploy cycles — first deploy adds new columns/tables (old code ignores them, new code can start using them), later deploy (after old code is fully retired) removes the old now-unused columns.

**Q. Tricky interview question**

```javascript
// Migration A: creates table "orders"
// Migration B: adds column "status" to "orders"
// Developer runs: npx sequelize-cli db:migrate:undo:all
// Then runs: npx sequelize-cli db:migrate
// What's the final state of the "orders" table, and in what ORDER did operations run?
```

**A.** `db:migrate:undo:all` reverts ALL applied migrations in **REVERSE** order (most recent first) — so Migration B's `down()` (removing the `status` column) runs FIRST, then Migration A's `down()` (dropping the `orders` table entirely) runs SECOND, leaving NO `orders` table at all. Then `db:migrate` re-applies ALL pending migrations in their ORIGINAL defined order — Migration A's `up()` (create table) runs first, THEN Migration B's `up()` (add status column) runs second. Final state: the `orders` table exists again WITH the `status` column, functionally identical to before — but the key interview insight is understanding that `down()` ALWAYS runs in reverse chronological order relative to how `up()` was applied, since later migrations may depend on earlier ones existing.

## [149. Sequelize Associations](../06-database/149-sequelize-associations.md)

**Q1. What's the difference between `hasOne` and `belongsTo`?**

**A.** Both represent a 1-to-1 relationship but differ in where the foreign key lives. `hasOne` means the OTHER model holds the foreign key (e.g., `User.hasOne(Profile)` → `Profile` table gets `userId`). `belongsTo` means THIS model holds the foreign key (e.g., `Profile.belongsTo(User)` → `Profile` table gets `userId`). They're usually used together on the two sides of the same relationship.

**Q2. How does `belongsToMany` work and what is `through`?**

**A.** `belongsToMany` creates a many-to-many relationship using a junction/pivot table, specified via `through`. E.g., `Order.belongsToMany(MenuItem, { through: OrderItem })` creates an `OrderItem` table with `orderId` and `menuItemId` columns. You can add extra columns to the junction table (like `quantity`) by defining `through` as a full model instead of a string name.

**Q3. What is eager loading vs lazy loading in Sequelize?**

**A.** Eager loading fetches associated data in the SAME query using `include` — e.g., `User.findAll({ include: Order })` generates a single SQL JOIN. Lazy loading fetches associated data in a SEPARATE query, triggered on demand — e.g., `const orders = await user.getOrders()`. Eager loading is more efficient for known use cases (avoids N+1 queries); lazy loading is simpler when you don't always need the related data.

**Q4. What does the N+1 query problem mean, and how do associations help avoid it?**

**A.** N+1 happens when you fetch N parent records, then run 1 additional query PER record to get related data (e.g., fetch 100 users, then loop and run `user.getOrders()` 100 times = 101 queries). Using eager loading with `include` fixes this: `User.findAll({ include: Order })` generates ONE query with a JOIN (or Sequelize batches sub-queries efficiently), avoiding 100 extra round trips.

**Q5. How do you handle cascading deletes with associations?**

**A.** Pass `onDelete: 'CASCADE'` in the association options: `Restaurant.hasMany(MenuItem, { onDelete: 'CASCADE' })`. This tells the DB (via the foreign key constraint) to automatically delete child rows (MenuItems) when the parent (Restaurant) is deleted. Other options: `'SET NULL'` (sets FK to null instead of deleting child) and `'RESTRICT'` (blocks the delete if children exist).

**Q. Tricky interview question**

```javascript
// What happens here?
User.hasMany(Order, { as: 'orders', foreignKey: 'userId' });
Order.belongsTo(User, { foreignKey: 'userId' });

const user = await User.findOne({ include: Order }); // no alias given
```

**A.** This throws an error — `"Order is associated to User using an alias. You must use the 'as' keyword to include the correct association"`. Because `hasMany` was defined with `as: 'orders'`, Sequelize expects `include: { model: Order, as: 'orders' }` (or `include: 'orders'`), not the bare model. Aliases must match exactly between the association definition and every `include` call that uses it.

## [150. Sequelize Hooks](../06-database/150-sequelize-hooks.md)

**Q1. What are the main hook types available in Sequelize?**

**A.** Grouped by operation: Create (`beforeCreate`, `afterCreate`), Update (`beforeUpdate`, `afterUpdate`), Destroy (`beforeDestroy`, `afterDestroy`), Save (`beforeSave`/`afterSave` — fires for both create AND update), Validate (`beforeValidate`, `afterValidate`), Bulk operations (`beforeBulkCreate`, `beforeBulkUpdate`, `beforeBulkDestroy`), and transaction-level (`beforeTransaction`, `afterCommit`).

**Q2. How do you cancel an operation from inside a hook?**

**A.** Throw an error (or return a rejected Promise) inside a "before" hook. Sequelize catches it, stops the operation (no SQL query is sent), and propagates the error to the caller. This is commonly used for custom validation that's too complex for built-in `validate` rules — e.g., checking account balance before a debit.

**Q3. What is the difference between `beforeSave` and `beforeCreate`/`beforeUpdate`?**

**A.** `beforeSave` fires on BOTH create and update operations (it's a combined hook), while `beforeCreate` only fires on create and `beforeUpdate` only fires on update. Use `beforeSave` for logic that should apply regardless of whether it's a new or existing record (e.g., always normalize an email to lowercase); use the specific ones when behavior differs (e.g., only rehash password if changed, on update).

**Q4. Do hooks fire for bulk operations like `bulkCreate` or `Model.update()`?**

**A.** By default, individual instance hooks (`beforeCreate`) do NOT fire for `bulkCreate()` or `Model.update()` (these skip per-instance hooks for performance). You must pass `{ individualHooks: true }` to force per-row hooks to run, or use the dedicated bulk hooks (`beforeBulkCreate`, `beforeBulkUpdate`) which receive the whole array/options instead of a single instance.

**Q5. Can hooks be async, and how does Sequelize handle that?**

**A.** Yes — hooks can be `async` functions or return a Promise. Sequelize awaits the hook's Promise before proceeding to the next step (or the SQL query). This lets you do things like calling an external API, hashing passwords with async bcrypt, or running nested DB queries inside a hook, all while keeping the operation properly sequenced.

**Q. Tricky interview question**

```javascript
User.beforeCreate(() => { throw new Error('Blocked!'); });
User.afterCreate(() => { console.log('After ran'); });

try {
  await User.create({ email: 'a@a.com', password: 'x' });
} catch (e) {
  console.log('Caught:', e.message);
}
```

**A.** Output is only `"Caught: Blocked!"` — `"After ran"` never prints. When a `beforeCreate` hook throws, Sequelize immediately cancels the entire operation: no INSERT query runs, and no subsequent hooks (including `afterCreate`) execute. The error propagates up to the caller's `try/catch`. This is why `beforeCreate`/`beforeUpdate` hooks are the right place for validation that should block the operation.

## [151. Prisma ORM — Complete Guide](../06-database/151-prisma-orm-complete-guide.md)

**Q1. What are the three main components of Prisma?**

**A.** (1) **Prisma Schema** (`schema.prisma`) — single file defining data source, models, and relations in Prisma's own DSL. (2) **Prisma Migrate** — CLI tool (`prisma migrate dev`/`deploy`) that generates versioned SQL migration files from schema changes and applies them. (3) **Prisma Client** — an auto-generated, fully type-safe query builder/ORM client (`@prisma/client`) created by running `prisma generate`, used in app code to query the DB.

**Q2. How does Prisma achieve type safety that Sequelize doesn't have by default?**

**A.** Prisma generates TypeScript types directly FROM the schema file every time you run `prisma generate`. Every model field, relation, and query result is fully typed — autocomplete works, and typos in field names or wrong data types are caught at COMPILE TIME. Sequelize (in plain JS) has no such static generation step; even with `sequelize-typescript`, types must be manually kept in sync with decorators on classes.

**Q3. What is `prisma migrate dev` vs `prisma migrate deploy`?**

**A.** `migrate dev` is for LOCAL development — it compares the schema to the DB, generates a new migration file, applies it, and regenerates the client; it may also reset the dev DB if migrations are out of sync. `migrate deploy` is for PRODUCTION/CI — it only applies existing, already-committed migration files in order, without generating new ones or prompting interactively. You never run `migrate dev` in production.

**Q4. What does `prisma.$transaction()` do, and what are the two forms?**

**A.** It groups multiple queries so they succeed or fail together (atomicity). Two forms: (1) **Sequential array form**: `prisma.$transaction([query1, query2])` — runs an array of prepared queries in one transaction, simpler but can't contain conditional logic between queries. (2) **Interactive callback form**: `prisma.$transaction(async (tx) => {...})` — gives you a transaction client `tx` to run dependent queries with branching logic inside, rolling back everything if any step throws.

**Q5. How does Prisma handle relations differently from Sequelize's `include`?**

**A.** Prisma uses `include` (load full related objects) or `select` (pick specific fields, including nested ones) directly in the query: `prisma.user.findMany({ include: { orders: true } })`. Unlike Sequelize, there's no need to call `.hasMany()`/`.belongsTo()` association setup separately — relations are declared once in the schema via `@relation` fields, and `include`/`select` work automatically off that schema definition, with fully typed nested results.

**Q. Tricky interview question**

```javascript
// What's wrong with this, assuming `email` is marked @unique in schema.prisma?
const user = await prisma.user.create({ data: { email: 'a@a.com' } });
const user2 = await prisma.user.create({ data: { email: 'a@a.com' } }); // duplicate!
```

**A.** The second `create` call throws a `Prisma.PrismaClientKnownRequestError` with code `P2002` ("Unique constraint failed on the fields: (`email`)"). Prisma enforces the `@unique` constraint at the database level, and the client surfaces it as a typed, catchable error. Production code should wrap such calls in try/catch and check `err.code === 'P2002'` to return a friendly 409 Conflict response instead of crashing.

## [152. Prisma Schema](../06-database/152-prisma-schema.md)

**Q1. What are the three blocks every `schema.prisma` file typically has?**

**A.** (1) `generator client` — specifies which client to generate (usually `prisma-client-js`). (2) `datasource db` — specifies the DB provider (`postgresql`, `mysql`, `sqlite`, `sqlserver`, `mongodb`) and connection `url` (usually from an env variable). (3) One or more `model` blocks — each defines a table's fields, types, and relations.

**Q2. What do `@id`, `@unique`, `@default`, and `@updatedAt` do?**

**A.** `@id` marks the field as the primary key. `@unique` adds a unique constraint. `@default(value)` sets a default value when none is provided (e.g., `@default(now())`, `@default(autoincrement())`, `@default(uuid())`). `@updatedAt` automatically sets the field to the current timestamp every time the record is updated — no manual code needed.

**Q3. What's the difference between `@unique` and `@@unique`?**

**A.** `@unique` (single `@`) is a FIELD attribute — applies a unique constraint to ONE field. `@@unique([field1, field2])` (double `@@`) is a BLOCK attribute — applies a COMPOSITE unique constraint across MULTIPLE fields together (e.g., `sku` can repeat across different warehouses, but not within the SAME `warehouseId`).

**Q4. How are relations represented in the Prisma schema, and is a foreign key column always explicit?**

**A.** Relations use `@relation(fields: [...], references: [...])` on the "many" or "belongs-to" side, which explicitly declares the foreign key column (e.g., `authorId Int`). The "one" or "has-many" side (e.g., `posts Post[]` on `User`) is just a VIRTUAL field — Prisma doesn't create a column for it; it's purely for the client to know how to query/include related records.

**Q5. What is `prisma format` and `prisma validate` used for?**

**A.** `prisma format` auto-formats the `schema.prisma` file (consistent indentation/alignment) and can auto-complete missing relation back-references. `prisma validate` checks the schema for syntax errors and semantic issues (e.g., missing `@relation` references) WITHOUT touching the database — useful in CI pipelines to catch schema mistakes before attempting a migration.

**Q. Tricky interview question**

```prisma
model Post {
  id       Int  @id @default(autoincrement())
  authorId Int
  author   User @relation(fields: [authorId], references: [id])
}
```
What happens if you try `prisma.post.create({ data: { authorId: 999 } })` when no User with id 999 exists?

**A.** It throws a `PrismaClientKnownRequestError` with code `P2003` — "Foreign key constraint failed on the field: `authorId`". Prisma enforces referential integrity at the database level via the foreign key Prisma generates from the `@relation` declaration. The insert never happens; you must catch `P2003` and return a meaningful error (e.g., 400 "Invalid author ID") rather than letting it crash the request.

## [153. Prisma Migrations](../06-database/153-prisma-migrations.md)

**Q1. What's the difference between `prisma migrate dev` and `prisma migrate deploy`?**

**A.** `migrate dev` is for LOCAL development: it detects schema changes, generates new migration files, applies them, regenerates the client, and can interactively reset the DB if history conflicts. `migrate deploy` is for PRODUCTION/CI: it ONLY applies existing, already-generated migration files in order — it never creates new migrations, never prompts, and never resets data. You should never run `migrate dev` against a production database.

**Q2. What is the `_prisma_migrations` table?**

**A.** It's a special table Prisma creates in your database to track which migrations have been applied, their checksums, and timestamps. This is how `migrate deploy` knows which migration files are "new" and need to run versus which are already applied — it's Prisma's internal migration ledger.

**Q3. How do you handle a destructive migration (e.g., dropping a column with existing data) safely?**

**A.** When `migrate dev` detects a potentially destructive change, it warns you and may ask for confirmation (data loss warning). Best practice for production: split it into multiple migrations — (1) add new column, (2) backfill data via a script, (3) a LATER migration that drops the old column — deployed across separate releases so there's no data loss window.

**Q4. What does `prisma migrate resolve` do?**

**A.** It's used to manually mark a migration as applied or rolled-back in the `_prisma_migrations` tracking table WITHOUT actually running its SQL — useful when a migration was applied manually/outside Prisma, or to recover from a failed migration in production by telling Prisma "treat this as already done" or "treat this as rolled back."

**Q5. Can you use Prisma Migrate with an existing (legacy) database?**

**A.** Yes, via `npx prisma db pull` (introspection) — Prisma reads the existing DB structure and writes a matching `schema.prisma`. Then you'd run `prisma migrate dev --create-only` to baseline the migration history without re-applying SQL that's already there, confirming the first migration matches the existing schema before continuing with normal migrate workflow for future changes.

**Q. Tricky interview question**

```
# Two developers both add a migration locally without pulling each other's changes first.
# Dev A: 20240301_add_phone
# Dev B: 20240301_add_address (created at nearly the same time, before seeing A's migration)
# Dev B pushes first. Dev A pulls and runs `prisma migrate dev`.
```
What happens?

**A.** Prisma detects that Dev A's local DB has a migration (`add_phone`) applied that ISN'T in the migration history Dev A just pulled (which now includes `add_address` but not `add_phone` from A's own earlier local run, depending on order) — this causes a **migration history conflict/drift**. Prisma will warn about divergent migration history and, in `migrate dev`, may prompt to reset the local dev DB to reconcile. The fix: always `git pull` the latest `prisma/migrations/` folder BEFORE running `migrate dev` locally, so your new migration is based on the latest shared history, avoiding conflicting migration timestamps.

## [154. Prisma CRUD Operations](../06-database/154-prisma-crud-operations.md)

**Q1. What's the difference between `findUnique`, `findFirst`, and `findMany`?**

**A.** `findUnique` requires a field marked `@id` or `@unique` in `where` and returns one record or `null`. `findFirst` accepts ANY filter (not necessarily unique) and returns the first matching record (or `null`) based on `orderBy`. `findMany` returns an ARRAY of all matching records, supporting pagination (`take`/`skip`/`cursor`) and sorting.

**Q2. How does `upsert` work and when would you use it over separate create/update logic?**

**A.** `upsert({ where, update, create })` atomically checks if a record matching `where` exists: if yes, applies `update`; if no, runs `create`. It's a single DB operation, avoiding the race condition of manually doing `findFirst` then conditionally `create`/`update` (where two concurrent requests could both see "not found" and both try to create, causing a unique constraint violation).

**Q3. What's the difference between `select` and `include` in a query?**

**A.** `select` explicitly picks ONLY the listed fields (and can nest to pick specific related fields too) — everything else is excluded from the result. `include` returns ALL scalar fields of the model PLUS the specified relations loaded. You can't mix `select` and `include` at the same level in one query — use nested `select` inside `include` if you need to pick specific related fields while still getting all parent fields.

**Q4. Why does `updateMany`/`deleteMany` return `{ count }` instead of the updated/deleted records?**

**A.** Because these operations can affect MANY rows in one SQL statement (`UPDATE ... WHERE ...` / `DELETE ... WHERE ...`), returning all affected rows would require an extra `RETURNING`-style query that not all DB providers support efficiently. Prisma keeps it simple and fast: you just get the count of affected rows. If you need the actual updated rows, use `findMany` with the same `where` filter BEFORE or AFTER the operation.

**Q5. How do you build complex filters using `AND`, `OR`, and `NOT` in Prisma?**

**A.** Prisma's `where` object supports `AND: [...]`, `OR: [...]`, and `NOT: {...}` as special keys, each taking an array (for AND/OR) or object (for NOT) of more `where` conditions. These can nest arbitrarily to express complex boolean logic, e.g., `where: { OR: [{ status: 'active' }, { AND: [{ status: 'pending' }, { amount: { gt: 1000 } }] }] }`.

**Q. Tricky interview question**

```javascript
const result = await prisma.user.updateMany({
  where: { email: 'nonexistent@example.com' },
  data: { name: 'Nobody' },
});
console.log(result);
```

**A.** Output is `{ count: 0 }` — NOT an error. Unlike `update()` (which throws `P2025` if no record matches a unique `where`), `updateMany()` NEVER throws for zero matches — it simply returns how many rows were affected. This distinction matters: code checking "did this succeed" must check `result.count > 0`, not rely on a try/catch, when using `updateMany`/`deleteMany`.

## [155. Prisma Relations](../06-database/155-prisma-relations.md)

**Q1. How do you model a 1-to-1 relation in Prisma, and what makes it different from 1-to-many?**

**A.** A 1-to-1 relation requires the foreign key field to ALSO be marked `@unique` (e.g., `Profile.userId Int @unique`). Without `@unique`, the same schema shape (`User` has `profile Profile?`, `Profile` has `userId` + `@relation`) would represent a 1-to-many relation instead, because nothing prevents multiple Profile rows from pointing to the same userId.

**Q2. What's the difference between `connect`, `create`, and `connectOrCreate` in a nested write?**

**A.** `connect` links to an ALREADY EXISTING related record by a unique identifier — no new row created. `create` makes a BRAND NEW related record and links it. `connectOrCreate` tries to find an existing record matching `where`; if found, links it (connect); if not found, creates a new one with the given `create` data — all atomically in one operation.

**Q3. What is the difference between implicit and explicit many-to-many relations?**

**A.** Implicit**: both models just declare array fields pointing at each other (e.g., `Post posts Tag[]` and `Tag posts Post[]`), and Prisma auto-creates a hidden join table you never interact with directly — simplest when the relation has NO extra data. **Explicit**: you define the join table as its OWN model (e.g., `OrderItem`) with its own fields (`quantity`), `@relation` to both sides, and you query/write through that model directly — required whenever the relationship itself needs extra attributes.

**Q4. How do you prevent the N+1 query problem when fetching nested relations in Prisma?**

**A.** Use `include` or nested `select` to fetch related data in the SAME query (Prisma internally optimizes this into efficient joins or batched queries), rather than looping over parent records and calling a separate query per record. E.g., `prisma.order.findMany({ include: { items: true } })` fetches all orders AND their items in a controlled number of queries, not one query per order.

**Q5. Can you update a relation (e.g., move a Post to a different author) using nested writes?**

**A.** Yes — using `update` with a nested `connect`/`disconnect`: `prisma.post.update({ where: { id }, data: { author: { connect: { id: newAuthorId } } } })` re-links to a different author. For optional relations, `disconnect: true` removes the link (sets FK to null) without deleting either record.

**Q. Tricky interview question**

```javascript
const order = await prisma.order.create({
  data: {
    items: { create: [{ productId: 1, quantity: 2 }] },
  },
});
console.log(order.items); // ???
```

**A.** `order.items` is `undefined` — NOT the created items array. By default, `create` returns only the SCALAR fields of the top-level model, never nested relations, even when the nested write succeeded. You must explicitly add `include: { items: true }` (or `select`) to the `create` call to get the nested data back in the response. This is a very common bug: data IS created correctly in the DB, but the returned object looks incomplete.

## [156. Prisma vs Sequelize](../06-database/156-prisma-vs-sequelize.md)

**Q1. What is the fundamental architectural difference between Prisma and Sequelize?**

**A.** Sequelize is a traditional class/object-based ORM — you define models as JS classes and call instance/static methods. Prisma is schema-first — you define models in a separate declarative DSL file (`schema.prisma`), and Prisma's CLI GENERATES a fully-typed client code (`@prisma/client`) from that schema; you never write the client code by hand.

**Q2. How do migrations differ between the two?**

**A.** Sequelize CLI (`sequelize-cli`) requires you to write (or semi-generate) migration files using its migration API (`queryInterface.createTable()`, etc.) — more manual control but more boilerplate. Prisma Migrate (`prisma migrate dev`) auto-diffs your schema against the DB and generates the SQL migration file for you automatically — less manual work, but less fine-grained control unless you hand-edit the generated SQL.

**Q3. Which ORM has better TypeScript support out of the box?**

**A.** Prisma — type safety is a core design goal; every query result, filter, and relation is fully typed automatically from the schema with zero extra configuration. Sequelize supports TypeScript but requires either manually writing interfaces matching your models or using `sequelize-typescript` (a separate decorator-based wrapper) to get similar ergonomics — more setup, and manual upkeep when models change.

**Q4. How do raw SQL escape hatches compare?**

**A.** Both support raw SQL when the ORM's query builder can't express something. Sequelize: `sequelize.query(sql, { replacements })` — a plain string with parameter substitution. Prisma: `prisma.$queryRaw` / `$executeRaw` using TAGGED TEMPLATE LITERALS — syntactically enforces safe parameterization (harder to accidentally create a SQL injection vulnerability) and returns typed results when combined with `Prisma.sql` helpers.

**Q5. In what scenario would you still choose Sequelize over Prisma today?**

**A.** When: (1) the project already has a large, working Sequelize codebase with custom hooks/scopes/instance methods, and rewriting isn't worth the cost; (2) the team needs fine-grained, dynamic query-building (e.g., building WHERE clauses conditionally at runtime) that feels more natural in Sequelize's chainable API; (3) specific Sequelize ecosystem plugins (e.g., certain audit/versioning libraries) aren't yet available for Prisma.

**Q. Tricky interview question**

**Q: A team says "Prisma is strictly better than Sequelize, we should always use it." Is this true?**

**A.** No — it's context-dependent. Prisma wins on type safety, developer experience, and auto-generated migrations for NEW TypeScript projects. But Sequelize has a longer track record, more flexible dynamic query building (useful for highly dynamic admin/reporting tools), broader historical community plugins, and better support for some advanced features like scopes and complex hooks that have existed for years. A legacy codebase heavily invested in Sequelize hooks/scopes would pay a large rewrite cost to "upgrade," often not worth it just for type safety alone. The right choice depends on team skills (TypeScript adoption), existing codebase, and specific feature needs.

## [157. Connecting PostgreSQL with Node](../06-database/157-connecting-postgresql-with-node.md)

**Q1. What is a connection pool, and why use `pool.query()` instead of a single persistent connection?**

**A.** A connection pool maintains a set of ready-to-use DB connections (e.g., `max: 20`) that are handed out to queries as needed and returned afterward. `pool.query()` automatically checks out a connection, runs the query, and releases it — ideal for simple, independent queries. A single persistent connection would serialize ALL queries (one at a time) and risk becoming a bottleneck or single point of failure under concurrent load.

**Q2. When do you need to use `pool.connect()` instead of `pool.query()` directly?**

**A.** When you need MULTIPLE queries to run on the SAME underlying connection — most commonly for transactions (`BEGIN`/`COMMIT`/`ROLLBACK`), since each must execute on the same session/connection to see each other's uncommitted changes. `pool.query()` might use a DIFFERENT connection for each call, which would break transactional consistency.

**Q3. How do parameterized queries (`$1`, `$2`) prevent SQL injection?**

**A.** The `pg` driver sends the SQL query text and the parameter VALUES separately to PostgreSQL using the wire protocol's prepared-statement mechanism. PostgreSQL treats parameters strictly as DATA, never parsing them as part of the SQL syntax — so even malicious strings like `'; DROP TABLE users; --` are just treated as a literal string value, not executable SQL.

**Q4. What happens if the connection pool is exhausted (all connections busy)?**

**A.** New queries/`pool.connect()` calls WAIT in an internal queue until a connection becomes free, up to `connectionTimeoutMillis` — after which they throw a timeout error. This is why setting an appropriate `max` pool size (balanced against PostgreSQL's `max_connections` setting and expected concurrent load) and ALWAYS releasing connections promptly matters for app stability.

**Q5. Why should you use environment variables (`DATABASE_URL`, `PGHOST`, etc.) instead of hardcoding DB credentials?**

**A.** Hardcoding credentials (1) leaks secrets into version control if committed, (2) makes it impossible to use different credentials across dev/staging/production without code changes, and (3) violates basic security hygiene. Using environment variables (loaded via `.env` + `dotenv` locally, or injected by the deployment platform in production) keeps secrets out of code and makes config environment-specific.

**Q. Tricky interview question**

```javascript
// Why is string interpolation here dangerous, and what's the fix?
const userInput = "'; DROP TABLE users; --";
await pool.query(`SELECT * FROM users WHERE name = '${userInput}'`);
```

**A.** This is a classic **SQL injection** vulnerability. Because the user input is directly interpolated into the SQL string, an attacker can inject arbitrary SQL (here, a `DROP TABLE` statement). The fix is to use **parameterized queries** with placeholders (`$1`, `$2`, ...) and pass values separately — the `pg` driver sends them to PostgreSQL as DATA, never as executable SQL text: `await pool.query('SELECT * FROM users WHERE name = $1', [userInput]);`. This neutralizes injection regardless of what the input contains.

## [158. pg Package](../06-database/158-pg-package.md)

**Q1. What's the difference between `Pool` and `Client` in the `pg` package?**

**A.** `Client` represents a SINGLE database connection — you connect, use it, and disconnect. `Pool` manages MULTIPLE `Client` connections automatically, handing them out and reclaiming them as needed (`pool.query()` auto-checks-out and releases). Use `Pool` for typical app query patterns; use a standalone `Client` for scenarios needing a persistent single connection, like `LISTEN`/`NOTIFY` or explicit session-level settings.

**Q2. What does the `Result` object returned by `query()` contain?**

**A.** `{ rows, rowCount, fields, command, oid }`. `rows` is an array of row objects (column name → value). `rowCount` is the number of rows affected/returned. `fields` describes each column's name and PostgreSQL type OID. `command` tells you which SQL command ran (`SELECT`, `INSERT`, etc.) — useful for generic query-executing utility functions.

**Q3. How does `pg` handle automatic type conversion between PostgreSQL and JavaScript?**

**A.** `pg` ships with built-in type parsers mapping common PostgreSQL OIDs to JS types: `INTEGER`→`Number`, `TEXT`/`VARCHAR`→`String`, `BOOLEAN`→`Boolean`, `TIMESTAMP`/`TIMESTAMPTZ`→`Date`, `JSON`/`JSONB`→parsed `Object`/`Array`. Some types are intentionally kept as strings to avoid precision loss (`NUMERIC`, `BIGINT` beyond safe integer range). You can override any parser via `pg.types.setTypeParser(oid, parserFn)`.

**Q4. Why is `LISTEN`/`NOTIFY` useful, and what are its limitations?**

**A.** `LISTEN`/`NOTIFY` is PostgreSQL's built-in pub/sub mechanism — a client subscribes to a channel (`LISTEN channel`), and any session can broadcast a message (`NOTIFY channel, 'payload'`), instantly delivered to all listeners on that channel, without polling. Limitations: payload is limited to ~8KB, there's no message persistence/replay (if no one's listening when NOTIFY fires, the message is lost), and it doesn't scale to very high-frequency event streams as well as a dedicated message queue (Kafka, Redis Pub/Sub) would.

**Q5. How would you stream millions of rows from PostgreSQL without running out of memory?**

**A.** Use `pg-cursor` or `pg-query-stream` instead of `pool.query()`. These fetch rows in small batches (e.g., 500 at a time) under the hood using PostgreSQL's cursor protocol, exposing them to Node as a readable stream. You process each row/batch as it arrives (e.g., `stream.on('data', row => {...})`), keeping memory usage constant regardless of total row count — essential for exports, ETL jobs, and reports over large tables.

**Q. Tricky interview question**

```javascript
const result = await pool.query('SELECT 99999999999999999999.5::numeric as big_num');
console.log(typeof result.rows[0].big_num, result.rows[0].big_num);
```

**A.** Output is `string '99999999999999999999.5'` — NOT a number. By default, `pg` parses PostgreSQL's `NUMERIC`/`DECIMAL` type as a STRING, because JavaScript's `Number` type (IEEE 754 double) cannot represent arbitrary-precision decimals without losing precision. This is a deliberate safety choice. If you need it as a float (accepting potential precision loss for values within safe range), you must explicitly override with `pg.types.setTypeParser(1700, parseFloat)`.

## [159. MongoDB with Node.js](../06-database/159-mongodb-with-nodejs.md)

**Q1. What is the role of `MongoClient` in the Node.js driver?**

**A.** `MongoClient` represents the connection to a MongoDB cluster/server. It internally manages a connection pool (similar to `pg.Pool`) — you create ONE `MongoClient` instance, call `.connect()` once, and reuse it (via `client.db(name)`) for all database/collection access throughout the app's lifetime. You should NOT create a new client per request.

**Q2. How do MongoDB documents differ from relational database rows?**

**A.** A document is a self-contained, JSON-like (BSON) structure that CAN be nested (objects within objects, arrays of objects) and doesn't require every document in a collection to have the same fields/shape. A relational row is a fixed set of columns defined by the table schema, and relationships to other data require JOINs across separate tables. Documents favor embedding related data; relational rows favor normalization and JOINs.

**Q3. What is the `_id` field, and what type is it by default?**

**A.** Every MongoDB document automatically gets an `_id` field acting as its primary key, unique within the collection. By default it's an `ObjectId` — a 12-byte identifier (timestamp + machine + process + counter) that's NOT a plain string. When querying by `_id` using a string from a URL param, you must convert it: `new ObjectId(idString)`, or the query silently returns no matches (invalid ObjectId strings throw an error instead).

**Q4. What's the difference between `insertOne`/`insertMany` performance-wise, and when should you use `insertMany`?**

**A.** `insertOne` sends ONE document per network round trip. `insertMany` batches multiple documents into significantly fewer round trips (configurable `ordered: true/false` — unordered allows MongoDB to continue inserting remaining docs even if one fails, useful for bulk imports where partial success is acceptable). Use `insertMany` whenever inserting more than a handful of documents at once — looping `insertOne` is much slower for bulk data.

**Q5. How do indexes work in MongoDB, and why are they important?**

**A.** Indexes are data structures (commonly B-trees) that speed up queries on specific fields by avoiding a full collection scan. `db.collection('x').createIndex({ field: 1 })` creates an ascending index. Without an index on frequently-queried fields (e.g., `restaurantId` in a menu lookup), MongoDB must scan EVERY document to find matches — fine for small collections but catastrophic for millions of documents. Compound indexes (`{ a: 1, b: 1 }`) and unique indexes (`{ unique: true }`) support more complex query/constraint patterns.

**Q. Tricky interview question**

```javascript
await collection.insertOne({ name: 'Item A', price: 100 });
await collection.insertOne({ name: 'Item B' }); // no "price" field at all!

const result = await collection.find({ price: { $exists: true } }).toArray();
console.log(result.length);
```

**A.** Output is `1` — only "Item A" matches. Because MongoDB is schema-FLEXIBLE, "Item B" was inserted successfully even without a `price` field — there's no schema enforcing all documents to have the same shape. This demonstrates MongoDB's core trade-off: flexibility means the application code itself (or optional schema validation rules at the collection level) must handle missing/inconsistent fields, since the database won't reject them by default.

## [160. Mongoose — Complete Guide](../06-database/160-mongoose-complete-guide.md)

**Q1. What is the relationship between a Mongoose Schema and a Model?**

**A.** A `Schema` is a BLUEPRINT describing field names, types, validation, and defaults — it's not directly usable for DB operations. A `Model` is created by COMPILING a schema with `mongoose.model(name, schema)` — it's the actual class/constructor you use to create documents, run queries (`find`, `updateOne`), and that enforces the schema's rules at runtime.

**Q2. What's the difference between document middleware and query middleware in Mongoose?**

**A.** Document middleware (`schema.pre('save', fn)`) runs on `.save()`/`.remove()` calls on a DOCUMENT instance (`this` is the document). Query middleware (`schema.pre('findOneAndUpdate', fn)`) runs on QUERY methods like `updateOne`, `findOneAndUpdate`, `find` (`this` is the Query object, not a document) — these don't trigger document hooks like `pre('save')`, which is why hooks must sometimes be duplicated or `runValidators: true` set explicitly for query-based updates to validate data.

**Q3. What does `populate()` do, and how is it different from a SQL JOIN?**

**A.** `populate()` replaces a referenced `ObjectId` field (declared with `ref: 'ModelName'`) with the actual referenced document, by running a SEPARATE query behind the scenes and merging results in the application layer — unlike SQL's JOIN, which happens in a single query at the database engine level. This means `populate()` is effectively 2+ round trips to MongoDB, which is fine for most use cases but can be less efficient than embedding data directly for very hot-path queries.

**Q4. What are virtuals, and when would you use one?**

**A.** Virtuals are computed properties defined on a schema that are NOT persisted to the database — e.g., a `fullName` virtual combining `firstName` + `lastName`, or a `totalAmount` virtual computed from an `items` array. They behave like regular properties when accessed (`doc.totalAmount`) but require no extra storage and stay automatically in sync with the underlying stored fields.

**Q5. How do you enforce schema validation on bulk update operations like `updateMany`?**

**A.** By default, Mongoose query-based updates (`updateOne`, `updateMany`, `findOneAndUpdate`) do NOT run schema validators unless you explicitly pass `{ runValidators: true }` in the options. Without it, invalid data can bypass validation when updating via queries (as opposed to loading a document and calling `.save()`, which always validates).

**Q. Tricky interview question**

```javascript
const schema = new mongoose.Schema({ name: String });
const Model1 = mongoose.model('Item', schema);
const Model2 = mongoose.model('Item', schema); // called again with the same name!
```

**A.** This throws `OverwriteModelError: Cannot overwrite 'Item' model once compiled.` Mongoose keeps an internal registry of compiled models by name — calling `mongoose.model('Item', schema)` a SECOND time with the same name throws, because the model is already compiled. This commonly happens in tests or hot-reloading dev environments; the fix is to check `mongoose.models.Item || mongoose.model('Item', schema)` before compiling, or structure model files to only compile once per process.

## [161. Mongoose Schema + Model](../06-database/161-mongoose-schema-and-model.md)

**Q1. What's the difference between the shorthand type syntax (`name: String`) and the object syntax (`name: { type: String, required: true }`)?**

**A.** Shorthand (`name: String`) just declares the TYPE with no additional rules. The object syntax lets you ALSO specify validators (`required`, `min`, `max`, `match`, `enum`), a `default` value, `unique` index creation, and more. Use shorthand only for simple, unconstrained fields; use object syntax whenever you need validation or defaults.

**Q2. How does Mongoose derive the actual MongoDB collection name from a Model name?**

**A.** By default, Mongoose takes the model name (e.g., `'User'`), lowercases it, and pluralizes it using a built-in pluralization library — `'User'` → collection `users`, `'Category'` → `categories`. You can override this with the third argument to `mongoose.model(name, schema, collectionName)` if you need an exact custom collection name.

**Q3. What is the difference between built-in validators and custom validators?**

**A.** Built-in validators (`required`, `min`, `max`, `minlength`, `maxlength`, `match`, `enum`) cover common constraints declaratively. Custom validators (`validate: { validator: fn, message: str }`) let you write ARBITRARY logic — e.g., checking a field's value against another field on the same document (`this.otherField`), or an async check against the database — for rules too complex for the built-ins to express.

**Q4. What does `{ _id: false }` do on a sub-schema, and when would you use it?**

**A.** By default, EVERY schema (including nested/embedded sub-schemas) automatically gets its own `_id` field (an `ObjectId`). For sub-documents embedded purely as structured data (like an `address` object that will never be queried/referenced independently), this extra `_id` is wasted overhead. Setting `{ _id: false }` on the sub-schema disables auto-generating an `_id` for each embedded instance.

**Q5. Why would a field validation pass at the schema level but still fail to persist correctly in the database?**

**A.** Common causes: (1) validation only runs on `.save()`/`.create()` by default — direct query-based updates (`updateOne`) skip it unless `runValidators: true` is passed; (2) `strict: true` (default) silently drops fields not in the schema, which can look like "data loss" rather than a validation failure; (3) async custom validators that aren't properly awaited/returned can pass incorrectly if written wrong.

**Q. Tricky interview question**

```javascript
const schema = new mongoose.Schema({ name: String });
const Model = mongoose.model('Thing', schema);

const doc = new Model({ name: 'Test', extraField: 'surprise' });
console.log(doc.extraField); // ???
console.log(doc.toObject()); // ???
```

**A.** `doc.extraField` is `undefined` — accessing it directly doesn't error, but Mongoose never assigned it because it's not in the schema (default `strict: true` mode ignores unknown fields when constructing a document). `doc.toObject()` similarly won't include `extraField`. This is different from the native MongoDB driver, which would have stored `extraField` as-is. Only with `strict: false` on the schema would Mongoose preserve and save arbitrary extra fields.

## [162. Mongoose CRUD](../06-database/162-mongoose-crud.md)

**Q1. What's the difference between `Model.create()` and `new Model() + doc.save()`?**

**A.** `Model.create(data)` is a shorthand that instantiates AND saves in one call, returning the saved document (or throwing on validation failure) — convenient for simple creates. `new Model(data)` + `doc.save()` gives you a document instance you can inspect/modify BEFORE persisting (e.g., run custom logic, set computed fields) — useful when creation isn't a single atomic step.

**Q2. Why does `findByIdAndUpdate` need `{ new: true }`, and what's the default without it?**

**A.** By default, `findByIdAndUpdate`/`findOneAndUpdate` return the document as it was BEFORE the update (the old version) — this mirrors MongoDB's native `findOneAndUpdate` default behavior. Passing `{ new: true }` tells Mongoose to return the document AFTER applying the update, which is almost always what application code actually wants.

**Q3. What does `.lean()` do, and what's the trade-off?**

**A.** `.lean()` tells Mongoose to skip hydrating query results into full Mongoose Document instances, returning plain JavaScript objects instead. Trade-off: you lose access to instance methods, virtuals, and change-tracking (`isModified()`), but gain significant performance (less memory, faster serialization) — ideal for read-only operations like API responses or exports where you never call `.save()` on the result.

**Q4. How do you perform a condition-guarded atomic update to avoid race conditions?**

**A.** Include the GUARD CONDITION directly in the `findOneAndUpdate`/`updateOne` filter itself, not in a separate `if` check after a `find`. E.g., `findOneAndUpdate({ _id, status: 'completed' }, { status: 'refunded' })` — MongoDB atomically checks the filter AND applies the update as one indivisible operation, so a concurrent request can't slip in between the check and the update.

**Q5. What's the benefit of `bulkWrite()` over looping individual `updateOne`/`create` calls?**

**A.** `bulkWrite()` sends MULTIPLE different operations (mix of inserts, updates, deletes) to MongoDB in a SINGLE network round trip, which MongoDB executes far more efficiently than N separate round trips. For batch jobs updating hundreds/thousands of documents with different values each, `bulkWrite` is dramatically faster than looping individual calls.

**Q. Tricky interview question**

```javascript
const result = await Transaction.updateMany({ status: 'pending' }, { status: 'cancelled' });
console.log(result);
```

**A.** The result is an object like `{ acknowledged: true, matchedCount: N, modifiedCount: M }` — NOT the updated documents themselves. `updateMany` (like the native driver) reports counts, not data. Also note: `matchedCount` (how many matched the filter) can differ from `modifiedCount` (how many actually changed) — e.g., if a document already had `status: 'cancelled'`, it's matched by a broader filter but wouldn't count as "modified" if the update made no actual change... though in this specific example all pending docs WOULD change, so matchedCount === modifiedCount here. The key interview point is distinguishing `matchedCount` vs `modifiedCount`.

## [163. Mongoose Middleware (Hooks)](../06-database/163-mongoose-middleware-hooks.md)

**Q1. What's the difference between document middleware and query middleware in Mongoose?**

**A.** Document middleware (`pre('save')`, `pre('validate')`, `pre('remove')`) runs when calling methods DIRECTLY on a document instance (`doc.save()`) — inside, `this` refers to the document. Query middleware (`pre('find')`, `pre('findOneAndUpdate')`, `pre('updateMany')`) runs for Model-level QUERY methods — inside, `this` refers to the Query object, which has methods like `getFilter()`/`getUpdate()` instead of document fields directly.

**Q2. How do you abort an operation from within a hook?**

**A.** In callback style, call `next(someError)` instead of `next()` — Mongoose stops the chain and rejects the triggering Promise with that error. In Promise/async style, simply `throw` an error (or return a rejected Promise) — Mongoose propagates it the same way. Either approach prevents the underlying save/update/delete from executing.

**Q3. Why doesn't `pre('save')` fire when you call `Model.updateOne()`?**

**A.** `updateOne`/`updateMany`/`findOneAndUpdate` are QUERY-based operations that send an update command directly to MongoDB without loading a full Mongoose document — they never call `.save()` internally, so document middleware tied to `save` simply never triggers. If you need hook-like behavior for these, you must register separate QUERY middleware for the specific method name (e.g., `pre('updateOne', ...)`).

**Q4. What's a practical use case for `post` hooks?**

**A.** Side effects that should happen only AFTER an operation definitively succeeds — e.g., sending a welcome email after a user is created (`post('save')`), logging an audit entry after an update, invalidating a cache entry after a delete, or triggering a downstream event/message queue publish. Since `post` hooks run after success, they won't fire if the main operation (or an earlier `pre` hook) failed.

**Q5. What happens if you mix callback-style (`next`) and Promise-style (`async`) incorrectly in the same hook?**

**A.** If an `async` function also accepts and calls a `next` callback AND returns a Promise, Mongoose can get confused about when the hook is "done," potentially causing the next hook/operation to run before intended side effects finish, or double-execution in edge cases. Best practice: pick ONE style per hook — either declare `async function(next)` and ONLY call `next()`, never `return`ing a value, or declare `async function()` with no `next` param and just `await`/`throw` — don't combine both signaling mechanisms.

**Q. Tricky interview question**

```javascript
userSchema.pre('save', function (next) {
  console.log('Hook A');
  next();
});
userSchema.pre('save', function (next) {
  console.log('Hook B');
  next();
});
await User.create({ email: 'x@x.com', password: 'pwd' });
```

**A.** Output is `"Hook A"` then `"Hook B"` — Mongoose runs multiple `pre` hooks of the SAME TYPE in the ORDER they were registered (FIFO), and each must call `next()` before the next hook in the chain runs. If any hook calls `next(err)` instead, the chain stops immediately and the save is aborted with that error — subsequent hooks (including the actual save) never execute.

## [164. Mongoose Population (Joins)](../06-database/164-mongoose-population-joins.md)

**Q1. How does `populate()` work internally — is it a single query or multiple?**

**A.** It's MULTIPLE queries, run efficiently in batch. Mongoose first runs the main query (e.g., `Post.find()`), collects all the unique referenced IDs across all returned documents, then runs ONE additional query per populated path (e.g., `User.find({ _id: { $in: [...uniqueIds] } })`), and finally merges the results back into the original documents in the application layer — not a database-level JOIN.

**Q2. What's the difference between `ref` and virtual populate?**

**A.** A normal `ref` field stores the actual foreign-key-like `ObjectId` on the document that OWNS the reference (e.g., `Post.author` pointing to `User`). Virtual populate defines a REVERSE relation on the schema that DOESN'T store any field in the database — it's computed on query time by matching `localField`/`foreignField` (e.g., `User.virtual('orders', { ref: 'Order', localField: '_id', foreignField: 'userId' })`), useful for "get all the children of this parent" without storing an array of child IDs on the parent.

**Q3. Can you populate a field inside an array of sub-documents?**

**A.** Yes — use dot notation: `.populate('items.productId')` resolves the `productId` reference inside EACH element of the `items` array. Mongoose still batches this into one efficient query for all unique product IDs across the whole array, not one query per item.

**Q4. What are the performance trade-offs of population versus embedding data directly?**

**A.** Population keeps data NORMALIZED (one source of truth, smaller documents, no duplication) but costs extra query round trips and can't be indexed/filtered as efficiently as single-document queries. Embedding DUPLICATES related data directly into the parent document, making reads faster (one query, no populate needed) but risking data staleness/duplication (if the embedded copy changes, you must update it everywhere it's embedded). Choose based on read/write patterns — "data that's always read together and rarely changes" favors embedding; "data that's large, shared, and frequently updated independently" favors referencing + population.

**Q5. How do you limit which fields get returned when populating?**

**A.** Pass a projection string or object as the second argument (or `select` in the object form): `.populate('author', 'name email')` or `.populate({ path: 'author', select: 'name email -_id' })`. This avoids pulling back the ENTIRE referenced document's fields when only a few are actually needed, reducing payload size and query cost.

**Q. Tricky interview question**

```javascript
const post = await Post.findById(id).populate('author');
console.log(post.author.name);     // works fine

const rawPost = await Post.findById(id).lean().populate('author');
console.log(rawPost.author.name);  // also works — but WHY might this surprise someone?
```

**A.** Many assume `.lean()` and `.populate()` are incompatible since `.lean()` skips Mongoose document hydration — but they actually work together fine. `.populate()` runs its own separate query regardless of `.lean()`; the DIFFERENCE is that with `.lean()`, the final merged result (including the populated `author` field) is a PLAIN JavaScript object, not a Mongoose document — so `rawPost.author` is a plain object too, and neither `rawPost` nor `rawPost.author` has access to Mongoose instance methods or virtuals.

## [165. Mongoose Aggregation](../06-database/165-mongoose-aggregation.md)

**Q1. What is the purpose of `$match`, and why should it usually appear early in the pipeline?**

**A.** `$match` filters documents based on conditions, similar to SQL's `WHERE`. Placing it EARLY reduces the number of documents flowing into subsequent (often more expensive) stages like `$lookup`, `$unwind`, or `$group` — improving performance significantly, and it can also use indexes if it's the FIRST stage in the pipeline (MongoDB can optimize an early `$match` with existing indexes, unlike later stages).

**Q2. How does `$lookup` differ from a SQL JOIN?**

**A.** `$lookup` performs a left-outer-join-like operation, matching documents from another collection based on a field equality, and embeds the matched documents as an ARRAY field in the output. Unlike SQL JOINs (which can be inner, left, right, full), `$lookup`'s default behavior is closer to a LEFT JOIN (keeps documents even with no match, giving an empty array), and more complex join conditions require an additional `pipeline` option within `$lookup` (correlated sub-pipeline) rather than simple ON-clause syntax.

**Q3. What does `$unwind` do, and why is it often needed after `$lookup`?**

**A.** `$unwind` deconstructs an ARRAY field, producing one output document per array element (duplicating all other fields). It's often needed after `$lookup` because `$lookup` always outputs an array (even for 1-to-1 matches) — `$unwind` flattens that array into a single embedded object per document, making subsequent stages (like accessing `restaurant.cuisine`) straightforward.

**Q4. What's the difference between `$match` before `$group` versus after `$group`?**

**A.** `$match` BEFORE `$group` filters the RAW input documents (like SQL `WHERE`) — reduces data entering the grouping stage. `$match` AFTER `$group` filters the GROUPED/aggregated results (like SQL `HAVING`) — e.g., "only show groups with total > 1000," a condition that only makes sense once the aggregate value exists.

**Q5. How would you implement pagination with a total count in a single aggregation query?**

**A.** Use `$facet` — it runs MULTIPLE independent sub-pipelines in parallel over the SAME input documents in one query. E.g., one sub-pipeline does `$sort` + `$skip` + `$limit` for the actual page of data, and another does `$count` for the total matching document count — both returned together in a single aggregate call, avoiding a separate `countDocuments()` round trip.

**Q. Tricky interview question**

```javascript
const result = await Order.aggregate([
  { $group: { _id: '$restaurantId', total: { $sum: '$amount' } } },
  { $match: { total: { $gt: 1000 } } },
]);
```
Why can't this `$match` be replaced with a `WHERE`-style filter BEFORE `$group`?

**A.** Because the condition (`total > 1000`) depends on the AGGREGATED value, which doesn't exist until AFTER `$group` runs — this is exactly analogous to SQL's `HAVING` clause versus `WHERE`. `WHERE`/early `$match` filters raw documents BEFORE grouping; `HAVING`/post-group `$match` filters the GROUPED results. Trying to filter by `total` before `$group` would fail because no document has a `total` field yet — it's computed by the grouping stage itself.

## [166. Redis with Node.js](../06-database/166-redis-with-nodejs.md)

**Q1. Why is Redis so much faster than a disk-based database for simple key lookups?**

**A.** Redis stores all data in RAM (memory), and memory access is orders of magnitude faster than disk I/O (even SSDs) — typical Redis operations complete in under a millisecond. It also uses highly optimized, simple data structures (hash tables, skip lists) tailored to its specific operations, avoiding the overhead of a general-purpose query planner/parser that relational databases have.

**Q2. What is the "cache-aside" pattern?**

**A.** The application code is responsible for managing the cache: on a read, check Redis first; if present (cache hit), return it; if absent (cache miss), fetch from the primary database, then WRITE the result into Redis for future reads (with a TTL). Redis sits "aside" the main data flow rather than being transparently in front of every database call — this is the most common and flexible caching pattern in Node.js apps.

**Q3. What's the difference between the `redis` and `ioredis` npm packages?**

**A.** `redis` is the official, actively maintained Node.js client with a modern Promise-based API (v4+). `ioredis` is a popular alternative with built-in support for Redis Cluster, Sentinel (for high availability), more flexible pipelining, and has historically had broader feature coverage for advanced Redis deployments. For simple caching use cases, either works; for complex production topologies (cluster/sentinel), `ioredis` has traditionally had smoother support, though `redis` v4 has closed much of that gap.

**Q4. How would you implement basic rate limiting with Redis?**

**A.** Use `INCR` (atomic increment) on a key representing the user+time-window (e.g., `ratelimit:user123`), and set an expiry (`EXPIRE`) ONLY the first time the key is created (when the incremented value is 1) so the counter resets after the window. Compare the returned count against your limit — if it exceeds the max allowed requests, reject the request (429 Too Many Requests). This is atomic and safe under concurrent requests because `INCR` is a single atomic Redis operation.

**Q5. What is Redis Pub/Sub, and what are its limitations compared to a message queue like Kafka or RabbitMQ?**

**A.** Pub/Sub lets a publisher broadcast messages to a named channel, and all currently-SUBSCRIBED clients receive them instantly. Limitations: messages are NOT persisted — if no subscriber is listening when a message is published, it's lost forever (fire-and-forget, no replay); there's no built-in message acknowledgment, retry, or durable queuing. For use cases needing guaranteed delivery, message persistence, or complex routing, a dedicated message queue (Kafka, RabbitMQ, or Redis Streams which DOES persist) is more appropriate.

**Q. Tricky interview question**

```javascript
// Two concurrent requests both check the cache at the same time, both get a cache MISS
// Both then query the database AND both set the cache. What problem does this create?
```

**A.** This is the **cache stampede** (or "thundering herd") problem — when a popular cache key expires, MANY concurrent requests simultaneously miss the cache and hit the database at once, spiking database load exactly when it's least able to handle it. Common fixes: (1) **Locking** — use `SET key value NX EX ttl` (set-if-not-exists) so only ONE request computes the value while others wait/retry. (2) **Probabilistic early expiration** — refresh the cache slightly before actual expiry. (3) **Stale-while-revalidate** — serve the slightly stale cached value while ONE request refreshes it in the background.

## [167. ioredis Package](../06-database/167-ioredis-package.md)

**Q1. What are the main advantages of `ioredis` over the basic `redis` package?**

**A.** Built-in support for Redis Cluster (automatic sharding/routing) and Sentinel (automatic failover for high availability), native pipelining and transaction (MULTI/EXEC) chaining with a fluent API, `defineCommand` for registering custom Lua scripts as regular-feeling methods, and historically more mature/battle-tested handling of complex production topologies. The basic `redis` client has closed much of this gap in v4+, but `ioredis` remains popular for cluster/sentinel-heavy deployments.

**Q2. What is pipelining, and how does it improve performance?**

**A.** Pipelining batches multiple Redis commands and sends them together in ONE network round trip, rather than waiting for each command's response before sending the next. This amortizes network latency across many commands — instead of N round trips (each with its own latency cost), you pay for roughly ONE round trip's latency for the whole batch, dramatically speeding up bulk operations like cache warming or bulk key reads.

**Q3. How does `ioredis` handle Redis Cluster mode differently from a single-instance connection?**

**A.** `new Redis.Cluster([...seed nodes...])` tells ioredis to discover the full cluster topology (which node owns which hash slots) from the seed nodes. For every subsequent command, ioredis computes the key's hash slot and routes the command DIRECTLY to the node responsible for it — transparently to application code. If the cluster topology changes (node added/removed, failover), ioredis automatically refreshes its routing table.

**Q4. Why would you use a Lua script instead of separate Redis commands for some operations?**

**A.** Redis guarantees that a Lua script executes ATOMICALLY and IN ISOLATION on the server — no other command can interleave in the middle of it, even under heavy concurrency. This is essential for "check-then-act" logic (like checking stock before decrementing) where separate GET+DECR commands from the application would have a race-condition window between the two network calls. A Lua script performs the whole check-and-modify as one indivisible server-side operation.

**Q5. What happens to in-flight commands if a `ioredis` connection drops (e.g., during a Sentinel failover)?**

**A.** `ioredis` has built-in automatic reconnection logic — by default it queues commands issued while disconnected (configurable via `enableOfflineQueue`) and retries/reconnects according to a configurable retry strategy. During a Sentinel-managed failover, `ioredis` detects the new master (by querying Sentinel) and transparently reconnects and resumes sending commands to the new master, without requiring application code to handle the failover manually.

**Q. Tricky interview question**

```javascript
const pipeline = redis.pipeline();
pipeline.set('a', 1);
pipeline.get('nonexistent-key-that-errors-on-wrong-type'); // suppose this throws a type error
pipeline.set('b', 2);
const results = await pipeline.exec();
console.log(results);
```

**A.** Unlike a single command that would reject the whole call on error, `pipeline.exec()` returns an ARRAY of `[error, result]` PAIRS for EACH command, even if one command failed — it does NOT abort the remaining commands in the pipeline. So `results` looks like `[[null, 'OK'], [TypeError, null], [null, 'OK']]` — the `set('a', 1)` and `set('b', 2)` still succeed even though the middle command errored. Developers must check each `[error, result]` pair individually rather than assuming a single try/catch around `exec()` covers per-command failures.

## [168. Redis Caching in Node](../06-database/168-redis-caching-in-node.md)

**Q1. What's the key trade-off between cache-aside and write-through caching?**

**A.** Cache-aside only updates the cache on READ misses — writes to the DB don't touch the cache, leaving a staleness window until the next read (miss) or TTL expiry, UNLESS you explicitly invalidate. Write-through updates the cache synchronously on EVERY write, keeping it always fresh, but adds latency to every write operation (now waiting on both the DB write and cache write) and wastes cache space for data that might never be read again.

**Q2. What is cache stampede, and how do you prevent it?**

**A.** Cache stampede happens when a popular cache key expires and MANY concurrent requests simultaneously experience a cache miss, all hammering the database at once. Prevention: use a distributed lock (`SET key val NX EX ttl`) so only ONE request fetches from the DB and repopulates the cache while others wait briefly and retry reading the now-fresh cache; or use probabilistic early expiration / stale-while-revalidate patterns.

**Q3. Why is `SCAN` preferred over `KEYS` for finding cache keys matching a pattern in production?**

**A.** `KEYS pattern` scans the ENTIRE keyspace in one blocking operation — on a large production dataset, this can freeze the Redis server for other clients during the scan, causing a system-wide outage. `SCAN` (and `scanStream` in ioredis) iterates the keyspace INCREMENTALLY in small batches (cursor-based), never blocking the server for more than a tiny slice of time per call.

**Q4. How would you design cache invalidation for data that's cached under MULTIPLE different keys (e.g., a product cached both individually and within a category listing)?**

**A.** You need to invalidate ALL related cache keys when the underlying data changes, not just the primary one — e.g., maintain a naming convention/pattern (`product:1`, `category:5:products`) and invalidate both on update, or maintain a reverse index (a Redis SET tracking which composite cache keys reference a given product) so you can look up and invalidate everything affected. Alternatively, shorter TTLs on composite/listing caches reduce the staleness window without complex invalidation logic.

**Q5. When would write-behind (write-back) caching be appropriate despite its data-loss risk?**

**A.** When write throughput is extremely high and slight data loss on a rare crash is an acceptable trade-off for massive write-latency improvement — e.g., high-frequency analytics event counters, view counts, or non-critical activity logs where losing the last few seconds of unflushed writes during a crash is tolerable. It's NOT appropriate for financial transactions or anything requiring strong durability guarantees.

**Q. Tricky interview question**

**Q: You invalidate the cache (`DEL`) immediately AFTER updating the database. A request reads the cache microseconds BEFORE the `DEL` runs but AFTER the DB update committed. What does it see, and is this a bug?**

**A.** That request would see the OLD cached value — not technically a "bug" in the invalidation logic itself, but a brief WINDOW of staleness (a race condition inherent to cache-aside with a two-step update+invalidate). This is usually acceptable for most data (eventual consistency within milliseconds), but for critical operations (payments, stock reservation), you need STRONGER consistency guarantees: either read-through logic that always re-validates against the DB for that specific critical path, or wrap the update+invalidate in a way that readers can detect a version/timestamp mismatch and refetch.

## [169. Redis Session Store](../06-database/169-redis-session-store.md)

**Q1. Why not just use JWT instead of Redis sessions?**

**A.** JWT is stateless (no server storage) but harder to revoke instantly — once issued, a JWT is valid until expiry unless you maintain a blocklist (which itself needs Redis). Redis sessions can be destroyed immediately (`session.destroy()`), support server-side data without bloating the token, and are easier to update (e.g. ban a user instantly). JWT is better for stateless microservices/mobile APIs; Redis sessions are better for traditional server-rendered or cookie-based web apps needing instant revocation.

**Q2. What happens if Redis goes down while using Redis session store?**

**A.** All session reads/writes fail — `connect-redis` will error, and users effectively get logged out or requests may hang/error depending on error handling. Mitigate with Redis Sentinel/Cluster for high availability, connection retry strategies (`reconnectStrategy`), and graceful degradation (catch errors, show "service temporarily unavailable" instead of crashing the whole app).

**Q3. How does session TTL relate to cookie `maxAge`?**

**A.** `cookie.maxAge` controls how long the browser keeps the cookie. `connect-redis`'s `ttl` option controls how long Redis keeps the key before auto-deleting it (via Redis `EXPIRE`). They should generally match; if Redis TTL is shorter than cookie maxAge, the browser may send a cookie pointing to an already-expired/missing session.

**Q4. What is `rolling: true` in express-session config?**

**A.** It resets the session's expiration (both cookie `maxAge` and Redis TTL) on every request — a "sliding window" session. Without it, a session expires N hours after creation regardless of activity. With it, an active user's session keeps extending, while an idle user's session still expires on schedule.

**Q5. How would you scale session storage further if a single Redis instance isn't enough?**

**A.** Use **Redis Cluster** (sharded across multiple nodes by key hash) or **Redis Sentinel** (for failover/HA, not sharding). For session data specifically, since each session is a single small key, Cluster mode scales well because sessions are naturally partition-friendly (no cross-key transactions needed).

**Q. Tricky interview question**

```javascript
// Two servers (A and B) share the same Redis instance.
// User logs in via server A, then their next request hits server B.
// Will req.session.userId be available on server B?
```

**A.** Yes.** Because both servers use `RedisStore` pointing to the same Redis instance, the session cookie (`sessionId`) sent by the browser is used by server B's `express-session` middleware to fetch the SAME session data from Redis (`GET sess:<id>`). Session data isn't tied to any one Node process — it lives in Redis, making it "stateless" from the server's perspective. This is exactly why Redis session store is required for horizontally scaled apps.

## [170. Redis Pub/Sub in Node](../06-database/170-redis-pub-sub-in-node.md)

**Q1. What's the difference between Redis Pub/Sub and a message queue like RabbitMQ?**

**A.** Pub/Sub is fire-and-forget — no persistence, no acknowledgment, messages lost if no subscriber is listening. A message queue persists messages until a consumer acknowledges them, supports retry, dead-letter queues, and guarantees at-least-once delivery. Use Pub/Sub for real-time, loss-tolerant broadcasts (live notifications, cache invalidation); use a queue for critical tasks (order processing, payment events) that must not be lost.

**Q2. How does `socket.io-redis` (the Redis adapter) use Pub/Sub internally?**

**A.** Each Socket.IO server instance subscribes to a shared Redis channel. When `io.emit()` is called on any instance, instead of only emitting to its local sockets, the adapter publishes the event to Redis. Every instance (including the originator) receives it via subscription and emits to its own locally-connected sockets, achieving a broadcast across the whole cluster.

**Q3. Can one channel have multiple subscribers, and do they all get the message?**

**A.** Yes — Pub/Sub is many-to-many. Every active subscriber of a channel receives every message published to it (not load-balanced like a queue — it's a broadcast, not a "first subscriber wins" queue).

**Q4. What is `PSUBSCRIBE` and when would you use it?**

**A.** `PSUBSCRIBE` subscribes using a glob-style pattern (e.g., `order:*`) instead of an exact channel name, so a client can listen to all channels matching that pattern (`order:updates`, `order:cancelled`, etc.) with one subscription. Useful when channel names are dynamic (e.g., per-order or per-room channels) and you want one listener to catch all of them.

**Q5. How do you handle Redis Pub/Sub connection drops gracefully?**

**A.** Listen for `'error'` and `'reconnecting'` events on the client, use `reconnectStrategy` with backoff, and re-subscribe to channels on reconnect (the `redis` npm client auto re-subscribes previously subscribed channels after reconnecting in recent versions, but always verify and add fallback logic). Also design the app so a missed message during a brief Redis outage doesn't cause permanent inconsistency — reconcile state periodically from the source of truth (DB) if criticality demands it.

**Q. Tricky interview question**

```javascript
// Server A subscribes to 'alerts' at 10:00:00.
// Server B publishes a message to 'alerts' at 10:00:05.
// Server C subscribes to 'alerts' at 10:00:10 (AFTER the publish).
// Does Server C receive the message published at 10:00:05?
```

**A.** No.** Redis Pub/Sub is "fire-and-forget" with no message history or queue. A subscriber only receives messages published WHILE it is actively subscribed. Server C subscribing after the fact means it missed that message permanently — this is a core difference from a message queue (which persists until consumed) or Redis Streams (which can replay from an offset).

## [171. Database Transactions in Node](../06-database/171-database-transactions-in-node.md)

**Q1. What does ACID stand for?**

**A.** Atomicity** — all operations succeed or none do. **Consistency** — the database moves from one valid state to another, respecting constraints. **Isolation** — concurrent transactions don't interfere with each other's intermediate states. **Durability** — once committed, changes survive crashes/restarts (written to disk/WAL).

**Q2. Does MongoDB support transactions, and what's required?**

**A.** Yes, since MongoDB 4.0 for replica sets (and 4.2 for sharded clusters). A standalone MongoDB instance does NOT support multi-document transactions — it requires a replica set (even a single-node one for dev) because transactions rely on the oplog for rollback capability.

**Q3. What is an isolation level, and what's the default in PostgreSQL?**

**A.** Isolation level controls how much one transaction can "see" of another transaction's uncommitted or concurrent changes. Levels (from least to most strict): Read Uncommitted, Read Committed, Repeatable Read, Serializable. PostgreSQL's default is **Read Committed** — each query within a transaction sees only data committed before that query started, preventing dirty reads but allowing some anomalies like non-repeatable reads.

**Q4. How do nested transactions / savepoints work?**

**A.** Most databases don't have true nested transactions, but support **savepoints** — a named point within a transaction you can roll back to without aborting the whole transaction. E.g., `SAVEPOINT sp1; ... ROLLBACK TO sp1;` lets you undo part of a transaction while keeping earlier work intact, useful for complex multi-step flows with partial recovery.

**Q5. Why should transactions be kept short?**

**A.** A long-running transaction holds locks on rows/tables for its entire duration, blocking other transactions from reading/writing those rows (depending on isolation level), which hurts concurrency and throughput. Long transactions also increase the chance of deadlocks and make rollback more expensive. Best practice: fetch data outside the transaction where possible, keep the actual transactional critical section minimal (just the writes that must be atomic).

**Q. Tricky interview question**

```javascript
// Inside a transaction, you SELECT a row, then UPDATE it based on the value read.
// Another request runs the SAME operation concurrently, on the same row.
// Without any locking, what can go wrong?
```

**A.** This is a **race condition** known as "lost update." Both transactions read the SAME initial value (e.g., stock = 5), both compute a deduction (e.g., -1), and both write back stock = 4 — even though 2 units should have been deducted, leaving stock = 3. The fix: use row-level locking (`SELECT ... FOR UPDATE` in SQL) so the second transaction BLOCKS until the first commits, or use atomic conditional updates (`UPDATE products SET stock = stock - 1 WHERE stock >= 1`) that let the database do the read-check-write atomically.

## [172. Database Error Handling](../06-database/172-database-error-handling.md)

**Q1. How do you distinguish a transient DB error from a permanent one?**

**A.** Transient errors relate to infrastructure/timing: connection drops, network timeouts, deadlocks, serialization failures (retryable — the same operation might succeed if retried). Permanent errors relate to the data/request itself: validation failures, duplicate keys, foreign key violations (retrying with the SAME input will always fail again — must fix the input, not retry). Classify by error code/name and only apply retry logic to the transient category.

**Q2. What's the difference between operational and programming errors in Node.js error handling?**

**A.** Operational errors** are expected failure modes of a working system — invalid user input, duplicate record, DB temporarily down, network timeout. They should be handled gracefully and shown to the user appropriately. **Programming errors** are bugs — undefined is not a function, wrong types passed, logic errors. These indicate the code itself is broken; the safest action is often to log extensively and let the process crash/restart (via a process manager) rather than continue in a corrupted state.

**Q3. Why is it dangerous to let an unhandled promise rejection from a DB call go uncaught in Node.js?**

**A.** In modern Node.js, an unhandled promise rejection terminates the process by default (since Node 15+, `--unhandled-rejections=strict` is default behavior in many setups). A single uncaught DB error could crash the entire server, dropping ALL in-flight requests, not just the one that failed. Always wrap async DB code in try/catch or attach `.catch()` handlers.

**Q4. How should connection pool exhaustion errors be handled?**

**A.** Detect via timeout errors when acquiring a connection from the pool (e.g., "timeout exceeded when trying to connect"). Mitigate by: setting a reasonable pool size matched to expected concurrency, adding a request queue/timeout at the application level, monitoring pool usage metrics, and returning `503 Service Unavailable` with a `Retry-After` header rather than hanging indefinitely.

**Q5. What is a dead-letter / fallback strategy for failed DB writes in an async pipeline (e.g., a queue worker)?**

**A.** If a worker consuming from a queue fails to write to the DB after retries, instead of losing the message or retrying forever, move it to a **dead-letter queue (DLQ)** for manual inspection/reprocessing later, and alert monitoring. This prevents one bad message from blocking the whole queue (head-of-line blocking) while not silently losing data.

**Q. Tricky interview question**

```javascript
// A write operation times out after 5 seconds, so the client retries the SAME request.
// Unknown to the client, the first request actually succeeded on the DB side
// just after the timeout fired. What problem does this cause, and how do you prevent it?
```

**A.** This causes a **duplicate write** (e.g., double order creation, double payment charge) — the classic "timeout doesn't mean failure" problem. The fix is **idempotency keys**: the client sends a unique idempotency key with the request; the server checks if that key was already processed (store result in Redis/DB) and if so, returns the SAME result without re-executing the write. This decouples "did my request get a response" from "did the operation actually happen," making retries safe.
