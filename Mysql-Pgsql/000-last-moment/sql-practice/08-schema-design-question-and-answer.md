# Schema Design Q&A

## Important scenario Q&A

**Q. An order must keep prices as charged even after the catalog changes. Where does the amount belong?**

**A.** Store charged price and currency as order-line snapshots while retaining a product reference. Verify reports remain stable after a catalog edit.

## [Q141. 1NF, 2NF, 3NF — Real Example Each](../../sql-practice/08-schema-design/141-1nf-2nf-3nf-real-example-each.md)

**Q.**

Take one messy e-commerce table and normalize it step by step to 1NF, 2NF and 3NF. For each normal form, state the rule, the anomaly it removes, and show the final schema with a query that proves it works.

**A.**

```sql
-- ============================================
-- SETUP: the messy starting table (violates everything)
-- ============================================

CREATE TABLE orders_flat (
  order_id      INT,
  customer_name VARCHAR(50),
  phones        VARCHAR(100),      -- '98450,98451'  -> NOT atomic (1NF violation)
  product_id    INT,
  product_name  VARCHAR(50),       -- depends only on product_id, not on (order_id, product_id)  (2NF violation)
  unit_price    DECIMAL(10,2),     -- same
  quantity      INT                -- depends on the WHOLE key (order_id, product_id): fine
);
-- Customer city would be derived from pincode: pincode -> city  (3NF violation, shown below)

INSERT INTO orders_flat VALUES
  (100, 'Asha', '98450,98451', 10, 'Keyboard', 1000.00, 1),
  (100, 'Asha', '98450,98451', 11, 'Mouse',     500.00, 2),
  (101, 'Ravi', '98111',       10, 'Keyboard', 1000.00, 3);

-- Update anomaly: price change touches one row, leaves the other stale
UPDATE orders_flat SET unit_price = 1100.00 WHERE product_id = 10 AND order_id = 100;
SELECT product_id, unit_price, order_id FROM orders_flat WHERE product_id = 10 ORDER BY order_id;
-- product_id | unit_price | order_id
-- 10         | 1100.00    | 100
-- 10         | 1000.00    | 101       <- same product, two prices = inconsistent (real output)

-- ============================================
-- SOLUTION: normalized schema (1NF -> 2NF -> 3NF)
-- ============================================

-- 1NF: phones split into rows (customer_phones(customer_id, phone)) - one value per cell
-- 2NF: product attributes moved to products (key = product_id alone)
-- 3NF: city moved to pincodes because pincode -> city (transitive dependency)

CREATE TABLE pincodes (
  pincode VARCHAR(10) PRIMARY KEY,
  city    VARCHAR(50)
);
CREATE TABLE customers (
  customer_id   INT PRIMARY KEY,
  customer_name VARCHAR(50),
  pincode       VARCHAR(10),
  FOREIGN KEY (pincode) REFERENCES pincodes(pincode)
);
CREATE TABLE products (
  product_id   INT PRIMARY KEY,
  product_name VARCHAR(50),
  unit_price   DECIMAL(10,2)           -- PgSQL: NUMERIC(10,2)
);
CREATE TABLE orders (
  order_id    INT PRIMARY KEY,
  customer_id INT NOT NULL,
  order_date  DATE,
  FOREIGN KEY (customer_id) REFERENCES customers(customer_id)
);
CREATE TABLE order_items (
  order_id   INT,
  product_id INT,
  quantity   INT,
  PRIMARY KEY (order_id, product_id),  -- composite key; every column depends on ALL of it
  FOREIGN KEY (order_id)   REFERENCES orders(order_id),
  FOREIGN KEY (product_id) REFERENCES products(product_id)
);

INSERT INTO pincodes VALUES ('560001','Bengaluru'), ('110001','Delhi');
INSERT INTO customers VALUES (1,'Asha','560001'), (2,'Ravi','110001');
INSERT INTO products VALUES (10,'Keyboard',1000.00), (11,'Mouse',500.00);
INSERT INTO orders VALUES (100,1,'2024-05-01'), (101,2,'2024-05-02');
INSERT INTO order_items VALUES (100,10,1), (100,11,2), (101,10,3);

SELECT o.order_id, c.customer_name, p.product_name, oi.quantity,
       p.unit_price * oi.quantity AS line_total
FROM orders o
JOIN customers c    ON c.customer_id = o.customer_id
JOIN order_items oi ON oi.order_id   = o.order_id
JOIN products p     ON p.product_id  = oi.product_id
ORDER BY o.order_id, p.product_id;

-- ============================================
-- EXPECTED OUTPUT (identical on MySQL 9.1.0 and PGlite)
-- ============================================

-- order_id | customer_name | product_name | quantity | line_total
-- 100      | Asha          | Keyboard     | 1        | 1000.00
-- 100      | Asha          | Mouse        | 2        | 1000.00
-- 101      | Ravi          | Keyboard     | 3        | 3000.00

UPDATE products SET unit_price = 1100.00 WHERE product_id = 10;   -- ONE row changed, no anomaly
-- city lookup:  customers JOIN pincodes -> Asha/560001/Bengaluru, Ravi/110001/Delhi
```

Each fact is stored exactly once: price in products, city in pincodes, phone as its own row, so updates, inserts and deletes cannot create contradictions. The JOIN reassembles the original wide view when needed.
हिंदी: हर fact सिर्फ एक जगह store होता है, इसलिए update/insert/delete anomalies नहीं बनतीं; JOIN से पुराना wide view वापस मिल जाता है।

## [Q142. When to Denormalize — Real Scenario](../../sql-practice/08-schema-design/142-when-to-denormalize-real-scenario.md)

**Q.**

A blog listing page shows every post with its comment count, and it is hit thousands of times a second. `COUNT(*)` over comments per request is too slow. When is it right to denormalize, how do you store the redundant value, and how do you keep it from drifting?

**A.**

```sql
-- ============================================
-- SETUP (run this first)
-- ============================================

CREATE TABLE posts (
  post_id       INT PRIMARY KEY,
  title         VARCHAR(100),
  comment_count INT NOT NULL DEFAULT 0      -- <- the denormalized (redundant) column
);

CREATE TABLE comments (
  comment_id INT PRIMARY KEY,
  post_id    INT NOT NULL,
  body       VARCHAR(200),
  FOREIGN KEY (post_id) REFERENCES posts(post_id)
);

INSERT INTO posts (post_id, title) VALUES (1, 'Intro to MVCC'), (2, 'Indexing 101');
INSERT INTO comments VALUES (1, 1, 'Nice'), (2, 1, 'Thanks'), (3, 2, 'Great');

-- ============================================
-- SOLUTION
-- ============================================

-- Step 1: backfill the counter from the source of truth
UPDATE posts p
SET comment_count = (SELECT COUNT(*) FROM comments c WHERE c.post_id = p.post_id);

-- Step 2: read path is now a plain column read (no join, no GROUP BY)
--   SELECT post_id, title, comment_count FROM posts ORDER BY post_id;

-- Step 3: write path keeps it in sync INSIDE the same transaction
--   BEGIN;
--   INSERT INTO comments VALUES (4, 2, 'Question');
--   UPDATE posts SET comment_count = comment_count + 1 WHERE post_id = 2;
--   COMMIT;

-- Step 4: audit query - compare cache vs truth
SELECT p.post_id, p.title,
       COUNT(c.comment_id) AS live_count,
       p.comment_count     AS cached_count
FROM posts p
LEFT JOIN comments c ON c.post_id = p.post_id
GROUP BY p.post_id, p.title, p.comment_count
ORDER BY p.post_id;

-- ============================================
-- EXPECTED OUTPUT (real; same on MySQL 9.1.0 and PGlite)
-- ============================================

-- post_id | title         | live_count | cached_count
-- 1       | Intro to MVCC | 2          | 2
-- 2       | Indexing 101  | 1          | 1

-- Now simulate DRIFT: a code path inserts a comment but forgets the counter
INSERT INTO comments VALUES (4, 2, 'Question');
UPDATE posts SET comment_count = comment_count + 1 WHERE post_id = 2;     -- correct path
INSERT INTO comments VALUES (5, 2, 'Sneaky insert, forgot counter');      -- buggy path

SELECT p.post_id, COUNT(c.comment_id) AS live_count, p.comment_count AS cached_count
FROM posts p LEFT JOIN comments c ON c.post_id = p.post_id
GROUP BY p.post_id, p.comment_count
HAVING COUNT(c.comment_id) <> p.comment_count;       -- find drifted rows
-- post_id | live_count | cached_count
-- 2       | 3          | 2                <- drift detected

-- Repair (run as a periodic reconciliation job):
UPDATE posts p
SET comment_count = (SELECT COUNT(*) FROM comments c WHERE c.post_id = p.post_id);
-- post 1 -> 2, post 2 -> 3
```

The counter turns an O(comments) aggregate into an O(1) column read, and the audit/repair query keeps the redundant copy honest against the source of truth. Updating it in the same transaction as the insert prevents partial updates.
हिंदी: Counter से O(1) read मिलता है; audit/repair query source of truth से मिलान करके drift ठीक करती है, और same transaction में update होने से अधूरा update नहीं होता।

## [Q143. Many-to-Many Relationship Design](../../sql-practice/08-schema-design/143-many-to-many-relationship-design.md)

**Q.**

Students enroll in many courses and a course has many students. Design the tables with a junction (bridge) table, prevent duplicate enrollments, store attributes of the relationship (grade, date), and write the common queries (list pairs, count per course, students with no course).

**A.**

