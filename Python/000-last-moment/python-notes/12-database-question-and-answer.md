# Database Q&A

## Important scenario Q&A

**Q. A transaction never releases its connection when validation fails. What should own it?**

**A.** Use context-managed transaction and session boundaries with rollback and close. Inject a failure and verify the next request can acquire a connection.

## [351. Database in Python Overview](../../python-notes/12-database/351-database-in-python-overview.md)

**Q1. What is DB-API (PEP 249)?**

**A.** A standard interface for Python SQL drivers: `connect`, `cursor`, `execute`, `fetchone/fetchmany/fetchall`, `commit`, `rollback`, `close` and a hierarchy of exceptions (`IntegrityError`, `OperationalError`...).

**Q2. Driver vs ORM?**

**A.** A driver sends SQL and returns rows. An ORM (SQLAlchemy) maps tables to classes and builds SQL for you, using a driver underneath.

**Q3. Why do drivers use placeholders and a separate params argument?**

**A.** So the database treats values as data, never as SQL. This blocks SQL injection and lets the server reuse query plans.

**Q4. Which driver for which database?**

**A.** PostgreSQL: `psycopg` 3 (sync/async) or `psycopg2` (legacy), `asyncpg` (async only). MySQL: `mysql-connector-python`, `PyMySQL`, `mysqlclient`, `aiomysql`. SQLite: built-in `sqlite3`, `aiosqlite` for async.

**Q5. When do you need a connection pool?**

**A.** Almost always in a web app: opening connections is slow and databases have a connection limit. SQLAlchemy's engine pools for you; with raw drivers use `psycopg_pool` or `mysql.connector.pooling`.

**Q. Tricky interview question**

**Q**: What happens?

```python
import sqlite3
with sqlite3.connect(":memory:") as cn:
    pass
print(cn.execute("SELECT 1").fetchone())
```

**A.**

```
(1,)
```
In `sqlite3`, `with connection:` is a transaction manager (commit on success, rollback on exception); it does NOT close the connection. To close it, call `cn.close()` or wrap with `contextlib.closing(...)`; after closing, `execute` raises `sqlite3.ProgrammingError: Cannot operate on a closed database.` (Both verified by running.) Note: Python 3.12+ adds an `autocommit` attribute to sqlite3, but the context-manager behaviour above is unchanged.

## [352. psycopg2 — PostgreSQL](../../python-notes/12-database/352-psycopg2-postgresql.md)

**Q1. `psycopg2` vs `psycopg2-binary`?**

**A.** Same code. `-binary` ships a precompiled wheel (easy for dev). The plain package compiles against your system libpq (recommended for production, because the binary wheel bundles its own libraries).

**Q2. What does `with conn:` do?**

**A.** Starts a transaction block: commit on success, rollback on exception. It does not close the connection.

**Q3. How do you insert many rows fast?**

**A.** `psycopg2.extras.execute_values` (single multi-row INSERT) or `COPY` through `cur.copy_expert` for very large loads. `executemany` is slower because it runs one statement per row.

**Q4. Why a named cursor?**

**A.** It creates a server-side cursor so rows are streamed in batches (`itersize`). Without a name, psycopg2 downloads the entire result set to client memory.

**Q5. Is psycopg2 still recommended?**

**A.** It is maintained but in maintenance mode; new projects should consider `psycopg` 3 (async support, server-side binding, `COPY` API). Existing apps and SQLAlchemy with `postgresql+psycopg2://` work fine.

**Q. Tricky interview question**

**Q**: What happens on the last line?

```python
try:
    with conn.cursor() as cur:
        cur.execute("SELECT 1/0")
except psycopg2.Error as e:
    print(type(e).__name__)
with conn.cursor() as cur:
    cur.execute("SELECT 1")
```

**A.**

```
DivisionByZero
psycopg2.errors.InFailedSqlTransaction: current transaction is aborted, commands ignored until end of transaction block
```
After an error inside a transaction, PostgreSQL refuses every command until you call `conn.rollback()`. The `with conn.cursor()` block only closes the cursor; it does not clean the transaction. (The two exception names were verified by running.)

## [353. psycopg3 (async)](../../python-notes/12-database/353-psycopg3-async.md)

**Q1. psycopg2 vs psycopg3?**

**A.** psycopg3 (package `psycopg`) has native async, server-side binding, `COPY` via `cursor.copy()`, pipeline mode and `psycopg_pool`. psycopg2 is sync and in maintenance mode.

**Q2. Is `%s` string formatting?**

**A.** No. It is a placeholder. By default psycopg 3 sends SQL and values separately (server-side binding), so values cannot change the SQL structure.

**Q3. How do you make a transaction?**

**A.** `async with conn.transaction():` (savepoints if nested), or rely on `async with conn:` which commits at the end. By default psycopg opens a transaction on the first query (autocommit is off).

**Q4. How to get dict rows?**

**A.** Pass `row_factory=dict_row` to `connect()` or the cursor. Other factories: `namedtuple_row`, `class_row(MyModel)` which fits Pydantic/dataclasses.

**Q5. Why a pool?**

**A.** Opening a Postgres connection is expensive and the server has a connection limit. A pool reuses connections and queues extra requests.

**Q. Tricky interview question**

**Q**: A literal `%` is needed in the SQL (`LIKE 'a%'`). What goes wrong, and what is the fix?

```python
await cur.execute("SELECT * FROM users WHERE name LIKE 'a%'")            # (1) no params
await cur.execute("SELECT * FROM users WHERE name LIKE 'a%' AND id = %s", (1,))  # (2)
await cur.execute("SELECT * FROM users WHERE name LIKE %s", ("a%",))     # (3)
```

**A.** (1) works because when no parameters are given psycopg does not parse `%`. (2) raises `ProgrammingError` because `%'` is read as a bad placeholder; write `'a%%'` when parameters are present. (3) is the best style: put the pattern in the parameter. Also remember `async with conn` commits when the block ends, but a plain `await conn.close()` without commit rolls back uncommitted work.

## [354. mysql-connector-python](../../python-notes/12-database/354-mysql-connector-python.md)

**Q1. How does `mysql-connector-python` differ from `PyMySQL` and `mysqlclient`?**

