---

# Q161. Stored Procedure vs Function — When to Use Each
# Category: Stored Procedures
# Difficulty: ⭐⭐ Medium
# DB: Both (MySQL + PostgreSQL)

---

## ❓ Question
What is the difference between a stored procedure and a function? Show a real stored procedure with error handling and a useful user-defined function. When do you use each?

---

## 💡 Quick Concept (2 lines only)
Function: returns a single value, usable in SELECT/WHERE, can be volatile and modify data in PostgreSQL, with transaction boundaries controlled by the caller. Stored procedure: executes a sequence of statements, can have multiple outputs, handle errors, and manage transactions — called with CALL, not in SELECT.
हिंदी: Function = single value return, SELECT में use होती है। Stored procedure = complex logic + transactions + error handling, CALL से execute होती है।

---

## ✅ Answer / Solution

```sql
-- ============================================
-- STORED PROCEDURE — MySQL Example
-- ============================================

-- Transfer money between accounts with full ACID safety:
DELIMITER $$

CREATE PROCEDURE transfer_money(
  IN  p_from_id   INT,
  IN  p_to_id     INT,
  IN  p_amount    DECIMAL(10,2),
  OUT p_status    VARCHAR(50),
  OUT p_message   VARCHAR(200)
)
transfer_money: BEGIN
  -- Declare variables and handlers FIRST (MySQL requirement)
  DECLARE v_from_balance DECIMAL(10,2);
  DECLARE v_to_exists    INT DEFAULT 0;
  DECLARE EXIT HANDLER FOR SQLEXCEPTION
  BEGIN
    ROLLBACK;
    SET p_status = 'ERROR';
    SET p_message = 'Transaction failed — rolled back';
  END;

  -- Input validation
  IF p_amount IS NULL OR p_amount <= 0 OR p_from_id IS NULL
     OR p_to_id IS NULL OR p_from_id = p_to_id THEN
    SET p_status = 'ERROR';
    SET p_message = 'Amount must be positive';
    LEAVE transfer_money;  -- named EXIT (MySQL uses block label)
  END IF;

  START TRANSACTION;

  -- Check source account balance (lock the row)
  SELECT balance INTO v_from_balance
  FROM accounts
  WHERE id = p_from_id
  FOR UPDATE;

  -- Check destination exists
  SELECT COUNT(*) INTO v_to_exists FROM accounts WHERE id = p_to_id;

  IF v_from_balance IS NULL THEN
    ROLLBACK;
    SET p_status = 'ERROR';
    SET p_message = 'Source account not found';
  ELSEIF v_to_exists = 0 THEN
    ROLLBACK;
    SET p_status = 'ERROR';
    SET p_message = 'Destination account not found';
  ELSEIF v_from_balance < p_amount THEN
    ROLLBACK;
    SET p_status = 'ERROR';
    SET p_message = CONCAT('Insufficient funds. Balance: ', v_from_balance);
  ELSE
    -- Both accounts valid, balance sufficient → do the transfer
    UPDATE accounts SET balance = balance - p_amount WHERE id = p_from_id;
    UPDATE accounts SET balance = balance + p_amount WHERE id = p_to_id;

    -- Audit trail
    INSERT INTO transactions (from_id, to_id, amount, created_at)
    VALUES (p_from_id, p_to_id, p_amount, NOW());

    COMMIT;
    SET p_status = 'SUCCESS';
    SET p_message = CONCAT('Transferred ', p_amount, ' successfully');
  END IF;
END$$

DELIMITER ;

-- Call the procedure:
CALL transfer_money(1, 2, 100.00, @status, @message);
SELECT @status, @message;
-- @status = 'SUCCESS', @message = 'Transferred 100.00 successfully'

-- ============================================
-- STORED PROCEDURE — PostgreSQL Example
-- ============================================

-- PostgreSQL exercise: use a disposable database session.
-- The caller owns the transaction. A rejected transfer raises an error.
BEGIN;

CREATE TEMP TABLE accounts (
  id INT PRIMARY KEY,
  balance NUMERIC(10,2) NOT NULL CHECK (balance >= 0)
);
CREATE TEMP TABLE transactions (
  from_id INT REFERENCES accounts(id),
  to_id INT REFERENCES accounts(id),
  amount NUMERIC(10,2) NOT NULL CHECK (amount > 0),
  created_at TIMESTAMPTZ NOT NULL
);
INSERT INTO accounts VALUES (1, 1000.00), (2, 0.00);

CREATE OR REPLACE PROCEDURE transfer_money(
  p_from_id INT,
  p_to_id INT,
  p_amount NUMERIC,
  INOUT p_result JSON DEFAULT NULL
)
LANGUAGE plpgsql
AS $$
DECLARE
  v_locked INT;
  v_from_balance NUMERIC;
BEGIN
  IF p_from_id IS NULL OR p_to_id IS NULL OR p_from_id = p_to_id
     OR p_amount IS NULL OR p_amount <= 0
     OR p_amount >= 100000000 OR p_amount <> round(p_amount, 2) THEN
    RAISE EXCEPTION 'Invalid transfer' USING ERRCODE = '22023';
  END IF;

  -- All callers acquire both account locks in ID order.
  PERFORM id FROM accounts
    WHERE id IN (p_from_id, p_to_id)
    ORDER BY id FOR UPDATE;
  GET DIAGNOSTICS v_locked = ROW_COUNT;
  IF v_locked <> 2 THEN
    RAISE EXCEPTION 'Account missing' USING ERRCODE = 'P0002';
  END IF;

  SELECT balance INTO v_from_balance FROM accounts WHERE id = p_from_id;
  IF v_from_balance < p_amount THEN
    RAISE EXCEPTION 'Insufficient balance' USING ERRCODE = '23514';
  END IF;

  UPDATE accounts SET balance = balance - p_amount WHERE id = p_from_id;
  UPDATE accounts SET balance = balance + p_amount WHERE id = p_to_id;
  INSERT INTO transactions (from_id, to_id, amount, created_at)
    VALUES (p_from_id, p_to_id, p_amount, now());

  p_result := json_build_object('status', 'SUCCESS', 'amount', p_amount);
END;
$$;

CALL transfer_money(1, 2, 100.00, NULL);
-- Expected balances: 900.00 and 100.00, with one audit row.
SELECT * FROM accounts ORDER BY id;

-- Inject a failure in the final insert and verify atomic recovery.
ALTER TABLE transactions ADD CHECK (amount <= 100);
DO $$
DECLARE v_result JSON;
BEGIN
  BEGIN
    CALL transfer_money(1, 2, 150.00, v_result);
    RAISE EXCEPTION 'Expected the audit insert to fail';
  EXCEPTION WHEN check_violation THEN
    -- The exception block has rolled back its subtransaction.
    NULL;
  END;
  IF (SELECT balance FROM accounts WHERE id = 1) <> 900
     OR (SELECT balance FROM accounts WHERE id = 2) <> 100
     OR (SELECT count(*) FROM transactions) <> 1 THEN
    RAISE EXCEPTION 'Atomicity check failed';
  END IF;
END;
$$;

ROLLBACK;  -- disposable fixture only, including procedure definition
-- Production: call within the application's transaction and commit on success.
-- Roll back at the application boundary if an error escapes the procedure.

-- ============================================
-- USER-DEFINED FUNCTION — MySQL
-- ============================================

-- A function to calculate age from birth date:
DELIMITER $$

CREATE FUNCTION calculate_age(p_birth_date DATE)
RETURNS INT
DETERMINISTIC          -- same input always gives same output (optimizer hint)
NO SQL                 -- no SQL statements (pure calculation)
BEGIN
  RETURN TIMESTAMPDIFF(YEAR, p_birth_date, CURDATE())
    - (DATE_FORMAT(CURDATE(), '%m%d') < DATE_FORMAT(p_birth_date, '%m%d'));
  -- subtract 1 if birthday hasn't happened yet this year
END$$

DELIMITER ;

-- Use in queries (this is where functions shine!):
SELECT name, birth_date, calculate_age(birth_date) AS age
FROM users
WHERE calculate_age(birth_date) BETWEEN 18 AND 25;

-- ============================================
-- USER-DEFINED FUNCTION — PostgreSQL
-- ============================================

-- Function to slugify a string (URL-friendly):
CREATE OR REPLACE FUNCTION slugify(input TEXT)
RETURNS TEXT
LANGUAGE plpgsql
IMMUTABLE  -- same input = same output, no side effects (optimizer can cache/inline)
STRICT     -- returns NULL if any input is NULL
AS $$
BEGIN
  RETURN LOWER(
    REGEXP_REPLACE(
      REGEXP_REPLACE(
        TRIM(input),
        '[^a-zA-Z0-9\s-]', '', 'g'  -- remove non-alphanumeric
      ),
      '\s+', '-', 'g'               -- replace spaces with hyphens
    )
  );
END;
$$;

-- Use in queries:
SELECT title, slugify(title) AS slug FROM posts;
-- 'Hello World!' → 'hello-world'

-- Use as generated column (PgSQL):
ALTER TABLE posts ADD COLUMN slug TEXT GENERATED ALWAYS AS (slugify(title)) STORED;

-- ============================================
-- COMPARISON TABLE
-- ============================================

/*
Feature              | Stored Procedure              | Function
─────────────────────┼───────────────────────────────┼──────────────────────────
Return value         | 0 or more (via OUT params)    | Exactly 1 value (or TABLE)
Use in SELECT        | ❌ Cannot                     | ✅ Yes: SELECT func()
Transaction control  | MySQL; PgSQL top-level CALL  | No transaction termination
Side effects         | ✅ Can INSERT/UPDATE/DELETE    | PgSQL IMMUTABLE = no side effects
Called with          | CALL proc_name(args)          | SELECT func_name(args)
Error handling       | ✅ Full HANDLER support       | ✅ EXCEPTION in PgSQL
Multiple result sets | ✅ MySQL: multiple SELECTs    | ❌
Use in WHERE         | ❌                            | ✅ WHERE func(col) = value
Reuse in expressions | ❌                            | ✅ price * tax_rate(country)
*/

-- ============================================
-- WHEN TO USE STORED PROCEDURES
-- ============================================

/*
Good use cases for procedures:
  ✅ Complex multi-step transactions (transfer, order placement)
  ✅ Batch operations (monthly interest calculation, data cleanup)
  ✅ Encapsulate business rules that MUST run at DB level
  ✅ Legacy system integration (some systems call via CALL)
  ✅ When you need COMMIT/ROLLBACK control (MySQL)

Avoid procedures when:
  ❌ Business logic belongs in the application layer
  ❌ Logic needs to be version-controlled cleanly (procedures are harder)
  ❌ Logic changes frequently (deploy procedure = DB migration, not code deploy)
  ❌ You need to test with mocks (procedures are hard to unit test)

When to use functions:
  ✅ Computed columns: calculate_tax(price, country)
  ✅ Reusable expressions in WHERE, SELECT, ORDER BY
  ✅ Text transformations: slugify(), format_phone()
  ✅ Business calculations: discount_rate(customer_tier)
  ✅ PgSQL: table-returning functions (alternative to views)

2024 best practice:
  - Keep most logic in application code
  - Use triggers for automatic side effects (auditing, denormalization)
  - Use functions for pure computations and generated columns
  - Use procedures only when truly necessary (complex atomic operations)
*/
```