```sql
-- ============================================
-- SETUP (run this first)
-- ============================================

CREATE TABLE students (
  student_id   INT PRIMARY KEY,
  student_name VARCHAR(50) NOT NULL
);

CREATE TABLE courses (
  course_id    INT PRIMARY KEY,
  course_title VARCHAR(80) NOT NULL
);

CREATE TABLE enrollments (
  student_id  INT NOT NULL,
  course_id   INT NOT NULL,
  enrolled_on DATE NOT NULL,
  grade       VARCHAR(2),                       -- NULL until graded
  PRIMARY KEY (student_id, course_id),          -- also prevents duplicate enrollment
  FOREIGN KEY (student_id) REFERENCES students(student_id) ON DELETE CASCADE,
  FOREIGN KEY (course_id)  REFERENCES courses(course_id)   ON DELETE CASCADE
);

-- Reverse-direction index: PK covers "courses of a student"; this covers "students of a course"
CREATE INDEX idx_enrollments_course ON enrollments (course_id, student_id);

INSERT INTO students VALUES (1,'Asha'), (2,'Ravi'), (3,'Meera');
INSERT INTO courses  VALUES (10,'Databases'), (11,'Networks'), (12,'Compilers');
INSERT INTO enrollments VALUES
  (1, 10, '2024-01-10', 'A'),
  (1, 11, '2024-01-11', NULL),
  (2, 10, '2024-01-12', 'B');

-- ============================================
-- SOLUTION
-- ============================================

-- Query 1: all pairs with relationship attributes
SELECT s.student_name, c.course_title, e.grade
FROM enrollments e
JOIN students s ON s.student_id = e.student_id
JOIN courses  c ON c.course_id  = e.course_id
ORDER BY s.student_name, c.course_title;

-- Query 2: enrolment count per course, including empty courses (LEFT JOIN from courses)
SELECT c.course_title, COUNT(e.student_id) AS enrolled
FROM courses c
LEFT JOIN enrollments e ON e.course_id = c.course_id
GROUP BY c.course_id, c.course_title
ORDER BY c.course_id;

-- Query 3: students with no enrollment
SELECT s.student_name
FROM students s
WHERE NOT EXISTS (SELECT 1 FROM enrollments e WHERE e.student_id = s.student_id);

-- ============================================
-- EXPECTED OUTPUT (real; same on MySQL 9.1.0 and PGlite)
-- ============================================

-- Query 1:
-- student_name | course_title | grade
-- Asha         | Databases    | A
-- Asha         | Networks     | NULL
-- Ravi         | Databases    | B
--
-- Query 2:
-- course_title | enrolled
-- Databases    | 2
-- Networks     | 1
-- Compilers    | 0
--
-- Query 3:
-- student_name
-- Meera

-- Duplicate enrollment is rejected by the composite PK:
INSERT INTO enrollments VALUES (1, 10, '2024-02-01', NULL);
-- MySQL: ERROR 1062 (23000): Duplicate entry '1-10' for key 'enrollments.PRIMARY'
-- PgSQL: ERROR: duplicate key value violates unique constraint "enrollments_pkey"
```

The composite primary key guarantees one row per (student, course) pair and gives an index for lookups by student; the second index serves lookups by course. Foreign keys keep both sides valid and ON DELETE CASCADE cleans up the junction rows.
हिंदी: Composite PK हर जोड़ी को unique रखता है और student से lookup को index देता है; दूसरा index course से lookup तेज़ करता है।

## [Q144. Polymorphic Association — 3 Patterns](../../sql-practice/08-schema-design/144-polymorphic-association-3-patterns.md)

**Q.**

Comments can belong to a post OR a video (more types later). Design the schema in three ways: generic type+id columns, one nullable FK per parent type, and a shared supertype table. Compare integrity guarantees and query cost.

**A.**

```sql
-- ============================================
-- SETUP (shared parents)
-- ============================================

CREATE TABLE posts  (post_id  INT PRIMARY KEY, title VARCHAR(100));
CREATE TABLE videos (video_id INT PRIMARY KEY, title VARCHAR(100));
INSERT INTO posts  VALUES (1,'Intro to MVCC'), (2,'Indexing 101');
INSERT INTO videos VALUES (1,'Locking explained');

-- ============================================
-- PATTERN 1: generic type + id ("Rails-style")  - NO foreign key possible
-- ============================================

CREATE TABLE comments_generic (
  comment_id       INT PRIMARY KEY,
  commentable_type VARCHAR(20) NOT NULL,     -- 'post' | 'video'
  commentable_id   INT NOT NULL,
  body             VARCHAR(200)
);
INSERT INTO comments_generic VALUES
  (1,'post',1,'Nice post'),
  (2,'video',1,'Great video'),
  (3,'post',99,'Orphan - post 99 does not exist');   -- the DB happily accepts this!

-- Find orphans (you must police integrity yourself):
SELECT c.comment_id, c.commentable_type, c.body
FROM comments_generic c
LEFT JOIN posts  p ON c.commentable_type = 'post'  AND p.post_id  = c.commentable_id
LEFT JOIN videos v ON c.commentable_type = 'video' AND v.video_id = c.commentable_id
WHERE p.post_id IS NULL AND v.video_id IS NULL;
-- comment_id | commentable_type | body
-- 3          | post             | Orphan - post 99 does not exist      (real output)

-- ============================================
-- PATTERN 2: one nullable FK per parent + CHECK "exactly one"
-- ============================================

CREATE TABLE comments_fk (
  comment_id INT PRIMARY KEY,
  post_id    INT NULL,
  video_id   INT NULL,
  body       VARCHAR(200),
  FOREIGN KEY (post_id)  REFERENCES posts(post_id),
  FOREIGN KEY (video_id) REFERENCES videos(video_id),
  CONSTRAINT chk_one_parent CHECK (
    (post_id IS NOT NULL AND video_id IS NULL) OR
    (post_id IS NULL AND video_id IS NOT NULL)
  )
);
INSERT INTO comments_fk VALUES (1,1,NULL,'Nice post'), (2,NULL,1,'Great video');
INSERT INTO comments_fk VALUES (3,1,1,'Both parents');
-- MySQL: ERROR 3819 (HY000): Check constraint 'chk_one_parent' is violated.
-- PgSQL: ERROR: new row for relation "comments_fk" violates check constraint "chk_one_parent"

-- ============================================
-- PATTERN 3: supertype table (class-table inheritance)
-- ============================================

CREATE TABLE commentables (commentable_id INT PRIMARY KEY, kind VARCHAR(10) NOT NULL);
CREATE TABLE posts2  (post_id  INT PRIMARY KEY, title VARCHAR(100),
                      FOREIGN KEY (post_id)  REFERENCES commentables(commentable_id));
CREATE TABLE videos2 (video_id INT PRIMARY KEY, title VARCHAR(100),
                      FOREIGN KEY (video_id) REFERENCES commentables(commentable_id));
CREATE TABLE comments_super (
  comment_id     INT PRIMARY KEY,
  commentable_id INT NOT NULL,
  body           VARCHAR(200),
  FOREIGN KEY (commentable_id) REFERENCES commentables(commentable_id)
);
INSERT INTO commentables VALUES (1,'post'), (2,'post'), (3,'video');
INSERT INTO posts2  VALUES (1,'Intro to MVCC'), (2,'Indexing 101');
INSERT INTO videos2 VALUES (3,'Locking explained');
INSERT INTO comments_super VALUES (1,1,'Nice post'), (2,3,'Great video');

SELECT c.comment_id, c.body, COALESCE(p.title, v.title) AS parent_title
FROM comments_super c
LEFT JOIN posts2  p ON p.post_id  = c.commentable_id
LEFT JOIN videos2 v ON v.video_id = c.commentable_id
ORDER BY c.comment_id;

-- ============================================
-- EXPECTED OUTPUT (real; same on MySQL 9.1.0 and PGlite)
-- ============================================

-- comment_id | body        | parent_title
-- 1          | Nice post   | Intro to MVCC
-- 2          | Great video | Locking explained

INSERT INTO comments_super VALUES (3, 99, 'Orphan');
-- MySQL: ERROR 1452 (23000): Cannot add or update a child row: a foreign key constraint fails ...
-- PgSQL: ERROR: insert or update on table "comments_super" violates foreign key constraint "comments_super_commentable_id_fkey"
```

Foreign keys can only reference one table, so integrity needs either one FK per parent (pattern 2) or a single common parent table (pattern 3); pattern 1 gives that up for flexibility. The CHECK in pattern 2 stops a comment from having two parents.
हिंदी: FK सिर्फ एक table को reference कर सकती है, इसलिए integrity के लिए हर parent का FK (pattern 2) या साझा supertype table (pattern 3) चाहिए।

## [Q145. Soft Delete — Design + Query Implications](../../sql-practice/08-schema-design/145-soft-delete-design-query-implications.md)

**Q.**

Instead of physically deleting users, mark them deleted with a `deleted_at` timestamp. What breaks (unique constraints, queries, foreign keys, indexes), and how do you fix each in MySQL and PostgreSQL?

**A.**

```sql
-- ============================================
-- SETUP (MySQL)
-- ============================================

CREATE TABLE users (
  user_id    INT PRIMARY KEY AUTO_INCREMENT,
  email      VARCHAR(100) NOT NULL,
  full_name  VARCHAR(80),
  deleted_at TIMESTAMP NULL DEFAULT NULL,       -- NULL = alive
  UNIQUE KEY uq_users_email (email)             -- the naive version
);

INSERT INTO users (email, full_name) VALUES
  ('asha@example.com', 'Asha'),
  ('ravi@example.com', 'Ravi');

-- ============================================
-- SOLUTION
-- ============================================

-- Step 1: "delete" Asha
UPDATE users SET deleted_at = '2024-06-01 10:00:00' WHERE email = 'asha@example.com';

-- Step 2: every read must exclude deleted rows
SELECT user_id, email, deleted_at FROM users WHERE deleted_at IS NULL;
-- user_id | email            | deleted_at
-- 2       | ravi@example.com | NULL

-- Step 3: Asha signs up again with the same email -> naive UNIQUE blocks it
INSERT INTO users (email, full_name) VALUES ('asha@example.com', 'Asha again');
-- MySQL: ERROR 1062 (23000): Duplicate entry 'asha@example.com' for key 'users.uq_users_email'

-- Step 4 (MySQL fix): unique only among ALIVE rows via a generated column.
-- MySQL has no partial indexes, but UNIQUE ignores NULLs, so expose email only when alive:
ALTER TABLE users DROP INDEX uq_users_email;
ALTER TABLE users
  ADD COLUMN active_email VARCHAR(100)
    GENERATED ALWAYS AS (CASE WHEN deleted_at IS NULL THEN email END) VIRTUAL,
  ADD UNIQUE KEY uq_users_active_email (active_email);

INSERT INTO users (email, full_name) VALUES ('asha@example.com', 'Asha again');   -- OK now
INSERT INTO users (email, full_name) VALUES ('asha@example.com', 'Asha third');
-- ERROR 1062 (23000): Duplicate entry 'asha@example.com' for key 'users.uq_users_active_email'

-- Step 5: hide the filter in a view so nobody forgets it
CREATE VIEW active_users AS
  SELECT user_id, email, full_name FROM users WHERE deleted_at IS NULL;
SELECT * FROM active_users ORDER BY user_id;

-- ============================================
-- EXPECTED OUTPUT (real MySQL 9.1.0)
-- ============================================

-- user_id | email            | full_name
-- 2       | ravi@example.com | Ravi
-- 4       | asha@example.com | Asha again      <- id 4, not 3: the failed INSERT burned id 3 (AUTO_INCREMENT gaps are normal)
--
-- SELECT COUNT(*) AS all_rows, SUM(deleted_at IS NULL) AS active_rows FROM users;
-- all_rows | active_rows
-- 3        | 2

-- ============================================
-- PostgreSQL: partial unique index (the clean way)
-- ============================================

CREATE TABLE users (
  user_id    SERIAL PRIMARY KEY,
  email      VARCHAR(100) NOT NULL,
  full_name  VARCHAR(80),
  deleted_at TIMESTAMPTZ NULL
);
CREATE UNIQUE INDEX uq_users_active_email ON users (email) WHERE deleted_at IS NULL;
-- same inserts/updates as above ->
-- re-signup after soft delete: OK ; second alive duplicate:
--   ERROR: duplicate key value violates unique constraint "uq_users_active_email"
-- active_users view returns: (2 Ravi) and (3 Asha again); all_rows = 3, active_rows = 2  (real PGlite)
```