**A.** Connector is Oracle's official driver (pure Python + optional C ext). PyMySQL is pure Python and community-maintained. `mysqlclient` is a C extension needing `libmysqlclient`, fastest but harder to install.

**Q2. Which placeholder is used?**

**A.** `%s` for positional (tuple) and `%(name)s` for named (dict), regardless of the data type.

**Q3. Buffered vs unbuffered cursor?**

**A.** Buffered fetches the whole result to the client at once (safe, uses memory). Unbuffered streams rows (low memory) but you must read all rows before running the next query.

**Q4. Does it support async?**

**A.** The standard API is blocking. Use `aiomysql`/`asyncmy` or SQLAlchemy async for non-blocking code, or run it in a thread pool (FastAPI `def` endpoints do this).

**Q5. How to avoid "Too many connections"?**

**A.** Use `MySQLConnectionPool` with a fixed size, always `close()` connections to return them, and keep the pool size times worker count below MySQL's `max_connections`.

**Q. Tricky interview question**

**Q**: After this code, is the row in the table?

```python
conn = mysql.connector.connect(**cfg)          # autocommit default
cur = conn.cursor()
cur.execute("INSERT INTO t (x) VALUES (%s)", (1,))
conn.close()                                   # (A)
```

And what changes if the table uses the MyISAM engine instead of InnoDB?

**A.** With InnoDB the row is NOT saved: the connector's autocommit defaults to `False`, so the open transaction is rolled back at close. With MyISAM there are no transactions, so every statement is applied immediately and the row stays even without `commit()` (and `rollback()` cannot undo it). Always use InnoDB for data you care about.

## [355. PyMySQL](../../python-notes/12-database/355-pymysql.md)

**Q1. What is the difference between PyMySQL and mysqlclient?**

**A.** PyMySQL is pure Python (slower, easy to install, no C dependencies). `mysqlclient` wraps the C library `libmysqlclient` (faster, but needs headers and a compiler). Both follow DB-API 2.0 and both work as the dialect driver under SQLAlchemy (`mysql+pymysql://`).

**Q2. Why must you use `%s` placeholders instead of f-strings?**

**A.** Placeholders send values separately from the SQL text and the driver escapes them, which blocks SQL injection. f-strings put user input straight into SQL. Note `%s` is used for every type (int, str, date), not `%d`.

**Q3. What does `commit()` do, and what is autocommit?**

**A.** With autocommit off (default in PyMySQL), statements run inside a transaction that becomes permanent only on `commit()`. With `autocommit=True` each statement is committed instantly, so multi-step operations are not atomic.

**Q4. How do you read millions of rows without running out of memory?**

**A.** Use a server-side cursor: `pymysql.cursors.SSCursor` or `SSDictCursor`. It streams rows from the server instead of buffering the whole result. You must read all rows (or close the cursor) before running another query on the same connection.

**Q5. Can you use PyMySQL in an `async def` FastAPI endpoint?**

**A.** Not directly: it blocks the event loop and freezes all other requests. Use a plain `def` endpoint (thread pool), or an async driver such as `aiomysql` / `asyncmy` (or SQLAlchemy async with `mysql+aiomysql`).

**Q. Tricky interview question**

```python
# What will this output? (assume table t is empty, autocommit off, InnoDB)
import pymysql
c1 = pymysql.connect(host="127.0.0.1", user="app", password="x", database="d")
c2 = pymysql.connect(host="127.0.0.1", user="app", password="x", database="d")
with c1.cursor() as a:
    a.execute("INSERT INTO t (v) VALUES (1)")        # no commit on c1
with c2.cursor() as b:
    b.execute("SELECT COUNT(*) FROM t")
    print(b.fetchone())
```

**A.** `(0,)`. Connection `c1` has an open transaction, and its INSERT is not committed, so the other connection `c2` cannot see it (the InnoDB default isolation level is REPEATABLE READ, which never shows uncommitted data). Only after `c1.commit()` would a new query on `c2` return `(1,)`. Note: c2 also starts its own snapshot at its first read, so a long-lived c2 may keep seeing old data until it commits or rolls back too.

## [356. SQLAlchemy ORM — Complete Guide](../../python-notes/12-database/356-sqlalchemy.md)

**Q1. What is the Unit of Work pattern in SQLAlchemy?**

**A.** The `Session` implements the Unit of Work pattern — it tracks all objects you've loaded or added, records all changes (dirty tracking), and on `commit()` generates the minimum SQL needed to sync the Python objects with the DB. You don't call UPDATE manually — you just modify Python attributes, and the Session figures out what changed.

**Q2. What is the difference between `session.flush()` and `session.commit()`?**

**A.** `flush()` sends pending SQL to the DB within the current transaction (INSERT/UPDATE/DELETE) — useful for getting generated IDs before committing. But changes are not durable yet — a rollback still undoes them. `commit()` makes changes permanent, ends the transaction. In FastAPI patterns with `yield`, `commit()` is called at the end of the request if no exception.

**Q3. What is lazy loading vs eager loading?**

**A.** Lazy loading: relationship attributes are loaded from DB on first access (generates a query per attribute access). This causes N+1 problem in loops. Eager loading: SQLAlchemy loads related objects upfront in the same or a second query. Use `selectinload(Model.relation)` or `joinedload(Model.relation)` in your `select()` statement. In async, lazy loading causes errors because you can't run sync queries.

**Q4. What is Alembic?**

**A.** Alembic is SQLAlchemy's migration tool. It compares your Python model definitions to the current DB schema and generates migration scripts (`alembic revision --autogenerate -m "add price column"`). Migrations are versioned Python files. `alembic upgrade head` applies all pending migrations. Essential for production — never use `create_all()` in production.

**Q5. What is `expire_on_commit=False` and why is it important for async?**

**A.** By default, SQLAlchemy expires all object attributes after `commit()` — next access to any attribute fires a lazy-load query to refresh. In async, lazy loading isn't supported (it would need to run a sync query). `expire_on_commit=False` keeps attributes set even after commit. In async FastAPI code, always set this on `async_sessionmaker`, or call `await session.refresh(obj)` after commit if you need fresh DB data.

**Q. Tricky interview question**

