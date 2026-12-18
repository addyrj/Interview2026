# Interview Problems Q&A

## Important scenario Q&A

**Q. How do you show that a MongoDB optimization helped without hiding a write regression?**

**A.** Compare representative plans and p95, then measure insert or update latency, index size and storage cost in the same workload.

## [115. Design a URL Shortener Schema](../../mongodb-notes/10-interview-problems/115-design-a-url-shortener-schema.md)

**Q. Tricky interview question**

```javascript
// Two servers run this at the same instant for the same new code "xyz":
if (!db.urls.findOne({ code: "xyz" })) db.urls.insertOne({ code: "xyz", long: A_or_B });
```

**A.** Without a unique index **both inserts can succeed**, giving two documents for `xyz`, so `findOne` later returns an arbitrary one — a user may be redirected to somebody else's site. With `createIndex({ code: 1 }, { unique: true })` the second insert fails with **E11000**, and you retry with a new code. Lesson: uniqueness must be enforced by the database, never by a read-before-write in the app.

**Q1. Random codes or a counter — which is better?**

**A.** Random base62 (7 chars = 62^7 ≈ 3.5 trillion) needs no shared state and is hard to enumerate, but needs a duplicate-retry loop. A counter gives short sequential codes with no collisions, but the `counters` doc is a hot spot, codes are guessable (privacy concern), and sharding needs ranges per server. Many systems pre-allocate counter ranges per app server.

**Q2. How do you make redirects fast?**

**A.** Unique index on `code` (index lookup + one document), `findOneAndUpdate` to combine read and count, a Redis/in-memory cache for hot codes, and an update of the counter that can be batched or made async if it contends.

**Q3. How do you store analytics without bloating `urls`?**

**A.** Append-only `clicks` events (or a time-series collection) keyed by `code` and `ts`, aggregated per day with `$group`; keep only a cheap `clicks` total on the URL doc. Use TTL on events if only recent data is needed.

**Q4. How do you shard this?**

**A.** Shard `urls` on a hashed `code` (`{ code: "hashed" }`) so reads for a code go to a single shard and writes spread evenly. Note: a unique index must include the shard key, which `{code: 1}` unique does when sharding on code.

**Q5. How do you expire links?**

**A.** Absolute-TTL: `expireAt` with `expireAfterSeconds: 0`. The TTL monitor runs about every 60 s, so also add `expireAt > now` to the redirect query for correctness.

## [116. Design a Chat App Schema](../../mongodb-notes/10-interview-problems/116-design-a-chat-app-schema.md)

**Q. Tricky interview question**

```javascript
// 500-member group, 100 messages/min. Each message has readBy: [userIds].
// What goes wrong, and how do you fix it?
```

**A.** Each message could receive up to 500 `readBy` updates — 50,000 writes/min plus a `readBy` array of 500 ids growing every message, wasting space and I/O. Fix: store a **watermark per member** (`lastReadTs` or `lastReadMsgId`) in the room/membership doc — one tiny write when a user opens the chat. "Seen by" for a message = members whose watermark >= message `ts`. Keep per-message `readBy` only for small 1-to-1 chats where exact receipts matter.

**Q1. Why separate `rooms` and `messages` collections?**

**A.** Messages are unbounded and append-only; rooms are small and mutable. Embedding messages would violate the 16 MB cap and force whole-document rewrites. The rule: embed when the child set is small and bounded and read together; reference when it is large/unbounded.

**Q2. How do you paginate older messages efficiently?**

**A.** Keyset (cursor) pagination: `{ roomId, ts: { $lt: cursor } }` sorted by `ts: -1` with `limit`, supported by `{ roomId: 1, ts: -1 }`. Time is O(page size), unlike `skip`, which is O(skipped).

**Q3. How would you deliver messages in real time?**

**A.** Write to MongoDB, then push through WebSockets. Use a message broker or a **change stream** (needs a replica set) on `messages` to fan out inserts to connected clients. MongoDB is the source of truth, not the transport.

**Q4. How do you keep `lastMsg` consistent with `messages`?**

**A.** Usually accept eventual consistency (two writes, the preview can be recomputed). If it must be atomic, use a multi-document transaction (needs a replica set) — but it costs throughput.

**Q5. How do you shard a chat database?**

