# Postgresql Specific Q&A

## Important scenario Q&A

**Q. A PostgreSQL table update leaves disk space high. What do you examine?**

**A.** Compare live and dead tuples, vacuum progress and long transactions. Choose maintenance based on evidence and measure resource impact.

## [Q181. PostgreSQL JSONB — Operators, Indexing, and Real Use Cases](../../sql-practice/10-postgresql-specific/181-jsonb-operators.md)

**Q.**

Explain JSONB vs JSON in PostgreSQL. Show the key operators (@>, ?, #>, #>>). How do you index JSONB for fast queries? When should you use JSONB vs a relational column?

**A.**

```sql
-- ============================================
-- JSONB vs JSON
-- ============================================

/*
Feature               | JSON          | JSONB
──────────────────────┼───────────────┼──────────────────────
Storage               | Text (exact)  | Binary (parsed)
Key order             | Preserved     | NOT preserved (sorted)
Duplicate keys        | Allowed       | Last value wins
Whitespace            | Preserved     | Stripped
Indexing              | ❌ No GIN     | ✅ GIN index supported
Operators (@>, ?)     | ❌            | ✅
Read performance      | Slower (parse)| Faster (already parsed)
Write performance     | Faster        | Slightly slower (parse on write)
Use when              | Preserving    | Querying, indexing,
                      | exact format  | most production use
*/

-- ============================================
-- SETUP
-- ============================================

CREATE TABLE products (
  id    SERIAL PRIMARY KEY,
  name  VARCHAR(200),
  data  JSONB   -- use JSONB not JSON!
);

INSERT INTO products (name, data) VALUES
('Laptop Pro', '{
  "brand": "Dell",
  "specs": {"cpu": "i7", "ram": 16, "storage": 512},
  "tags": ["electronics", "laptop", "sale"],
  "price": 1299.99,
  "available": true,
  "variants": [
    {"color": "black", "stock": 10},
    {"color": "silver", "stock": 5}
  ]
}'),
('Wireless Mouse', '{
  "brand": "Logitech",
  "specs": {"wireless": true, "dpi": 1200},
  "tags": ["electronics", "peripheral"],
  "price": 49.99,
  "available": true
}'),
('USB-C Hub', '{
  "brand": "Anker",
  "specs": {"ports": 7, "power_delivery": true},
  "tags": ["electronics", "accessory"],
  "price": 79.99,
  "available": false
}');

-- ============================================
-- BASIC ACCESS OPERATORS
-- ============================================

-- -> returns JSONB (key or array index):
SELECT data -> 'brand' FROM products;
-- "Dell"     (JSONB — quoted!)
-- "Logitech"
-- "Anker"

-- ->> returns TEXT (key or array index):
SELECT data ->> 'brand' FROM products;
-- Dell       (text — no quotes)
-- Logitech
-- Anker

-- Nested access with ->:
SELECT data -> 'specs' -> 'cpu' FROM products WHERE name = 'Laptop Pro';
-- "i7"  (JSONB)

-- Nested with ->> (cast to text):
SELECT data -> 'specs' ->> 'cpu' FROM products WHERE name = 'Laptop Pro';
-- i7  (text)

-- Array element:
SELECT data -> 'tags' -> 0 FROM products WHERE name = 'Laptop Pro';
-- "electronics"

-- ============================================
-- PATH OPERATORS (#> and #>>)
-- ============================================

-- #> navigates nested path (returns JSONB):
SELECT data #> '{specs, cpu}' FROM products WHERE name = 'Laptop Pro';
-- "i7"

-- #>> navigates nested path (returns TEXT):
SELECT data #>> '{specs, ram}' FROM products WHERE name = 'Laptop Pro';
-- 16

-- Array path:
SELECT data #>> '{variants, 0, color}' FROM products WHERE name = 'Laptop Pro';
-- black  (first variant's color)

SELECT data #>> '{variants, 1, stock}' FROM products WHERE name = 'Laptop Pro';
-- 5

-- ============================================
-- CONTAINMENT OPERATOR @> (MOST IMPORTANT FOR INDEXING)
-- ============================================

-- @> left contains right (tests if left includes the right structure):

-- Find all Dell products:
SELECT name FROM products WHERE data @> '{"brand": "Dell"}';
-- Laptop Pro ✅

-- Find products available for sale:
SELECT name FROM products WHERE data @> '{"available": true}';
-- Laptop Pro, Wireless Mouse

-- Find products with "sale" tag:
SELECT name FROM products WHERE data @> '{"tags": ["sale"]}';
-- Laptop Pro ✅ (array containment — does tags array contain "sale"?)

-- Find products with specific nested spec:
SELECT name FROM products WHERE data @> '{"specs": {"cpu": "i7"}}';
-- Laptop Pro ✅

-- @> is invertible:
SELECT name FROM products WHERE '{"brand": "Dell", "available": true}' <@ data;
-- <@ is "contained by" (right contains left) — equivalent

-- ============================================
-- KEY EXISTENCE OPERATORS ? and ?| and ?&
-- ============================================

-- ? tests if key exists at top level:
SELECT name FROM products WHERE data ? 'brand';
-- All products (all have 'brand' key)

SELECT name FROM products WHERE data -> 'specs' ? 'cpu';
-- Only Laptop Pro (only one with cpu key in specs)

-- ?| any key exists:
SELECT name FROM products WHERE data ?| ARRAY['discount', 'brand'];
-- All products (all have 'brand')

-- ?& all keys exist:
SELECT name FROM products WHERE data ?& ARRAY['brand', 'price', 'available'];
-- All products (all have all three keys)

-- ============================================
-- MODIFYING JSONB (jsonb_set, ||)
-- ============================================

-- Update a field: jsonb_set(target, path, new_value)
UPDATE products
SET data = jsonb_set(data, '{price}', '999.99')
WHERE name = 'Laptop Pro';
-- Sets price to 999.99

-- Update nested field:
UPDATE products
SET data = jsonb_set(data, '{specs, ram}', '32')
WHERE name = 'Laptop Pro';
-- Sets specs.ram to 32

-- Merge/add keys with || (concatenation operator):
UPDATE products
SET data = data || '{"discount": 0.1, "featured": true}'
WHERE name = 'Laptop Pro';
-- Adds discount and featured keys (overwrites if key exists)

-- Remove a key with - operator:
UPDATE products
SET data = data - 'discount'
WHERE name = 'Laptop Pro';

-- Remove nested key with #- operator:
UPDATE products
SET data = data #- '{specs, storage}'
WHERE name = 'Laptop Pro';

-- ============================================
-- GIN INDEX ON JSONB (CRITICAL FOR PERFORMANCE!)
-- ============================================

-- Without index: @> does sequential scan on all rows!
-- With GIN index: @> uses index → O(log N) lookup

-- Default GIN index (supports @>, ?, ?|, ?&):
CREATE INDEX idx_products_data_gin ON products USING GIN(data);

-- EXPLAIN ANALYZE after index:
EXPLAIN ANALYZE SELECT name FROM products WHERE data @> '{"brand": "Dell"}';
-- Bitmap Index Scan on idx_products_data_gin
-- ← Index used! Fast for any @> query on any key

-- jsonb_path_ops (smaller index — supports only @> and jsonpath):
CREATE INDEX idx_products_data_path ON products USING GIN(data jsonb_path_ops);
-- Smaller and faster for @> only
-- Cannot use for ? and ?| operators
-- Use when you only need @> containment queries

-- Index specific key (smaller, faster for that key):
CREATE INDEX idx_products_brand ON products((data ->> 'brand'));
-- B-Tree index on extracted brand value (not GIN)
-- Use for: WHERE data ->> 'brand' = 'Dell' (equality only, no containment)
-- Much smaller than full GIN index

-- ============================================
-- JSONB AGGREGATION AND QUERYING
-- ============================================

-- Expand JSONB array to rows with jsonb_array_elements:
SELECT name, tag
FROM products, jsonb_array_elements_text(data -> 'tags') AS tag
ORDER BY name, tag;
-- Laptop Pro   | electronics
-- Laptop Pro   | laptop
-- Laptop Pro   | sale
-- Wireless Mouse | electronics
-- Wireless Mouse | peripheral

-- Build JSONB from aggregate (jsonb_agg):
SELECT jsonb_agg(jsonb_build_object('name', name, 'price', data ->> 'price'))
FROM products WHERE data @> '{"available": true}';
-- [{"name":"Laptop Pro","price":"1299.99"},{"name":"Wireless Mouse","price":"49.99"}]

-- Extract to relational columns (json_populate_record — for migration):
SELECT name, (jsonb_populate_record(NULL::products_spec, data -> 'specs')).*
FROM products WHERE name = 'Laptop Pro';

-- ============================================
-- WHEN TO USE JSONB vs RELATIONAL COLUMNS
-- ============================================

/*
Use JSONB for:
  ✅ Schema varies per row (products with different attributes)
  ✅ Storing external API responses (unpredictable structure)
  ✅ Feature flags / user preferences (sparse, variable keys)
  ✅ Audit logs / event sourcing (capture arbitrary payloads)
  ✅ Prototyping (iterate quickly before schema stabilizes)

Use relational columns for:
  ✅ Fixed, known schema (all rows have same columns)
  ✅ Columns used in JOINs (can't JOIN on JSONB key efficiently)
  ✅ Columns with constraints (NOT NULL, UNIQUE, FK references)
  ✅ Columns used in aggregations (SUM, AVG — cast overhead from JSONB)
  ✅ Columns in high-cardinality WHERE (B-Tree index more efficient than GIN)

Hybrid pattern (BEST practice):
  - Fixed, critical columns as proper columns (id, user_id, created_at, status)
  - Variable, optional attributes in JSONB (metadata, settings, extra_data)
*/

-- Hybrid example:
CREATE TABLE events (
  id         BIGSERIAL PRIMARY KEY,
  user_id    INT NOT NULL,       -- relational (used in JOINs, FK)
  event_type VARCHAR(50) NOT NULL,  -- relational (indexed, filtered)
  occurred_at TIMESTAMPTZ NOT NULL, -- relational (partitioned on this)
  payload    JSONB             -- arbitrary event-specific data
);

CREATE INDEX ON events(user_id);
CREATE INDEX ON events(event_type);
CREATE INDEX ON events(occurred_at);
CREATE INDEX ON events USING GIN(payload);  -- for payload queries
```

JSONB's GIN index creates an inverted index over all keys and values in the document — a single GIN index supports `@>`, `?`, `?|`, and `?&` queries on ANY key without knowing the schema in advance. The `@>` containment operator is the most powerful for complex nested queries, and it benefits from the GIN index directly. For known, frequently-queried keys, a targeted B-Tree index on the extracted value is faster than GIN.
हिंदी: GIN index = inverted index over all keys — ANY key पर @> और ? queries fast होती हैं। Known keys के लिए B-Tree on extracted value ज्यादा efficient।

## [Q182. JSONB Indexing — GIN Index](../../sql-practice/10-postgresql-specific/182-jsonb-indexing-gin-index.md)

**Q.**

How do you index a JSONB column in PostgreSQL? Compare the default GIN operator class, `jsonb_path_ops`, and a B-tree expression index. Which operators does each accelerate, and what are the size trade-offs?

**A.**

```sql
-- ============================================
-- SETUP (run this first)
-- ============================================

CREATE TABLE products (id INT PRIMARY KEY, name TEXT, attrs JSONB);

INSERT INTO products
SELECT i, 'Product ' || i,
  jsonb_build_object(
    'brand', (ARRAY['acme','zenith','nova','orbit'])[1 + i % 4],
    'color', (ARRAY['red','blue','green'])[1 + i % 3],
    'tags',  jsonb_build_array('t' || (i % 50), 'sale'),
    'price', i % 1000)
FROM generate_series(1, 20000) i;

CREATE INDEX idx_products_attrs         ON products USING GIN (attrs);                  -- default jsonb_ops
CREATE INDEX idx_products_attrs_pathops ON products USING GIN (attrs jsonb_path_ops);   -- @> only
CREATE INDEX idx_products_brand         ON products ((attrs->>'brand'));                -- B-tree on one key
ANALYZE products;

-- ============================================
-- SOLUTION
-- ============================================

-- Step 1: containment (matches key AND value, nested ok)
SELECT count(*) FROM products WHERE attrs @> '{"brand":"nova","color":"red"}';
-- count
-- 1667

-- Step 2: key exists
SELECT count(*) FROM products WHERE attrs ? 'brand';
-- 20000

-- Step 3: array element inside a key
SELECT count(*) FROM products WHERE attrs -> 'tags' ? 't7';
-- 400

-- Step 4: which index does the planner pick? (seqscan disabled only to prove index applicability on this small table)
SET enable_seqscan = off;

EXPLAIN SELECT id FROM products WHERE attrs @> '{"tags":["t7"]}';
-- Bitmap Heap Scan on products
--   Recheck Cond: (attrs @> '{"tags": ["t7"]}'::jsonb)
--   ->  Bitmap Index Scan on idx_products_attrs_pathops      <- smaller path_ops index wins for @>

EXPLAIN SELECT id FROM products WHERE attrs ? 'brand';
-- Bitmap Index Scan on idx_products_attrs                    <- only default jsonb_ops supports ?

EXPLAIN SELECT id FROM products WHERE attrs->>'brand' = 'nova';
-- Bitmap Index Scan on idx_products_brand                    <- expression B-tree

EXPLAIN SELECT id FROM products WHERE attrs->>'color' = 'red';
-- Seq Scan on products (Disabled: true)                      <- no index on ->>'color'; GIN can't help ->> equality

-- Step 5: index sizes
SELECT pg_size_pretty(pg_relation_size('idx_products_attrs'))         AS gin_default,
       pg_size_pretty(pg_relation_size('idx_products_attrs_pathops')) AS gin_pathops,
       pg_size_pretty(pg_relation_size('idx_products_brand'))         AS btree_expr;
-- gin_default | gin_pathops | btree_expr
-- 472 kB      | 352 kB      | 152 kB
-- (sizes are specific to this synthetic data)

-- ============================================
-- Operator support
-- ============================================
-- Operator               jsonb_ops (default)   jsonb_path_ops   B-tree on (col->>'k')
-- @>  contains                 yes                  yes (best)        no
-- ?  ?|  ?&  key exists        yes                  no                no
-- @@  @?  (jsonpath)           yes                  yes               no
-- =  <  >  on ->> value        no                   no                yes
```

GIN is an inverted index: each key/value (or hashed path+value in `jsonb_path_ops`) points to a posting list of rows, and a bitmap scan then rechecks the exact condition. `jsonb_path_ops` stores only hashed paths-to-values so it is smaller but cannot answer key-existence. `->>` equality on a specific key is a plain scalar comparison, so a B-tree expression index is the smallest and fastest.
हिंदी: GIN inverted index है; path_ops छोटा है पर सिर्फ `@>` के लिए, और fixed key पर equality के लिए expression B-tree सबसे अच्छा है।

## [Q183. Array Data Type — Operators + Indexing](../../sql-practice/10-postgresql-specific/183-array-data-type-operators-indexing.md)

**Q.**

How do PostgreSQL arrays work? Show the containment/overlap operators, `ANY`/`ALL`, `unnest`, `array_agg`, NULL/empty-array behaviour, and which queries a GIN index accelerates.

**A.**

```sql
-- ============================================
-- SETUP (run this first)
-- ============================================

CREATE TABLE articles (id INT PRIMARY KEY, title TEXT, tags TEXT[], scores INT[]);

INSERT INTO articles VALUES
 (1,'Intro to Postgres', ARRAY['db','sql','beginner'], ARRAY[5,7,9]),
 (2,'Index Deep Dive',   ARRAY['db','performance','index'], ARRAY[8,9]),
 (3,'Docker Basics',     ARRAY['devops','docker','beginner'], ARRAY[6]),
 (4,'Tuning Queries',    ARRAY['sql','performance'], '{}'),      -- empty array
 (5,'Untagged Draft',    NULL, NULL);                            -- NULL array

-- ============================================
-- SOLUTION
-- ============================================

-- Step 1: access + length (1-based!)
SELECT id, tags[1] AS first_tag, array_length(tags,1) AS n_tags, cardinality(tags) AS c FROM articles ORDER BY id;
-- id | first_tag | n_tags | c
-- 1  | db        | 3      | 3
-- 2  | db        | 3      | 3
-- 3  | devops    | 3      | 3
-- 4  | sql       | 2      | 2
-- 5  | NULL      | NULL   | NULL

-- Step 2: contains ALL of these
SELECT id FROM articles WHERE tags @> ARRAY['sql','performance'];     -- 4

-- Step 3: overlaps ANY of these
SELECT id FROM articles WHERE tags && ARRAY['docker','index'];        -- 2, 3

-- Step 4: contained BY (every element of tags is in the given list)
SELECT id FROM articles WHERE tags <@ ARRAY['sql','performance','db','extra'];   -- 4

-- Step 5: single value tests
SELECT id FROM articles WHERE 'beginner' = ANY(tags);                 -- 1, 3
SELECT id FROM articles WHERE 'beginner' = ALL(tags);                 -- (no rows)

-- Step 6: modify (returns new arrays, does not change the row)
SELECT array_append(tags,'new') a, array_remove(tags,'db') r, array_cat(tags, ARRAY['x']) c FROM articles WHERE id = 1;
-- a = {db,sql,beginner,new} | r = {sql,beginner} | c = {db,sql,beginner,x}

-- Step 7: array -> rows, then aggregate back
SELECT t AS tag, count(*) FROM articles, unnest(tags) AS t GROUP BY t ORDER BY 2 DESC, 1;
-- beginner 2 | db 2 | performance 2 | sql 2 | devops 1 | docker 1 | index 1

SELECT array_agg(title ORDER BY id) FROM articles WHERE tags @> ARRAY['db'];
-- {"Intro to Postgres","Index Deep Dive"}

-- Step 8: edge cases (real output)
SELECT tags[0] AS zero_idx, tags[10] AS out_of_bounds FROM articles WHERE id = 1;
-- NULL | NULL                       <- no error, just NULL
SELECT ARRAY[1,2] < ARRAY[1,3] AS lt;                   -- true (element-wise compare)
SELECT id, cardinality(scores) FROM articles ORDER BY id;
-- 1:3  2:2  3:1  4:0  5:NULL         <- empty array = 0, NULL array = NULL
SELECT id FROM articles WHERE array_length(scores,1) IS NULL;   -- 4, 5  (array_length of '{}' is NULL, not 0!)

-- ============================================
-- INDEXING: GIN on array column
-- ============================================
CREATE TABLE articles_big AS
SELECT i AS id, ARRAY['t'||(i%100), 't'||(i%37), 'all'] AS tags FROM generate_series(1,30000) i;
CREATE INDEX idx_articles_big_tags ON articles_big USING GIN (tags);
ANALYZE articles_big;
SET enable_seqscan = off;      -- to prove applicability on small data

EXPLAIN SELECT id FROM articles_big WHERE tags @> ARRAY['t5'];
-- Bitmap Index Scan on idx_articles_big_tags     (uses GIN)
EXPLAIN SELECT id FROM articles_big WHERE tags && ARRAY['t5'];
-- Bitmap Index Scan on idx_articles_big_tags     (uses GIN)
EXPLAIN SELECT id FROM articles_big WHERE 't5' = ANY(tags);
-- Seq Scan (Disabled: true)                      <- ANY() is NOT indexable by GIN
```

GIN indexes each array element separately, so `@>` and `&&` become "find rows in these elements' posting lists" (intersection or union). `= ANY(col)` is a scalar-vs-array expression the operator class does not recognise, so it scans. Arrays are fine for small, tightly-owned lists; if elements need their own attributes or foreign keys, use a child table.
हिंदी: GIN हर element को अलग index करता है इसलिए `@>`/`&&` तेज़ हैं; `= ANY(col)` index नहीं use करता, इसलिए `@> ARRAY[x]` लिखो।

## [Q184. Full-Text Search — tsvector + tsquery](../../sql-practice/10-postgresql-specific/184-full-text-search-tsvector-tsquery.md)

**Q.**

Implement ranked full-text search in PostgreSQL over a `docs` table with a title and body. Cover `tsvector`, `tsquery` variants, ranking, highlighting, weights, a GIN index and a stored generated column.

**A.**

```sql
-- ============================================
-- SETUP (run this first)
-- ============================================

CREATE TABLE docs (
  id    INT PRIMARY KEY,
  title TEXT,
  body  TEXT,
  search_vec tsvector GENERATED ALWAYS AS (          -- maintained automatically
      setweight(to_tsvector('english', coalesce(title,'')), 'A') ||   -- title matches rank higher
      setweight(to_tsvector('english', coalesce(body ,'')), 'B')
  ) STORED
);

INSERT INTO docs (id, title, body) VALUES
 (1,'Postgres Indexing Guide','Learn how B-tree and GIN indexes speed up queries in PostgreSQL.'),
 (2,'Running Databases in Docker','Containers make it easy to run Postgres locally for testing.'),
 (3,'Full Text Search Basics','Use tsvector and tsquery to search documents. Ranking sorts results by relevance.'),
 (4,'Cooking Pasta','Boil water, add salt, and cook the pasta until it is al dente.'),
 (5,'Query Tuning','Slow queries can often be fixed by adding the right index; indexing matters.');

CREATE INDEX idx_docs_search ON docs USING GIN (search_vec);

-- ============================================
-- SOLUTION
-- ============================================

-- Step 1: what normalisation does (stemming, stop-words dropped, positions kept)
SELECT to_tsvector('english','The quick brown foxes were jumping over lazy dogs');
-- 'brown':3 'dog':9 'fox':4 'jump':6 'lazi':8 'quick':2

-- Step 2: the three ways to build a query
SELECT to_tsquery('english','running & databases'),
       plainto_tsquery('english','running databases'),
       websearch_to_tsquery('english','"full text" -pasta OR docker');
-- 'run' & 'databas' | 'run' & 'databas' | 'full' <-> 'text' & !'pasta' | 'docker'
-- websearch_to_tsquery accepts Google-style input and never raises syntax errors.

-- Step 3: basic matches (stemming: "index" matches "indexes" and "indexing")
SELECT id, title FROM docs WHERE search_vec @@ to_tsquery('english','index') ORDER BY id;
-- 1 Postgres Indexing Guide | 5 Query Tuning

-- Step 4: AND / OR / NOT / prefix
SELECT id FROM docs WHERE search_vec @@ to_tsquery('english','postgres & docker');            -- 2
SELECT id FROM docs WHERE search_vec @@ to_tsquery('english','postgres | pasta');             -- 1, 2, 4
SELECT id FROM docs WHERE search_vec @@ to_tsquery('english','!pasta & (search | index:*)');  -- 1, 3, 5

-- Step 5: ranking (title weight A beats body weight B)
SELECT id, title, round(ts_rank(search_vec, q)::numeric, 4) AS rank
FROM docs, to_tsquery('english','index') q
WHERE search_vec @@ q
ORDER BY rank DESC, id;
-- id | title                   | rank
-- 1  | Postgres Indexing Guide | 0.6687   <- "Indexing" in the title (weight A)
-- 5  | Query Tuning            | 0.3040   <- only in body

-- Step 6: highlight snippets
SELECT id, ts_headline('english', body, to_tsquery('english','index'),
                       'StartSel=<<, StopSel=>>, MaxWords=12, MinWords=5')
FROM docs WHERE id IN (1,5) ORDER BY id;
-- 1 | <<indexes>> speed up queries in PostgreSQL
-- 5 | adding the right <<index>>; <<indexing>> matters.

-- Step 7: language config matters
SELECT id FROM docs WHERE to_tsvector('english', body) @@ to_tsquery('english','running');  -- 2 (stems run/running)
SELECT id FROM docs WHERE to_tsvector('simple',  body) @@ to_tsquery('simple','running');   -- no rows (no stemming; body has "run")

-- Step 8: stop-words produce empty values
SELECT to_tsvector('english','the and of'), to_tsquery('english','the');
-- (empty) | (empty)   <- and PostgreSQL emits a NOTICE "text-search query contains only stop words"

-- Step 9: index is used on larger data (30,000 rows)
CREATE TABLE docs_big AS
SELECT i AS id, to_tsvector('english','word'||(i%500)||' filler text number '||i) AS v FROM generate_series(1,30000) i;
CREATE INDEX idx_docs_big ON docs_big USING GIN (v);
ANALYZE docs_big;
EXPLAIN SELECT id FROM docs_big WHERE v @@ to_tsquery('english','word42');
-- Bitmap Heap Scan on docs_big
--   Recheck Cond: (v @@ '''word42'''::tsquery)
--   ->  Bitmap Index Scan on idx_docs_big
```

Both document and query go through the same text-search configuration, so "indexes", "indexing" and "index" reduce to the same lexeme and match. A GIN index stores lexeme -> row lists, and a stored generated tsvector avoids recomputing `to_tsvector` on every query or needing a trigger.
हिंदी: Document और query एक ही config से गुज़रते हैं इसलिए stemming से शब्द match होते हैं; generated tsvector पर GIN index सबसे तेज़ रहता है।

## [Q185. PostgreSQL LISTEN / NOTIFY — Real-Time Events](../../sql-practice/10-postgresql-specific/185-listen-notify.md)

**Q.**

What is LISTEN/NOTIFY in PostgreSQL? How does it work? Build a real-time notification system using LISTEN/NOTIFY with Node.js. When should you use it vs a dedicated message queue?

**A.**

```sql
-- ============================================
-- HOW IT WORKS
-- ============================================

-- Session A (subscriber):
LISTEN new_orders;        -- subscribe to channel "new_orders"
LISTEN user_updates;      -- can listen to multiple channels

-- Session B (publisher):
BEGIN;
  INSERT INTO orders (user_id, amount, status)
  VALUES (42, 149.99, 'pending');
  NOTIFY new_orders, '{"order_id": 1234, "user_id": 42}';  -- payload (max 8000 chars)
COMMIT;
-- ← Notification fires AFTER COMMIT (not during transaction)
-- If transaction rolls back → NOTIFY is NOT sent! ← transactionally safe!

-- Session A receives immediately after Session B commits:
-- Asynchronous notification received:
-- channel = "new_orders"
-- payload = {"order_id": 1234, "user_id": 42}
-- pid     = 12345  (Session B's backend PID)

-- ============================================
-- TRIGGER-BASED NOTIFY (practical pattern)
-- ============================================

-- Auto-notify on every INSERT — no need to add NOTIFY to every query!

CREATE OR REPLACE FUNCTION notify_new_order()
RETURNS TRIGGER AS $$
BEGIN
  PERFORM pg_notify(
    'new_orders',
    json_build_object(
      'id',      NEW.id,
      'user_id', NEW.user_id,
      'amount',  NEW.amount,
      'status',  NEW.status
    )::text
  );
  RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trigger_notify_new_order
  AFTER INSERT ON orders
  FOR EACH ROW
  EXECUTE FUNCTION notify_new_order();

-- Now ANY insert triggers a notification automatically:
INSERT INTO orders (user_id, amount, status) VALUES (42, 149.99, 'pending');
-- ← Automatically fires: pg_notify('new_orders', '{"id":1, "user_id":42, ...}')

-- ============================================
-- UPDATE NOTIFICATION (notify on status change)
-- ============================================

CREATE OR REPLACE FUNCTION notify_order_status_change()
RETURNS TRIGGER AS $$
BEGIN
  IF OLD.status IS DISTINCT FROM NEW.status THEN  -- only fire on actual status change
    PERFORM pg_notify(
      'order_status_changed',
      json_build_object(
        'id',         NEW.id,
        'user_id',    NEW.user_id,
        'old_status', OLD.status,
        'new_status', NEW.status
      )::text
    );
  END IF;
  RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trigger_order_status
  AFTER UPDATE OF status ON orders
  FOR EACH ROW
  EXECUTE FUNCTION notify_order_status_change();

-- ============================================
-- NODE.JS SUBSCRIBER (pg library)
-- ============================================

/*
const { Client } = require('pg');

async function startOrderListener() {
  const client = new Client({
    host: 'localhost',
    database: 'myapp',
    user: 'postgres',
    password: 'secret'
  });

  await client.connect();

  // Subscribe to channels
  await client.query('LISTEN new_orders');
  await client.query('LISTEN order_status_changed');

  console.log('Listening for order events...');

  // Handle notifications
  client.on('notification', async (msg) => {
    const payload = JSON.parse(msg.payload);

    if (msg.channel === 'new_orders') {
      console.log('New order:', payload);
      // Push to WebSocket clients:
      wss.clients.forEach(ws => {
        if (ws.userId === payload.user_id) {
          ws.send(JSON.stringify({ type: 'order_created', data: payload }));
        }
      });
      // Or add to job queue:
      await queue.add('send-confirmation-email', payload);
    }

    if (msg.channel === 'order_status_changed') {
      console.log('Order status changed:', payload);
      // Real-time update to customer UI
      await pushNotificationToUser(payload.user_id, {
        message: `Order ${payload.id} is now ${payload.new_status}`
      });
    }
  });

  // Handle connection errors — reconnect on disconnect!
  client.on('error', async (err) => {
    console.error('Listener connection error:', err);
    await reconnectWithBackoff();
  });
}

// IMPORTANT: Use a DEDICATED connection for LISTEN (not from connection pool!)
// Pool connections are borrowed/returned — UNLISTEN happens on connection return
// A dedicated persistent connection is required for LISTEN
startOrderListener();
*/

-- ============================================
-- ARCHITECTURE: POSTGRES NOTIFY + WEBSOCKETS
-- ============================================

/*
                 ┌──────────────────────────────────────┐
                 │           PostgreSQL                  │
                 │                                       │
  Application ──→│ INSERT/UPDATE → TRIGGER → pg_notify  │
                 │                          (channel)   │
                 └──────────────────────────────────────┘
                                    │
                            NOTIFY delivered
                                    │
                 ┌──────────────────▼──────────────────┐
                 │         Node.js Listener             │
                 │  (dedicated pg.Client connection)    │
                 │  client.on('notification', handler)  │
                 └──────────────────────────────────────┘
                          │               │
               Process event        Push to WebSocket
               (send email,          clients / SSE /
                queue job)           real-time UI update
*/

-- ============================================
-- MULTI-INSTANCE SCALING (Multiple Node Processes)
-- ============================================

/*
Problem: 3 Node.js instances, each has a LISTEN connection.
A notification goes to ALL listeners — all 3 instances will process the same event!

Solution 1: Use a coordinator (Redis pub/sub or sticky sessions)
Solution 2: Idempotent processing — each handler checks if already processed:
  - Insert to processed_events table with ON CONFLICT DO NOTHING
  - Only process if INSERT succeeds (1 row affected)

Solution 3: Advisory lock — first to acquire processes, others skip:
  IF NOT pg_try_advisory_lock(order_id) THEN RETURN; END IF;
  -- process event
  pg_advisory_unlock(order_id);

In practice: for 3-5 instances, idempotency is simplest.
For larger deployments: use a message queue (NOTIFY triggers queue push, consumers process from queue)
*/

-- ============================================
-- WHEN TO USE LISTEN/NOTIFY vs MESSAGE QUEUE
-- ============================================

/*
Use LISTEN/NOTIFY when:
  ✅ Events originate from DB changes (INSERT/UPDATE triggers)
  ✅ Small payload (< 8000 chars)
  ✅ Low-to-medium volume (< 10,000 events/second)
  ✅ You want to avoid external infrastructure (Redis, RabbitMQ, Kafka)
  ✅ Event triggers need to be transactionally safe (NOTIFY on rollback = not sent)
  ✅ Simple fan-out to connected clients (admin dashboard, real-time updates)

Use message queue (Redis Pub/Sub, RabbitMQ, Kafka) when:
  ❌ LISTEN/NOTIFY doesn't persist messages — if listener is down, notifications are lost!
     → Kafka/RabbitMQ retain messages until consumed
  ❌ Need guaranteed delivery (exactly-once, at-least-once semantics)
  ❌ Very high volume (100,000+ events/sec)
  ❌ Complex routing (topic filters, dead-letter queues, delayed messages)
  ❌ Cross-service messaging (events from non-Postgres sources)
  ❌ Large payloads (> 8KB)

Hybrid: NOTIFY + outbox pattern
  INSERT into orders + INSERT into outbox table (same transaction)
  Trigger NOTIFY → app reads from outbox table
  Outbox guarantees persistence even if listener was down
*/

-- ============================================
-- PRACTICAL: ONLINE USER STATUS
-- ============================================

-- Track which users are currently connected via LISTEN:
CREATE TABLE user_presence (
  user_id    INT PRIMARY KEY,
  status     VARCHAR(20) DEFAULT 'online',
  last_seen  TIMESTAMPTZ DEFAULT NOW()
);

-- When user connects: notify others
-- When user disconnects (pg connection closes): trigger cleanup
CREATE OR REPLACE FUNCTION notify_user_online()
RETURNS TRIGGER AS $$
BEGIN
  PERFORM pg_notify('user_presence', json_build_object(
    'user_id', NEW.user_id,
    'status', NEW.status
  )::text);
  RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trg_user_presence
  AFTER INSERT OR UPDATE ON user_presence
  FOR EACH ROW EXECUTE FUNCTION notify_user_online();
```

NOTIFY fires after COMMIT within the same transaction context — this transactional guarantee means no spurious notifications for rolled-back changes. Each listening connection is maintained by PostgreSQL's background process and receives notifications via the async message channel without polling. Triggers automate NOTIFY so application code doesn't need to manually call pg_notify on every relevant operation.
हिंदी: NOTIFY COMMIT के बाद fire होता है — rollback पर notification नहीं जाती (transactionally safe)। Trigger + pg_notify = auto notification, application code में manually नहीं।

## [Q186. LATERAL JOIN with Function](../../sql-practice/10-postgresql-specific/186-lateral-join-with-function.md)

**Q.**

Use `LATERAL` to call a set-returning function (or subquery) once per row of another table: "last 2 orders per customer" via a SQL function, keeping customers with no orders. Explain `CROSS JOIN LATERAL` vs `LEFT JOIN LATERAL ... ON true`.

**A.**

```sql
-- ============================================
-- SETUP (run this first) - verified on PostgreSQL 18.6 (PGlite)
-- ============================================

CREATE TABLE customers (id INT PRIMARY KEY, name TEXT, tier TEXT);
CREATE TABLE orders (id INT PRIMARY KEY, customer_id INT, amount NUMERIC(10,2), created_at DATE);

INSERT INTO customers VALUES (1,'Asha','gold'),(2,'Bilal','silver'),(3,'Chen','gold'),(4,'Divya','bronze');  -- Divya: no orders
INSERT INTO orders VALUES
 (1,1,120.00,'2024-01-05'),(2,1,80.00,'2024-02-10'),(3,1,200.00,'2024-03-15'),(4,1,50.00,'2024-04-01'),
 (5,2,300.00,'2024-01-20'),(6,2,45.00,'2024-03-02'),
 (7,3,75.00,'2024-02-14');

CREATE FUNCTION recent_orders(p_customer INT, p_limit INT)
RETURNS TABLE (order_id INT, amount NUMERIC, created_at DATE)
LANGUAGE sql STABLE AS $$
  SELECT id, amount, created_at FROM orders
  WHERE customer_id = p_customer ORDER BY created_at DESC LIMIT p_limit
$$;

-- ============================================
-- SOLUTION
-- ============================================

-- Step 1: CROSS JOIN LATERAL - customers with no orders disappear
SELECT c.name, r.order_id, r.amount, r.created_at
FROM customers c
CROSS JOIN LATERAL recent_orders(c.id, 2) r
ORDER BY c.id, r.created_at DESC;
-- name  | order_id | amount | created_at
-- Asha  | 4        | 50.00  | 2024-04-01
-- Asha  | 3        | 200.00 | 2024-03-15
-- Bilal | 6        | 45.00  | 2024-03-02
-- Bilal | 5        | 300.00 | 2024-01-20
-- Chen  | 7        | 75.00  | 2024-02-14        <- Divya missing

-- Step 2: LEFT JOIN LATERAL ... ON true - keep customers without orders
SELECT c.name, r.order_id, r.amount
FROM customers c
LEFT JOIN LATERAL recent_orders(c.id, 2) r ON true
ORDER BY c.id, r.created_at DESC;
-- Asha 4 50.00 | Asha 3 200.00 | Bilal 6 45.00 | Bilal 5 300.00 | Chen 7 75.00 | Divya NULL NULL

-- Step 3: functions in FROM are implicitly LATERAL (comma form), so LATERAL keyword is optional for functions
SELECT c.name, r.order_id FROM customers c, recent_orders(c.id, 1) r ORDER BY c.id;
-- Asha 4 | Bilal 6 | Chen 7

-- Step 4: aggregate per outer row with a LATERAL subquery
SELECT c.name, s.total, s.n
FROM customers c
CROSS JOIN LATERAL (
  SELECT sum(amount) AS total, count(*) AS n FROM orders o WHERE o.customer_id = c.id
) s
ORDER BY c.id;
-- Asha 450.00 4 | Bilal 345.00 2 | Chen 75.00 1 | Divya NULL 0     <- aggregate subquery always returns 1 row

-- Step 5: variable-length expansion per row
SELECT c.name, g.d
FROM customers c
CROSS JOIN LATERAL generate_series(1, CASE c.tier WHEN 'gold' THEN 2 ELSE 1 END) AS g(d)
ORDER BY c.id, g.d;
-- Asha 1,2 | Bilal 1 | Chen 1,2 | Divya 1

-- Step 6: unnest an expression built from the outer row
SELECT c.name, j.k FROM customers c
CROSS JOIN LATERAL unnest(ARRAY[c.name, upper(c.tier)]) AS j(k) WHERE c.id <= 2 ORDER BY 1,2;
-- Asha Asha | Asha GOLD | Bilal Bilal | Bilal SILVER
```

The planner executes the right side as a parameterised nested loop: for each outer row it passes `c.id` in and gets 0..N rows back, which makes "top-N per group" cheap with an index on `(customer_id, created_at DESC)`. `LEFT JOIN LATERAL ... ON true` is a left join with a condition that is always true, so only emptiness of the lateral result decides whether the NULL row appears.
हिंदी: हर outer row के लिए right side parameter के साथ चलता है; `LEFT JOIN ... ON true` खाली result पर भी outer row बचाता है।

## [Q187. PgSQL Row-Level Security (RLS)](../../sql-practice/10-postgresql-specific/187-pgsql-row-level-security-rls.md)

**Q.**

Your SaaS app stores all tenants' invoices in one table. How do you make sure a connection acting for tenant 1 can never read, update, or insert tenant 2's rows — even if a developer forgets the `WHERE tenant_id = ...`? Show how RLS policies enforce this in the database.

**A.**

```sql
-- ============================================
-- SETUP (run this first)  -- verified on PostgreSQL 18 (PGlite)
-- ============================================

CREATE TABLE invoices (
  id         INT PRIMARY KEY,
  tenant_id  INT NOT NULL,
  amount     NUMERIC,
  note       TEXT
);

INSERT INTO invoices VALUES
  (1, 1, 100, 'a'), (2, 1, 250, 'b'),
  (3, 2, 999, 'c'), (4, 2,  50, 'd');

-- Application role (NOT superuser, NOT table owner -> RLS applies to it)
CREATE ROLE app_user NOLOGIN;
GRANT SELECT, INSERT, UPDATE, DELETE ON invoices TO app_user;

-- ============================================
-- SOLUTION
-- ============================================

-- Step 1: turn RLS on (default-deny for non-owners once enabled)
ALTER TABLE invoices ENABLE ROW LEVEL SECURITY;
-- Step 2: make even the table owner obey policies (superusers/BYPASSRLS still bypass)
ALTER TABLE invoices FORCE ROW LEVEL SECURITY;

-- Step 3: one policy for all commands, tenant id comes from a session setting
CREATE POLICY tenant_isolation ON invoices
  FOR ALL TO app_user
  USING      (tenant_id = current_setting('app.tenant_id')::int)  -- which rows are visible
  WITH CHECK (tenant_id = current_setting('app.tenant_id')::int); -- which rows may be written

-- Step 4: act as tenant 1 (in a real app: SET LOCAL at start of each transaction)
SET ROLE app_user;
SET app.tenant_id = '1';

SELECT * FROM invoices ORDER BY id;           -- no WHERE needed!
INSERT INTO invoices VALUES (5, 2, 1, 'evil');-- tries to write into tenant 2
UPDATE invoices SET amount = 0 WHERE id = 3;  -- tenant 2's row: silently 0 rows updated
DELETE FROM invoices WHERE id = 3;            -- silently 0 rows deleted

SET app.tenant_id = '2';
SELECT * FROM invoices ORDER BY id;

RESET ROLE;
SELECT count(*) FROM invoices;                -- superuser bypasses RLS

-- ============================================
-- EXPECTED OUTPUT (real output seen)
-- ============================================

-- As tenant 1:
-- id | tenant_id | amount | note
-- ---+-----------+--------+------
-- 1  | 1         | 100    | a
-- 2  | 1         | 250    | b
--
-- INSERT (5,2,...) -> ERROR: new row violates row-level security policy for table "invoices"
-- UPDATE id=3      -> UPDATE 0   (row is invisible, not an error)
-- DELETE id=3      -> DELETE 0
--
-- As tenant 2:
-- 3 | 2 | 999 | c
-- 4 | 2 |  50 | d
--
-- After RESET ROLE (superuser): count = 4   (bypasses RLS)
-- pg_policies: tenant_isolation | cmd = ALL
```

Once RLS is enabled the planner adds the policy's `USING` expression to every scan, so invisible rows can't leak via SELECT/UPDATE/DELETE; `WITH CHECK` rejects writes that would land outside the tenant. Tenant identity is passed through a custom GUC (`app.tenant_id`), so one policy serves all tenants.
हिंदी: USING = कौन सी rows दिखें, WITH CHECK = कौन सी rows लिखी जा सकें; tenant id session setting से आती है।

## [Q188. Inheritance in PostgreSQL](../../sql-practice/10-postgresql-specific/188-inheritance-in-postgresql.md)

**Q.**

What is table inheritance (`INHERITS`) in PostgreSQL? Show how parent queries include child rows, how to query `ONLY` the parent, and the limitations (unique keys, foreign keys). When would you use it today versus declarative partitioning?

**A.**

```sql
-- ============================================
-- SETUP (run this first)
-- ============================================

CREATE TABLE vehicles (
  id         SERIAL PRIMARY KEY,
  plate      TEXT NOT NULL,
  created_at DATE DEFAULT '2024-01-01'
);
CREATE TABLE cars   (doors      INT) INHERITS (vehicles);
CREATE TABLE trucks (payload_kg INT) INHERITS (vehicles);

INSERT INTO vehicles (plate)          VALUES ('GEN-001');
INSERT INTO cars     (plate, doors)   VALUES ('CAR-100', 4), ('CAR-200', 2);
INSERT INTO trucks   (plate, payload_kg) VALUES ('TRK-900', 8000);

-- ============================================
-- SOLUTION
-- ============================================

-- Step 1: parent query includes all children; tableoid tells which table a row lives in
SELECT tableoid::regclass AS source, id, plate FROM vehicles ORDER BY id;
-- source   | id | plate
-- vehicles | 1  | GEN-001
-- cars     | 2  | CAR-100
-- cars     | 3  | CAR-200
-- trucks   | 4  | TRK-900
-- (ids 1-4 come from the parent's one shared sequence; children inherit the DEFAULT, not a separate sequence)

-- Step 2: ONLY = just the parent's own rows
SELECT tableoid::regclass AS source, id, plate FROM ONLY vehicles;
-- vehicles | 1 | GEN-001

-- Step 3: child has its own extra columns
SELECT * FROM cars ORDER BY id;
-- id | plate   | created_at | doors
-- 2  | CAR-100 | 2024-01-01 | 4
-- 3  | CAR-200 | 2024-01-01 | 2

-- Step 4: UPDATE/DELETE on the parent also reach children
UPDATE vehicles SET plate = plate || '-X' WHERE plate LIKE 'CAR-1%';
SELECT plate FROM cars ORDER BY id;
-- CAR-100-X
-- CAR-200
UPDATE ONLY vehicles SET plate = 'NOPE' WHERE plate LIKE 'CAR%';   -- 0 rows: no parent-only row matches

-- Step 5: the catalog view
SELECT inhrelid::regclass AS child, inhparent::regclass AS parent FROM pg_inherits ORDER BY 1;
-- cars   | vehicles
-- trucks | vehicles

-- Step 6: schema changes on the parent cascade down
ALTER TABLE vehicles ADD COLUMN color TEXT DEFAULT 'white';
SELECT * FROM trucks;
-- id | plate   | created_at | payload_kg | color
-- 4  | TRK-900 | 2024-01-01 | 8000       | white

-- ============================================
-- LIMITATIONS (real output)
-- ============================================

-- (a) Primary key is NOT inherited -> duplicate id across the hierarchy
INSERT INTO cars (id, plate, doors) VALUES (1, 'DUP', 4);          -- succeeds!
SELECT id, plate FROM vehicles WHERE id = 1 ORDER BY plate;
-- 1 | DUP
-- 1 | GEN-001

-- (b) Foreign keys only see the parent's own rows
CREATE TABLE service_log (vehicle_id INT REFERENCES vehicles(id), note TEXT);
INSERT INTO service_log VALUES (2, 'oil change');       -- id 2 lives in cars
-- ERROR: insert or update on table "service_log" violates foreign key constraint "service_log_vehicle_id_fkey"

-- (c) Detach a child
ALTER TABLE cars NO INHERIT vehicles;
SELECT count(*) FROM vehicles;                           -- 2 (GEN-001 + trucks' TRK-900; the 3 cars rows no longer included)

-- (d) Cannot drop parent while children depend on it
DROP TABLE vehicles;
-- ERROR: cannot drop table vehicles because other objects depend on it    (use DROP ... CASCADE)
```

Inheritance is just a catalog link (`pg_inherits`): a scan of the parent becomes an Append over parent plus each child. Each table is physically independent, so indexes and constraints are per table; that independence is both the flexibility and the limitation (no global uniqueness, FKs ignore children).
हिंदी: Inheritance सिर्फ़ catalog link है; parent scan = parent + सभी children का Append, इसलिए constraints हर table के अपने होते हैं।

## [Q189. Table Partitioning in PgSQL (Declarative)](../../sql-practice/10-postgresql-specific/189-table-partitioning-pgsql-declarative.md)

**Q.**

Create a RANGE-partitioned `events` table by month in PostgreSQL. Show row routing, partition pruning in EXPLAIN, a DEFAULT partition, ATTACH/DETACH for zero-downtime lifecycle, partitioned indexes, and the primary-key restriction. Mention HASH and LIST.

**A.**

```sql
-- ============================================
-- SETUP (run this first)
-- ============================================

CREATE TABLE events (
  id         BIGINT GENERATED ALWAYS AS IDENTITY,
  user_id    INT NOT NULL,
  event_type TEXT NOT NULL,
  created_at TIMESTAMPTZ NOT NULL,
  region     TEXT,
  PRIMARY KEY (id, created_at)               -- partition key must be part of the PK / any UNIQUE
) PARTITION BY RANGE (created_at);

CREATE TABLE events_2024_01 PARTITION OF events FOR VALUES FROM ('2024-01-01') TO ('2024-02-01');  -- upper bound EXCLUSIVE
CREATE TABLE events_2024_02 PARTITION OF events FOR VALUES FROM ('2024-02-01') TO ('2024-03-01');
CREATE TABLE events_default PARTITION OF events DEFAULT;                                           -- catch-all

INSERT INTO events (user_id, event_type, created_at, region) VALUES
 (1,'login',   '2024-01-10 08:00+00','eu'),
 (2,'login',   '2024-01-31 23:59:59+00','us'),
 (1,'purchase','2024-02-01 00:00:00+00','eu'),   -- boundary: goes to Feb
 (3,'logout',  '2024-02-15 12:00+00','us'),
 (4,'login',   '2024-05-05 09:00+00','eu');      -- no May partition -> default

-- ============================================
-- SOLUTION
-- ============================================

-- Step 1: routing
SELECT tableoid::regclass AS partition, id, user_id, created_at FROM events ORDER BY id;
-- partition      | id | user_id | created_at
-- events_2024_01 | 1  | 1       | 2024-01-10 08:00:00+00
-- events_2024_01 | 2  | 2       | 2024-01-31 23:59:59+00
-- events_2024_02 | 3  | 1       | 2024-02-01 00:00:00+00   <- exclusive upper bound of Jan
-- events_2024_02 | 4  | 3       | 2024-02-15 12:00:00+00
-- events_default | 5  | 4       | 2024-05-05 09:00:00+00

-- Step 2: pruning with a plain range
EXPLAIN (COSTS OFF) SELECT * FROM events WHERE created_at >= '2024-02-01' AND created_at < '2024-03-01';
-- Seq Scan on events_2024_02 events             <- ONE partition only
--   Filter: (created_at >= ... AND created_at < ...)

-- Step 3: wrapping the key in a function defeats pruning
EXPLAIN (COSTS OFF) SELECT * FROM events WHERE date_trunc('month', created_at) = '2024-02-01';
-- Append -> Seq Scan on events_2024_01, events_2024_02, events_default   (all partitions)

-- Step 4: filter on a non-key column also scans all
EXPLAIN (COSTS OFF) SELECT * FROM events WHERE user_id = 1;
-- Append -> all 3 partitions

-- Step 5: an index on the parent is created on every partition (and future ones)
CREATE INDEX idx_events_user ON events (user_id, created_at);
SELECT relname, relkind FROM pg_class
WHERE relname LIKE 'idx_events_user%' OR relname LIKE 'events_%_user_id_created_at_idx' ORDER BY 1;
-- events_2024_01_user_id_created_at_idx | i
-- events_2024_02_user_id_created_at_idx | i
-- events_default_user_id_created_at_idx | i
-- idx_events_user                       | I   <- 'I' = partitioned index (metadata only)

-- Step 6: lifecycle - load offline, then ATTACH (brief lock only)
CREATE TABLE events_2024_03 (LIKE events INCLUDING DEFAULTS INCLUDING CONSTRAINTS);
ALTER TABLE events_2024_03 ADD CONSTRAINT chk_mar
  CHECK (created_at >= '2024-03-01' AND created_at < '2024-04-01');   -- lets ATTACH skip the validation scan
ALTER TABLE events ATTACH PARTITION events_2024_03 FOR VALUES FROM ('2024-03-01') TO ('2024-04-01');

-- Step 7: overlap is rejected
CREATE TABLE events_2024_02_dup PARTITION OF events FOR VALUES FROM ('2024-02-15') TO ('2024-02-20');
-- ERROR: partition "events_2024_02_dup" would overlap partition "events_2024_02"

-- Step 8: retire a month
ALTER TABLE events DETACH PARTITION events_2024_01;    -- (PG14+: DETACH ... CONCURRENTLY)
SELECT count(*) FROM events;                           -- 3  (the 2 Jan rows left with the partition)
SELECT count(*) FROM events_2024_01;                   -- 2  (still a normal table -> archive, then DROP)
DROP TABLE events_2024_01;

-- ============================================
-- ERRORS you will meet (real messages)
-- ============================================
CREATE TABLE events_nodefault (id INT, created_at DATE NOT NULL) PARTITION BY RANGE (created_at);
CREATE TABLE events_nd_jan PARTITION OF events_nodefault FOR VALUES FROM ('2024-01-01') TO ('2024-02-01');
INSERT INTO events_nodefault VALUES (1,'2024-06-01');
-- ERROR: no partition of relation "events_nodefault" found for row

CREATE TABLE bad_pk (id INT PRIMARY KEY, created_at DATE NOT NULL) PARTITION BY RANGE (created_at);
-- ERROR: unique constraint on partitioned table must include all partitioning columns

-- ============================================
-- HASH and LIST
-- ============================================
CREATE TABLE users_h (id INT, name TEXT) PARTITION BY HASH (id);
CREATE TABLE users_h0 PARTITION OF users_h FOR VALUES WITH (MODULUS 2, REMAINDER 0);
CREATE TABLE users_h1 PARTITION OF users_h FOR VALUES WITH (MODULUS 2, REMAINDER 1);
INSERT INTO users_h SELECT i, 'u'||i FROM generate_series(1,10) i;
SELECT tableoid::regclass, count(*) FROM users_h GROUP BY 1 ORDER BY 1;
-- users_h0 | 2
-- users_h1 | 8       <- hash split is NOT guaranteed even on 10 rows

CREATE TABLE regions_l (id INT, region TEXT NOT NULL) PARTITION BY LIST (region);
CREATE TABLE regions_eu PARTITION OF regions_l FOR VALUES IN ('eu','uk');
INSERT INTO regions_l VALUES (1,'eu'),(2,'uk');         -- both land in regions_eu
```

Partition bounds are stored in the catalog, so at plan time (and at run time for parameters) PostgreSQL compares the WHERE clause to the bounds and drops non-matching partitions from the Append. Unique indexes are enforced per partition, hence the PK must include the partition key. ATTACH with a matching CHECK constraint avoids a full scan, making new-period rollout nearly instant.
हिंदी: Bounds catalog में रहते हैं, इसलिए planner मेल न खाने वाले partitions हटा देता है; uniqueness per-partition है, इसलिए PK में partition key चाहिए।

## [Q190. PgSQL Extensions — pg_trgm, uuid-ossp, pgcrypto](../../sql-practice/10-postgresql-specific/190-pgsql-extensions-pg-trgm-uuid-ossp-pgcrypto.md)

**Q.**

What are PostgreSQL extensions and how do you install them? Show fuzzy/substring search with `pg_trgm` (and its GIN index), UUID generation with `uuid-ossp` (vs built-in `gen_random_uuid`), and password hashing / digests / encryption with `pgcrypto`.

**A.**

```sql
-- ============================================
-- SETUP (run this first; needs superuser or a trusted extension; per database)
-- ============================================

CREATE EXTENSION IF NOT EXISTS pg_trgm;
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";     -- hyphen in name => must be quoted
CREATE EXTENSION IF NOT EXISTS pgcrypto;

SELECT extname, extversion FROM pg_extension ORDER BY 1;
-- pg_trgm   | 1.6
-- pgcrypto  | 1.4
-- plpgsql   | 1.0
-- uuid-ossp | 1.1
-- (versions from PostgreSQL 18.6 in PGlite)

-- ============================================
-- SOLUTION 1: pg_trgm
-- ============================================

SELECT show_trgm('postgres');
-- {"  p"," po",es ,gre,ost,pos,res,stg,tgr}      (3-character windows, padded)

SELECT round(similarity('postgres','postgress')::numeric,3) AS s1,
       round(similarity('postgres','mysql')::numeric,3)     AS s2,
       'postgres' % 'postgress'                              AS is_similar;
-- s1 = 0.727 | s2 = 0.000 | is_similar = true       (% uses pg_trgm.similarity_threshold, default 0.3)

CREATE TABLE customers (id SERIAL PRIMARY KEY, name TEXT);
INSERT INTO customers (name) VALUES
 ('Aditya Ranjan'),('Adithya Ranjan'),('Aditi Rao'),('Rohan Mehta'),
 ('Priya Sharma'),('Priyanka Sharma'),('Ravi Kumar');

-- Typo-tolerant lookup
SELECT name, round(similarity(name,'Adityaa Ranjn')::numeric,3) AS sim
FROM customers WHERE name % 'Adityaa Ranjn' ORDER BY sim DESC, name;
-- Aditya Ranjan  | 0.556
-- Adithya Ranjan | 0.381
-- Aditi Rao      | 0.333

-- Index for LIKE '%...%' / ILIKE / similarity on 30,000 rows
CREATE TABLE names_big AS SELECT i AS id, md5(i::text) AS name FROM generate_series(1,30000) i;
CREATE INDEX idx_names_trgm ON names_big USING GIN (name gin_trgm_ops);
ANALYZE names_big;
SET enable_seqscan = off;      -- to show applicability on this small table
EXPLAIN SELECT id FROM names_big WHERE name ILIKE '%abcd%';
-- Bitmap Index Scan on idx_names_trgm      <- a plain B-tree can NOT serve a leading wildcard
EXPLAIN SELECT id FROM names_big WHERE name % 'abcdef12';
-- Bitmap Index Scan on idx_names_trgm
RESET enable_seqscan;

-- ============================================
-- SOLUTION 2: uuid-ossp (and the built-in alternative)
-- ============================================

SELECT length(uuid_generate_v4()::text) AS len;                 -- 36 (random UUID)
SELECT uuid_generate_v5(uuid_ns_url(), 'https://example.com');  -- deterministic (name-based)
-- 4fd35a71-71ef-5a55-a9d9-aa75c889a6d0        (same input -> same UUID, always)
SELECT length(gen_random_uuid()::text) AS len;                  -- 36; built into core since PG13, no extension needed

-- ============================================
-- SOLUTION 3: pgcrypto
-- ============================================

CREATE TABLE app_users (id SERIAL PRIMARY KEY, email TEXT, pwd_hash TEXT);
INSERT INTO app_users (email, pwd_hash) VALUES ('a@x.com', crypt('s3cret', gen_salt('bf', 8)));   -- bcrypt, cost 8

SELECT email,
       pwd_hash = crypt('s3cret', pwd_hash) AS right_pw,
       pwd_hash = crypt('wrong',  pwd_hash) AS wrong_pw,
       left(pwd_hash, 7)                    AS prefix
FROM app_users;
-- email   | right_pw | wrong_pw | prefix
-- a@x.com | true     | false    | $2a$08$           <- bcrypt, salt+cost embedded in the hash

SELECT encode(digest('hello','sha256'),'hex');
-- 2cf24dba5fb0a30e26e83b2ac5b9e29e1b161e5c1fa7425e73043362938b9824
SELECT encode(hmac('payload','key','sha256'),'hex');
-- 5d98b45c90a207fa998ce639fea6f02ecc8cc3f36fef81d694fb856b4d0a28ca
SELECT pgp_sym_decrypt(pgp_sym_encrypt('card-4111','passphrase'),'passphrase');   -- card-4111
SELECT length(gen_random_bytes(16));                                              -- 16

-- ============================================
-- What PGlite could not do
-- ============================================
CREATE EXTENSION pg_stat_statements;
-- ERROR: extension "pg_stat_statements" is not available   (not bundled in this WASM build; works on a real server
-- with shared_preload_libraries = 'pg_stat_statements' + restart. Not verified here.)
```

An extension is a versioned bundle (`.control` + SQL script + shared library) registered in `pg_extension`, so objects are created, upgraded (`ALTER EXTENSION ... UPDATE`) and dropped as a unit. Trigram GIN indexes break each string into 3-character chunks, so a substring search becomes a posting-list intersection. bcrypt in `crypt()` embeds salt and cost in the hash string, so verification just re-hashes with the stored value.
हिंदी: Extension एक versioned bundle है; trigram index तीन-अक्षर टुकड़ों से `%x%` search तेज़ करता है, और crypt() hash में salt व cost खुद रहते हैं।

## [Q191. PgSQL VACUUM — Regular vs VACUUM FULL](../../sql-practice/10-postgresql-specific/191-pgsql-vacuum-regular-vs-full.md)

**Q.**

Our `order_events` table has 10,000 rows and we delete half of them. Disk usage does not drop. Explain what plain `VACUUM` does vs `VACUUM FULL`, prove it with table sizes, and say which one is safe to run in production.

**A.**

```sql
-- ============================================
-- SETUP (run this first)  -- PostgreSQL
-- ============================================

-- autovacuum disabled ONLY so the demo is deterministic. Never do this in prod.
CREATE TABLE order_events (
  id       SERIAL PRIMARY KEY,
  order_id INT,
  status   TEXT,
  payload  TEXT
) WITH (autovacuum_enabled = false);

INSERT INTO order_events (order_id, status, payload)
SELECT g, 'new', repeat('x', 200) FROM generate_series(1, 10000) g;

-- ============================================
-- SOLUTION
-- ============================================

-- Step 1: size right after load
SELECT pg_size_pretty(pg_relation_size('order_events')) AS size_initial;

-- Step 2: delete every even id -> 5000 dead tuples, file does NOT shrink
DELETE FROM order_events WHERE id % 2 = 0;
SELECT pg_size_pretty(pg_relation_size('order_events')) AS size_after_delete;

-- Step 3: plain VACUUM -> dead space becomes reusable, file size unchanged
VACUUM order_events;
SELECT pg_size_pretty(pg_relation_size('order_events')) AS size_after_vacuum;

-- Step 4: new inserts REUSE the freed space (file does not grow)
INSERT INTO order_events (order_id, status, payload)
SELECT g, 'new', repeat('x', 200) FROM generate_series(1, 5000) g;
SELECT pg_size_pretty(pg_relation_size('order_events')) AS size_after_reinsert;

-- Step 5: delete again, then VACUUM FULL -> table rewritten, file shrinks
DELETE FROM order_events WHERE id % 2 = 0;
VACUUM FULL order_events;   -- ACCESS EXCLUSIVE lock: reads AND writes blocked
SELECT pg_size_pretty(pg_relation_size('order_events')) AS size_after_full;
SELECT count(*) FROM order_events;

-- ============================================
-- EXPECTED OUTPUT (real, PGlite = PostgreSQL 18)
-- ============================================

-- size_initial        = 2432 kB
-- size_after_delete   = 2432 kB   <- DELETE alone frees nothing
-- size_after_vacuum   = 2432 kB   <- plain VACUUM does not return space to the OS
-- size_after_reinsert = 2432 kB   <- but 5000 new rows fit in the freed space
-- size_after_full     = 1824 kB   <- VACUUM FULL rewrote the table
-- count               = 7500
-- (exact sizes vary by version/platform; the PATTERN is what matters)
```

DELETE only stamps a row with xmax; the bytes stay on the page until VACUUM proves no transaction can see them. Plain VACUUM updates the free-space map so INSERTs reuse pages, and only truncates trailing empty pages. VACUUM FULL builds a fresh compact copy, hence the exclusive lock and 2x temporary disk.
हिंदी: DELETE सिर्फ row को dead mark करता है; VACUUM जगह reuse के लिए तैयार करता है; FULL नई compact file बनाता है।

## [Q192. PgSQL TOAST — Large Value Storage](../../sql-practice/10-postgresql-specific/192-pgsql-toast-large-value-storage.md)

**Q.**

A `documents` table stores big text bodies, yet the table's heap is only 8 kB. Where does the data live? Explain TOAST, show how to see it, and how to control the storage strategy per column.

**A.**

```sql
-- ============================================
-- SETUP (run this first)  -- PostgreSQL
-- ============================================

CREATE TABLE documents (
  id    SERIAL PRIMARY KEY,
  title TEXT,
  body  TEXT
);

-- 3 small docs (240 chars)
INSERT INTO documents (title, body)
SELECT 'doc ' || g, repeat('lorem ipsum ', 20) FROM generate_series(1, 3) g;

-- 1 big doc, 160,000 chars of hex (hard to compress)
INSERT INTO documents (title, body)
VALUES ('big random',
        (SELECT string_agg(md5(i::text), '') FROM generate_series(1, 5000) i));

-- 1 big doc, 300,000 chars but highly compressible
INSERT INTO documents (title, body) VALUES ('big compressible', repeat('abc', 100000));

-- ============================================
-- SOLUTION
-- ============================================

-- Step 1: logical length vs bytes actually stored
SELECT id, title, length(body) AS chars, pg_column_size(body) AS stored_bytes
FROM documents ORDER BY id;

-- Step 2: find the hidden TOAST table of this table
SELECT c.relname, t.relname AS toast_table
FROM pg_class c LEFT JOIN pg_class t ON t.oid = c.reltoastrelid
WHERE c.relname = 'documents';

-- Step 3: heap alone vs heap + TOAST + (no indexes)
SELECT pg_size_pretty(pg_relation_size('documents')) AS main_heap,
       pg_size_pretty(pg_table_size('documents'))    AS heap_plus_toast;

-- Step 4: per-column strategy: p=plain, e=external, m=main, x=extended
SELECT attname, attstorage FROM pg_attribute
WHERE attrelid = 'documents'::regclass AND attnum > 0;

-- Step 5: change strategy (store out-of-line but do NOT compress -> faster substring())
ALTER TABLE documents ALTER COLUMN body SET STORAGE EXTERNAL;

-- ============================================
-- EXPECTED OUTPUT (real, PGlite = PostgreSQL 18)
-- ============================================

-- Step 1:
-- id | title            | chars  | stored_bytes
-- 1  | doc 1            | 240    | 244      <- small: stored inline (+4 byte header)
-- 2  | doc 2            | 240    | 244
-- 3  | doc 3            | 240    | 244
-- 4  | big random       | 160000 | 160000   <- stored out-of-line (not compressed in this build)
-- 5  | big compressible | 300000 | 3442     <- compressed ~87x
--
-- Step 2:  documents | pg_toast_16385   (the number is the table OID, differs on your DB)
-- Step 3:  main_heap = 8192 bytes | heap_plus_toast = 216 kB
-- Step 4:  id p | title x | body x       (x = extended: compress + out-of-line)
```

When a row exceeds TOAST_TUPLE_THRESHOLD (~2 kB), PgSQL first compresses the largest "extended" columns, then slices them into ~2 kB chunks in the TOAST table, leaving a small pointer in the heap. So the heap stays at 8 kB while `pg_table_size` shows the true cost.
हिंदी: Row बड़ी हो तो पहले compress, फिर 2KB chunks में TOAST table में; heap में सिर्फ pointer रहता है।

## [Q193. Materialized Views — Create + Refresh](../../sql-practice/10-postgresql-specific/193-materialized-views-create-refresh.md)

**Q.**

A dashboard runs a heavy monthly-revenue aggregation on every page load. Create a materialized view for it, show that it goes stale, refresh it, and explain `REFRESH ... CONCURRENTLY`.

**A.**

```sql
-- ============================================
-- SETUP (run this first)  -- PostgreSQL
-- ============================================

CREATE TABLE orders (
  id          SERIAL PRIMARY KEY,
  customer_id INT,
  amount      NUMERIC(10,2),
  created_at  DATE
);

INSERT INTO orders (customer_id, amount, created_at) VALUES
  (1, 100, '2024-01-05'), (1, 50, '2024-01-20'),
  (2, 200, '2024-01-21'), (2, 75, '2024-02-02'),
  (3, 300, '2024-02-10');

-- ============================================
-- SOLUTION
-- ============================================

-- Step 1: create + populate
CREATE MATERIALIZED VIEW monthly_revenue AS
SELECT date_trunc('month', created_at)::date AS month,
       SUM(amount) AS revenue,
       COUNT(*)    AS orders
FROM orders
GROUP BY 1
WITH DATA;

-- Step 2: unique index (required for CONCURRENTLY, also speeds lookups)
CREATE UNIQUE INDEX idx_monthly_revenue_month ON monthly_revenue (month);

SELECT * FROM monthly_revenue ORDER BY month;

-- Step 3: new order arrives -> the MV is STALE
INSERT INTO orders (customer_id, amount, created_at) VALUES (4, 500, '2024-02-15');
SELECT * FROM monthly_revenue ORDER BY month;      -- Feb still shows 375

-- Step 4: refresh (blocks readers while it runs)
REFRESH MATERIALIZED VIEW monthly_revenue;
SELECT * FROM monthly_revenue ORDER BY month;

-- Step 5: refresh without blocking readers
INSERT INTO orders (customer_id, amount, created_at) VALUES (5, 40, '2024-03-01');
REFRESH MATERIALIZED VIEW CONCURRENTLY monthly_revenue;
SELECT * FROM monthly_revenue ORDER BY month;

-- ============================================
-- EXPECTED OUTPUT (real, PGlite = PostgreSQL 18)
-- ============================================

-- After create (and still after step 3 insert = stale):
-- month      | revenue | orders
-- 2024-01-01 | 350.00  | 3
-- 2024-02-01 | 375.00  | 2
--
-- After REFRESH:
-- 2024-01-01 | 350.00  | 3
-- 2024-02-01 | 875.00  | 3
--
-- After CONCURRENTLY refresh:
-- 2024-01-01 | 350.00  | 3
-- 2024-02-01 | 875.00  | 3
-- 2024-03-01 | 40.00   | 1
```

The result set is physically stored, so reads are as cheap as a small table (and indexable). Plain REFRESH takes an ACCESS EXCLUSIVE lock and rebuilds; CONCURRENTLY builds a new copy and diffs it against the old one (hence the unique index), so SELECTs keep working.
हिंदी: Result physically store होता है इसलिए read तेज़; CONCURRENTLY नया copy बनाकर diff apply करता है।

## [Q194. PgSQL Sequences — nextval, currval, setval](../../sql-practice/10-postgresql-specific/194-pgsql-sequences-nextval-currval-setval.md)

**Q.**

Explain `nextval`, `currval`, `setval`. Show how a sequence behaves across rollbacks, and fix the classic bug where `INSERT` fails with a duplicate key after rows were loaded with explicit ids.

**A.**

```sql
-- ============================================
-- SETUP (run this first)  -- PostgreSQL
-- ============================================

CREATE SEQUENCE invoice_no_seq START 1000 INCREMENT 1;

CREATE TABLE customers (id SERIAL PRIMARY KEY, name TEXT);
-- Bulk-loaded with EXPLICIT ids (e.g. migration): sequence is NOT advanced
INSERT INTO customers (id, name) VALUES (1,'Asha'), (2,'Ravi'), (3,'Meena');

-- ============================================
-- SOLUTION
-- ============================================

-- Step 1: currval before any nextval in this session fails
SELECT currval('invoice_no_seq');
-- ERROR: currval of sequence "invoice_no_seq" is not yet defined in this session

-- Step 2: nextval / currval
SELECT nextval('invoice_no_seq');   -- 1000
SELECT nextval('invoice_no_seq');   -- 1001
SELECT currval('invoice_no_seq');   -- 1001

-- Step 3: setval(seq, value)        -> next nextval returns value+1
SELECT setval('invoice_no_seq', 5000);
SELECT nextval('invoice_no_seq');   -- 5001
-- setval(seq, value, false)         -> next nextval returns value itself
SELECT setval('invoice_no_seq', 7000, false);
SELECT nextval('invoice_no_seq');   -- 7000

-- Step 4: the duplicate key bug (sequence still at 1, ids 1..3 exist)
INSERT INTO customers (name) VALUES ('Karan');
-- ERROR: duplicate key value violates unique constraint "customers_pkey"

-- Step 5: the fix -- resync the sequence to MAX(id)
SELECT setval(pg_get_serial_sequence('customers', 'id'),
              (SELECT MAX(id) FROM customers));
INSERT INTO customers (name) VALUES ('Karan') RETURNING id;

-- Step 6: rollback does NOT give the number back
BEGIN;
SELECT nextval('invoice_no_seq');   -- 7001
ROLLBACK;
SELECT nextval('invoice_no_seq');   -- 7002  (7001 is a permanent gap)

-- ============================================
-- EXPECTED OUTPUT (real, PGlite = PostgreSQL 18)
-- ============================================

-- nextval: 1000, 1001 | currval: 1001 | setval -> 5000, next 5001
-- setval(...,false) -> 7000, next 7000
-- Step 5: setval returns 3, INSERT ... RETURNING id -> 4
-- Step 6: 7001 inside the rolled-back tx, then 7002
-- Note: in my run the failed INSERT in Step 4 also burned a sequence value; resync fixed it.
```

Sequences are designed for concurrency, so nextval is never rolled back and never blocks other sessions; the price is gaps. Explicit-id inserts bypass the default `nextval(...)`, so the counter lags behind until you `setval` it to MAX(id).
हिंदी: Sequence concurrency के लिए बना है इसलिए rollback नहीं होता; explicit id insert करने पर counter पीछे रह जाता है, setval से ठीक करो।

## [Q195. PgSQL Advisory Locks — pg_try_advisory_lock](../../sql-practice/10-postgresql-specific/195-pgsql-advisory-locks-pg-try-advisory-lock.md)

**Q.**

Three app servers run the same nightly cron job; only one may run it at a time. How do you implement this with PostgreSQL advisory locks, and what is the difference between session-level and transaction-level locks?

**A.**

```sql
-- ============================================
-- SETUP (run this first)  -- PostgreSQL
-- ============================================
-- No tables needed. Choose a stable integer key per job, e.g. hash of a name:
SELECT hashtext('nightly-report') AS lock_key;   -- 759228614 (hashtext is internal; any fixed int works)

-- ============================================
-- SOLUTION
-- ============================================

-- Step 1 (cron worker): try to take the lock, never wait
SELECT pg_try_advisory_lock(42) AS got_lock;      -- true  -> I am the runner
-- other workers (OTHER sessions) running the same call get: false -> exit quietly

-- Step 2: same session asking again SUCCEEDS (locks are re-entrant and stack)
SELECT pg_try_advisory_lock(42);                  -- true (count = 2)

-- Step 3: inspect
SELECT locktype, classid, objid, mode, granted FROM pg_locks WHERE locktype = 'advisory';

-- Step 4: release -- once per acquisition!
SELECT pg_advisory_unlock(42);                    -- true
SELECT pg_advisory_unlock(42);                    -- true
SELECT pg_advisory_unlock(42) AS third_unlock;    -- false (warning: not held)

-- Step 5: transaction-level lock: auto-released on COMMIT/ROLLBACK, no unlock call
BEGIN;
SELECT pg_try_advisory_xact_lock(7) AS got;       -- true
SELECT count(*) FROM pg_locks WHERE locktype = 'advisory';   -- 1
COMMIT;
SELECT count(*) FROM pg_locks WHERE locktype = 'advisory';   -- 0

-- Step 6: two-int form (namespace, id), and release everything
SELECT pg_try_advisory_lock(1, 2);                -- true
SELECT pg_advisory_unlock_all();

-- ============================================
-- EXPECTED OUTPUT (real, PGlite = PostgreSQL 18, single connection)
-- ============================================

-- got_lock true | again true
-- pg_locks: advisory | classid 0 | objid 42 | ExclusiveLock | granted t
-- unlock: true, true, false
-- xact lock: 1 row inside tx, 0 after COMMIT
-- NOT VERIFIED: the "other session gets false" behaviour. PGlite has one connection,
-- so cross-session contention was not run. It is documented PostgreSQL behaviour.
```

The lock manager treats the number as a lockable resource, so only one session can hold it exclusively; a second session's `try` returns false instead of blocking. Session-level locks live until unlock or disconnect (so a crashed worker releases automatically); xact-level locks vanish at transaction end.
हिंदी: Lock manager number को resource मानता है; session lock disconnect पर अपने आप छूट जाता है, xact lock transaction खत्म होने पर।

## [Q196. pg_stat_activity — See Running Queries](../../sql-practice/10-postgresql-specific/196-pg-stat-activity-see-running-queries.md)

**Q.**

The API is slow. Find (a) currently running queries sorted by runtime, (b) sessions "idle in transaction", (c) who is blocking whom, and then cancel or kill the culprit.

**A.**

```sql
-- ============================================
-- SETUP (run this first)  -- PostgreSQL
-- ============================================
-- No tables needed. Needs a role with pg_read_all_stats (or superuser) to see OTHER users' queries.

-- ============================================
-- SOLUTION
-- ============================================

-- Step 1: longest-running active queries
SELECT pid, usename, state, wait_event_type, wait_event,
       now() - query_start AS runtime,
       left(query, 80)     AS query_snippet
FROM pg_stat_activity
WHERE state = 'active'
  AND pid <> pg_backend_pid()          -- exclude myself
ORDER BY runtime DESC;

-- Step 2: "idle in transaction" -- holds locks, blocks VACUUM, classic outage cause
SELECT pid, usename, now() - xact_start AS tx_age, left(query, 80) AS last_query
FROM pg_stat_activity
WHERE state = 'idle in transaction'
ORDER BY tx_age DESC;

-- Step 3: who is blocking whom
SELECT pid,
       pg_blocking_pids(pid) AS blocked_by,     -- array of blocker pids
       wait_event_type, left(query, 60) AS waiting_query
FROM pg_stat_activity
WHERE cardinality(pg_blocking_pids(pid)) > 0;

-- Step 4: act (nicest first)
-- SELECT pg_cancel_backend(12345);      -- cancels current query, keeps connection
-- SELECT pg_terminate_backend(12345);   -- kills the connection, rolls back its tx

-- ============================================
-- EXPECTED OUTPUT
-- ============================================
-- Verified on PGlite (PostgreSQL 18, ONE connection): the view returns exactly 1 row
-- (pid 42, state 'active', backend_type 'standalone backend'), blockers = 0, and the
-- column list is: datid, datname, pid, leader_pid, usesysid, usename, application_name,
-- client_addr, client_hostname, client_port, backend_start, xact_start, query_start,
-- state_change, wait_event_type, wait_event, state, backend_xid, backend_xmin, query_id,
-- query, backend_type.
-- NOT VERIFIED: a real multi-session blocking scenario (needs 2+ connections).
-- On a real server you would see e.g.:
-- pid  | usename | state  | wait_event_type | runtime  | query_snippet
-- 8812 | app     | active | Lock            | 00:02:11 | UPDATE accounts SET balance = ...
-- 8790 | app     | idle in transaction | ... (this one is the blocker: pg_blocking_pids = {8790})
```

Each backend publishes its state into shared memory, and the view reads it live (needs `track_activities = on`, which is the default and was `on` in my run). `wait_event_type = Lock` plus `pg_blocking_pids` points straight at the head of the blocking chain.
हिंदी: हर backend अपनी state shared memory में लिखता है, view उसे live पढ़ता है; Lock wait + blocking_pids से blocker मिल जाता है।

## [Q197. pg_stat_statements — Track Query Performance](../../sql-practice/10-postgresql-specific/197-pg-stat-statements-track-query-performance.md)

**Q.**

The database CPU is at 90%. How do you find the top queries by total time, by mean time and by calls, across all sessions, even for queries that finished long ago?

**A.**

```sql
-- ============================================
-- SETUP -- PostgreSQL  (NOT RUN: extension unavailable in PGlite;
--          I confirmed CREATE EXTENSION pg_stat_statements -> "extension is not available")
-- ============================================
-- postgresql.conf (restart required):
--   shared_preload_libraries = 'pg_stat_statements'
--   pg_stat_statements.track = all          -- top | all | none
--   compute_query_id = auto                 -- PG14+
-- then, in the database:
CREATE EXTENSION IF NOT EXISTS pg_stat_statements;

-- ============================================
-- SOLUTION (column names are PostgreSQL 13+; total_exec_time replaced total_time)
-- ============================================

-- Step 1: top 10 by TOTAL time = what burns the CPU
SELECT queryid,
       calls,
       round(total_exec_time::numeric, 1) AS total_ms,
       round(mean_exec_time::numeric, 2)  AS mean_ms,
       rows,
       left(query, 70)                    AS query
FROM pg_stat_statements
ORDER BY total_exec_time DESC
LIMIT 10;

-- Step 2: slow on average (even if rarely called)
SELECT calls, round(mean_exec_time::numeric, 2) AS mean_ms,
       round(stddev_exec_time::numeric, 2) AS stddev_ms, left(query, 70) AS query
FROM pg_stat_statements WHERE calls > 50 ORDER BY mean_exec_time DESC LIMIT 10;

-- Step 3: cache-unfriendly queries
SELECT left(query, 70) AS query,
       shared_blks_hit, shared_blks_read,
       round(100.0 * shared_blks_hit / NULLIF(shared_blks_hit + shared_blks_read, 0), 1) AS hit_pct
FROM pg_stat_statements ORDER BY shared_blks_read DESC LIMIT 10;

-- Step 4: reset counters before a load test
SELECT pg_stat_statements_reset();

-- ============================================
-- EXPECTED OUTPUT (illustrative -- NOT from a real run)
-- ============================================
-- queryid | calls  | total_ms  | mean_ms | rows   | query
-- 8123..  | 912344 | 4812340.2 | 5.27    | 912344 | SELECT * FROM orders WHERE customer_id = $1
-- 5521..  | 12     | 2210033.0 | 184169  | 12     | SELECT ... FROM events e JOIN ... GROUP BY ...
```

Queries are fingerprinted after parsing, so `WHERE id = 5` and `WHERE id = 9` collapse into one row with summed stats. Sorting by total time finds the biggest aggregate cost (a 5 ms query called 900k times beats a rare slow one).
हिंदी: Query fingerprint होती है इसलिए अलग-अलग values वाली same query एक row में जुड़ जाती है; total time से असली बोझ दिखता है।

## [Q198. Logical Replication vs Physical Replication](../../sql-practice/10-postgresql-specific/198-logical-vs-physical-replication.md)

**Q.**

Compare PostgreSQL physical (streaming) replication with logical replication. When would you use each, and how do you set up a logical publication/subscription?

**A.**

```sql
-- ============================================
-- SETUP -- PostgreSQL  (config + commands; NOT RUN end-to-end:
--          PGlite is a single embedded instance with no networking/replication slots)
-- ============================================

-- Both modes need on the PRIMARY (restart):
--   wal_level = logical          -- 'replica' is enough for physical only
--   max_wal_senders = 10
--   max_replication_slots = 10

-- ============================================
-- SOLUTION A: PHYSICAL (streaming replica)   [not run]
-- ============================================
-- primary: CREATE ROLE replicator REPLICATION LOGIN PASSWORD '...';
--          pg_hba.conf: host replication replicator 10.0.0.0/24 scram-sha-256
-- standby: pg_basebackup -h primary -U replicator -D /var/lib/postgresql/data -R -X stream
--          (-R writes standby.signal + primary_conninfo)
-- check on primary:
SELECT client_addr, state, sent_lsn, replay_lsn,
       pg_wal_lsn_diff(sent_lsn, replay_lsn) AS lag_bytes
FROM pg_stat_replication;

-- ============================================
-- SOLUTION B: LOGICAL (publication / subscription)
-- ============================================

-- On the PUBLISHER (the CREATE PUBLICATION part was RUN on PGlite):
CREATE TABLE products (id INT PRIMARY KEY, name TEXT);   -- PK (or REPLICA IDENTITY) needed for UPDATE/DELETE
CREATE PUBLICATION pub_products FOR TABLE products;
SELECT pubname, puballtables, pubinsert, pubupdate, pubdelete FROM pg_publication;

-- On the SUBSCRIBER (separate server; table must already exist; NOT RUN):
CREATE SUBSCRIPTION sub_products
  CONNECTION 'host=primary dbname=shop user=replicator password=...'
  PUBLICATION pub_products;

-- ============================================
-- EXPECTED OUTPUT
-- ============================================
-- Verified on PGlite:  SHOW wal_level -> replica   (so logical needs the config change + restart)
-- pg_publication:  pubname = pub_products | puballtables = f | pubinsert = t | pubupdate = t | pubdelete = t
-- Everything involving a second server (pg_basebackup, CREATE SUBSCRIPTION,
-- pg_stat_replication rows) is NOT verified here.
```

Physical replay applies the same disk-level WAL records, so the standby must match version/architecture and can only be read-only, but it is simple, complete, and lowest overhead. Logical decoding turns WAL into row events via a replication slot, enabling selective, cross-version, zero-downtime upgrade and CDC use cases at the cost of no DDL replication and sequences not being synced.
हिंदी: Physical = identical copy, HA और read scaling के लिए; Logical = चुनिंदा tables, version upgrade और CDC के लिए, पर DDL और sequences अपने आप sync नहीं होते।

## [Q199. PgSQL Foreign Data Wrappers (FDW)](../../sql-practice/10-postgresql-specific/199-pgsql-foreign-data-wrappers-fdw.md)

**Q.**

The reporting database needs to query the `customers` table living in another PostgreSQL server (and ideally a CSV file) without copying data. How do FDWs work and how do you set one up with `postgres_fdw`?

**A.**

```sql
-- ============================================
-- SETUP -- PostgreSQL
-- postgres_fdw / file_fdw are contrib extensions: NOT available in PGlite
-- (CREATE EXTENSION postgres_fdw -> "extension is not available"), so the
-- postgres_fdw block below is NOT RUN. The generic DDL objects were run (see output).
-- ============================================

-- ============================================
-- SOLUTION (postgres_fdw)  [not run]
-- ============================================

-- Step 1: extension (superuser or trusted)
CREATE EXTENSION IF NOT EXISTS postgres_fdw;

-- Step 2: describe the remote server
CREATE SERVER crm_server
  FOREIGN DATA WRAPPER postgres_fdw
  OPTIONS (host 'crm-db.internal', port '5432', dbname 'crm');

-- Step 3: map local role -> remote credentials
CREATE USER MAPPING FOR reporting_user
  SERVER crm_server
  OPTIONS (user 'readonly_report', password 'S3cret!');

-- Step 4: expose remote tables (all at once, or one by one)
CREATE SCHEMA crm_remote;
IMPORT FOREIGN SCHEMA public LIMIT TO (customers)
  FROM SERVER crm_server INTO crm_remote;

-- Step 5: query it, even join with local tables
SELECT o.id, o.amount, c.name
FROM orders o
JOIN crm_remote.customers c ON c.id = o.customer_id
WHERE o.created_at >= current_date - 7;

-- Check pushdown: look for "Remote SQL:" in the plan
EXPLAIN (VERBOSE, COSTS OFF)
SELECT * FROM crm_remote.customers WHERE id = 42;
-- Foreign Scan on crm_remote.customers
--   Remote SQL: SELECT id, name, ... FROM public.customers WHERE ((id = 42))   <- illustrative

-- ============================================
-- EXPECTED OUTPUT
-- ============================================
-- Real PGlite run of the generic objects (a dummy wrapper with no handler):
--   CREATE FOREIGN DATA WRAPPER dummy_fdw;                     -> ok
--   CREATE SERVER remote_srv FOREIGN DATA WRAPPER dummy_fdw OPTIONS (host 'x');  -> ok
--   SELECT srvname, srvoptions FROM pg_foreign_server;         -> remote_srv | {host=x}
--   CREATE FOREIGN TABLE ft (id INT) SERVER remote_srv;        -> ok (listed in information_schema.foreign_tables)
--   SELECT * FROM ft;  -> ERROR: foreign-data wrapper "dummy_fdw" has no handler
-- i.e. the catalog objects exist, but a real wrapper (the .so handler) does the actual IO.
-- The postgres_fdw query results are NOT verified.
```

A wrapper is a handler library that implements scan callbacks; `postgres_fdw` opens a connection per (server, user) and ships generated SQL. With `use_remote_estimate` and pushdown of filters/joins/sorts, only the needed rows cross the network.
हिंदी: Wrapper एक handler library है; postgres_fdw remote को SQL भेजता है और filters pushdown होने से सिर्फ ज़रूरी rows आती हैं।

## [Q200. TimescaleDB — Time-Series Extension](../../sql-practice/10-postgresql-specific/200-timescaledb-time-series-extension.md)

**Q.**

We ingest 50k sensor readings/second into PostgreSQL and queries are mostly "last N hours" and hourly averages. What does TimescaleDB add over plain PostgreSQL, and what does the plain-PostgreSQL equivalent look like?

**A.**

```sql
-- ============================================
-- SETUP
-- ============================================
-- TimescaleDB is NOT available in PGlite (CREATE EXTENSION timescaledb ->
-- "extension is not available"), so every timescaledb_* call below is NOT RUN.
-- The plain-PostgreSQL equivalent (declarative partitioning + date_bin) WAS run.

-- ============================================
-- SOLUTION A: TimescaleDB  [not run]
-- ============================================
CREATE EXTENSION IF NOT EXISTS timescaledb;

CREATE TABLE readings (
  device_id INT         NOT NULL,
  ts        TIMESTAMPTZ NOT NULL,
  temp      NUMERIC(5,2)
);
SELECT create_hypertable('readings', 'ts', chunk_time_interval => INTERVAL '1 day');

-- hourly average per device
SELECT time_bucket('1 hour', ts) AS bucket, device_id, AVG(temp)
FROM readings WHERE ts > now() - INTERVAL '24 hours'
GROUP BY 1, 2 ORDER BY 1;

-- auto-maintained rollup
CREATE MATERIALIZED VIEW readings_hourly WITH (timescaledb.continuous) AS
SELECT time_bucket('1 hour', ts) AS bucket, device_id, AVG(temp) AS avg_temp
FROM readings GROUP BY 1, 2;

SELECT add_compression_policy('readings', INTERVAL '7 days');
SELECT add_retention_policy('readings',   INTERVAL '90 days');

-- ============================================
-- SOLUTION B: plain PostgreSQL (this part was RUN on PGlite)
-- ============================================
CREATE TABLE readings (device_id INT, ts TIMESTAMPTZ NOT NULL, temp NUMERIC(5,2))
  PARTITION BY RANGE (ts);
CREATE TABLE readings_2024_01 PARTITION OF readings FOR VALUES FROM ('2024-01-01') TO ('2024-02-01');
CREATE TABLE readings_2024_02 PARTITION OF readings FOR VALUES FROM ('2024-02-01') TO ('2024-03-01');
INSERT INTO readings VALUES
  (1,'2024-01-01 00:10+00',20.0), (1,'2024-01-01 00:50+00',22.0),
  (1,'2024-01-01 01:20+00',24.0), (2,'2024-01-01 00:30+00',30.0),
  (1,'2024-02-01 00:05+00',19.0);

SET TIME ZONE 'UTC';
SELECT device_id,
       date_bin('1 hour', ts, TIMESTAMPTZ '2024-01-01') AS bucket,   -- PG14+, like time_bucket
       AVG(temp)::numeric(5,2) AS avg_temp
FROM readings
WHERE ts >= '2024-01-01' AND ts < '2024-01-02'
GROUP BY 1, 2 ORDER BY 1, 2;

EXPLAIN (COSTS OFF) SELECT * FROM readings WHERE ts >= '2024-02-01' AND ts < '2024-02-10';

CREATE INDEX idx_readings_ts_brin ON readings USING brin (ts);   -- tiny index for append-only time data
DROP TABLE readings_2024_01;                                      -- instant "retention"

-- ============================================
-- EXPECTED OUTPUT (real, PGlite = PostgreSQL 18, Solution B)
-- ============================================
-- device_id | bucket              | avg_temp
-- 1         | 2024-01-01 00:00:00 | 21.00
-- 1         | 2024-01-01 01:00:00 | 24.00
-- 2         | 2024-01-01 00:00:00 | 30.00
--
-- EXPLAIN: "Seq Scan on readings_2024_02 readings" -> partition pruning: only Feb partition touched
-- After DROP TABLE readings_2024_01: SELECT count(*) FROM readings -> 1
```

Time-chunked partitions mean recent-data queries touch only a few small chunks (pruning) and old data is dropped by detaching or dropping whole chunks instead of slow DELETE plus VACUUM. TimescaleDB automates chunk creation, columnar compression of old chunks and incremental rollups that you would otherwise script by hand.
हिंदी: Time chunks से query सिर्फ ज़रूरी partitions छूती है और पुराना data DROP से तुरंत हटता है; TimescaleDB यह सब automate करता है।