```python
# What is the difference between selectinload and joinedload?
from sqlalchemy.orm import selectinload, joinedload

# joinedload:
stmt = select(Product).options(joinedload(Product.category))
# Generates: SELECT products.*, categories.* FROM products LEFT JOIN categories ...
# One query — categories loaded in same result set

# selectinload:
stmt = select(Product).options(selectinload(Product.category))
# Generates TWO queries:
# 1. SELECT * FROM products
# 2. SELECT * FROM categories WHERE id IN (1, 2, 3, ...)
# Separate query using IN clause
```

**A.** `joinedload` uses a SQL JOIN — one query, but may cause row duplication for one-to-many (100 products each with 3 tags = 300 rows). `selectinload` uses two queries with an `IN` clause — better for one-to-many collections (avoids cartesian explosion). Use `joinedload` for many-to-one (product → category), `selectinload` for one-to-many (category → products).

## [357. SQLAlchemy ORM](../../python-notes/12-database/357-sqlalchemy-orm.md)

**Q1. What is the difference between Engine, Connection and Session?**

**A.** The Engine holds the connection pool and dialect (one per app). A Connection is one checked-out DB connection. A Session is the ORM "unit of work": it tracks objects and uses a connection while a transaction is active. Create one Session per request or task.

**Q2. What does `flush()` do compared to `commit()`?**

**A.** `flush()` sends pending SQL to the database inside the current transaction (ids are assigned, constraints are checked) but the data can still be rolled back. `commit()` flushes and then permanently commits the transaction.

**Q3. What is `expire_on_commit` and why do APIs often set it to False?**

**A.** By default after `commit()` all loaded attributes are expired and reloaded with a new query on next access. After the session is closed, that access raises `DetachedInstanceError`. Setting `expire_on_commit=False` keeps the data, which helps when returning objects from an endpoint or using async.

**Q4. What is the N+1 query problem?**

**A.** Loading N parent rows and then lazily loading a relationship for each makes 1 + N queries. Fix with `selectinload()` or `joinedload()`. (See topic 359.)

**Q5. Why store money as an integer?**

**A.** Floats cannot represent most decimals exactly (0.1 + 0.2 != 0.3). Store integer paise or use `Numeric`/`Decimal`.

**Q. Tricky interview question**

```python
# What will this output?
from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column

class Base(DeclarativeBase): pass
class U(Base):
    __tablename__ = "u"
    id: Mapped[int] = mapped_column(primary_key=True)
    n: Mapped[str]

e = create_engine("sqlite://")
Base.metadata.create_all(e)
with Session(e) as s:
    u = U(n="a")
    s.add(u)
    print(u.id)
    s.flush()
    print(u.id)
    s.rollback()
    print(s.get(U, 1))
```

**A.** `None`, then `1`, then `None`. Before `flush()` the object is only "pending" and has no id. `flush()` sends the INSERT inside the open transaction and fills the primary key. `rollback()` cancels that transaction, so the row is gone and `get` returns `None`. flush is not commit: it does not make data permanent.

## [358. SQLAlchemy Sessions](../../python-notes/12-database/358-sqlalchemy-sessions.md)

**Q1. What is the identity map?**

**A.** A per-session dictionary keyed by (class, primary key). If you load the same row twice in a session, you get the same Python object, so changes are consistent.

**Q2. What is autoflush?**

**A.** Before a query runs, the session first flushes pending changes so the query sees them. It can be turned off (`autoflush=False`) or temporarily with `with session.no_autoflush:`.

**Q3. What are the object states?**

**A.** Transient (not in a session), pending (added, not flushed), persistent (has a row and belongs to a session), deleted, and detached (has a row but no session). Inspect with `sqlalchemy.inspect(obj)`.

**Q4. What is `begin_nested()`?**

**A.** A SAVEPOINT. You can roll back part of a transaction (e.g. one failing insert) while keeping earlier work and continuing the outer transaction.

**Q5. Is a Session thread-safe? Is it OK to share between asyncio tasks?**

**A.** No. Use one session per thread/request/task. For async code use `AsyncSession` (with `create_async_engine`) and do not share it between concurrent tasks.

**Q. Tricky interview question**

```python
# What will this output?
from sqlalchemy import create_engine, select
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column

class Base(DeclarativeBase): pass
class P(Base):
    __tablename__ = "p"
    id: Mapped[int] = mapped_column(primary_key=True)
    n: Mapped[int]

e = create_engine("sqlite://")
Base.metadata.create_all(e)
with Session(e) as s1, Session(e) as s2:
    s1.add(P(n=1)); s1.commit()
    a = s1.get(P, 1)
    b = s2.get(P, 1)
    print(a is b)
    a.n = 5
    s1.flush()
    print(b.n)
    s1.commit()
    s2.refresh(b)
    print(b.n)
```

**A.** `False`, `1`, `5`. The identity map is per session, so two sessions hold two different objects for the same row. `a.n = 5` and `flush` change the DB inside s1's transaction, but `b` already loaded `n=1` and is not refreshed automatically, so it still shows 1. After `commit` and an explicit `refresh`, `b` reads the new value 5.

## [359. SQLAlchemy Relationships](../../python-notes/12-database/359-sqlalchemy-relationships.md)

**Q1. What is the difference between `ForeignKey` and `relationship()`?**

**A.** `ForeignKey` is a database column constraint. `relationship()` is ORM-only, it does not create a column; it gives Python attribute access and tells the unit of work how to fill the foreign key.

**Q2. What is the N+1 problem and how do you fix it?**

**A.** One query loads N parents, then lazy loading runs one query per parent for its children. Fix with `selectinload` (second query with IN, best for collections) or `joinedload` (single JOIN, best for many-to-one). Detect it by logging SQL (`echo=True`).

**Q3. `selectinload` vs `joinedload`?**

**A.** `joinedload` uses one query with a LEFT JOIN and repeats parent columns per child (needs `.unique()` for collections). `selectinload` runs a second `SELECT ... WHERE parent_id IN (...)`, no duplicated rows. Use selectin for one-to-many, joined for many-to-one.

**Q4. How do you model many-to-many?**

**A.** Use an association table with two foreign keys that form a composite primary key, and `relationship(secondary=table)`. If the link needs extra columns (quantity, date), make it a full model (association object) instead.

**Q5. What do cascade options mean?**

**A.** `save-update` (default) saves children with the parent, `delete` deletes children with the parent, `delete-orphan` deletes a child removed from the parent's collection. `"all, delete-orphan"` is the common choice for owned children. Do not use it where children belong to many parents.