Uniqueness is enforced only on the "alive" subset: PgSQL does it with a partial index, MySQL by making the indexed value NULL for deleted rows (UNIQUE allows many NULLs). A view or default filter centralizes the `deleted_at IS NULL` rule.
हिंदी: Uniqueness सिर्फ "alive" rows पर लागू होती है: PgSQL में partial index से, MySQL में deleted rows के लिए NULL वाला generated column से।

## [Q146. Audit Log Table Design](../../sql-practice/08-schema-design/146-audit-log-table-design.md)

**Q.**

Design an audit log that records who changed what and when for the `products` table (INSERT, UPDATE, DELETE) with before/after values, then query the history of one row. Show how the "who" gets from the application into the database.

**A.**

```sql
-- ============================================
-- SETUP (MySQL)
-- ============================================

CREATE TABLE products (
  product_id INT PRIMARY KEY,
  name       VARCHAR(80),
  price      DECIMAL(10,2)
);

CREATE TABLE audit_log (
  audit_id   BIGINT PRIMARY KEY AUTO_INCREMENT,
  table_name VARCHAR(64) NOT NULL,
  row_pk     VARCHAR(64) NOT NULL,                      -- string so any key type fits
  action     ENUM('INSERT','UPDATE','DELETE') NOT NULL,
  old_data   JSON NULL,                                 -- NULL for INSERT
  new_data   JSON NULL,                                 -- NULL for DELETE
  changed_by VARCHAR(100),
  changed_at TIMESTAMP(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
  INDEX idx_audit_row (table_name, row_pk, changed_at)  -- "history of one row"
);

-- ============================================
-- SOLUTION (MySQL triggers; in the mysql client set DELIMITER //)
-- ============================================

DELIMITER //
CREATE TRIGGER trg_products_ai AFTER INSERT ON products FOR EACH ROW
BEGIN
  INSERT INTO audit_log (table_name,row_pk,action,new_data,changed_by)
  VALUES ('products', NEW.product_id, 'INSERT',
          JSON_OBJECT('name',NEW.name,'price',NEW.price),
          COALESCE(@app_user, CURRENT_USER()));        -- app sets @app_user per connection
END//
CREATE TRIGGER trg_products_au AFTER UPDATE ON products FOR EACH ROW
BEGIN
  INSERT INTO audit_log (table_name,row_pk,action,old_data,new_data,changed_by)
  VALUES ('products', NEW.product_id, 'UPDATE',
          JSON_OBJECT('name',OLD.name,'price',OLD.price),
          JSON_OBJECT('name',NEW.name,'price',NEW.price),
          COALESCE(@app_user, CURRENT_USER()));
END//
CREATE TRIGGER trg_products_ad AFTER DELETE ON products FOR EACH ROW
BEGIN
  INSERT INTO audit_log (table_name,row_pk,action,old_data,changed_by)
  VALUES ('products', OLD.product_id, 'DELETE',
          JSON_OBJECT('name',OLD.name,'price',OLD.price),
          COALESCE(@app_user, CURRENT_USER()));
END//
DELIMITER ;

SET @app_user = 'asha@example.com';
INSERT INTO products VALUES (1, 'Keyboard', 1000.00);
UPDATE products SET price = 1100.00 WHERE product_id = 1;
SET @app_user = 'ravi@example.com';
DELETE FROM products WHERE product_id = 1;

SELECT audit_id, action, old_data, new_data, changed_by
FROM audit_log WHERE table_name = 'products' AND row_pk = '1' ORDER BY audit_id;

-- ============================================
-- EXPECTED OUTPUT (real MySQL 9.1.0; changed_at omitted - varies)
-- ============================================

-- audit_id | action | old_data                               | new_data                               | changed_by
-- 1        | INSERT | NULL                                   | {"name": "Keyboard", "price": 1000.00} | asha@example.com
-- 2        | UPDATE | {"name": "Keyboard", "price": 1000.00} | {"name": "Keyboard", "price": 1100.00} | asha@example.com
-- 3        | DELETE | {"name": "Keyboard", "price": 1100.00} | NULL                                   | ravi@example.com

-- Query a field inside the JSON: old vs new price of updates
SELECT JSON_EXTRACT(old_data,'$.price') AS old_price,
       JSON_EXTRACT(new_data,'$.price') AS new_price
FROM audit_log WHERE action = 'UPDATE';
-- old_price | new_price
-- 1000.00   | 1100.00
```

Row-level AFTER triggers fire inside the same transaction as the change, so the audit row commits or rolls back with it and cannot be bypassed by another code path. JSON images keep one table usable for every audited table.
हिंदी: AFTER trigger उसी transaction में चलता है, इसलिए audit row बदलाव के साथ ही commit/rollback होती है; JSON से एक ही table सब tables के लिए चलती है।

## [Q147. Multi-Tenancy — 3 Patterns (Separate DB / Schema / Shared Table)](../../sql-practice/08-schema-design/147-multi-tenancy-3-patterns.md)

**Q.**

Explain the three multi-tenancy patterns. Show schema and code for the shared-table approach with tenant isolation. How do you use PostgreSQL Row-Level Security for automatic enforcement?

**A.**