**PostgreSQL transaction ownership.** A block with an EXCEPTION handler uses a subtransaction, so ending a transaction inside that block is prohibited. A procedure called inside an explicit transaction also cannot end it. Let the caller commit when all steps succeed and roll back on error. The example above verifies a failure after the balance updates. Retry a serialization failure or deadlock from a fresh transaction. For API retries, persist a unique transfer operation ID in the same transaction. [PostgreSQL transaction management](https://www.postgresql.org/docs/current/plpgsql-transactions.html) · [CALL](https://www.postgresql.org/docs/current/sql-call.html)

---

## 🔍 Why This Works (3 lines max)
Stored procedures encapsulate multi-step logic at the database level, participate in atomic transactions owned by the caller or an eligible procedure, and can output multiple values via OUT parameters — ideal for complex financial transactions. Functions can return scalar values or sets of rows, can be embedded in SQL expressions, and when marked IMMUTABLE give the optimizer a hint to cache or inline them. Functions often serve query expressions. Procedures suit explicit multi-step operations. PostgreSQL VOLATILE functions can also write data.
हिंदी: Procedure = multi-step transaction + error handling + COMMIT/ROLLBACK। Function = pure computation, SELECT में embed होती है। Business logic application layer में रखो, DB procedures minimally use करो।

---

## ⚡ Alternative Solution

```sql
-- PgSQL: Table-valued function (returns a set of rows — like a parameterized view):
CREATE OR REPLACE FUNCTION get_user_orders(p_user_id INT, p_status VARCHAR DEFAULT NULL)
RETURNS TABLE(id INT, amount DECIMAL, status VARCHAR, created_at TIMESTAMPTZ)
LANGUAGE sql
STABLE  -- reads DB but doesn't modify; result can change per transaction
AS $$
  SELECT id, amount, status, created_at
  FROM orders
  WHERE user_id = p_user_id
    AND (p_status IS NULL OR status = p_status)
  ORDER BY created_at DESC;
$$;

-- Use like a table:
SELECT * FROM get_user_orders(42, 'completed');
SELECT * FROM get_user_orders(42) WHERE amount > 100;
-- Can JOIN with other tables!
SELECT u.name, o.amount FROM users u, get_user_orders(u.id) o WHERE o.status = 'pending';
```

---

## ⚠️ Common Mistake

```sql
-- ❌ Wrong: Using function for operations with side effects in MySQL
-- MySQL functions used in SELECT cannot modify data (strict DETERMINISTIC/NO SQL rules)
-- ✅ Move INSERT/UPDATE logic to a procedure, call it separately

-- ❌ Wrong: DETERMINISTIC keyword when function isn't actually deterministic
CREATE FUNCTION get_current_price(product_id INT)
RETURNS DECIMAL DETERMINISTIC  -- ← WRONG! price changes in DB!
BEGIN
  SELECT price FROM products WHERE id = product_id;
END;
-- DETERMINISTIC = optimizer may cache result and not re-execute
-- ✅ Don't mark as DETERMINISTIC if the result depends on DB state that can change

-- ❌ Wrong: Too much business logic in stored procedures
-- Procedures in DB = hard to test, hard to version, tightly coupled to DB engine
-- ✅ Keep procedures for: atomic transactions, batch jobs, triggers
-- Move business logic to application layer (Node.js / Python / Go)

-- ❌ Wrong: PgSQL function without SECURITY DEFINER when needed for RLS bypass
-- By default function runs with CALLER's privileges
-- For admin functions that need to bypass RLS:
CREATE FUNCTION admin_get_all_orders()
RETURNS SETOF orders
LANGUAGE sql SECURITY DEFINER  -- runs with function OWNER's privileges (bypasses RLS)
AS $$ SELECT * FROM orders; $$;
```

---

## 🎯 Interview Tip (1 line)
Say: "I use stored procedures for complex atomic operations that need explicit transaction control — like financial transfers where I need to lock rows, validate, commit or rollback in one atomic unit. Functions are for pure computations used inline in SQL: `calculate_age(birth_date)` in SELECT, `slugify(title)` for generated columns. In general I keep business logic in the application layer and limit procedures to truly DB-specific concerns."

---

## 🔗 Related Questions
→ Q129 (deadlock) | Q121 (isolation levels) | Q225 (ACID) | Q196 (row-level security)

## PostgreSQL follow-up interview questions

**Q. Can a procedure call COMMIT or ROLLBACK?**

**A.** Transaction control is permitted in eligible top-level CALL/DO chains. A call inside an explicit transaction cannot terminate it. A PL/pgSQL block with an exception handler uses a subtransaction. Use the application's transaction boundary for this transfer.

**Q. How do you prevent two simultaneous transfers from corrupting the balance?**

**A.** Acquire locks on the affected account rows in a consistent order, check balances after locking, update both and record the audit row inside one transaction. Re-run an aborted transaction when its SQLSTATE indicates a supported transient conflict. A stable idempotency operation key handles ambiguous client retries.

**Q. How do you call this procedure from a Python/FastAPI service using psycopg?**

**A.** Use a connected database session with the procedure deployed, bind parameters, and let the transaction context commit or roll back.

```python
def transfer(db, source_id: int, target_id: int, amount):
    with db.transaction():
        return db.execute(
            "CALL transfer_money(%s, %s, %s, NULL)",
            (source_id, target_id, amount),
        ).fetchone()
```

A connection pool owns connection acquisition and release. Authenticate and authorize both resources in the service. SQL errors that escape the transaction cause rollback, then the API maps known error classes to a controlled response. Use Decimal for the amount and add an idempotency ledger in the production design.

**Q. What if the procedure finishes but the HTTP response is lost?**

**A.** A fresh retry with a new operation ID can execute again. Persist a scoped operation ID and result in the same database transaction, and return the recorded result for an identical retry.

**हिंदी में।** CALL की transaction ownership साफ़ रखें। Row locks सही order में लें, errors बाहर propagate करें और HTTP retry में वही operation ID उपयोग करें।