**Q. Tricky interview question**

```python
# What will this output?
from sqlalchemy import ForeignKey, create_engine
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column, relationship

class Base(DeclarativeBase): pass
class P(Base):
    __tablename__ = "p"
    id: Mapped[int] = mapped_column(primary_key=True)
    kids: Mapped[list["C"]] = relationship(back_populates="parent")
class C(Base):
    __tablename__ = "c"
    id: Mapped[int] = mapped_column(primary_key=True)
    p_id: Mapped[int | None] = mapped_column(ForeignKey("p.id"))
    parent: Mapped[P | None] = relationship(back_populates="kids")

p1, p2 = P(), P()
c = C(parent=p1)
print(len(p1.kids), len(p2.kids))
c.parent = p2
print(len(p1.kids), len(p2.kids), c.p_id)
```

**A.** `1 0`, then `0 1 None`. With `back_populates`, setting `c.parent = p1` immediately appends `c` to `p1.kids` in memory (no database needed). Moving it to `p2` removes it from `p1.kids` and adds it to `p2.kids`. `c.p_id` is still `None` because the foreign key is only filled at flush time, when the objects are saved.

## [360. SQLAlchemy Migrations](../../python-notes/12-database/360-sqlalchemy-migrations.md)

**Q1. Why use Alembic instead of `create_all()`?**

**A.** `create_all` cannot alter or drop anything and keeps no history. Alembic provides versioned, ordered, reversible schema changes that behave the same in every environment.

**Q2. What does autogenerate not detect?**

**A.** Table or column renames (seen as drop + add), changes of server defaults and some type changes (unless `compare_type=True`), anonymous constraints, and data changes. Always review.

**Q3. How do you handle a data migration?**

**A.** Write it inside `upgrade()` using `op.execute()` or lightweight `sa.table()` constructs, not your app's ORM models (the models change over time and break old migrations). Do large backfills in batches.

**Q4. How do you do zero-downtime schema changes?**

**A.** Use the expand/contract pattern: first add the new nullable column (old code still works), deploy code that writes both, backfill, deploy code that reads the new column, and only then drop the old one in a later release.

**Q5. What are branches/heads and `alembic_version`?**

**A.** Each revision has a `down_revision` forming a chain. `alembic_version` stores the current head id. Two developers creating revisions from the same parent produce two heads; fix with `alembic merge heads`.

**Q. Tricky interview question**

```python
# What will this output? (SQLite, no existing alembic setup)
import sqlalchemy as sa
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

class Base(DeclarativeBase): pass
class T(Base):
    __tablename__ = "t"
    id: Mapped[int] = mapped_column(primary_key=True)

e = sa.create_engine("sqlite://")
with e.begin() as c:
    c.exec_driver_sql("CREATE TABLE t (id INTEGER PRIMARY KEY)")
class T2(Base):
    __tablename__ = "t2"
    id: Mapped[int] = mapped_column(primary_key=True)
Base.metadata.create_all(e)
print(sorted(sa.inspect(e).get_table_names()))
```

**A.** `['t', 't2']`. `create_all` checks each table by name, creates only the missing ones and silently skips existing ones. If you had added a column to `T`, `create_all` would not add it. That is the reason migrations exist.

## [361. Alembic Migrations — Complete Guide](../../python-notes/12-database/361-alembic-migrations.md)

**Q1. What is the difference between `--autogenerate` and manual migration?**

**A.** `--autogenerate` compares your SQLAlchemy models (`Base.metadata`) against the current DB schema and generates a migration script for the differences. Fast for: new tables, new columns, new indexes. Misses: custom DB types, stored procedures, complex constraints, check constraints on some DBs. Always review autogenerated migrations. Manual migration: write `op.create_table()` / `op.add_column()` etc. yourself — full control. Use autogenerate as a starting point, then edit.

**Q2. What is `alembic_version` table?**

**A.** Alembic creates a `alembic_version` table in your database with one row: the current migration revision ID (e.g., `"abc123"`). `alembic upgrade head` checks this, runs all migrations with `down_revision` forming a chain from current to latest. `alembic current` reads from this table. Multiple heads are possible (branching migrations) — use `alembic merge` to combine branches. In testing: `alembic downgrade base` drops to clean state; `alembic upgrade head` recreates all tables.

**Q3. How do you run migrations in Docker/production automatically?**

**A.** CMD in Dockerfile: `CMD alembic upgrade head && uvicorn main:app --host 0.0.0.0 --port 8000`. Or separate migration container in docker-compose: `command: alembic upgrade head` with `depends_on: db`. Kubernetes: use an init container that runs migrations before the app pod starts. FastAPI lifespan: `run_migrations()` call (works for single-instance deployment; for multi-pod: use K8s Job instead to avoid race conditions). Always: migrations before new app code deploys.

**Q4. What is the difference between schema migration and data migration?**

**A.** Schema migration**: changes to table structure — add/drop column, create/drop table, add index. Pure DDL (Data Definition Language). **Data migration**: transforming existing data — populate new column from old, merge two tables, normalize data. Alembic handles both but data migrations need SQL inside `op.execute()`. Risk: schema migrations are usually fast. Data migrations on large tables can lock and take minutes — do them in batches: `UPDATE ... WHERE id BETWEEN 1 AND 10000; UPDATE ... WHERE id BETWEEN 10001 AND 20000;`.

**Q5. How do you test migrations?**