```sql
-- ============================================
-- PATTERN 1: SEPARATE DATABASE PER TENANT
-- ============================================

-- Each tenant gets their own MySQL/PgSQL database:
-- tenant_acme_db  → all Acme's tables
-- tenant_beta_db  → all Beta's tables
-- tenant_gamma_db → all Gamma's tables

-- Pros:
--   ✅ Maximum isolation (data breach can't leak cross-tenant)
--   ✅ Easy per-tenant backup and restore
--   ✅ Per-tenant customization (different schemas per customer)
--   ✅ Compliance-friendly (GDPR: "delete all user data" = drop database)
--   ✅ Performance isolation (one busy tenant doesn't affect others)

-- Cons:
--   ❌ 1000 tenants = 1000 databases (connection overhead, management nightmare)
--   ❌ Migrations must run on every database
--   ❌ Expensive (database per tenant has baseline resource cost)
--   ❌ Analytics across all tenants is hard (need federated queries)

-- Use when: enterprise SaaS with few (< 50) large tenants needing strong isolation

-- ============================================
-- PATTERN 2: SEPARATE SCHEMA PER TENANT (PostgreSQL)
-- ============================================

-- One database, one schema per tenant:
CREATE SCHEMA tenant_acme;
CREATE SCHEMA tenant_beta;
CREATE SCHEMA tenant_gamma;

-- Each schema has same tables:
CREATE TABLE tenant_acme.orders (id SERIAL PRIMARY KEY, user_id INT, amount DECIMAL);
CREATE TABLE tenant_beta.orders (id SERIAL PRIMARY KEY, user_id INT, amount DECIMAL);

-- Route queries via search_path:
SET search_path TO tenant_acme;     -- ← all queries now hit tenant_acme schema
SELECT * FROM orders;               -- → queries tenant_acme.orders!

-- Node.js: Set search_path per connection:
-- await client.query(`SET search_path TO ${tenantSchema}`);
-- await client.query('SELECT * FROM orders');  -- hits correct schema

-- Pros:
--   ✅ Good isolation (queries can't accidentally cross schemas)
--   ✅ Easier to manage than separate databases (1 DB, N schemas)
--   ✅ Shared connection pool (PgBouncer works well here)
--   ✅ PostgreSQL-native, good tooling support

-- Cons:
--   ❌ 10,000 tenants = 10,000 schemas (schema metadata can bloat)
--   ❌ Migrations still run per-schema (use migration tools that support this)
--   ❌ MySQL doesn't have separate schema isolation (schema ≈ database in MySQL)

-- Use when: mid-range (50-10,000 tenants), PgSQL, need schema isolation

-- ============================================
-- PATTERN 3: SHARED TABLES WITH TENANT_ID (Most Common)
-- ============================================

-- All tenants share the same tables, tenant_id column separates them:

CREATE TABLE tenants (
  id         INT PRIMARY KEY AUTO_INCREMENT,
  name       VARCHAR(200) NOT NULL,
  subdomain  VARCHAR(100) UNIQUE NOT NULL,
  plan       VARCHAR(20) DEFAULT 'starter',
  created_at DATETIME DEFAULT NOW()
);

CREATE TABLE users (
  id         INT PRIMARY KEY AUTO_INCREMENT,
  tenant_id  INT NOT NULL,         -- ← every table has tenant_id!
  email      VARCHAR(255) NOT NULL,
  name       VARCHAR(200),
  role       VARCHAR(50) DEFAULT 'member',
  FOREIGN KEY (tenant_id) REFERENCES tenants(id),
  UNIQUE (tenant_id, email)        -- email unique per tenant (not globally)
);

CREATE TABLE orders (
  id         BIGINT PRIMARY KEY AUTO_INCREMENT,
  tenant_id  INT NOT NULL,         -- ← every table has tenant_id!
  user_id    INT NOT NULL,
  amount     DECIMAL(10,2),
  status     VARCHAR(20),
  created_at DATETIME DEFAULT NOW(),
  FOREIGN KEY (tenant_id) REFERENCES tenants(id),
  FOREIGN KEY (user_id) REFERENCES users(id)
);

-- CRITICAL: Every index must include tenant_id as LEFTMOST column!
CREATE INDEX idx_users_tenant ON users(tenant_id, email);
CREATE INDEX idx_orders_tenant_user ON orders(tenant_id, user_id);
CREATE INDEX idx_orders_tenant_status ON orders(tenant_id, status, created_at DESC);

-- ← tenant_id first = queries always filter to one tenant's data first!
-- Without: index scan across ALL tenants → data leakage risk + slow

-- ============================================
-- APPLICATION-LAYER ENFORCEMENT (Node.js)
-- ============================================

/*
// Middleware: attach tenant to every request
app.use(async (req, res, next) => {
  const subdomain = req.hostname.split('.')[0];  // e.g., 'acme' from acme.app.com
  const tenant = await Tenant.findOne({ where: { subdomain } });
  if (!tenant) return res.status(404).json({ error: 'Tenant not found' });
  req.tenantId = tenant.id;
  next();
});

// Repository layer: ALWAYS filter by tenantId
class OrderRepository {
  constructor(tenantId) {
    this.tenantId = tenantId;
  }

  async findAll(filters = {}) {
    return db.query(
      'SELECT * FROM orders WHERE tenant_id = ? AND status = ?',
      [this.tenantId, filters.status]  // tenant_id always first!
    );
  }

  async findById(orderId) {
    const [rows] = await db.query(
      'SELECT * FROM orders WHERE tenant_id = ? AND id = ?',
      [this.tenantId, orderId]          // ← both tenant_id AND id!
    );
    // Without tenant_id check: tenant B could access tenant A's orders by guessing IDs!
    return rows[0] || null;
  }
}

// Usage:
const repo = new OrderRepository(req.tenantId);
const orders = await repo.findAll({ status: 'pending' });
*/

-- ============================================
-- POSTGRESQL ROW-LEVEL SECURITY (AUTOMATIC ENFORCEMENT)
-- ============================================

-- Enable RLS on the table:
ALTER TABLE orders ENABLE ROW LEVEL SECURITY;
ALTER TABLE users ENABLE ROW LEVEL SECURITY;

-- Create policy: users can only see rows where tenant_id matches their session variable
CREATE POLICY tenant_isolation ON orders
  USING (tenant_id = current_setting('app.current_tenant_id')::int);
-- ← Every SELECT/UPDATE/DELETE on orders automatically has this WHERE condition appended!

CREATE POLICY tenant_isolation ON users
  USING (tenant_id = current_setting('app.current_tenant_id')::int);

-- Set the tenant context before queries:
-- In Node.js, at request start:
-- await client.query("SET app.current_tenant_id = $1", [tenantId]);
-- Now ALL queries on orders/users are automatically scoped!

-- Even if developer forgets tenant_id in query:
SELECT * FROM orders WHERE status = 'pending';
-- PgSQL automatically rewrites to:
-- SELECT * FROM orders WHERE status = 'pending' AND tenant_id = 42
-- (where 42 = app.current_tenant_id session variable)

-- ← RLS = defense in depth: even buggy code can't accidentally leak cross-tenant data!

-- Force RLS even for table owner (important!):
ALTER TABLE orders FORCE ROW LEVEL SECURITY;
-- Without FORCE: table owner bypasses RLS (dangerous!)

-- Separate read and write policies:
CREATE POLICY tenant_read ON orders FOR SELECT
  USING (tenant_id = current_setting('app.current_tenant_id')::int);

CREATE POLICY tenant_write ON orders FOR INSERT
  WITH CHECK (tenant_id = current_setting('app.current_tenant_id')::int);
-- ← Prevents INSERT with wrong tenant_id too!

-- ============================================
-- MYSQL EQUIVALENT (No RLS — must use views)
-- ============================================

-- MySQL has no RLS — use views as a workaround:
CREATE VIEW v_orders AS
  SELECT * FROM orders WHERE tenant_id = @current_tenant_id;
-- SET @current_tenant_id = 42; SELECT * FROM v_orders;
-- Weak: variable must be set manually, can be bypassed by querying the base table

-- Better MySQL approach: enforce at application layer (repository pattern above)
-- and use a static analysis tool to check all queries have tenant_id filter

-- ============================================
-- COMPARISON TABLE
-- ============================================

/*
Pattern           | Isolation | Cost    | Tenants | Best For
──────────────────┼───────────┼─────────┼─────────┼──────────────────────────
Separate DB       | ⭐⭐⭐⭐⭐ | $$$     | < 50    | Enterprise, compliance
Separate Schema   | ⭐⭐⭐⭐   | $$      | 50-10K  | Mid-range PgSQL SaaS
Shared Table+RLS  | ⭐⭐⭐     | $       | 10K+    | High-scale B2B/B2C SaaS
Shared Table only | ⭐⭐       | $       | 10K+    | Small apps (careful!)
*/
```

Shared-table multi-tenancy is cheapest but puts all trust in application code to filter by tenant_id — one missing WHERE clause leaks another tenant's data. PgSQL RLS turns this into a database-enforced constraint: the session variable approach sets context once per request, and RLS appends the tenant filter to every query automatically. Putting tenant_id as the leftmost column in every index ensures queries don't scan across all tenants' data.
हिंदी: Shared table = cheapest लेकिन tenant_id filter हर query में जरूरी। PgSQL RLS = database level enforcement, code bug से data leak नहीं। tenant_id leftmost index = one tenant का data scan।

## [Q148. Time-Series Data Schema Design](../../sql-practice/08-schema-design/148-time-series-data-schema-design.md)

**Q.**

Design a table for IoT sensor readings (millions of rows per day). Queries are mostly "last N hours for sensor X" and "hourly average per sensor". Show the primary key choice, a roll-up table for dashboards, and how to keep the table from growing forever.

**A.**

```sql
-- ============================================
-- SETUP (MySQL)
-- ============================================

CREATE TABLE sensor_readings (
  sensor_id   INT NOT NULL,
  recorded_at TIMESTAMP NOT NULL,
  temperature DECIMAL(5,2),
  PRIMARY KEY (sensor_id, recorded_at)   -- InnoDB clusters rows by PK: one sensor's readings sit together, in time order
);

INSERT INTO sensor_readings VALUES
  (1,'2024-05-01 10:00:00',21.5),(1,'2024-05-01 10:30:00',22.0),(1,'2024-05-01 11:10:00',23.5),
  (2,'2024-05-01 10:05:00',19.0),(2,'2024-05-01 11:45:00',20.5),(1,'2024-05-02 09:00:00',20.0);

-- ============================================
-- SOLUTION
-- ============================================

-- Step 1: Raw table above (narrow row, no surrogate id, no secondary index)
-- Step 2: Roll-up table for dashboards (1 row per sensor per hour)

CREATE TABLE sensor_readings_hourly (
  sensor_id    INT NOT NULL,
  bucket_start DATETIME NOT NULL,
  avg_temp     DECIMAL(5,2),
  min_temp     DECIMAL(5,2),
  max_temp     DECIMAL(5,2),
  sample_cnt   INT,
  PRIMARY KEY (sensor_id, bucket_start)
);

-- Step 3: Populate (run from a scheduled job, e.g. every hour for the previous hour)
INSERT INTO sensor_readings_hourly
SELECT sensor_id,
       DATE_FORMAT(recorded_at, '%Y-%m-%d %H:00:00'),   -- hour bucket
       ROUND(AVG(temperature), 2), MIN(temperature), MAX(temperature), COUNT(*)
FROM sensor_readings
GROUP BY sensor_id, DATE_FORMAT(recorded_at, '%Y-%m-%d %H:00:00');

SELECT * FROM sensor_readings_hourly ORDER BY sensor_id, bucket_start;

-- Result:
-- sensor_id | bucket_start        | avg_temp | min_temp | max_temp | sample_cnt
-- 1         | 2024-05-01 10:00:00 | 21.75    | 21.50    | 22.00    | 2
-- 1         | 2024-05-01 11:00:00 | 23.50    | 23.50    | 23.50    | 1
-- 1         | 2024-05-02 09:00:00 | 20.00    | 20.00    | 20.00    | 1
-- 2         | 2024-05-01 10:00:00 | 19.00    | 19.00    | 19.00    | 1
-- 2         | 2024-05-01 11:00:00 | 20.50    | 20.50    | 20.50    | 1

-- Step 4: Range query on the raw table uses the PK range scan
EXPLAIN SELECT * FROM sensor_readings
WHERE sensor_id = 1 AND recorded_at >= '2024-05-01 10:00:00' AND recorded_at < '2024-05-01 11:00:00';

-- EXPLAIN (MySQL 9.1):
-- type=range | key=PRIMARY | key_len=8 | rows=2 | Extra=Using where
-- (2 rows returned: the 10:00 and 10:30 readings for sensor 1)
```

PK (sensor_id, recorded_at) turns "last hour for sensor X" into one contiguous range scan with no extra index to maintain on a write-heavy table. The roll-up table answers dashboard queries from hundreds of rows instead of millions. Retention is a partition drop (O(1)) rather than a huge DELETE.
हिंदी: PK (sensor_id, time) = एक range scan, extra index नहीं। Roll-up table dashboard fast करता है, partition drop से retention।

## [Q149. Hierarchical Data — Adjacency List vs Nested Set vs Closure Table](../../sql-practice/08-schema-design/149-hierarchical-data-adjacency-list-vs-nested-set-vs-closure-table.md)

**Q.**

Model a product category tree (Electronics > Laptops > Gaming Laptops, ...). Show the three classic designs and fetch (a) all descendants of Electronics and (b) the breadcrumb (ancestors) of Gaming Laptops with each.

**A.**