**A.** Shard `messages` on hashed `roomId` (even distribution, all of a room's messages on one shard so a page query is targeted) or `{ roomId: 1, ts: 1 }` for ranges. Avoid shard key `ts` alone — monotonic keys create a hot shard.

## [117. Top N per Group Query](../../mongodb-notes/10-interview-problems/117-top-n-per-group-query.md)

**Q. Tricky interview question**

```javascript
// Gulab 4.7, Jalebi 4.7, Kheer 4.0 are desserts. "Top 2 per category" using
// $denseRank <= 2 returns how many dessert rows? And with $topN n:2?
```

**A.** `$denseRank` gives Gulab=1, Jalebi=1, Kheer=2, so `rank <= 2` returns **3** rows. `$topN` with `n: 2` returns exactly **2** (Gulab and Jalebi, deterministic because of the `name` tie-breaker). Which one is right depends on the business rule: "ties share a place" (rank) vs "exactly N items" (topN/rowNumber). Mention the choice explicitly.

**Q1. How do you get the top N documents per group in MongoDB?**

**A.** `$group` by the group key with the `$topN` accumulator (5.2+), or `$setWindowFields` with partitionBy + rank and then `$match`, or on old versions `$sort` → `$group` + `$push` → `$slice`.

**Q2. Difference between `$topN` and `$firstN`?**

**A.** `$firstN` returns the first N values in the current document order (so you must `$sort` earlier); `$topN` specifies its own `sortBy` and returns the top N by that order, with an `output` expression. Both keep only N per group in memory.

**Q3. `$rank` vs `$denseRank` vs `$rowNumber`?**

**A.** With scores 10, 10, 8: `$rank` -> 1,1,3 (gaps), `$denseRank` -> 1,1,2 (no gaps), `$rowNumber` -> 1,2,3 (unique). For "exactly N", use `$rowNumber`.

**Q4. How do you make it fast on large data?**

**A.** `$match` early, project only needed fields, an index supporting the sort (`{ cat: 1, rating: -1 }`) for `$sort` + `$firstN`, and use `allowDiskUse` only as a last resort. `$topN` avoids building whole arrays.

**Q5. What is the drawback of the `$push` + `$slice` approach?**

**A.** It collects every document of a group into an array first (memory heavy; a group can hit the 16 MB document cap) just to throw most of them away.

## [118. Find Duplicate Documents](../../mongodb-notes/10-interview-problems/118-find-duplicate-documents.md)

**Q. Tricky interview question**

```javascript
// 'dupes' has [{email:"a@x.in"}, {email:"a@x.in"}]. You run:
db.users.createIndex({ email: 1 }, { unique: true })
// What happens? And how do you add uniqueness without first cleaning (legacy data)?
```

**A.** The build **fails** with `E11000 duplicate key error` and no index is created. You must remove the duplicates first. If you cannot immediately, you can add a **partial unique index** that only covers new/clean records, e.g. `createIndex({ email: 1 }, { unique: true, partialFilterExpression: { migrated: true } })`, and migrate documents gradually by setting `migrated: true` after cleaning each one. Another valid answer: add a `unique` index on a new field (`emailLower`) populated only for validated rows.

**Q1. How do you find duplicate documents by a field?**

**A.** `aggregate([{ $group: { _id: "$field", ids: { $push: "$_id" }, n: { $sum: 1 } } }, { $match: { n: { $gt: 1 } } }])`. For several fields, make `_id` an object: `{ a: "$a", b: "$b" }`.

**Q2. How do you delete duplicates but keep one?**

**A.** Sort so the survivor comes first, group with `$push` of ids, drop the first id of each group, and `deleteMany({ _id: { $in: rest } })`. Alternatively, use `$group` with `$first: "$$ROOT"` to pick the survivor and `$out`/`$merge` into a clean collection, then swap.

**Q3. How do you prevent duplicates permanently?**

**A.** A unique index (`{ unique: true }`), optionally compound, partial or with a case-insensitive collation `{ locale: "en", strength: 2 }`. Handle error 11000 in the app. For idempotent imports use upsert with `$setOnInsert`.

**Q4. Why can `createIndex` with unique fail, and what is the error?**

**A.** Existing duplicates for the indexed key; the server returns `E11000 DuplicateKey` (code 11000) and aborts the build. Clean data first or use a partial index.

**Q5. Any performance issues with `$group`?**

**A.** `$group` holds data in memory with a 100 MB per-stage limit (spills to disk only with `allowDiskUse: true`; newer versions can spill automatically depending on settings). Use `$match`/`$project` first and an index on the group key to help the scan.

## [119. Paginated Search API with Filters](../../mongodb-notes/10-interview-problems/119-paginated-search-api-with-filters.md)

**Q. Tricky interview question**

```javascript
// Index: { brand: 1, price: 1 }. Query:
db.items.find({ brand: "Apple", price: { $gte: 3000 } }).sort({ rating: -1 }).limit(10)
// Is the index good for this query?
```

**A.** Only partly. The filter on `brand` + `price` can use the index, but the **sort field `rating` is not in the index**, so MongoDB must fetch every matching document and sort in memory (a blocking `SORT` stage, 100 MB limit). Better index by ESR: `{ brand: 1, rating: -1, price: 1 }` — equality (`brand`), sort (`rating`), range (`price`). With it MongoDB walks the index in rating order and applies the price range on index keys, stopping after 10 matches.

**Q1. Offset vs keyset pagination?**

**A.** Offset (`skip/limit`) is simple and supports random page jumps, but cost is O(skip) and results shift when data changes. Keyset (cursor with `$gt` on the sort key) is O(limit), stable and index-friendly, but only supports next/previous and needs a unique tie-breaker.

**Q2. How do you return the total count efficiently?**

**A.** `countDocuments(filter)` uses the index but still counts every match; for huge sets use `$facet` for one trip, an approximate number (`estimatedDocumentCount` for the whole collection), a capped count (`limit(10001)` then count), or cache it. Often UIs only need "hasMore", obtained by fetching `limit + 1`.

**Q3. What is the ESR rule?**

**A.** When designing a compound index: **E**quality fields first, then **S**ort fields, then **R**ange fields. It lets the index satisfy filter and sort without an in-memory sort and with tight scan bounds.

**Q4. How do you prevent NoSQL injection in search APIs?**

**A.** Whitelist allowed fields, check `typeof` (reject objects/arrays), cast to expected types (Mongoose schema casting, Zod/Joi), strip `$`-prefixed keys (e.g. `express-mongo-sanitize`), cap `limit`, and avoid user-supplied `$where`/regex without escaping.

**Q5. How do you check that a paginated query is efficient?**

**A.** `explain("executionStats")`: stage `IXSCAN` (not `COLLSCAN`), no `SORT`, `totalKeysExamined` and `totalDocsExamined` close to `nReturned`.

## [120. Leaderboard with Aggregation](../../mongodb-notes/10-interview-problems/120-leaderboard-with-aggregation.md)

**Q. Tricky interview question**

```javascript
// Totals: Kunal 120, Asha 110, Ravi 110, Meera 60.
// What are the ranks with $rank and with $denseRank, and what is Meera's rank
// via "count of strictly higher totals + 1"?
```

**A.** `$rank` → 1, 2, 2, **4**; `$denseRank` → 1, 2, 2, **3**; the count method gives 3 higher + 1 = **4**, i.e. it matches `$rank` (competition ranking, like Olympic medals). Which is "correct" is a product decision, so state it. In the interview also mention that the count approach is O(number of players ahead) and fine for a one-off rank, but for rank of every player use window functions.

**Q1. How do you compute a leaderboard from raw score events?**

**A.** `$group` by player with `$sum`, then `$setWindowFields` with `sortBy: { total: -1 }` and `$rank` / `$denseRank`, then `$sort` and `$limit`. Add a `$match` before the group for time periods.

**Q2. How do you get one user's rank without ranking everyone?**

**A.** Count players with a strictly higher score and add 1 (`countDocuments({ pts: { $gt: myPts } }) + 1`) against an indexed `pts`. That is an index-only count, no sort of the whole board.

**Q3. How do you keep reads fast with millions of players?**

**A.** Maintain precomputed totals via `$inc` (atomic), index `{ pts: -1 }`, serve top-N from the index, cache the top list for a few seconds, and refresh derived boards with `$merge` on a schedule. For extreme update rates use Redis sorted sets and persist in MongoDB.

**Q4. How do you handle ties?**

**A.** Decide the policy: shared rank with gaps (`$rank`), without gaps (`$denseRank`), or unique rank using a tie-breaker such as earliest achievement time (`$rowNumber` with `sortBy: { pts: -1, updatedAt: 1 }`).

**Q5. Can the leaderboard be partitioned (per game/region)?**

**A.** Yes: `partitionBy: "$game"` in `$setWindowFields`, or keep a `{ game, pts }` compound index with per-game queries (`{ game: 1, pts: -1 }`).

## [121. Soft Delete + Audit Log Pattern](../../mongodb-notes/10-interview-problems/121-soft-delete-and-audit-log-pattern.md)

**Q. Tricky interview question**

"After soft-deleting user 1 (email `a@x.com`) you created user 3 with the same email. Now support clicks Restore on user 1. What happens, and how do you handle it?"

**A.** The update `deletedAt: null` makes user 1 active again, which would put two active documents with `a@x.com` in the partial index, so MongoDB rejects it with **E11000 duplicate key** (we reproduced `restore conflict 11000`). The restore API must catch 11000 and return a 409 telling support to rename/merge or delete the new account first. Options: restore with a changed email, or soft-delete user 3 first (then restore works: after that both steps succeeded in our test). This is the hidden cost of "reusable unique values"; a plain unique index would avoid the conflict but block the re-signup.

**Q1. Soft delete vs hard delete: when each?**

**A.** Soft delete when you need restore, history or legal retention (users, orders, invoices). Hard delete for truly disposable data (sessions, caches) and when law demands erasure (GDPR right to erasure needs a real purge or anonymization, not just a flag).

**Q2. Why `deletedAt` (a Date) instead of `isDeleted` (a boolean)?**

**A.** A Date tells you *when* and enables retention jobs ("purge everything deleted over 90 days ago") and TTL indexes. A boolean needs a second field for time. `deletedAt: null` also works neatly with partial indexes.

**Q3. Can a TTL index physically purge soft-deleted documents?**

**A.** Yes. `createIndex({deletedAt: 1}, {expireAfterSeconds: 7776000})` removes documents 90 days after `deletedAt`. Rows with `deletedAt: null` are not Date values, so TTL ignores them. The TTL monitor runs about every 60 seconds, so it is approximate.

**Q4. How do you build the audit log reliably?**

**A.** Write the audit entry in the same multi-document transaction as the change (replica set required), or use **change streams** to copy changes into the audit collection asynchronously (no app code can forget it). Without a transaction, a crash between the two writes leaves a missing entry.

**Q5. Does a filter on `deletedAt: null` hurt performance?**

**A.** It adds a predicate, so include it in compound indexes (`{userId:1, deletedAt:1, createdAt:-1}`) or use a partial index with `partialFilterExpression: {deletedAt: null}` so deleted rows are not even in the index. The query must contain the same `deletedAt: null` condition for the partial index to be chosen.

## [122. Implement Optimistic Locking with Versioning](../../mongodb-notes/10-interview-problems/122-implement-optimistic-locking-with-versioning.md)

**Q. Tricky interview question**

"MongoDB single-document writes are already atomic. So why do we need version checks at all?"

**A.** Atomicity only guarantees that *one* update operation is applied all-or-nothing. It does not protect the *read-modify-write cycle* that happens in your application between two separate operations. Two clients can both read `qty = 100`, and each writes `99`; both writes are atomic and both succeed, yet one decrement is lost (we measured 99 instead of 90). Fixes: use a single atomic operator (`$inc`), or put the expected version in the filter so the write succeeds only if the state you based your decision on is still current. Multi-document transactions also help but cost more and still need retry logic for `TransientTransactionError`.

**Q1. Optimistic vs pessimistic locking?**

**A.** Pessimistic locks the record up front, so others wait (safe with heavy contention, but risks deadlocks and slow throughput). Optimistic takes no lock, detects conflicts at write time and retries or fails. MongoDB has no user-level row locks, so optimistic locking with a version field is the standard application-level approach.

**Q2. What does Mongoose `__v` do by default, and what is `optimisticConcurrency`?**

**A.** By default `__v` is only checked when you modify arrays (positional changes could corrupt). Setting `optimisticConcurrency: true` makes every `save()` include `__v` in the filter and increment it, throwing `VersionError` on a conflict. Note it does not apply to `updateOne`/`findOneAndUpdate` query calls; those need a manual version filter.

**Q3. How do you expose it in a REST API?**

**A.** Send the version as an `ETag`, require `If-Match` on `PUT/PATCH`, and return `412 Precondition Failed` (or 409) on mismatch and `428 Precondition Required` if the header is missing.

**Q4. When should you retry automatically and when return an error?**

**A.** Retry when the change can be recomputed safely from the fresh document (counters, appending to a list, setting a derived field). Return a conflict to the user when a human made a decision from stale data (editing a price or description), because blind retry would overwrite their colleague's work.

**Q5. Can a timestamp (`updatedAt`) replace the version number?**

**A.** It is risky. Two updates inside the same millisecond have equal timestamps, and clocks differ between servers. A monotonically increasing integer incremented with `$inc` is exact. Using an `ObjectId`/UUID "etag" regenerated on each write also works, but integers are easy to read and debug.

## [123. Full-text Search + Autocomplete](../../mongodb-notes/10-interview-problems/123-full-text-search-and-autocomplete.md)

**Q. Tricky interview question**

"A user types `sam` in the search box. `db.products.find({ $text: { $search: 'sam' } })` returns nothing although 'Samsung Galaxy S24' exists, and `find({name: /sam/i})` works but is slow. Why, and what is the fix?"

**A.** A text index stores whole, stemmed **words** ("samsung", "galaxy", "s24"). `sam` is not a word in the index, so `$text` finds nothing; text search has no prefix matching. The `/sam/i` regex works but is unanchored and case-insensitive, so it cannot use index bounds and does a COLLSCAN (we confirmed `COLLSCAN` in `explain`). Fix: store `nameLower`, index it, and query the anchored, case-sensitive `^sam` (or `$gte "sam", $lt "san"`), which produced `IXSCAN` with 3 keys examined and 2 documents returned. Use `$text` for the full search results page, and the prefix query for the suggest dropdown. For typo tolerance and real edge n-gram autocomplete on large catalogs, move to Atlas Search.

**Q1. How does a MongoDB text index work and what are its limits?**

**A.** It tokenizes and stems text per language, drops stop words, and stores term-to-document entries. Limits: one text index per collection, whole-word matching only (no partial or fuzzy), no typo tolerance, limited language support, text score is simple TF-IDF-like, and `$text` must be in the first `$match` stage of an aggregation. It is perfect for small to medium search needs.

**Q2. How do `weights` and `textScore` work?**

**A.** Each field gets a weight (default 1); a term found in a heavier field raises the score. The score is exposed via `{ $meta: "textScore" }` for projection and sorting. In our test a title weight of 10 and description weight of 1 put "Samsung Galaxy S24" first for "android phone" (1.2 vs 0.667).

**Q3. How do you build autocomplete without Atlas?**

**A.** Keep a lower-cased (and possibly accent-stripped) copy of the searchable string, index it, and run an anchored prefix query with a small `limit`. For middle-of-word matches store n-grams or keywords in an array field with a multikey index. Debounce requests on the client and require at least 2 characters.

**Q4. Text index vs Atlas Search vs Elasticsearch?**

**A.** Text index: built in, free, basic, same transaction/consistency as the data. Atlas Search: Lucene engine inside Atlas, with fuzzy, autocomplete, facets, highlights, synonyms and vector search, synced automatically. Elasticsearch: most powerful and flexible, but a separate cluster you must keep in sync (change streams or CDC) and operate. Choose by feature need and operational budget.

**Q5. How do you search with a filter (brand = Samsung, price < 500) and text together?**

**A.** `$text` can be combined with other conditions in the same `find`. For speed, build a compound text index with equality prefix fields (`{brand:1, name:"text"}`); queries must then include equality on `brand`. Range conditions like price are applied after the text match as filters on the matched documents. In Atlas Search use the `compound` operator with `filter` clauses.

## [124. Analytics Dashboard Pipeline (daily revenue)](../../mongodb-notes/10-interview-problems/124-analytics-dashboard-pipeline-daily-revenue.md)

**Q. Tricky interview question**

"The dashboard shows Rs 900 on 2 Jan, but finance says Rs 700. Orders are correct. What is wrong?"

**A.** The pipeline groups in UTC. Order 5 (Rs 200) was placed at 00:30 IST on 3 Jan, which is 19:00 UTC on 2 Jan, so 700 + 200 = 900 appears on 2 Jan. Add `timezone: "Asia/Kolkata"` to `$dateToString` (or `$dateTrunc` with `timezone`) and 2 Jan becomes Rs 700, 3 Jan becomes Rs 600. Bonus: store timestamps in UTC always, and convert only at query time.

**Q1. Why must `$match` be the first stage?**

**A.** Only a leading `$match` (and `$sort`) can use indexes. Early filtering also reduces documents flowing through later stages. The optimizer can sometimes move `$match` earlier automatically, but do not rely on it.

**Q2. `$addToSet` vs `$sum: 1` for unique users?**

**A.** `$addToSet` builds a deduplicated array in memory per group, fine for thousands of users per day, risky for millions (16 MB document limit for a group value is enforced). For huge cardinality, group by `{day, userId}` first and then group again by day with `$sum: 1`.

**Q3. How do you make a dashboard fast when data grows to 100 million orders?**

**A.** Pre-aggregate: a scheduled job runs the pipeline for the last day and `$merge`s into `daily_revenue`. The dashboard reads that small collection. Alternatively use time-series collections or on-demand materialized views.

**Q4. When would you use `$facet`?**

**A.** To compute several aggregations over the same input in a single query (revenue by city, by category, total). Limitation: sub-pipelines cannot use indexes and the combined output must fit in 16 MB.

**Q5. How do you compute a running total or a 7-day moving average?**

**A.** `$setWindowFields` (5.0+) with `window: { documents: [-6, 0] }` for a 7-row moving average, or `["unbounded","current"]` for cumulative sums.

## [125. Slow Query Debugging Scenario](../../mongodb-notes/10-interview-problems/125-slow-query-debugging-scenario.md)

**Q. Tricky interview question**

"The query uses `IXSCAN` yet is still slow. How is that possible?"

**A.** An index scan can still be bad: (1) the index is not selective (e.g., on `status` with 3 values), so it scans millions of keys; (2) `keysExamined` is huge but `nReturned` tiny, meaning most entries are filtered later; (3) there is still a blocking `SORT` stage because the index does not cover the sort; (4) a big `FETCH` reads many documents from disk because the working set does not fit RAM; (5) an anchored vs unanchored regex. Always compare `totalKeysExamined`, `totalDocsExamined` and `nReturned`, and look for a `SORT` stage.

**Q1. What do you look at in `explain("executionStats")`?**

**A.** `winningPlan` stages (COLLSCAN, IXSCAN, FETCH, SORT), `nReturned`, `totalKeysExamined`, `totalDocsExamined`, and `executionTimeMillis`. The goal is examined values close to `nReturned`.

**Q2. What is the ESR rule?**

**A.** Order compound index fields as Equality, Sort, Range. Equality narrows to a contiguous index range, sort fields then come out pre-ordered (no in-memory SORT), and range fields last so they do not break sort order.

**Q3. What is a covered query?**

**A.** One where all filter and projected fields are in the index, so MongoDB never reads documents (`totalDocsExamined: 0`, stage `PROJECTION_COVERED`). You must exclude `_id` from projection unless it is in the index.

**Q4. How do you find slow queries in production?**

**A.** Profiler (`setProfilingLevel(1, {slowms: 100})` and read `system.profile`), the slow-query log in the mongod log, Atlas Performance Advisor, and `$currentOp` for queries running right now.

**Q5. Why not just index every field?**

**A.** Each index adds write cost and memory; the planner may also pick a worse one. Design indexes from real query patterns, then remove unused ones via `$indexStats`.

## [126. Migrate Schema Without Downtime](../../mongodb-notes/10-interview-problems/126-migrate-schema-without-downtime.md)

**Q. Tricky interview question**

**Q:** You run the backfill while users are updating profiles. A user changes their name via old code between your read and your write. How do you avoid overwriting their change?

**A.** Do the transformation **inside a single atomic update** (pipeline update computes from the *current* `$name` on the server), and filter on the "unmigrated" condition. Never read in the app, compute, and write back with only `{_id}` as the filter. During expand, old pods write only `name` (no `schemaVersion` bump), so a doc they touch after migration would have stale `firstName`. Hence in the expand release **all writers** must write both shapes, and the backfill re-checks (`schemaVersion` missing or `name` != joined fields) or you finish by deploying the dual-writer everywhere *before* starting the backfill.

**Q1. Why does MongoDB make zero-downtime migrations easier than SQL?**

**A.** There is no table-level schema lock or `ALTER`. Documents with different shapes coexist, so you can add fields instantly and migrate documents gradually. Schema validation is optional and can be tightened later.

**Q2. What is a `schemaVersion` field for?**

**A.** It labels each document's shape, so code can branch (`if v==1 upgrade`), backfills can find remaining work (`schemaVersion != 2`), and progress is measurable. It is the "Schema Versioning" pattern.

**Q3. Lazy vs eager migration?**

**A.** Lazy upgrades a document when it is read/written (no big job, hot data first, but cold data stays old forever). Eager backfill touches everything in the background. Best practice: lazy + eager backfill, then contract.

**Q4. How do you throttle a backfill?**

**A.** Small batches (500-1000), a sleep between batches, run off-peak, use a bounded `_id` range or "unmigrated" filter, watch replication lag and WiredTiger cache, and make it resumable.

**Q5. How do you change a field's *type* (string to number)?**

**A.** Add the new field (`priceNum`), dual-write, backfill with `$toInt/$convert` in a pipeline update, switch reads, then drop the old field. Never change in place while old code reads it.

## [127. MongoDB Interview Classics — 20 Most Asked Questions](../../mongodb-notes/10-interview-problems/127-mongodb-interview-classics-20-most-asked.md)

**Q. Tricky interview question**

**Q:** `db.orders.find({ city: "Pune" }).sort({ amt: -1 })` with only an index `{ city: 1 }` vs `{ city: 1, amt: -1 }`. What differs?

**A.** With `{city:1}` MongoDB finds Pune docs through the index but must **sort in memory** (a `SORT` stage; fails/spills past the sort memory limit unless `allowDiskUse`). With `{city:1, amt:-1}` the index entries are already ordered by amt within city, so the plan is `FETCH -> IXSCAN` with no sort (verified above, 2 docs examined). Rule: **Equality, Sort, Range (ESR)** for compound index field order.

**Q1. What is MongoDB and why use it?**

**A.** A document database storing BSON. Flexible schema, embedded data, horizontal scaling (sharding), rich query/aggregation. Use when data is hierarchical or evolves fast.

**Q2. What is BSON?**

**A.** Binary JSON: JSON plus extra types (ObjectId, Date, Decimal128, Binary, int/long) and length prefixes for fast traversal.

**Q3. What is `ObjectId`?**

**A.** 12 bytes: 4-byte timestamp, 5-byte random value, 3-byte counter. Roughly time-ordered, unique without coordination. It's not a string; wrap with `new ObjectId(str)`.

**Q4. Embedding vs referencing?**

**A.** Embed for one-to-few, data read together, bounded growth. Reference for one-to-many unbounded, many-to-many, data shared or updated independently. 16 MB document limit forces reference for unbounded arrays.

**Q5. What is the max document size?**

**A.** 16 MB. Use GridFS for larger files.

**Q6. How do indexes work and what are the costs?**

**A.** B-tree structures that avoid collection scans. Costs: slower writes, more RAM/disk. Verify with `explain("executionStats")`: want `IXSCAN`, small `totalDocsExamined`.

**Q7. What is a compound index and what is ESR?**

**A.** Index on multiple fields; order matters (prefix rule). Put Equality fields first, then Sort, then Range.

**Q8. What is a covered query?**

**A.** Filter and projection use only indexed fields (exclude `_id` unless indexed); no document fetch (`PROJECTION_COVERED`, 0 docs examined, shown above).

**Q9. Aggregation pipeline vs `find`?**

**A.** Pipeline = ordered stages (`$match`, `$group`, `$lookup`, `$project`, `$sort`...). Put `$match`/`$sort` early to use indexes.

**Q10. Does MongoDB support joins?**

**A.** `$lookup` does a left outer join (verified: user with no orders kept, count 0). It is not a replacement for good schema design; heavy joins signal a modelling problem.

**Q11. Replica set?**

**A.** A group of nodes: one primary takes writes, secondaries replicate via the oplog; automatic election on failure (needs a majority). Gives HA, not scaling.

**Q12. Sharding?**

**A.** Horizontal partitioning by shard key across shards; `mongos` routes. Pick a high-cardinality, well-distributed key; avoid monotonically increasing keys (hot shard) unless hashed.

**Q13. Write concern vs read concern?**

**A.** Write concern (`w:1`, `w:"majority"`, `j`) = acknowledgement level. Read concern (`local`, `majority`, `snapshot`) = data visibility/consistency. `majority` for both avoids rollback surprises.

**Q14. Transactions?**

**A.** Multi-document ACID since 4.0 (replica sets) and 4.2 (sharded). Cost latency/locks; prefer a document model where one document = one atomic unit.

**Q15. Are single-document operations atomic?**

**A.** Yes, including nested fields and arrays inside that document.

**Q16. `updateOne` vs `replaceOne`, and `$set` vs replacement?**

**A.** Update operators (`$set`, `$inc`) change fields; passing a plain document to replace swaps the whole document (except `_id`). Forgetting `$set` in a replacement is a classic data-loss bug.

**Q17. What are TTL and partial/sparse/unique indexes?**

**A.** TTL deletes docs after N seconds (background monitor ~60 s). Partial indexes only index docs matching a filter (smaller). Sparse skips docs missing the field. Unique enforces uniqueness (error 11000).

**Q18. How to find and fix a slow query?**

**A.** Profiler/slow log, `explain`, add/adjust index (ESR), project fewer fields, avoid deep `skip`, avoid unanchored regex, check cardinality.

**Q19. MongoDB vs SQL, when to pick which?**

**A.** Mongo: variable shape, nested reads, scale-out. SQL: heavy relational integrity, complex multi-table joins and transactions as the norm.

**Q20. What is `$exists:false` vs `null` query semantics?**

**A.** `{a:null}` matches null OR missing; `{a:{$exists:false}}` only missing (verified: 2 vs 1).

## [128. $unwind Stage](../../mongodb-notes/10-interview-problems/128-unwind-stage.md)

**Q. What is the main interview takeaway from $unwind Stage?**

**A.** Unwind turns each array element into a row, changing cardinality.

**Q. How can you practise or verify this topic?**

**A.** Use { $unwind: { path: "$items", preserveNullAndEmptyArrays: true } } and compare arrays with two values, empty arrays and missing fields.

[Reference](https://www.mongodb.com/docs/manual/reference/mql/aggregation-stages/)

## [129. $lookup Stage (Join)](../../mongodb-notes/10-interview-problems/129-lookup-stage-join.md)

**Q. What is the main interview takeaway from $lookup Stage (Join)?**

**A.** Lookup adds an array of matches from another collection.

**Q. How can you practise or verify this topic?**

**A.** Join orders.customerId to customers._id and decide how to handle orders without a match.

[Reference](https://www.mongodb.com/docs/manual/reference/mql/aggregation-stages/)

## [130. $addFields Stage](../../mongodb-notes/10-interview-problems/130-addfields-stage.md)

**Q. What is the main interview takeaway from $addFields Stage?**

**A.** AddFields adds or replaces fields while retaining the rest of the document.

**Q. How can you practise or verify this topic?**

**A.** Calculate a derived total and check that original filter fields remain available.

[Reference](https://www.mongodb.com/docs/manual/reference/mql/aggregation-stages/)

## [131. $set + $unset Stage](../../mongodb-notes/10-interview-problems/131-set-unset-stage.md)

**Q. What is the main interview takeaway from $set + $unset Stage?**

**A.** Set is an alias for addFields in aggregation, and unset can remove fields.

**Q. How can you practise or verify this topic?**

**A.** Add a public display label, then remove one internal field before returning the result.

[Reference](https://www.mongodb.com/docs/manual/reference/mql/aggregation-stages/)

## [132. $replaceRoot Stage](../../mongodb-notes/10-interview-problems/132-replaceroot-stage.md)

**Q. What is the main interview takeaway from $replaceRoot Stage?**

**A.** ReplaceRoot swaps the entire output document with a document-valued expression.

**Q. How can you practise or verify this topic?**

**A.** Promote an embedded profile and decide how to handle a missing or non-document value.

[Reference](https://www.mongodb.com/docs/manual/reference/mql/aggregation-stages/)

## [133. $replaceWith Stage](../../mongodb-notes/10-interview-problems/133-replacewith-stage.md)

**Q. What is the main interview takeaway from $replaceWith Stage?**

**A.** ReplaceWith expresses document replacement directly.

**Q. How can you practise or verify this topic?**

**A.** Promote a selected subdocument while preserving the original ID through a merge expression if required.

[Reference](https://www.mongodb.com/docs/manual/reference/mql/aggregation-stages/)

## [134. $count Stage](../../mongodb-notes/10-interview-problems/134-count-stage.md)

**Q. What is the main interview takeaway from $count Stage?**

**A.** Count emits one document when there is input to count.

**Q. How can you practise or verify this topic?**

**A.** Check what a filtered pipeline returns for zero inputs and normalize the application's read contract.

[Reference](https://www.mongodb.com/docs/manual/reference/mql/aggregation-stages/)

## [135. $sample Stage](../../mongodb-notes/10-interview-problems/135-sample-stage.md)

**Q. What is the main interview takeaway from $sample Stage?**

**A.** Sample chooses a random sample of documents.

**Q. How can you practise or verify this topic?**

**A.** Explain why random sampling differs from stable pagination and how sample placement affects the workload.

[Reference](https://www.mongodb.com/docs/manual/reference/mql/aggregation-stages/)

## [136. $bucket Stage](../../mongodb-notes/10-interview-problems/136-bucket-stage.md)

**Q. What is the main interview takeaway from $bucket Stage?**

**A.** Bucket groups numeric values under explicit boundaries.

**Q. How can you practise or verify this topic?**

**A.** Choose price bands and a default bucket, then check values on each interval edge.

[Reference](https://www.mongodb.com/docs/manual/reference/mql/aggregation-stages/)

## [137. $bucketAuto Stage](../../mongodb-notes/10-interview-problems/137-bucketauto-stage.md)

**Q. What is the main interview takeaway from $bucketAuto Stage?**

**A.** BucketAuto chooses approximate distribution boundaries for a given bucket count.

**Q. How can you practise or verify this topic?**

**A.** Explain why automatically chosen ranges can change as the input population changes.

[Reference](https://www.mongodb.com/docs/manual/reference/mql/aggregation-stages/)

## [138. $facet Stage](../../mongodb-notes/10-interview-problems/138-facet-stage.md)

**Q. What is the main interview takeaway from $facet Stage?**

**A.** Facet runs distinct subpipelines over the same input and collects separate result arrays.

**Q. How can you practise or verify this topic?**

**A.** Return a page of orders and a total count while maintaining a consistent filter.

[Reference](https://www.mongodb.com/docs/manual/reference/mql/aggregation-stages/)

## [139. $sortByCount Stage](../../mongodb-notes/10-interview-problems/139-sortbycount-stage.md)

**Q. What is the main interview takeaway from $sortByCount Stage?**

**A.** SortByCount groups matching values and sorts by descending frequency.

**Q. How can you practise or verify this topic?**

**A.** Rank product categories and add an explicit secondary sort when ties must be stable.

[Reference](https://www.mongodb.com/docs/manual/reference/mql/aggregation-stages/)

## [140. $out Stage](../../mongodb-notes/10-interview-problems/140-out-stage.md)

**Q. What is the main interview takeaway from $out Stage?**

**A.** Out writes results to a target collection and can replace its contents.

**Q. How can you practise or verify this topic?**

**A.** Use only a disposable reporting target and review replacement semantics before running it.

[Reference](https://www.mongodb.com/docs/manual/reference/mql/aggregation-stages/)

## [141. $merge Stage](../../mongodb-notes/10-interview-problems/141-merge-stage.md)

**Q. What is the main interview takeaway from $merge Stage?**

**A.** Merge writes results according to match keys and configured actions.

**Q. How can you practise or verify this topic?**

**A.** Rerun a staging summary refresh and confirm what happens on matched and unmatched rows.

[Reference](https://www.mongodb.com/docs/manual/reference/mql/aggregation-stages/)

## [142. $unionWith Stage](../../mongodb-notes/10-interview-problems/142-unionwith-stage.md)

**Q. What is the main interview takeaway from $unionWith Stage?**

**A.** UnionWith combines streams from collections with optional transformation.

**Q. How can you practise or verify this topic?**

**A.** Normalize archived and active order records before combining them and decide whether duplicates are valid.

[Reference](https://www.mongodb.com/docs/manual/reference/mql/aggregation-stages/)

## [143. $graphLookup Stage](../../mongodb-notes/10-interview-problems/143-graphlookup-stage.md)

**Q. What is the main interview takeaway from $graphLookup Stage?**

**A.** GraphLookup follows graph relationships within a collection.

**Q. How can you practise or verify this topic?**

**A.** Traverse a fixture category tree with a bound on depth and document the termination condition.

[Reference](https://www.mongodb.com/docs/manual/reference/mql/aggregation-stages/)

## [144. $geoNear Stage](../../mongodb-notes/10-interview-problems/144-geonear-stage.md)

**Q. What is the main interview takeaway from $geoNear Stage?**

**A.** GeoNear ranks by distance and belongs at the required beginning of a pipeline where supported.

**Q. How can you practise or verify this topic?**

**A.** Select the intended geospatial index and check distance units on a known fixture.

[Reference](https://www.mongodb.com/docs/manual/reference/mql/aggregation-stages/)

## [145. Aggregation Expressions](../../mongodb-notes/10-interview-problems/145-aggregation-expressions.md)

**Q. What is the main interview takeaway from Aggregation Expressions?**

**A.** Expressions compute values from fields, literals and operators inside compatible stages.

**Q. How can you practise or verify this topic?**

**A.** Distinguish an expression that produces a total from a stage that transforms the document stream.

[Reference](https://www.mongodb.com/docs/manual/reference/mql/aggregation-stages/)

## [146. Arithmetic Expressions](../../mongodb-notes/10-interview-problems/146-arithmetic-expressions.md)

**Q. What is the main interview takeaway from Arithmetic Expressions?**

**A.** Arithmetic operators need explicit expectations for input types and edge cases.

**Q. How can you practise or verify this topic?**

**A.** Compute quantity times price, then handle division with a denominator that can be zero.

[Reference](https://www.mongodb.com/docs/manual/reference/mql/aggregation-stages/)

## [147. String Expressions](../../mongodb-notes/10-interview-problems/147-string-expressions.md)

**Q. What is the main interview takeaway from String Expressions?**

**A.** String operators transform text, and byte-based operations can differ from code-point ones.

**Q. How can you practise or verify this topic?**

**A.** Test Unicode labels before choosing a substring or length operator.

[Reference](https://www.mongodb.com/docs/manual/reference/mql/aggregation-stages/)

## [148. Date Expressions](../../mongodb-notes/10-interview-problems/148-date-expressions.md)

**Q. What is the main interview takeaway from Date Expressions?**

**A.** Date expressions should use an explicit timezone when reporting depends on business dates.

**Q. How can you practise or verify this topic?**

**A.** Try a fixture near midnight UTC and compare reporting dates in two time zones.

[Reference](https://www.mongodb.com/docs/manual/reference/mql/aggregation-stages/)

## [149. Array Expressions](../../mongodb-notes/10-interview-problems/149-array-expressions.md)

**Q. What is the main interview takeaway from Array Expressions?**

**A.** Array expressions transform arrays within a document without requiring one output row per element.

**Q. How can you practise or verify this topic?**

**A.** Use filter for active items and map for labels, keeping the parent document intact.

[Reference](https://www.mongodb.com/docs/manual/reference/mql/aggregation-stages/)

## [150. Conditional Expressions](../../mongodb-notes/10-interview-problems/150-conditional-expressions.md)

**Q. What is the main interview takeaway from Conditional Expressions?**

**A.** Conditional expressions select an output based on predicates or null handling.

**Q. How can you practise or verify this topic?**

**A.** Use ifNull for a default display field and switch for several status labels.

[Reference](https://www.mongodb.com/docs/manual/reference/mql/aggregation-stages/)

## [151. Comparison Expressions](../../mongodb-notes/10-interview-problems/151-comparison-expressions.md)

**Q. What is the main interview takeaway from Comparison Expressions?**

**A.** Comparison expressions return booleans under MongoDB comparison rules.

**Q. How can you practise or verify this topic?**

**A.** Compare typed fixture values and avoid relying on accidental numeric-string equivalence.

[Reference](https://www.mongodb.com/docs/manual/reference/mql/aggregation-stages/)

## [152. Boolean Expressions](../../mongodb-notes/10-interview-problems/152-boolean-expressions.md)

**Q. What is the main interview takeaway from Boolean Expressions?**

**A.** Boolean expressions combine conditions within a stage expression.

**Q. How can you practise or verify this topic?**

**A.** Build an explicit condition for active and in-budget orders and check both rejection cases.

[Reference](https://www.mongodb.com/docs/manual/reference/mql/aggregation-stages/)

## [153. Type Conversion Expressions](../../mongodb-notes/10-interview-problems/153-type-conversion-expressions.md)

**Q. What is the main interview takeaway from Type Conversion Expressions?**

**A.** Conversion operators need an explicit failure policy for inconsistent source data.

**Q. How can you practise or verify this topic?**

**A.** Use convert with onError and onNull values and count the rows that needed either fallback.

[Reference](https://www.mongodb.com/docs/manual/reference/mql/aggregation-stages/)

## [154. $group Accumulators](../../mongodb-notes/10-interview-problems/154-group-accumulators.md)

**Q. What is the main interview takeaway from $group Accumulators?**

**A.** Group accumulators summarize rows per group. Ordering-dependent operators need a defined sort.

**Q. How can you practise or verify this topic?**

**A.** Produce counts and sums per shop, then explain where you would sort before selecting the first record.

[Reference](https://www.mongodb.com/docs/manual/reference/mql/aggregation-stages/)

## [155. Window Functions](../../mongodb-notes/10-interview-problems/155-window-functions.md)

**Q. What is the main interview takeaway from Window Functions?**

**A.** Window calculations retain detail rows while computing values relative to neighboring rows or a partition.

**Q. How can you practise or verify this topic?**

**A.** Add a rolling total per shop without collapsing the individual sales.

[Reference](https://www.mongodb.com/docs/manual/reference/mql/aggregation-stages/)

## [156. $setWindowFields](../../mongodb-notes/10-interview-problems/156-setwindowfields.md)

**Q. What is the main interview takeaway from $setWindowFields?**

**A.** SetWindowFields defines a partition, ordering and output windows.

**Q. How can you practise or verify this topic?**

**A.** Use documents: ["unbounded", "current"] for a running total and specify a deterministic order.

[Reference](https://www.mongodb.com/docs/manual/reference/mql/aggregation-stages/)

## [157. Aggregation with $lookup](../../mongodb-notes/10-interview-problems/157-aggregation-with-lookup.md)

**Q. What is the main interview takeaway from Aggregation with $lookup?**

**A.** A lookup pipeline is useful when joined data needs narrow filtering or projection.

**Q. How can you practise or verify this topic?**

**A.** Reduce the joined payload to only required product fields and inspect execution statistics.

[Reference](https://www.mongodb.com/docs/manual/reference/mql/aggregation-stages/)

## [158. Multiple $lookup Joins](../../mongodb-notes/10-interview-problems/158-multiple-lookup-joins.md)

**Q. What is the main interview takeaway from Multiple $lookup Joins?**

**A.** Each additional lookup can amplify work or intermediate sizes.

**Q. How can you practise or verify this topic?**

**A.** Test missing, single and multiple matches and measure whether a join should move earlier or later.

[Reference](https://www.mongodb.com/docs/manual/reference/mql/aggregation-stages/)

## [159. Pipeline Optimization](../../mongodb-notes/10-interview-problems/159-pipeline-optimization.md)

**Q. What is the main interview takeaway from Pipeline Optimization?**

**A.** Optimization depends on data shape, stage order and actual planner decisions.

**Q. How can you practise or verify this topic?**

**A.** Compare execution plans before and after reducing input rows with a selective early filter.

[Reference](https://www.mongodb.com/docs/manual/reference/mql/aggregation-stages/)

## [160. allowDiskUse Option](../../mongodb-notes/10-interview-problems/160-allowdiskuse-option.md)

**Q. What is the main interview takeaway from allowDiskUse Option?**

**A.** Disk use can permit eligible stages to spill under memory pressure, with runtime overhead.

**Q. How can you practise or verify this topic?**

**A.** Review server and command configuration and treat spill metrics as a performance signal.

[Reference](https://www.mongodb.com/docs/manual/reference/mql/aggregation-stages/)

## [161. Aggregation Index Usage](../../mongodb-notes/10-interview-problems/161-aggregation-index-usage.md)

**Q. What is the main interview takeaway from Aggregation Index Usage?**

**A.** Indexes help compatible filters, sorts and join access paths. Verify the plan for actual predicates.

**Q. How can you practise or verify this topic?**

**A.** Inspect docs examined and the access path in execution statistics.

[Reference](https://www.mongodb.com/docs/manual/reference/mql/aggregation-stages/)

## [162. Aggregation Performance](../../mongodb-notes/10-interview-problems/162-aggregation-performance.md)

**Q. What is the main interview takeaway from Aggregation Performance?**

**A.** Measure latency, examined documents, cardinality and spill together.

**Q. How can you practise or verify this topic?**

**A.** Compare representative data and include an extreme-cardinality fixture.

[Reference](https://www.mongodb.com/docs/manual/reference/mql/aggregation-stages/)

## [163. Aggregation Best Practices](../../mongodb-notes/10-interview-problems/163-aggregation-best-practices.md)

**Q. What is the main interview takeaway from Aggregation Best Practices?**

**A.** Use selective inputs, bounded outputs and explicit handling of missing data.

**Q. How can you practise or verify this topic?**

**A.** Review data volume, indexes and output limits with the application owner.

[Reference](https://www.mongodb.com/docs/manual/reference/mql/aggregation-stages/)

## [164. Common Aggregation Patterns](../../mongodb-notes/10-interview-problems/164-common-aggregation-patterns.md)

**Q. What is the main interview takeaway from Common Aggregation Patterns?**

**A.** Common patterns include grouped summaries, faceted pagination, and reshaping nested records.

**Q. How can you practise or verify this topic?**

**A.** Choose a pattern for a dashboard and state how it handles empty input.

[Reference](https://www.mongodb.com/docs/manual/reference/mql/aggregation-stages/)

## [165. Aggregation for Analytics](../../mongodb-notes/10-interview-problems/165-aggregation-for-analytics.md)

**Q. What is the main interview takeaway from Aggregation for Analytics?**

**A.** Analytics pipelines should have an explicit grain, timezone and refresh strategy.

**Q. How can you practise or verify this topic?**

**A.** Produce daily totals per shop and verify that updates and late-arriving events are handled as designed.

[Reference](https://www.mongodb.com/docs/manual/reference/mql/aggregation-stages/)