**A.** (1) CI: fresh DB, `alembic upgrade head` — verify it runs clean. (2) Also test `downgrade -1` then `upgrade +1` — verify round-trip works. (3) Check final schema matches expected: `alembic check` (raises if models don't match DB). (4) Data migration tests: seed test data, run migration, verify data transformed correctly. (5) Use separate test DB (not production!). In pytest: `@pytest.fixture(scope="session")` that creates test DB with `alembic upgrade head`, runs all tests, drops DB after.

**Q. Tricky interview question**

**Q**: How do you handle migrations in a zero-downtime deployment?

**A.** Backward-compatible migrations strategy: (1) **Expand phase** (deploy with new migration first): add new columns as nullable, add new tables. Old code ignores new columns. (2) **Migrate phase**: deploy new code that writes to both old + new columns. (3) **Contract phase** (second migration): drop old columns once all code uses new ones. Never: make a column NOT NULL without a default on an existing table (locks table), drop a column that current code still reads, rename a column (effectively drop + add). Always: use nullable + default first, give yourself a rollback window.

## [362. Django ORM Basics](../../python-notes/12-database/362-django-orm-basics.md)

**Q1. What is a lazy QuerySet?**

**A.** Creating or chaining a QuerySet does not hit the database. SQL runs on evaluation (iteration, `list()`, `len()`, `bool()`, slicing with step, `get()`, `first()`, `count()`, `exists()`). Results are cached on the instance.

**Q2. `get()` vs `filter()`?**

**A.** `get()` returns exactly one object and raises `DoesNotExist` or `MultipleObjectsReturned` otherwise. `filter()` returns a QuerySet (possibly empty). `.first()` returns the first object or `None`.

**Q3. `select_related` vs `prefetch_related`?**

**A.** `select_related` uses a SQL JOIN for forward ForeignKey and OneToOne. `prefetch_related` runs a second query and joins in Python, for reverse FK and many-to-many.

**Q4. What are `Q` and `F` objects?**

**A.** `Q` builds complex conditions with `|`, `&`, `~` (OR, AND, NOT). `F` refers to a column value inside the database (`F("stock") - 1`), avoiding race conditions and extra reads.

**Q5. What does `transaction.atomic()` do?**

**A.** It wraps a block in a database transaction: commit on success, rollback on exception. Nested `atomic()` blocks use savepoints. Use it for multi-step writes.

**Q. Tricky interview question**

```python
# What will this output? (model Product exists, 3 rows)
qs = Product.objects.all()
print(len(qs))                          # evaluates and caches
Product.objects.create(name="New", price=1)
print(qs.count())                       # ?
print(Product.objects.count())          # ?
```

**A.** `3`, `3`, `4`. `len(qs)` runs the query and stores the 3 rows inside the QuerySet (result cache). After the new row is created, `qs.count()` sees the cache and returns its length (3) without asking the database. `Product.objects.count()` builds a fresh QuerySet and runs `SELECT COUNT(*)`, which returns 4. A cached QuerySet is a snapshot; call `qs.all()` or build a new QuerySet to see new data. (Checked by running it on Django 6.1.)

## [363. Peewee ORM](../../python-notes/12-database/363-peewee-orm.md)

**Q1. Peewee vs SQLAlchemy?**

**A.** Peewee is small, one-file, simple API, sync only. SQLAlchemy is larger, has Core + ORM, async support, better migrations (Alembic) and more database features. Choose Peewee for small tools and scripts, SQLAlchemy for big or async apps.

**Q2. What does `db.atomic()` do?**

**A.** It opens a transaction (or a savepoint when nested). It commits on success and rolls back if an exception escapes. Use it for any multi-statement change such as a money transfer.

**Q3. How do you avoid the N+1 problem?**

**A.** Use `join()` with the related model in `select(...)`, or `prefetch(users_query, posts_query)` for one-to-many. Check the generated SQL with logging.

**Q4. Does Peewee do migrations?**

**A.** Only simple ones with `playhouse.migrate` (add column, rename, drop). For serious schema management use a dedicated tool such as `peewee-migrate` or Alembic with another ORM.

**Q5. Is Peewee thread-safe?**

**A.** Yes, connection state is thread-local by default, so each thread has its own connection. Open a connection per request/thread and close it afterwards, or use a connection pool (`playhouse.pool`).

**Q. Tricky interview question**

```python
# What will this output?
from peewee import SqliteDatabase, Model, CharField
db = SqliteDatabase(":memory:")
class U(Model):
    n = CharField()
    class Meta:
        database = db
db.create_tables([U])
for i in range(3):
    U.create(n=str(i))
print(U.select().where(U.n == "1" or U.n == "2").count())
print(U.select().where((U.n == "1") | (U.n == "2")).count())
print(U.select().where(U.n == "9").first())
```

**A.** `1`, `2`, `None`. The Python `or` is evaluated BEFORE Peewee sees anything: `U.n == '1'` is a truthy expression object, so `or` returns it and the second condition is dropped. Peewee overloads `|` and `&` (which is why brackets are needed because of operator precedence). `.first()` returns `None` when there is no row; `.get()` would raise `DoesNotExist`. Verified with Peewee 4.5.

## [364. PyMongo — MongoDB](../../python-notes/12-database/364-pymongo-mongodb.md)

**Q1. What is `ObjectId`?**

**A.** A 12-byte unique id: 4-byte timestamp, 5-byte random value, 3-byte counter. It is the default `_id`. It sorts roughly by creation time and `ObjectId.generation_time` gives the creation time. Convert with `str()` and `ObjectId(str)`.

**Q2. When do you embed and when do you reference?**

**A.** Embed data that is read together and bounded in size (address, order lines). Reference (store another `_id`) for data that is shared, large or grows without limit (all comments of a viral post). There are no joins by default, so choose by access pattern; `$lookup` exists but is slower.

**Q3. Why create indexes?**

**A.** Without an index every query scans the whole collection. `create_index([("email", 1)], unique=True)` makes lookups O(log n) and enforces uniqueness. Check plans with `.explain()`.

**Q4. Is a single-document write atomic?**

**A.** Yes, writes to one document are atomic, including nested fields. Multi-document transactions need a replica set (`with client.start_session() as s: s.with_transaction(...)`).

**Q5. PyMongo vs Motor?**

**A.** PyMongo is blocking. Motor (and the newer PyMongo Async API in 4.9+) is for asyncio, with `await` on each call. The query syntax is the same.

**Q. Tricky interview question**

```python
# What will this output?
from pymongo import MongoClient
col = MongoClient("mongodb://127.0.0.1:34201").shop_demo.t1
col.drop()
d = {"name": "A"}
col.insert_one(d)
print("_id" in d)
print(col.update_one({"name": "A"}, {"$set": {"name": "A"}}).modified_count)
col.update_one({"name": "Z"}, {"$set": {"x": 1}}, upsert=True)
print(col.count_documents({}))
print(col.find_one({"name": "nobody"}))
```

**A.** `True`, `0`, `2`, `None`. `insert_one` mutates the dict you pass by adding `_id`. `update_one` that sets the same value reports `modified_count == 0` even though `matched_count == 1`. `upsert=True` creates a new document when nothing matches, so the count becomes 2. `find_one` with no match returns `None`, it does not raise. Verified against a local MongoDB.

## [365. Motor — Async MongoDB](../../python-notes/12-database/365-motor-async-mongodb.md)

**Q1. Motor vs PyMongo?**

**A.** Same query language. PyMongo blocks; Motor returns awaitables for asyncio. Motor actually runs PyMongo in a thread pool internally (3.x), while the newer PyMongo Async API is natively async.

**Q2. Why one client for the whole app?**

**A.** The client owns a connection pool and background monitoring tasks. Creating many clients wastes sockets and slows startup. Create it in `lifespan`, close at shutdown.

**Q3. How do you run several queries concurrently?**

**A.** `await asyncio.gather(q1(), q2())`. Each query is independent so total time is about the slowest one rather than the sum.

**Q4. How do you read many documents?**

**A.** `async for doc in col.find(...)` streams in batches (low memory). `await cursor.to_list(length=N)` loads up to N into a list; always pass a limit for user-facing endpoints.

**Q5. How do you avoid race conditions on counters/stock?**

**A.** Use atomic operators (`$inc`) and put the guard in the filter (`{"stock": {"$gte": qty}}`), then check `modified_count`. For multi-document work use a transaction (needs a replica set).

**Q. Tricky interview question**

```python
# What will this output?
import asyncio
from motor.motor_asyncio import AsyncIOMotorClient

async def main():
    col = AsyncIOMotorClient("mongodb://127.0.0.1:34201").shop_demo.t2
    await col.drop()
    await col.insert_one({"a": 1})
    cur = col.find({})
    print(type(cur).__name__)
    x = col.find_one({"a": 1})
    print(type(x).__name__)
    print((await x)["a"])

asyncio.run(main())
```

**A.** `AsyncIOMotorCursor`, `Future`, `1`. `find()` is NOT a coroutine: it returns a cursor immediately and the query only runs when you iterate. `find_one()` returns a Future that you must await, otherwise you hold a Future, not the document. Verified with Motor 3.7 (the exact type name of the awaitable may differ in other versions).

## [366. MongoEngine](../../python-notes/12-database/366-mongoengine.md)

**Q1. ODM vs ORM?**

**A.** ORM maps classes to relational tables, ODM maps classes to documents in a document database. Same idea (models, queries, validation), but ODM models can embed other documents instead of using joins.

**Q2. Embedded document vs ReferenceField?**

**A.** Embedded data lives inside the parent document and is returned in one read; it is best for small bounded data. A reference stores an `ObjectId` of another document; dereferencing costs an extra query (use `select_related` or `.only()` carefully). Use references for shared or large data.

**Q3. How do you make a field unique?**

**A.** `unique=True` on the field creates a unique index; duplicates raise `NotUniqueError`. Compound uniqueness: `meta = {"indexes": [{"fields": ["a", "b"], "unique": True}]}`.

**Q4. MongoEngine vs PyMongo vs Beanie?**

**A.** PyMongo is the low-level driver (fastest, no schema). MongoEngine adds schema and validation, sync only. Beanie adds Pydantic models with async Motor/PyMongo Async, which is a better fit for FastAPI.

**Q5. What does `meta = {"collection": ...}` do?**

**A.** It sets the collection name. By default MongoEngine uses the lower-cased class name (`User` -> `user`). `meta` also holds indexes, ordering and `allow_inheritance`.

**Q. Tricky interview question**

```python
# What will this output?
from mongoengine import Document, StringField, ValidationError, connect, DoesNotExist, MultipleObjectsReturned
connect(db="shop_demo", host="127.0.0.1", port=34201)
class U(Document):
    name = StringField(required=True)
    meta = {"collection": "t3"}
U.drop_collection()
try:
    U().save()
except ValidationError as e:
    print("VE", list(e.errors))
U(name="a").save(); U(name="a").save()
try:
    U.objects.get(name="a")
except MultipleObjectsReturned:
    print("Multiple")
try:
    U.objects.get(name="zz")
except DoesNotExist:
    print("DNE")
print(U.objects(name="zz").first())
```

**A.** `VE ['name']`, `Multiple`, `DNE`, `None`. Validation runs in Python BEFORE any write, so the empty document never reaches MongoDB. `get()` is strict: more than one match raises `MultipleObjectsReturned`, none raises `DoesNotExist`. `first()` is the forgiving version and returns `None`. Verified against a local MongoDB with MongoEngine 0.29.

## [367. Redis-py](../../python-notes/12-database/367-redis-py.md)

**Q1. Why is Redis fast?**

**A.** Data lives in RAM, it uses simple data structures, and commands run in a single thread (no locking), with an efficient network loop. Typical latency is well under a millisecond.

**Q2. What is cache-aside and what is a cache stampede?**

**A.** Cache-aside: app checks Redis, on miss loads from DB and stores in Redis with a TTL. A stampede happens when a hot key expires and thousands of requests hit the DB at once. Fix with a lock per key, jittered TTLs, or refresh-ahead.

**Q3. How do you build a safe distributed lock?**

**A.** `SET lock:name token NX EX 5` to acquire. Release with a Lua script that deletes only if the stored token still equals yours (compare-and-delete). For serious cases use Redlock or avoid locks with idempotent design.

**Q4. Pipeline vs transaction (`MULTI`/`EXEC`)?**

**A.** A pipeline just batches commands to save network round trips. With `transaction=True` (the default for `r.pipeline()`) redis-py wraps them in MULTI/EXEC so they run together without interleaving. Neither rolls back on a command error.

**Q5. Is Redis a database? Will data survive restart?**

**A.** It can be, with persistence: RDB snapshots and/or AOF log. But it is mainly a cache/broker, memory is limited, and by default you should treat data as recoverable from a source of truth.

**Q. Tricky interview question**

```python
# What will this output?
import fakeredis
r = fakeredis.FakeRedis()
r.set("k", "hello")
r.incr("n")
print(r.get("k"))
print(r.get("n"))
r.set("e", "x", ex=100)
r.set("e", "y")
print(r.ttl("e"))
```

**A.** `b'hello'`, `b'1'`, `-1`. Without `decode_responses=True` redis-py returns bytes. `INCR` creates the key if missing and stores the number as a string. A plain `SET` on an existing key clears its TTL, so `ttl` returns `-1` (no expiry; `-2` would mean the key does not exist). Verified with redis-py 8.1 and fakeredis 2.40.

## [368. aioredis](../../python-notes/12-database/368-aioredis.md)

**Q1. What happened to aioredis?**

**A.** Version 2.0 of aioredis was merged into redis-py 4.2 as `redis.asyncio`; the standalone package is archived. Migrate with `import redis.asyncio as redis` and mostly the same method names.

**Q2. Sync `redis` vs `redis.asyncio`?**

**A.** Same commands. The async client returns awaitables and must be used in a running event loop. Use sync for scripts, Flask and `def` endpoints; use async for `async def` FastAPI and websockets.

**Q3. How do you do pub/sub safely?**

**A.** Create a `pubsub()` object (it holds its own connection), `subscribe`, then loop with `async for msg in ps.listen()` and filter `msg["type"] == "message"`. Run the listener in a background task and handle reconnects. Pub/sub is fire-and-forget; for durable messages use Redis Streams.

**Q4. How do you prevent a cache stampede in async code?**

**A.** Use a per-key `asyncio.Lock` (single process) or a Redis lock (`SET NX EX`) so only one coroutine recomputes the value while the others wait and then read the cache.

**Q5. How do you close the client?**

**A.** `await r.aclose()` (redis-py >= 5.0.1) or `await r.close()` on older versions, and `await r.connection_pool.disconnect()` if needed. Do it in the lifespan shutdown.

**Q. Tricky interview question**

```python
# What will this output?
import asyncio
import fakeredis

async def main() -> None:
    r = fakeredis.FakeAsyncRedis(decode_responses=True)
    x = r.get("k")
    print(type(x).__name__)
    print(await x)
    async with r.pipeline(transaction=True) as pipe:
        pipe.incr("hits")
        pipe.get("hits")
        print(await pipe.execute())
    await r.aclose()

asyncio.run(main())
```

**A.** `coroutine`, `None`, `[1, '1']`. Calling an async command without `await` only creates a coroutine object; nothing is sent until you await it. Inside a pipeline the commands are NOT awaited one by one: you queue them, then a single `await pipe.execute()` sends all and returns a list of results (the `INCR` result is an int, the `GET` is the string '1' because Redis stores strings). Run with fakeredis 2.40 / redis-py 8.1.

## [369. Elasticsearch-py](../../python-notes/12-database/369-elasticsearch-py.md)

**Q1. What is an inverted index and why is search fast?**

**A.** An inverted index maps each token to the list of documents containing it (like the index at the end of a book). To find "paneer" Elasticsearch looks up one entry instead of scanning all documents. It also stores term frequency, which is used to compute the BM25 relevance score.

**Q2. What is the difference between `match` and `term` queries?**

**A.** `match` analyzes the input (lowercases, tokenizes) and is used for full-text fields (`text`). `term` does NOT analyze and looks for the exact value, used for `keyword`, numbers, booleans and dates. Using `term` on an analyzed text field is a very common bug because the stored tokens are lowercase.

**Q3. What is the difference between `must` and `filter` in a `bool` query?**

**A.** `must` clauses affect the relevance score. `filter` clauses only include or exclude documents, do not compute a score, and results can be cached by Elasticsearch, so they are faster. Use `filter` for city, price range, status and date; use `must` for the search text.

**Q4. Why is Elasticsearch called "near real-time"?**

**A.** New documents are written to an in-memory buffer and become searchable only after a refresh, which by default happens every second. `GET` by id is real-time, but `search` is near real-time. You can force it with `refresh=True`, but doing that on every write hurts performance.

**Q5. How do you read millions of documents with the Python client?**

**A.** Normal `from`/`size` paging is limited to 10,000 results (`index.max_result_window`). Use `helpers.scan()` (scroll API) for export, or `search_after` with a point-in-time (PIT) for consistent deep paging. `helpers.scan` yields documents lazily so memory stays small.

**Q. Tricky interview question**

```python
# What will this output? (no Elasticsearch server is running on port 9)
from elasticsearch import Elasticsearch
es = Elasticsearch("http://localhost:9")
print(es.ping())
print(es.options(request_timeout=5) is es)
print(type(es.options(request_timeout=5)).__name__)
```

**A.** `False`, `False`, `Elasticsearch`. `ping()` does not raise when the server is unreachable; it returns `False` (it is a health check). `options()` does not change the client in place: it returns a NEW client object that shares the same connection pool but has different per-request settings (timeout, headers, retries), so `is es` is `False`. This is a change from the old 7.x style where such settings were passed on each call. (Output verified with elasticsearch 9.5.1.)

## [370. Database Connection Pooling](../../python-notes/12-database/370-database-connection-pooling.md)

**Q1. Why is opening a database connection expensive?**

**A.** It needs a TCP handshake, usually TLS, authentication and server-side session setup. PostgreSQL forks a new backend process per connection (several MB RAM). Doing this per request adds milliseconds of latency and limits scale.

**Q2. What do `pool_size`, `max_overflow`, `pool_timeout` and `pool_recycle` mean?**

**A.** `pool_size` is how many connections are kept open. `max_overflow` is how many extra temporary connections are allowed on top. `pool_timeout` is how long a caller waits when everything is busy before an error. `pool_recycle` closes and replaces connections older than N seconds, useful because MySQL (`wait_timeout`) and cloud firewalls drop idle connections.

**Q3. What does `pool_pre_ping=True` do?**

**A.** Before handing out a connection, the pool sends a lightweight test query. If the connection died (database restart, network cut), it is replaced silently instead of your request failing with "connection closed". It costs one small round trip.

**Q4. Why do you need PgBouncer if the app already has a pool?**

**A.** App pools are per process. With many workers or many pods, the total can exceed the database limit. PgBouncer sits in front of PostgreSQL and multiplexes thousands of client connections onto a small number of server connections (often in transaction pooling mode). Caution: in transaction mode, session features such as prepared statements and `SET` need care.

**Q5. Is `async` code pooled differently?**

**A.** The idea is the same, but you need an async driver and pool (`asyncpg` pool, SQLAlchemy `create_async_engine`). The key rule: never run blocking sync DB calls inside `async def` because they block the event loop. Use sync endpoints (FastAPI runs them in a threadpool) or async drivers.

**Q. Tricky interview question**

```python
# What will this output?
from sqlalchemy import create_engine
e = create_engine("sqlite:///tk.db", pool_size=1, max_overflow=0, pool_timeout=0.2)
c = e.connect()
try:
    e.connect()
except Exception as ex:
    print(type(ex).__name__)
c.close()
c2 = e.connect()
print(c2.closed, e.pool.checkedout())
c2.close()
print(e.pool.checkedout())
```

**A.** it prints `TimeoutError`, then `False 1`, then `0`. The pool allows only one connection and the first one is still checked out, so the second `connect()` waits 0.2 seconds and raises SQLAlchemy's `TimeoutError`. After `c.close()` the connection goes back to the pool (the socket stays open), so `c2` can borrow it again. `c2.closed` is `False` (we only closed `c`), and one connection is checked out. After `c2.close()` zero are checked out. (Output verified; creates `tk.db`.)

## [371. SQLite with Python](../../python-notes/12-database/371-sqlite-with-python.md)

**Q1. Why is SQLite called serverless?**

**A.** There is no separate database process. The library is linked into your program and reads/writes the database file directly. No network, no users, no daemon to run.

**Q2. How does SQLite handle concurrency?**

**A.** Many readers can read at once, but only one writer at a time (file-level write lock). In the default rollback-journal mode, a writer blocks readers; in WAL mode (`PRAGMA journal_mode=WAL`) readers do not block the writer. Set `busy_timeout` so waiting writers retry instead of failing with "database is locked".

**Q3. What is type affinity in SQLite?**

**A.** SQLite columns have a preferred type, not a strict one. You can store text in an INTEGER column and it will not complain (e.g. `'5' + 3` gives 8, and `1/2` gives 0 with integer division). Use `CREATE TABLE ... STRICT` (SQLite 3.37+) or CHECK constraints for strict typing.

**Q4. When should you choose PostgreSQL over SQLite?**

**A.** When you need many concurrent writers, network access from multiple servers, advanced types and extensions, replication, or very large data. SQLite is great for single-node apps, tests, embedded and read-heavy workloads.

**Q5. How do you avoid SQL injection in `sqlite3`?**

**A.** Pass values as parameters (`execute("... where id = ?", (x,))`). Placeholders only work for values, not for table or column names. If a name is dynamic, validate it against an allow-list before putting it into the SQL string.

**Q. Tricky interview question**

```python
# What will this output?
import sqlite3, tempfile, os
d = tempfile.mkdtemp(); p = os.path.join(d, "t.db")
a = sqlite3.connect(p); a.execute("create table t (x)"); a.commit()
a.execute("insert into t values (1)")
b = sqlite3.connect(p)
print(b.execute("select count(*) from t").fetchone()[0])
a.commit()
print(b.execute("select count(*) from t").fetchone()[0])
with a:
    a.execute("insert into t values (2)")
try:
    a.execute("select 1")
    print("still open")
except Exception as e:
    print(type(e).__name__)
```

**A.** `0`, `1`, `still open`. The insert on connection `a` is inside an uncommitted transaction, so connection `b` cannot see it (count 0). After `a.commit()` it is visible (count 1). Last: `with conn:` on an sqlite3 connection only commits (or rolls back on error); it does NOT close the connection, so `a` is still usable. Many people expect `with` to close it like a file. Use `contextlib.closing(conn)` to close. (Verified on Python 3.13.3; the default `autocommit` behaviour is the legacy one.)

## [372. Database Best Practices](../../python-notes/12-database/372-database-best-practices.md)

**Q1. What is the N+1 query problem and how do you fix it?**

**A.** You run 1 query to fetch N parent rows, then 1 query per parent for its children, so N+1 queries in total. Fix with a JOIN or eager loading: `selectinload` (2 queries, good for collections) or `joinedload` (1 query with JOIN, good for many-to-one). Detect it by logging query counts, as in the Advanced example (6 queries became 2).

**Q2. How do indexes work and what is their cost?**

**A.** A B-tree index keeps a sorted copy of a column so lookups are O(log n) instead of a full scan. The cost: extra disk space and slower INSERT/UPDATE/DELETE because every index must be updated. Put indexes on columns in WHERE, JOIN and ORDER BY, and on foreign keys. Composite index order matters: `(user_id, created_at)` helps `WHERE user_id=? ORDER BY created_at` but not a filter on `created_at` alone.

**Q3. What are ACID properties?**

**A.** Atomicity (all or nothing), Consistency (constraints always hold), Isolation (concurrent transactions do not see each other's half-done work), Durability (committed data survives a crash). Transactions provide these.

**Q4. Why is keyset pagination better than OFFSET?**

**A.** `OFFSET n` makes the database walk past n rows every time, so deep pages become slow (O(n)). Keyset uses `WHERE id > last_seen ORDER BY id LIMIT k`, which uses the index to jump directly. Trade-off: you cannot jump to "page 57" directly, only next/previous, which suits infinite scroll and APIs.

**Q5. How do you make an API write idempotent so retries are safe?**

**A.** Put a UNIQUE constraint on a natural key (payment id, idempotency key) and use `INSERT ... ON CONFLICT DO NOTHING/UPDATE` (PostgreSQL, SQLite) or `ON DUPLICATE KEY UPDATE` (MySQL). Retried requests then do not create duplicates. Combine with a transaction so side effects commit together.

**Q. Tricky interview question**

```python
# What will this output? (SQLite)
import sqlite3
c = sqlite3.connect(":memory:")
print(c.execute("select 1/2, 1.0/2, '5'+3, 5='5'").fetchone())
print(0.1 + 0.2, 10 + 20)
```

**A.** `(0, 0.5, 8, 0)` and then `0.30000000000000004 30`. SQLite does integer division for `1/2` (result 0) and float division when one side is a float. `'5'+3` converts the string to a number (8) because of SQLite's loose typing, but `5='5'` is `0` (integer vs text comparison is false unless column affinity converts it). Python's float `0.1 + 0.2` is not exactly 0.3, which is why money is stored as integers. (Verified on Python 3.13.3.)