```sql
-- ============================================
-- SETUP
-- ============================================

CREATE TABLE categories (
  id        INT PRIMARY KEY,
  name      VARCHAR(50) NOT NULL,
  parent_id INT NULL,
  FOREIGN KEY (parent_id) REFERENCES categories(id)
);
INSERT INTO categories VALUES
  (1,'Electronics',NULL),(2,'Laptops',1),(3,'Phones',1),
  (4,'Gaming Laptops',2),(5,'Ultrabooks',2),(6,'Books',NULL);

-- ============================================
-- 1) ADJACENCY LIST — recursive CTE (MySQL 8.0+, all PgSQL)
-- ============================================

-- (a) all descendants of Electronics
WITH RECURSIVE subtree AS (
  SELECT id, name, parent_id, 0 AS depth FROM categories WHERE id = 1
  UNION ALL
  SELECT c.id, c.name, c.parent_id, s.depth + 1
  FROM categories c JOIN subtree s ON c.parent_id = s.id
)
SELECT id, name, depth FROM subtree ORDER BY depth, id;
-- id | name           | depth
-- 1  | Electronics    | 0
-- 2  | Laptops        | 1
-- 3  | Phones         | 1
-- 4  | Gaming Laptops | 2
-- 5  | Ultrabooks     | 2

-- (b) breadcrumb of Gaming Laptops (walk UP)
WITH RECURSIVE ancestors AS (
  SELECT id, name, parent_id FROM categories WHERE id = 4
  UNION ALL
  SELECT c.id, c.name, c.parent_id FROM categories c JOIN ancestors a ON c.id = a.parent_id
)
SELECT id, name FROM ancestors;
-- 4 Gaming Laptops | 2 Laptops | 1 Electronics

-- ============================================
-- 2) NESTED SET — subtree = lft BETWEEN parent.lft AND parent.rgt
-- ============================================

CREATE TABLE categories_ns (
  id INT PRIMARY KEY, name VARCHAR(50) NOT NULL, lft INT NOT NULL, rgt INT NOT NULL,
  INDEX (lft, rgt)
);
INSERT INTO categories_ns VALUES
  (1,'Electronics',1,10),(2,'Laptops',2,7),(4,'Gaming Laptops',3,4),
  (5,'Ultrabooks',5,6),(3,'Phones',8,9),(6,'Books',11,12);

SELECT child.id, child.name
FROM categories_ns parent
JOIN categories_ns child ON child.lft BETWEEN parent.lft AND parent.rgt
WHERE parent.id = 1 AND child.id <> parent.id ORDER BY child.lft;
-- 2 Laptops | 4 Gaming Laptops | 5 Ultrabooks | 3 Phones     (no recursion!)

SELECT a.id, a.name FROM categories_ns a
JOIN categories_ns n ON n.lft BETWEEN a.lft AND a.rgt
WHERE n.id = 4 AND a.id <> n.id ORDER BY a.lft;
-- 1 Electronics | 2 Laptops

-- ============================================
-- 3) CLOSURE TABLE — one row per (ancestor, descendant) incl. itself at depth 0
-- ============================================

CREATE TABLE category_closure (
  ancestor_id   INT NOT NULL,
  descendant_id INT NOT NULL,
  depth         INT NOT NULL,
  PRIMARY KEY (ancestor_id, descendant_id),
  INDEX (descendant_id)
);
INSERT INTO category_closure VALUES
  (1,1,0),(2,2,0),(3,3,0),(4,4,0),(5,5,0),(6,6,0),
  (1,2,1),(1,3,1),(2,4,1),(2,5,1),(1,4,2),(1,5,2);

SELECT c.id, c.name, cc.depth FROM category_closure cc
JOIN categories c ON c.id = cc.descendant_id
WHERE cc.ancestor_id = 1 AND cc.depth > 0 ORDER BY cc.depth, c.id;
-- 2 Laptops 1 | 3 Phones 1 | 4 Gaming Laptops 2 | 5 Ultrabooks 2

-- Insert a new leaf "Tablets" under Phones (id 3): copy parent's ancestor rows, +1 depth
INSERT INTO categories VALUES (7,'Tablets',3);
INSERT INTO category_closure
SELECT ancestor_id, 7, depth + 1 FROM category_closure WHERE descendant_id = 3
UNION ALL SELECT 7, 7, 0;

SELECT ancestor_id, descendant_id, depth FROM category_closure WHERE descendant_id = 7 ORDER BY depth;
-- ancestor_id | descendant_id | depth
-- 7           | 7             | 0
-- 3           | 7             | 1
-- 1           | 7             | 2
```

Adjacency needs one recursive step per level but writes touch one row. Nested set encodes the whole subtree as a numeric interval so reads are one range scan, but any insert renumbers lft/rgt of many rows. Closure table trades extra rows (N x avg depth) for join-only reads and cheap inserts.
हिंदी: Adjacency = write सस्ता, read recursive; Nested set = read सस्ता, write महंगा; Closure = extra storage देकर दोनों आसान।

## [Q150. Event Sourcing Schema Design](../../sql-practice/08-schema-design/150-event-sourcing-schema-design.md)

**Q.**

Design an append-only event store for bank accounts instead of a mutable `balance` column. Show how to rebuild the current balance, the balance as of a past date, how to prevent concurrent writers from corrupting an account, and how snapshots keep replay fast.

**A.**

```sql
-- ============================================
-- SETUP (MySQL; PgSQL changes listed in Alternative)
-- ============================================

CREATE TABLE account_events (
  event_id    BIGINT AUTO_INCREMENT PRIMARY KEY,
  account_id  INT NOT NULL,
  version     INT NOT NULL,               -- 1,2,3... per account
  event_type  VARCHAR(30) NOT NULL,
  amount      DECIMAL(12,2) NOT NULL DEFAULT 0,
  payload     JSON NULL,
  occurred_at DATETIME NOT NULL,
  UNIQUE KEY uq_account_version (account_id, version)   -- optimistic concurrency guard
);

INSERT INTO account_events (account_id, version, event_type, amount, payload, occurred_at) VALUES
  (1, 1, 'AccountOpened',  0,   '{"owner":"Asha"}', '2024-06-01 09:00:00'),
  (1, 2, 'MoneyDeposited', 500, NULL, '2024-06-01 09:05:00'),
  (1, 3, 'MoneyWithdrawn', 120, NULL, '2024-06-02 10:00:00'),
  (1, 4, 'MoneyDeposited', 70,  NULL, '2024-06-03 11:00:00'),
  (2, 1, 'AccountOpened',  0,   '{"owner":"Ravi"}', '2024-06-01 09:30:00'),
  (2, 2, 'MoneyDeposited', 900, NULL, '2024-06-01 09:35:00');

-- ============================================
-- SOLUTION
-- ============================================

-- Step 1: Current balance = replay (sum) of all events
SELECT account_id,
  SUM(CASE event_type WHEN 'MoneyDeposited' THEN amount
                      WHEN 'MoneyWithdrawn' THEN -amount ELSE 0 END) AS balance,
  MAX(version) AS current_version
FROM account_events GROUP BY account_id ORDER BY account_id;

-- Result:
-- account_id | balance | current_version
-- 1          | 450.00  | 4
-- 2          | 900.00  | 2

-- Step 2: Time travel — running balance up to 2024-06-02
SELECT version, event_type,
  SUM(CASE event_type WHEN 'MoneyDeposited' THEN amount
                      WHEN 'MoneyWithdrawn' THEN -amount ELSE 0 END) OVER (ORDER BY version) AS balance_after
FROM account_events
WHERE account_id = 1 AND occurred_at <= '2024-06-02 23:59:59'
ORDER BY version;

-- Result:
-- version | event_type     | balance_after
-- 1       | AccountOpened  | 0.00
-- 2       | MoneyDeposited | 500.00
-- 3       | MoneyWithdrawn | 380.00

-- Step 3: Concurrency — two writers both read version 4, both try to append version 5.
-- The second INSERT is rejected by the unique key instead of silently overwriting.
-- Demo with version 4 (already used):
INSERT INTO account_events (account_id, version, event_type, amount, occurred_at)
VALUES (1, 4, 'MoneyWithdrawn', 50, '2024-06-04 08:00:00');
-- MySQL : ERROR 1062 (23000): Duplicate entry '1-4' for key 'account_events.uq_account_version'
-- PgSQL : ERROR: duplicate key value violates unique constraint "uq_account_version"
-- App reaction: reload events, re-validate the command, retry with the new version.

-- Step 4: Snapshot = cached state at a version; replay only newer events
CREATE TABLE account_snapshots (
  account_id INT PRIMARY KEY, version INT NOT NULL, balance DECIMAL(12,2) NOT NULL
);
INSERT INTO account_snapshots VALUES (1, 3, 380.00);

SELECT s.account_id,
  s.balance + COALESCE(SUM(CASE e.event_type WHEN 'MoneyDeposited' THEN e.amount
                                             WHEN 'MoneyWithdrawn' THEN -e.amount ELSE 0 END), 0) AS balance
FROM account_snapshots s
LEFT JOIN account_events e ON e.account_id = s.account_id AND e.version > s.version
GROUP BY s.account_id, s.balance;

-- Result (same as full replay, but only 1 event read):
-- account_id | balance
-- 1          | 450.00
```

Events are facts that never change, so history, audit and "what was the balance on date X" come for free. The unique (account_id, version) key makes concurrent appends fail fast rather than lose updates. Snapshots bound replay cost to "events since last snapshot".
हिंदी: Events बदलते नहीं, इसलिए audit और time-travel free। Unique version = concurrent write safe। Snapshot = कम events replay।

## [Q151. Versioning Records — Schema Pattern](../../sql-practice/08-schema-design/151-versioning-records-schema-pattern.md)

**Q.**

Keep full history of a product's price/name changes so you can answer "what was the price on 15 April?" and still have a fast "current row" lookup. Also prevent two admins from overwriting each other's edits.

**A.**

