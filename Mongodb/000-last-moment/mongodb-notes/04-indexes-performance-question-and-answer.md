# Indexes Performance Q&A

## Start here for a five-year interview

**Q. What matters in executionStats for a slow MongoDB find?**

**A.** Compare nReturned, totalKeysExamined and totalDocsExamined. Inspect scans, fetches and sorts in the winning plan. Test a compound index for the exact query shape and compare latency and write overhead. [MongoDB explain results](https://www.mongodb.com/docs/manual/reference/explain-results/)

**Q. When should you embed rather than reference?**

**A.** Embed bounded data read or updated together. Reference independently owned or unbounded relationships. Defend the choice with expected read paths, document growth, consistency and update frequency.

## Important scenario Q&A

**Q. An index speeds up filtering but the query still sorts in memory. What do you check?**

**A.** Inspect the winning plan and match the filter and sort shape against the compound index order. Verify actual work with representative selectivity.

**Q. A query shows few documents examined but many keys scanned. What does that suggest?**

**A.** Compare index bounds and predicates with rows returned. A broad index scan can still dominate work. Verify a more selective index or query against production-like distributions.

## [41. What are Indexes + How B-Tree Works in MongoDB](../../mongodb-notes/04-indexes-performance/041-what-are-indexes-and-how-btree-works.md)

**Q. Tricky interview question**

```javascript
db.orders.createIndex({ userId: 1 })
db.orders.find({ userId: 42 }).explain("executionStats").executionStats.totalDocsExamined
```

**A.** `10` here, not 5000 - but if the query were `{ userId: { $ne: 42 } }` the planner would still examine nearly all documents; negation operators and low-selectivity filters cannot narrow the B-tree range much. An index helps only when it can bound the search.

**Q1. What data structure does MongoDB use for indexes?**

**A.** B-trees (WiredTiger), keeping keys sorted with pointers to documents; lookups are O(log n).

**Q2. What are the costs of indexes?**

**A.** Extra storage, RAM (working set), and slower writes since each write updates every relevant index.

**Q3. What is a COLLSCAN vs IXSCAN?**

**A.** COLLSCAN reads every document; IXSCAN walks index keys then fetches matching documents.

**Q4. Does `_id` have an index?**

**A.** Yes, a unique index on `_id` is created automatically and cannot be dropped.

**Q5. How can you safely test dropping an index?**

**A.** `hideIndex()` (MongoDB 4.4+) makes the planner ignore it while it is still maintained; unhide if performance degrades.

## [42. Single Field Index](../../mongodb-notes/04-indexes-performance/042-single-field-index.md)

**Q. Tricky interview question**

```javascript
db.orders.createIndex({ createdAt: 1 })
db.orders.find().sort({ createdAt: -1 }).limit(5)   // does it need a SORT stage?
```

**A.** No. A B-tree can be traversed backwards, so an ascending single-field index serves a descending sort with no in-memory sort. Direction matters only in compound indexes where multiple sort fields have mixed directions.

**Q1. Does ascending vs descending matter for a single field index?**

**A.** No for sorting; the index can be read in either direction.

**Q2. How do you index a nested field?**

**A.** Use dot notation in quotes: `createIndex({ "address.city": 1 })`.

**Q3. What happens if you index an embedded document directly?**

**A.** Queries must match the whole subdocument exactly, including field order, to use that index; usually index the specific subfields instead.

**Q4. How do you list or remove indexes?**

**A.** `getIndexes()`, `dropIndex("name")`, `dropIndexes()`.

**Q5. Does an index speed up `$regex`?**

**A.** Only a case-sensitive prefix regex (`/^abc/`) can bound the index range; unanchored or case-insensitive regex scans the whole index.

## [43. Compound Index + ESR Rule](../../mongodb-notes/04-indexes-performance/043-compound-index-and-esr-rule.md)

**Q. Tricky interview question**

```javascript
db.orders.createIndex({ status: 1, city: 1, amount: 1 })
db.orders.find({ status: "paid" }).sort({ amount: 1 })
```

**A.** The index is used for the filter on `status` (prefix), but the sort on `amount` cannot be satisfied from the index because `city` sits between them and varies across the slice, so MongoDB adds a SORT stage (verified: FETCH > SORT > IXSCAN, 1667 keys). You would need `{ status: 1, amount: 1 }` for index-ordered output.

**Q1. State the ESR rule.**

**A.** Order compound index fields as Equality, Sort, Range. Equality narrows to a contiguous slice, sort keeps results ordered, and range last because it breaks ordering for later fields.

**Q2. What is an index prefix?**

**A.** The leading fields of a compound index. `{a,b,c}` supports queries on `a`, `a+b`, `a+b+c`, not `b` or `c` alone.

**Q3. Does direction matter in compound indexes?**

**A.** Yes for sorts on multiple fields: the sort pattern must match the index or its exact reverse.

**Q4. How many indexes can one query use?**

**A.** Normally one index per query (plus `$or` can use one per clause; index intersection exists but is rarely chosen).

**Q5. Can you have more than one multikey field in a compound index?**

**A.** No, at most one array field per compound index entry (inserting a doc with two arrays in the indexed fields errors: "cannot index parallel arrays", verified).

## [44. Multikey Indexes (arrays)](../../mongodb-notes/04-indexes-performance/044-multikey-indexes-arrays.md)

**Q. Tricky interview question**

```javascript
db.orders.createIndex({ tags: 1 })
db.orders.find({ tags: "t3" }).explain("executionStats").executionStats.totalKeysExamined
// vs nReturned?
```

**A.** Both are `1571` here, because each document has `t3` at most once. If a document had `["t3","t3"]`, the index would contain duplicates for it, yet the result is deduplicated, so keys examined can exceed `nReturned`. Also note the index is "multikey" only after an array value is actually indexed.

**Q1. How do you create a multikey index?**

**A.** Just `createIndex` on an array field; MongoDB marks it multikey automatically and creates one entry per element.

**Q2. What is the parallel arrays restriction?**

**A.** A compound index cannot have more than one indexed field holding an array in the same document; such an insert fails.

**Q3. Why use `$elemMatch`?**

**A.** To require that multiple conditions hold on the same array element.

**Q4. Can multikey indexes be covered queries?**

**A.** Not for the array field values themselves (the index stores elements, not whole arrays), so those queries still FETCH.

**Q5. What is the downside?**

**A.** Index size and write cost grow with array length; avoid unbounded arrays.

## [45. Unique, Sparse and Partial Indexes](../../mongodb-notes/04-indexes-performance/045-unique-sparse-and-partial-indexes.md)

**Q. Tricky interview question**

```javascript
db.u.insertOne({ email: null })
db.u.insertOne({ email: null })   // with unique+sparse index on email
```

**A.** The second insert **fails** with E11000. Sparse skips only *missing* fields; an explicit `null` value is still indexed, so two `null`s collide. A partial index with `$type: "string"` (or `$exists: true` plus non-null) is the way to ignore nulls too.

**Q1. What does a unique index do with missing fields?**

**A.** Treats a missing field as `null`, so only one document can lack it; use sparse or partial to allow many.

**Q2. Sparse vs partial?**

**A.** Sparse indexes only documents where the field exists; partial uses an arbitrary filter expression and is the more powerful, recommended option (you cannot combine both options in one index).

**Q3. What error code signals a unique violation?**

**A.** `11000` (E11000 duplicate key error); respond with HTTP 409.

**Q4. When is a partial index used by the planner?**

**A.** Only if the query predicate implies the index's filter expression.

**Q5. Benefit of partial indexes besides uniqueness?**

**A.** Smaller index = less RAM and faster writes (for example only index active/paid/failed documents).

## [46. TTL Indexes](../../mongodb-notes/04-indexes-performance/046-ttl-indexes.md)

**Q. Tricky interview question**

```javascript
db.sessions.createIndex({ createdAt: 1 }, { expireAfterSeconds: 5 })
db.sessions.insertOne({ createdAt: new Date() })
// After 6 seconds, is the document gone?
```

**A.** Not necessarily. TTL monitor runs about every 60 seconds, so the document may live up to roughly a minute longer than 5 seconds (and longer under heavy load). TTL guarantees *eventual* removal, not exact-time removal. Always filter by time in queries when exactness matters.

**Q1. How often does the TTL monitor run?**

**A.** About every 60 seconds.

**Q2. Which field types are supported?**

**A.** A BSON Date or an array containing Dates (earliest date counts). Other types are ignored.

**Q3. How to expire a document at a specific time?**

**A.** Store the expiry timestamp in `expireAt` and create the index with `expireAfterSeconds: 0`.

**Q4. How to change `expireAfterSeconds`?**

**A.** `collMod` with `index.keyPattern` and the new value; no rebuild needed.

**Q5. Can a TTL index be compound?**

**A.** No, only single-field TTL indexes expire documents (a compound index with `expireAfterSeconds` does not behave as TTL).

## [47. Text, Hashed and Wildcard Indexes](../../mongodb-notes/04-indexes-performance/047-text-hashed-and-wildcard-indexes.md)

**Q. Tricky interview question**

```javascript
db.posts.createIndex({ t: "text" })
db.posts.createIndex({ body: "text" })   // second text index
```

**A.** The second call **fails** - a collection can have only one text index. To cover several fields put them all in one text index: `{ t: "text", body: "text" }`. Also `$text` cannot be combined with `$near`, and sorting by `textScore` needs the `$meta` projection.

**Q1. How many text indexes per collection?**

**A.** One (it can cover multiple fields, optionally with weights, or use `"$**": "text"` for all string fields).

**Q2. Why use a hashed index?**

**A.** For equality lookups and for hashed sharding that distributes monotonically increasing keys evenly. It cannot support range queries or sort.

**Q3. When is a wildcard index appropriate?**

**A.** Dynamic or user-defined attribute names where you cannot create targeted indexes upfront; it indexes every field under a path.

**Q4. Does a wildcard index support compound queries efficiently?**

**A.** It supports a query on one field at a time; for multi-field filters build a regular compound index.

**Q5. Text index vs regex?**

**A.** Text index is word-based, stemmed and ranked and can use the index; unanchored regex scans everything and has no relevance score.

## [48. explain() — Reading Query Plans](../../mongodb-notes/04-indexes-performance/048-explain-reading-query-plans.md)

**Q. Tricky interview question**

```javascript
db.orders.find({ city: "Goa", amount: { $gt: 90 } }, { _id: 0, city: 1, amount: 1 }).explain("executionStats")
// With index {city:1, amount:1}: how many documents examined?
```

**A.** `totalDocsExamined: 0`. The projection only needs fields stored in the index and `_id` is excluded, so the plan is `PROJECTION_COVERED > IXSCAN` and no documents are fetched (verified: 150 returned, 0 docs). Forgetting `_id: 0` would force a FETCH because `_id` is not in this index.

**Q1. Three explain modes?**

**A.** `queryPlanner` (plan only), `executionStats` (runs query, real stats), `allPlansExecution` (also candidate plan stats).

**Q2. What do you look for first?**

**A.** COLLSCAN, SORT stages, and the ratio of `totalDocsExamined` to `nReturned`.

**Q3. What is a covered query?**

**A.** One answered entirely from an index: all filter and projected fields in the index, `_id` excluded or indexed, `totalDocsExamined: 0`.

**Q4. How can you force an index?**

**A.** `.hint({ field: 1 })` or by name; `$natural: 1` forces a collection scan.

**Q5. Does `explain` change data?**

**A.** No for reads. For write ops (`update`, `delete`) explain shows the plan with `executionStats` without applying the write.

## [49. Covered Queries](../../mongodb-notes/04-indexes-performance/049-covered-queries.md)

**Q. Tricky interview question**

```javascript
db.orders.createIndex({ city: 1, amount: 1 })
db.orders.find({ city: "Delhi" }, { city: 1, amount: 1 }).explain("executionStats")
// Is this a covered query? What is totalDocsExamined?
```

**A.** Not covered.** `_id` is included in the output by default and is not part of `{ city, amount }`, so MongoDB must FETCH every matching document (`totalDocsExamined` equals `nReturned`, 1666 in our data). The fix is a one-word change: add `_id: 0` to the projection. This is the #1 reason people "have the right index but still see docsExamined > 0".

**Q1. What is a covered query?**

**A.** A query where the filter and the projection both use only fields in a single index, so MongoDB returns the result straight from index keys and never loads documents. `explain` shows `totalDocsExamined: 0`.

**Q2. What conditions must hold for a query to be covered?**

**A.** (1) All fields in the query are in the index; (2) all fields returned are in the index; (3) `_id` is in the index or excluded; (4) no queried/returned field is an array in any document (not multikey). Practically: equality + projection of indexed fields with `_id: 0`.

**Q3. How do you confirm a query is covered?**

**A.** `explain("executionStats")`: the winning plan has no `FETCH`, the top stage is `PROJECTION_COVERED`, and `totalDocsExamined` is 0 while `totalKeysExamined` > 0.

**Q4. What is the cost of a covering index?**

**A.** Wider index = more RAM, slower writes (every insert/update on those fields updates the index), more disk. You should cover only hot, high-frequency queries, not every query.

**Q5. Does field order in the covering index matter?**

**A.** Yes. Filter fields must form a usable prefix (equality first, then sort, then range — the ESR rule). Fields only needed in the output can go at the end, as `amount` did in `{ city, status, amount }`.

## [50. Index Selection + hint()](../../mongodb-notes/04-indexes-performance/050-index-selection-and-hint.md)

**Q. Tricky interview question**

```javascript
db.orders.createIndex({ city: 1, status: 1, amount: 1 })
db.orders.find({ status: "placed", amount: 100 }).explain()
// Can the compound index { city, status, amount } be used efficiently?
```

**A.** No. A compound index can be used only through a **prefix** (`city`, then `city+status`, ...). The filter skips `city`, so the index is not usable. Tested on MongoDB 8.0.4: the winning plan is `COLLSCAN`, `totalDocsExamined: 5000` for just 83 matches. Fix: create `{ status: 1, amount: 1 }` or add a `city` equality to the query.

**Q1. How does MongoDB choose among multiple indexes?**

**A.** The multi-planner runs candidate plans in a short trial and picks the one that returns results with the least work. The winning plan is cached per query shape; the losers appear in `rejectedPlans`.

**Q2. What is the plan cache and when is it invalidated?**

**A.** A per-collection cache of the winning plan per query shape. It is invalidated when an index is created/dropped, when the collection is dropped, on server restart, or when the cached plan "replans" because it performs much worse than when cached. `getPlanCache().clear()` empties it manually.

**Q3. When should you use `hint()`?**

**A.** To work around a bad planner choice temporarily, to compare plans while tuning, or to force `{ $natural: 1 }` for testing. In general you should fix indexes instead of hinting; hints break when indexes change.

**Q4. What does `{ $natural: 1 }` mean in `hint()`?**

**A.** It forces a collection scan in insertion/disk order (`$natural: -1` reverse). Useful to benchmark "no index" behaviour.

**Q5. What is the ESR rule?**

**A.** Order compound index fields as Equality, Sort, Range. Equality narrows the range, Sort lets the index provide ordering (no blocking SORT), and Range last keeps the index scan tight.

## [51. Query Optimization Checklist](../../mongodb-notes/04-indexes-performance/051-query-optimization-checklist.md)

**Q. Tricky interview question**

```javascript
// explain shows: winningPlan = IXSCAN, totalKeysExamined: 120000, totalDocsExamined: 120000, nReturned: 20
// "It uses an index, so it is fine." True?
```

**A.** No.** Using an index is not the same as using a *good* index. 120,000 keys and docs examined to return 20 means the index is not selective for this query (or the filter has a part that cannot use the index, so MongoDB fetches each doc and filters). Goal: `keysExamined ≈ docsExamined ≈ nReturned`. Fix by building a compound index that includes all the filter fields in ESR order, so the index narrows to ~20 entries.

**Q1. What is the first thing you do when a MongoDB query is slow?**

**A.** Measure it. Capture the exact query (profiler/logs) and run `explain("executionStats")`, look at the stage tree and the keys/docs examined vs returned. Only then decide on an index or rewrite.

**Q2. What does a high `totalDocsExamined / nReturned` ratio indicate?**

**A.** The query reads many documents it then discards — poor selectivity or missing index fields. Ideal is about 1.

**Q3. How do you avoid an in-memory sort?**

**A.** Create an index whose order matches the sort (after equality fields): `{ userId: 1, createdAt: -1 }` for `find({userId}).sort({createdAt:-1})`. The plan then has no `SORT` stage.

**Q4. Why is `skip()` bad for deep pagination and what is the alternative?**

**A.** It must step over all skipped entries every time. Use keyset/range pagination: filter by the last seen sort key plus a unique tiebreaker (like `_id`).

**Q5. How do you safely remove an index?**

**A.** Check `$indexStats` for zero usage, `hideIndex()` it first, watch latency, then `dropIndex()`. Hidden indexes are still updated, so unhiding is instant.

## [52. MongoDB Profiler and Slow Queries](../../mongodb-notes/04-indexes-performance/052-mongodb-profiler-and-slow-queries.md)

**Q. Tricky interview question**

```javascript
db.setProfilingLevel(0)          // profiler OFF
db.orders.find({}).sort({ amount: 1 }).toArray()   // takes 450 ms (slowms is 100)
// Is this query recorded anywhere?
```

**A.** Yes — in the mongod log**, not in `system.profile`. Operations slower than `slowms` are logged as "Slow query" lines in the server log even when the profiler level is 0. The profiler (`system.profile`) only gets documents at level 1 (slow ones) or level 2 (all). Also, `slowms` is both the profiler threshold at level 1 *and* the log threshold. And `db.setProfilingLevel(0, { slowms: 500 })` can raise the log threshold without enabling the profiler.

**Q1. What are the profiler levels?**

**A.** 0 = off (slow ops still go to the log), 1 = record only ops slower than `slowms`, 2 = record all operations. Controlled with `db.setProfilingLevel(level, { slowms, sampleRate })`.

**Q2. Where does profiler data live, and what are its limits?**

**A.** In the capped collection `<db>.system.profile` (1 MB default). Old entries are overwritten, it is per-database, and data is lost when you drop it or resize it.

**Q3. Which profile fields tell you a query is inefficient?**

**A.** `planSummary: COLLSCAN`, large `docsExamined`/`keysExamined` compared to `nreturned`, `hasSortStage: true`, high `millis`, high `numYield`.

**Q4. Profiler vs `explain()` — difference?**

**A.** The profiler tells you *what actually ran in the real workload and how long it took* (discovery). `explain()` shows the plan for a specific query you hand it (diagnosis). Use profiler to find, explain to fix.

**Q5. What is the performance cost of profiling?**

**A.** Level 2 writes a document for every operation, which can seriously hurt throughput. Level 1 with a reasonable `slowms` (and `sampleRate` if needed) is usually cheap.