```sql
-- ============================================
-- SETUP
-- ============================================

CREATE TABLE products (
  id            INT PRIMARY KEY,
  name          VARCHAR(100) NOT NULL,
  current_price DECIMAL(10,2) NOT NULL,
  version       INT NOT NULL DEFAULT 1
);

CREATE TABLE product_versions (
  product_id INT NOT NULL,
  version    INT NOT NULL,
  name       VARCHAR(100) NOT NULL,
  price      DECIMAL(10,2) NOT NULL,
  valid_from DATETIME NOT NULL,
  valid_to   DATETIME NULL,            -- NULL = still current
  changed_by VARCHAR(50),
  PRIMARY KEY (product_id, version)
);

INSERT INTO products VALUES (1, 'Wireless Mouse', 799.00, 3);
INSERT INTO product_versions VALUES
  (1, 1, 'Wireless Mouse', 999.00, '2024-01-01 00:00:00', '2024-03-01 00:00:00', 'admin'),
  (1, 2, 'Wireless Mouse', 899.00, '2024-03-01 00:00:00', '2024-06-01 00:00:00', 'pricing-bot'),
  (1, 3, 'Wireless Mouse', 799.00, '2024-06-01 00:00:00', NULL,                  'pricing-bot');

-- ============================================
-- SOLUTION
-- ============================================

-- Step 1: current version
SELECT product_id, version, price FROM product_versions WHERE product_id = 1 AND valid_to IS NULL;
-- product_id | version | price
-- 1          | 3       | 799.00

-- Step 2: point-in-time ("as of 15 April 2024")
SELECT product_id, version, price
FROM product_versions
WHERE product_id = 1
  AND valid_from <= '2024-04-15 12:00:00'
  AND (valid_to IS NULL OR valid_to > '2024-04-15 12:00:00');   -- half-open interval [from, to)
-- 1 | 2 | 899.00

-- Step 3: write a new version atomically
START TRANSACTION;                       -- PgSQL: BEGIN;
UPDATE product_versions SET valid_to = '2024-09-01 00:00:00'
 WHERE product_id = 1 AND valid_to IS NULL;                     -- close the current version
INSERT INTO product_versions VALUES
  (1, 4, 'Wireless Mouse', 849.00, '2024-09-01 00:00:00', NULL, 'admin');
UPDATE products SET current_price = 849.00, version = 4
 WHERE id = 1 AND version = 3;                                  -- optimistic lock: expects version 3
SELECT ROW_COUNT() AS rows_hit;          -- MySQL; in PgSQL check the driver's affected-row count
COMMIT;
-- rows_hit = 1  (if 0 -> someone else changed it first: ROLLBACK and retry)

SELECT version, price, valid_from, valid_to FROM product_versions WHERE product_id = 1 ORDER BY version;
-- version | price  | valid_from          | valid_to
-- 1       | 999.00 | 2024-01-01 00:00:00 | 2024-03-01 00:00:00
-- 2       | 899.00 | 2024-03-01 00:00:00 | 2024-06-01 00:00:00
-- 3       | 799.00 | 2024-06-01 00:00:00 | 2024-09-01 00:00:00
-- 4       | 849.00 | 2024-09-01 00:00:00 | NULL

-- Step 4: a stale writer (still thinks version = 3) is rejected
UPDATE products SET current_price = 700.00, version = 4 WHERE id = 1 AND version = 3;
SELECT ROW_COUNT() AS rows_hit_stale;
-- rows_hit_stale = 0   -> the app must reload and retry
```

The products table stays small and fast for current reads; history lives separately and is only queried for audits. Closing the old row and inserting the new one in a single transaction keeps intervals gap-free. `WHERE version = ?` turns a lost update into a detectable 0-rows-affected result.
हिंदी: Current data छोटी table में, history अलग। एक transaction में पुराना row बंद + नया insert। version check = lost update detect।

## [Q152. EAV (Entity-Attribute-Value) — When and Pitfalls](../../sql-practice/08-schema-design/152-eav-entity-attribute-value-when-and-pitfalls.md)

**Q.**

A catalog has phones, laptops and T-shirts, each with different attributes. Compare an EAV table with a JSON column: write "black products with RAM >= 8 GB", show the pivot query, and explain the pitfalls.

**A.**

```sql
-- ============================================
-- SETUP
-- ============================================

CREATE TABLE products_eav (id INT PRIMARY KEY, name VARCHAR(100) NOT NULL);
CREATE TABLE product_attributes (
  product_id INT NOT NULL,
  attr_name  VARCHAR(50) NOT NULL,
  attr_value VARCHAR(255),                 -- everything is text: the root of most pitfalls
  PRIMARY KEY (product_id, attr_name)
);
INSERT INTO products_eav VALUES (1,'Galaxy Phone'),(2,'Dell Laptop'),(3,'Cotton T-Shirt');
INSERT INTO product_attributes VALUES
  (1,'color','black'),(1,'ram_gb','8'),(1,'screen_in','6.1'),
  (2,'color','silver'),(2,'ram_gb','16'),(2,'screen_in','15.6'),
  (3,'color','black'),(3,'size','M');

-- ============================================
-- SOLUTION
-- ============================================

-- Step 1: filter on 2 attributes = 2 self-joins (N filters = N joins)
SELECT p.id, p.name
FROM products_eav p
JOIN product_attributes a1 ON a1.product_id = p.id AND a1.attr_name = 'color'  AND a1.attr_value = 'black'
JOIN product_attributes a2 ON a2.product_id = p.id AND a2.attr_name = 'ram_gb'
                          AND CAST(a2.attr_value AS UNSIGNED) >= 8      -- PgSQL: AS INTEGER
ORDER BY p.id;
-- id | name
-- 1  | Galaxy Phone

-- Step 2: pivot back to a normal row shape (conditional aggregation)
SELECT p.id, p.name,
  MAX(CASE WHEN a.attr_name = 'color'  THEN a.attr_value END) AS color,
  MAX(CASE WHEN a.attr_name = 'ram_gb' THEN a.attr_value END) AS ram_gb,
  MAX(CASE WHEN a.attr_name = 'size'   THEN a.attr_value END) AS size
FROM products_eav p LEFT JOIN product_attributes a ON a.product_id = p.id
GROUP BY p.id, p.name ORDER BY p.id;
-- id | name           | color  | ram_gb | size
-- 1  | Galaxy Phone   | black  | 8      | NULL
-- 2  | Dell Laptop    | silver | 16     | NULL
-- 3  | Cotton T-Shirt | black  | NULL   | M

-- Step 3: pitfall — nothing stops garbage values
INSERT INTO product_attributes VALUES (3,'ram_gb','lots');

SELECT product_id FROM product_attributes
WHERE attr_name = 'ram_gb' AND CAST(attr_value AS UNSIGNED) >= 8;
-- MySQL : returns 1 and 2 (the 'lots' row is silently cast to 0, only a warning)
-- PgSQL : ERROR: invalid input syntax for type integer: "lots"   (whole query fails)

-- Step 4: same data as JSON — one row per product, one query
CREATE TABLE products_json (id INT PRIMARY KEY, name VARCHAR(100) NOT NULL, specs JSON NOT NULL);
INSERT INTO products_json VALUES
  (1,'Galaxy Phone','{"color":"black","ram_gb":8,"screen_in":6.1}'),
  (2,'Dell Laptop','{"color":"silver","ram_gb":16}'),
  (3,'Cotton T-Shirt','{"color":"black","size":"M"}');

SELECT id, name FROM products_json
WHERE specs->>'$.color' = 'black' AND CAST(specs->>'$.ram_gb' AS UNSIGNED) >= 8;
-- id | name
-- 1  | Galaxy Phone
-- PgSQL (JSONB): WHERE specs->>'color' = 'black' AND (specs->>'ram_gb')::int >= 8
```

Each EAV filter needs its own join on the attribute table, so cost and SQL length grow with the number of conditions, and the text column cannot enforce numeric or enum types. A JSON column keeps attributes with the row, needs no joins, and can be indexed on specific paths.
हिंदी: EAV में हर filter = एक extra join और type safety नहीं; JSON में attributes उसी row में, join नहीं।

## [Q153. Partitioning Strategy for Large Tables](../../sql-practice/08-schema-design/153-partitioning-strategy-for-large-tables.md)

**Q.**

An `orders_log` table grows 50M rows a month. How do you partition it (range by date), how do you confirm partition pruning works, how do you drop old data, and what restrictions does partitioning impose on keys?

**A.**

```sql
-- ============================================
-- SETUP (MySQL)
-- ============================================

CREATE TABLE orders_log (
  id         BIGINT NOT NULL AUTO_INCREMENT,
  user_id    INT NOT NULL,
  amount     DECIMAL(10,2) NOT NULL,
  created_at DATE NOT NULL,
  PRIMARY KEY (id, created_at)          -- partition column MUST be part of every unique key
)
PARTITION BY RANGE COLUMNS (created_at) (
  PARTITION p2024_01 VALUES LESS THAN ('2024-02-01'),
  PARTITION p2024_02 VALUES LESS THAN ('2024-03-01'),
  PARTITION p2024_03 VALUES LESS THAN ('2024-04-01'),
  PARTITION pmax     VALUES LESS THAN (MAXVALUE)    -- catch-all so inserts never fail
);

INSERT INTO orders_log (user_id, amount, created_at) VALUES
  (1, 100, '2024-01-10'), (2, 250, '2024-01-25'), (1, 75, '2024-02-05'),
  (3, 300, '2024-02-20'), (2, 50, '2024-03-15'), (4, 500, '2024-05-01');

-- ============================================
-- SOLUTION
-- ============================================

-- Step 1: where did the rows land?
SELECT PARTITION_NAME, TABLE_ROWS FROM information_schema.PARTITIONS
WHERE TABLE_SCHEMA = DATABASE() AND TABLE_NAME = 'orders_log' ORDER BY PARTITION_ORDINAL_POSITION;
-- p2024_01 | 2
-- p2024_02 | 2
-- p2024_03 | 1
-- pmax     | 1        (TABLE_ROWS is an estimate; right after DDL it can show 0 until stats refresh)

-- Step 2: pruning — filter on the partition key
EXPLAIN SELECT * FROM orders_log WHERE created_at >= '2024-02-01' AND created_at < '2024-03-01';
-- partitions = p2024_02   (only 1 of 4 touched)   type=ALL on that partition, rows=2

-- No partition key in WHERE -> every partition scanned
EXPLAIN SELECT * FROM orders_log WHERE user_id = 1;
-- partitions = p2024_01,p2024_02,p2024_03,pmax

-- Step 3: key restriction
CREATE TABLE bad_part (id BIGINT PRIMARY KEY, created_at DATE NOT NULL)
PARTITION BY RANGE COLUMNS (created_at) (PARTITION p0 VALUES LESS THAN (MAXVALUE));
-- ERROR 1503: A PRIMARY KEY must include all columns in the table's partitioning function

-- Step 4: retention — instant, no row-by-row delete
ALTER TABLE orders_log DROP PARTITION p2024_01;
SELECT COUNT(*) AS rows_left FROM orders_log;      -- 4

-- Step 5: add the next month by splitting the catch-all partition
ALTER TABLE orders_log REORGANIZE PARTITION pmax INTO (
  PARTITION p2024_04 VALUES LESS THAN ('2024-05-01'),
  PARTITION pmax     VALUES LESS THAN (MAXVALUE)
);
SELECT COUNT(*) AS in_p2024_02 FROM orders_log PARTITION (p2024_02);   -- 2
SELECT COUNT(*) AS in_pmax     FROM orders_log PARTITION (pmax);       -- 1  (the May row)
```

The optimizer maps the WHERE range on `created_at` to partition boundaries and skips the rest, so scans and index trees stay small. DROP/DETACH PARTITION removes a whole file/table instead of deleting rows, which avoids undo, locks and replication lag. Unique keys must contain the partition column because each partition has its own local index.
हिंदी: WHERE में partition key हो तो बाकी partitions skip होते हैं। पुराना data DROP PARTITION से तुरंत जाता है। Unique key में partition column ज़रूरी है।

## [Q154. Sharding — Horizontal Partitioning](../../sql-practice/08-schema-design/154-sharding-horizontal-partitioning.md)

**Q.**

Your `users` table no longer fits on one server. Explain sharding, choose a shard key, show how a row is routed to a shard, why modulo-by-server-count is dangerous when you add servers, and what you lose (joins, transactions, global unique ids).

**A.**

```sql
-- ============================================
-- SETUP (single MySQL instance simulating the routing logic)
-- ============================================

-- Directory: many LOGICAL shards (4) mapped onto few PHYSICAL hosts (2).
CREATE TABLE shard_map (
  logical_shard INT PRIMARY KEY,
  physical_host VARCHAR(50) NOT NULL
);
INSERT INTO shard_map VALUES (0,'db-a'),(1,'db-a'),(2,'db-b'),(3,'db-b');

CREATE TABLE users (id INT PRIMARY KEY, email VARCHAR(100));
INSERT INTO users VALUES
  (1,'a@x.com'),(2,'b@x.com'),(3,'c@x.com'),(4,'d@x.com'),
  (5,'e@x.com'),(6,'f@x.com'),(7,'g@x.com'),(8,'h@x.com');

-- ============================================
-- SOLUTION
-- ============================================

-- Step 1: hash the shard key -> logical shard -> physical host
SELECT u.id, CRC32(u.id) % 4 AS logical_shard, m.physical_host
FROM users u JOIN shard_map m ON m.logical_shard = CRC32(u.id) % 4
ORDER BY u.id;

-- Result (MySQL CRC32; PgSQL has no CRC32, hashtext() gives different numbers):
-- id | logical_shard | physical_host
-- 1  | 3 | db-b
-- 2  | 1 | db-a
-- 3  | 3 | db-b
-- 4  | 0 | db-a
-- 5  | 2 | db-b
-- 6  | 0 | db-a
-- 7  | 2 | db-b
-- 8  | 3 | db-b

-- Step 2: check the distribution (hot-shard detection)
SELECT CRC32(u.id) % 4 AS logical_shard, COUNT(*) AS users_cnt
FROM users u GROUP BY 1 ORDER BY 1;
-- 0 -> 2 | 1 -> 1 | 2 -> 2 | 3 -> 3        (uneven with only 8 rows; evens out with volume)

-- Step 3: why "id % number_of_servers" breaks when you go from 2 to 3 servers
SELECT SUM((id % 2) <> (id % 3)) AS moved, COUNT(*) AS total FROM users;
-- moved | total
-- 5     | 8         -> 5 of 8 rows (62%) must migrate to another server!

-- Step 4: the fix — fixed number of logical shards + a directory table.
-- Adding a server = copy some logical shards and UPDATE shard_map. Rows never get re-hashed:
UPDATE shard_map SET physical_host = 'db-c' WHERE logical_shard = 3;   -- move shard 3 only
```

Hashing the shard key spreads rows evenly, and routing through many logical shards decouples "which shard" from "how many servers". Resizing then moves whole logical shards rather than re-hashing every row. A good shard key (tenant_id, user_id) keeps most queries on a single shard.
हिंदी: Hash से rows बराबर बंटती हैं; logical shards + directory से server जोड़ने पर सिर्फ पूरा shard move होता है, हर row नहीं।

## [Q155. Read Replica — What Queries Go Where](../../sql-practice/08-schema-design/155-read-replica-what-queries-go-where.md)

**Q.**

You added a read replica. Which queries can safely go to the replica and which must stay on the primary? How do you deal with replication lag and read-your-own-writes?

**A.**

```sql
-- ============================================
-- SETUP (conceptual routing table; verified only: the session-state queries below)
-- ============================================

-- Route to PRIMARY:
--   INSERT / UPDATE / DELETE / DDL
--   SELECT ... FOR UPDATE, SELECT ... FOR SHARE (they take locks)
--   Reads inside a write transaction
--   Read-your-own-writes: user just placed an order -> show "My orders" from primary
--   Critical checks: stock/balance validation, unique-username check, payment status
-- Route to REPLICA:
--   Product listing, search, public profile pages
--   Analytics / BI / export / long-running reports (protects primary)
--   Background jobs that tolerate seconds of staleness
--   Backups (run mysqldump / pg_dump against the replica)

-- ============================================
-- SOLUTION
-- ============================================

-- Step 1: know which node you are on
-- MySQL:
SELECT @@read_only, @@super_read_only;
-- Real output on my standalone test server: 0 | 0    (a replica should show 1 | 1)

-- PostgreSQL:
SELECT pg_is_in_recovery();
-- Real output on PGlite (a primary): false     (a streaming replica returns true)

-- Step 2: measure lag (NOT run here: needs a configured replica)
-- MySQL 8.0.22+ (on the replica):
SHOW REPLICA STATUS\G          -- look at Seconds_Behind_Source, Replica_IO_Running, Replica_SQL_Running
-- PostgreSQL (on the replica):
SELECT now() - pg_last_xact_replay_timestamp() AS replay_lag;
-- PostgreSQL (on the primary):
SELECT client_addr, state, replay_lag FROM pg_stat_replication;

-- Step 3: setup commands (NOT run)
-- MySQL replica:
--   CHANGE REPLICATION SOURCE TO SOURCE_HOST='primary', SOURCE_USER='repl', SOURCE_PASSWORD='***',
--     SOURCE_AUTO_POSITION=1;     -- GTID based
--   START REPLICA;
--   SET PERSIST super_read_only = ON;
-- PostgreSQL replica:
--   pg_basebackup -h primary -D /var/lib/postgresql/data -R -X stream
--   (the -R flag writes standby.signal + primary_conninfo)

-- Step 4: application-level read-your-own-writes patterns
-- a) After a write, pin that user's reads to the primary for ~5 seconds (cookie/session flag)
-- b) Or wait for the replica to catch up to a GTID (MySQL):
SELECT WAIT_FOR_EXECUTED_GTID_SET('3E11FA47-71CA-11E1-9E33-C80AA9429562:1-5', 1);   -- returns 0 on success, 1 on timeout
-- c) Or PgSQL: compare pg_current_wal_lsn() (primary) with pg_last_wal_replay_lsn() (replica)
```

Asynchronous replication means a replica may be milliseconds to minutes behind, so only queries that tolerate stale data are safe there. Locking reads and read-after-write flows need the primary's truth. Offloading heavy reads shrinks primary load and lets you scale reads horizontally.
हिंदी: Async replication में replica पीछे हो सकता है, इसलिए सिर्फ stale-tolerant reads वहां भेजो; locking और read-after-write primary पर।

## [Q156. Database per Service (Microservices)](../../sql-practice/08-schema-design/156-database-per-service-microservices.md)

**Q.**

In a microservices architecture each service owns its own database. How do you model `users` and `orders` across two services, what happens to foreign keys and JOINs, and how do you keep data consistent without cross-service transactions?

**A.**

```sql
-- ============================================
-- SETUP (simulated with 2 tables; in real life: 2 separate databases/servers)
-- Verified on MySQL 9.1.0 (same SQL works on 8.0 and PostgreSQL)
-- ============================================

-- ---- User Service DB ----
CREATE TABLE users_svc (
  user_id BIGINT PRIMARY KEY,
  email   VARCHAR(100) UNIQUE,
  name    VARCHAR(100)
);

-- ---- Order Service DB ----
CREATE TABLE orders_svc (
  order_id            BIGINT PRIMARY KEY,
  user_id             BIGINT NOT NULL,        -- plain reference, NO foreign key (other DB!)
  user_email_snapshot VARCHAR(100),           -- denormalized copy so orders still render if user svc is down
  total               DECIMAL(10,2),
  status              VARCHAR(20)
);

INSERT INTO users_svc VALUES (1,'a@x.com','Asha'),(2,'b@x.com','Bala');
INSERT INTO orders_svc VALUES
  (100, 1, 'a@x.com',     250.00, 'PAID'),
  (101, 2, 'b@x.com',      90.00, 'NEW'),
  (102, 99,'ghost@x.com',  10.00, 'NEW');     -- orphan: user 99 does not exist, nothing stops it

-- ============================================
-- SOLUTION
-- ============================================
-- Step 1: Order service queries ONLY its own DB (aggregate by user_id)
-- Step 2: Names are fetched via the User Service API / cached read model
-- (here we simulate the "API-composition join" with a LEFT JOIN)

SELECT o.order_id, o.total, u.name
FROM orders_svc o
LEFT JOIN users_svc u ON u.user_id = o.user_id   -- LEFT: tolerate missing/orphan users
ORDER BY o.order_id;

-- Per-user stats stay inside the Order service:
SELECT user_id, COUNT(*) AS c, SUM(total) AS s
FROM orders_svc GROUP BY user_id ORDER BY user_id;

-- ============================================
-- EXPECTED OUTPUT (real run)
-- ============================================

-- order_id | total  | name
-- 100      | 250.00 | Asha
-- 101      |  90.00 | Bala
-- 102      |  10.00 | NULL      <- orphan row, no FK to stop it

-- user_id | c | s
-- 1       | 1 | 250.00
-- 2       | 1 |  90.00
-- 99      | 1 |  10.00
```

Services deploy/scale/migrate independently because no schema is shared; the price is no FK, no cross-DB JOIN, no ACID across services. Use API composition or a CQRS read model for reads, and saga/outbox events for writes.
हिंदी: Independent deploy और scaling मिलती है, बदले में FK और cross-service transaction नहीं मिलता।

## [Q157. Migrations — Zero-Downtime Strategies](../../sql-practice/08-schema-design/157-migrations-zero-downtime-strategies.md)

**Q.**

You must replace `customers.full_name` with `first_name` on a live 500M-row table with no downtime. What are the safe steps, and which ALTERs are instant/online in MySQL vs PostgreSQL?

**A.**

```sql
-- ============================================
-- SETUP (MySQL 9.1.0 verified)
-- ============================================

CREATE TABLE customers (id INT PRIMARY KEY AUTO_INCREMENT, full_name VARCHAR(100));
INSERT INTO customers (full_name) VALUES ('Asha Rao'),('Bala Iyer'),('Chitra');

-- ============================================
-- SOLUTION (MySQL)
-- ============================================

-- Step 1 EXPAND: add nullable column - metadata only, no table rebuild
ALTER TABLE customers ADD COLUMN first_name VARCHAR(50) NULL, ALGORITHM=INSTANT;

-- Step 2 BACKFILL in small id-range batches (loop from app/script; repeat until 0 rows)
UPDATE customers
SET first_name = SUBSTRING_INDEX(full_name, ' ', 1)
WHERE id BETWEEN 1 AND 2 AND first_name IS NULL;      -- batch 1
UPDATE customers
SET first_name = SUBSTRING_INDEX(full_name, ' ', 1)
WHERE first_name IS NULL;                              -- batch 2 (rest)

-- Step 3: online index build (reads+writes allowed during build)
ALTER TABLE customers ADD INDEX idx_fn (first_name), ALGORITHM=INPLACE, LOCK=NONE;

-- Step 4: tighten to NOT NULL. INSTANT is NOT supported for this; INPLACE rebuilds online.
ALTER TABLE customers MODIFY first_name VARCHAR(50) NOT NULL, ALGORITHM=INSTANT;
--   ERROR 1845 (0A000): ALGORITHM=INSTANT is not supported for this operation. Try ALGORITHM=COPY/INPLACE.
ALTER TABLE customers MODIFY first_name VARCHAR(50) NOT NULL, ALGORITHM=INPLACE, LOCK=NONE;   -- OK

-- Step 5: deploy app reading first_name only, THEN contract
ALTER TABLE customers DROP COLUMN full_name, ALGORITHM=INSTANT;                               -- OK

-- ============================================
-- EXPECTED OUTPUT (after step 2)
-- ============================================
-- id | full_name | first_name
-- 1  | Asha Rao  | Asha
-- 2  | Bala Iyer | Bala
-- 3  | Chitra    | Chitra
-- Step 4 INSTANT attempt fails (error above) - this is why you always spell out ALGORITHM=: MySQL errors
-- instead of silently doing a blocking COPY.
```

Each step is individually safe and reversible, and old code keeps working because nothing is removed until readers have moved. Explicit `ALGORITHM=`/`LOCK=` makes MySQL fail fast instead of taking a long metadata/table lock.
हिंदी: ALGORITHM साफ लिखो ताकि blocking COPY की जगह error आए; पुराना column सबसे आखिर में हटाओ।

## [Q158. Generated Columns for Computed Data](../../sql-practice/08-schema-design/158-generated-columns-for-computed-data.md)

**Q.**

How do you store a derived value such as `line_total = qty * unit_price` (or a price band) so it can never go out of sync and can be indexed? What is the difference between VIRTUAL and STORED?

**A.**

```sql
-- ============================================
-- SETUP (MySQL 9.1.0 verified)
-- ============================================

CREATE TABLE order_items (
  id         INT PRIMARY KEY,
  qty        INT,
  unit_price DECIMAL(10,2),
  line_total DECIMAL(12,2) GENERATED ALWAYS AS (qty * unit_price) STORED,
  price_band VARCHAR(10)   GENERATED ALWAYS AS
             (CASE WHEN qty * unit_price >= 500 THEN 'HIGH' ELSE 'LOW' END) VIRTUAL,
  KEY idx_lt   (line_total),
  KEY idx_band (price_band)               -- index on a VIRTUAL column is allowed (value stored in the index)
);

INSERT INTO order_items (id, qty, unit_price) VALUES (1,2,100),(2,5,150),(3,1,20);

-- ============================================
-- SOLUTION
-- ============================================
-- Step 1: select - derived values appear automatically
SELECT * FROM order_items;

-- Step 2: direct write is rejected
INSERT INTO order_items (id, qty, unit_price, line_total) VALUES (4,1,1,5);
-- ERROR 3105 (HY000): The value specified for generated column 'line_total' in table 'order_items' is not allowed.

-- Step 3: filter uses the index
EXPLAIN SELECT id FROM order_items WHERE line_total >= 500;
-- type=range, key=idx_lt, Extra=Using where; Using index

-- Step 4: updating source columns recomputes
UPDATE order_items SET qty = 10 WHERE id = 1;
SELECT id, line_total, price_band FROM order_items WHERE id = 1;

-- ============================================
-- EXPECTED OUTPUT (real run)
-- ============================================
-- Step 1:
-- id | qty | unit_price | line_total | price_band
-- 1  | 2   | 100.00     | 200.00     | LOW
-- 2  | 5   | 150.00     | 750.00     | HIGH
-- 3  | 1   | 20.00      | 20.00      | LOW
-- Step 4:
-- id | line_total | price_band
-- 1  | 1000.00    | HIGH
```

The expression is part of the table definition, so every INSERT/UPDATE recomputes it - no trigger, no drift. Indexing the generated column makes expression predicates (JSON path, LOWER(email), qty*price) sargable.
हिंदी: Expression table definition में है, इसलिए data कभी out-of-sync नहीं होता और उस पर index भी बन सकता है।

## [Q159. Check Constraints vs Application Validation](../../sql-practice/08-schema-design/159-check-constraints-vs-application-validation.md)

**Q.**

Should rules like `price > 0` and `discount between 0 and 100` live in the database as CHECK constraints or only in application code? How do CHECKs treat NULL, and what changed in MySQL 8.0.16?

**A.**

```sql
-- ============================================
-- SETUP (MySQL 9.1.0 verified)
-- ============================================

CREATE TABLE products (
  id           INT PRIMARY KEY,
  name         VARCHAR(50),
  price        DECIMAL(10,2),
  discount_pct TINYINT UNSIGNED,
  CONSTRAINT chk_price CHECK (price > 0),
  CONSTRAINT chk_disc  CHECK (discount_pct BETWEEN 0 AND 100)
);

-- ============================================
-- SOLUTION
-- ============================================

INSERT INTO products VALUES (1, 'Pen', 10, 5);               -- OK
INSERT INTO products VALUES (2, 'Bad', -1, 5);               -- rejected
-- ERROR 3819 (HY000): Check constraint 'chk_price' is violated.
INSERT INTO products VALUES (3, 'Bad2', 10, 150);            -- rejected
-- ERROR 3819 (HY000): Check constraint 'chk_disc' is violated.
UPDATE products SET price = 0 WHERE id = 1;                  -- UPDATE is checked too
-- ERROR 3819 (HY000): Check constraint 'chk_price' is violated.

-- NULL passes a CHECK (the condition evaluates to UNKNOWN, not FALSE):
INSERT INTO products VALUES (4, 'Null', NULL, NULL);          -- OK!
-- Add NOT NULL to the column if NULL must be blocked.

-- ============================================
-- EXPECTED OUTPUT (real run)
-- ============================================
-- SELECT * FROM products;
-- id | name | price | discount_pct
-- 1  | Pen  | 10.00 | 5
-- 4  | Null | NULL  | NULL
```

The DB evaluates the predicate on every INSERT/UPDATE and rejects rows where it is FALSE; UNKNOWN (from NULL) passes. This protects data from bugs, ad-hoc SQL, and other services writing to the table.
हिंदी: Predicate FALSE हो तो row reject; NULL पर UNKNOWN आता है इसलिए वो pass हो जाता है।

## [Q160. UUID vs BIGINT — Trade-offs at Scale](../../sql-practice/08-schema-design/160-uuid-vs-bigint-trade-offs-at-scale.md)

**Q.**

Should the primary key be an auto-increment BIGINT or a UUID? How do storage size, index locality, and InnoDB's clustered index change the answer, and how do you store UUIDs efficiently in MySQL?

**A.**

```sql
-- ============================================
-- SETUP (MySQL 9.1.0 verified)
-- ============================================

CREATE TABLE ev_uuid    (id CHAR(36) PRIMARY KEY, v INT);                 -- anti-pattern: 36 bytes x utf8mb4 collation
CREATE TABLE ev_uuidbin (id BINARY(16) PRIMARY KEY, v INT);               -- good: 16 bytes
CREATE TABLE ev_big     (id BIGINT PRIMARY KEY AUTO_INCREMENT, v INT);    -- 8 bytes, sequential

-- ============================================
-- SOLUTION
-- ============================================
-- Step 1: store UUID compactly. UUID_TO_BIN(uuid, 1) swaps the time fields so that
--         UUIDv1 values become roughly time-ordered => much better insert locality.
INSERT INTO ev_uuidbin VALUES (UUID_TO_BIN(UUID(), 1), 1), (UUID_TO_BIN(UUID(), 1), 2);

-- Step 2: read back as text
SELECT BIN_TO_UUID(id, 1) AS u, LENGTH(id) AS bytes FROM ev_uuidbin;

-- ============================================
-- EXPECTED OUTPUT (values differ per run; lengths are stable)
-- ============================================
-- u                                    | bytes
-- 6e458754-d9a3-11f1-a2fe-5a0f3bfb3b33 | 16
-- 6e45884e-d9a3-11f1-a2fe-5a0f3bfb3b33 | 16     <- same time-ish prefix after the swap => sequential-ish
```

InnoDB stores rows in primary-key order and copies the PK into every secondary index, so a 36-byte random key bloats every index and splits pages on each insert. BINARY(16) with swapped time bits cuts size by more than half and restores near-append behaviour.
हिंदी: InnoDB में PK हर secondary index में copy होती है, इसलिए छोटी और sequential PK बहुत फायदेमंद है।
