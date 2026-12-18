# Crud Q&A

## Important scenario Q&A

**Q. Two workers decrement the same inventory at once. How do you prevent a negative result?**

**A.** Use one conditional update requiring enough stock and decrementing atomically. Check matched count and test simultaneous updates.

## [13. insertOne and insertMany](../../mongodb-notes/02-crud/013-insertone-and-insertmany.md)

**Q. Tricky interview question**

```javascript
db.t.insertMany([{ _id: 1 }, { _id: 1 }, { _id: 2 }]);              // (a) ordered
db.t.insertMany([{ _id: 3 }, { _id: 3 }, { _id: 4 }], { ordered: false }); // (b) unordered
// Which _id values exist in the collection afterwards?
```

**A.** `1` and `3` and `4`. In (a) the second document fails (duplicate `_id: 1`) and, being ordered, `_id: 2` is never attempted, so only `1` stays. In (b) the duplicate `3` fails but `4` is still inserted, so `3` and `4` exist. Both calls throw a bulk write error even though some documents were inserted, so catching the error does NOT mean "nothing was written".

**Q1. What does `insertOne` return?**

**A.** An acknowledgement object `{ acknowledged: true, insertedId: <_id> }`. The `insertedId` is the `_id` you supplied or the ObjectId the driver generated.

**Q2. What happens if you insert into a collection that does not exist?**

**A.** MongoDB creates the collection implicitly on the first insert. (Creation can also be explicit with `createCollection` when you need options like validation, capped, or time-series.)

**Q3. Difference between ordered and unordered `insertMany`?**

**A.** Ordered (default) processes documents in sequence and stops at the first error. Unordered continues past errors, can be faster because the server may run it in parallel, and reports all errors together. Choose unordered for bulk imports where independent rows should not block each other.

**Q4. Is `insertMany` atomic?**

**A.** No. Each single document insert is atomic, but the batch as a whole is not. For atomicity across documents use a transaction (needs a replica set or sharded cluster).

**Q5. Who generates the ObjectId, server or driver?**

**A.** The driver generates it client-side before sending (it contains a 4-byte timestamp, 5-byte random value and a 3-byte counter). That is why `insertedId` is available instantly and why ids are roughly time-ordered.

## [14. find and findOne](../../mongodb-notes/02-crud/014-find-and-findone.md)

**Q. Tricky interview question**

```javascript
const cursor = db.products.find();
cursor.toArray();
print(cursor.hasNext());
```

**A.** `false`. `toArray()` exhausts the cursor, and a cursor can only be traversed once. To read again you must call `find()` again. Also note that in the Node driver, `find()` itself does not hit the server until you iterate (lazy), so a `find()` without `await`/`toArray()` does nothing.

**Q1. What is the difference between `find` and `findOne`?**

**A.** `find` returns a cursor to all matches; `findOne` returns the first matching document (or `null`). `findOne` internally uses a limit of 1, so it stops scanning once one match is found.

**Q2. What does `findOne({})` return and in which order?**

**A.** It returns the first document in natural order (usually insertion order, but not guaranteed). If order matters, use `find().sort(...).limit(1)`.

**Q3. What is a cursor timeout?**

**A.** A server cursor idle for about 10 minutes is closed automatically, and further `getMore` calls fail with a "cursor not found" error. Process results promptly or use `noCursorTimeout` carefully.

**Q4. How many documents are in the first batch?**

**A.** By default the first batch has up to 101 documents (or 16 MB), after that batches are up to 16 MB each; `batchSize()` can tune it.

**Q5. Why use `.lean()` in Mongoose?**

**A.** `find` returns full Mongoose documents with getters, setters and change tracking. `.lean()` skips that and returns plain objects, which is much cheaper for read-only API responses.

## [15. Query Filters — equality and projection](../../mongodb-notes/02-crud/015-query-filters-equality-and-projection.md)

**Q. Tricky interview question**

```javascript
db.users.find({ address: null }, { name: 1, _id: 0 })
```

**A.** It returns Meera, whose document has NO `address` field at all. `{ field: null }` matches both an explicit `null` value and a missing field. To match only explicit nulls use `{ field: { $type: "null" } }`; to match only missing, `{ field: { $exists: false } }`.

**Q1. How do you query a field inside an embedded document?**

**A.** Use dot notation in quotes: `{ "address.state": "DL" }`. It works at any depth and also through arrays of subdocuments (`"items.sku": "A1"`).

**Q2. How does equality work on an array field?**

**A.** A scalar value matches if any element equals it. An array value matches only an identical array (same elements, same order), or an element that is itself that array. Use `$all` for "contains all in any order".

**Q3. Is `_id` returned when you project `{ name: 1 }`?**

**A.** Yes. `_id` is included by default. Add `_id: 0` to remove it.

**Q4. What is a covered query?**

**A.** A query where all filter fields and projected fields are in one index and `_id` is excluded (or indexed). MongoDB answers from the index alone without fetching documents; `explain()` shows `totalDocsExamined: 0`.

**Q5. Why is `find(req.query)` dangerous?**

**A.** Operators can be injected (`?password[$ne]=1`). Whitelist fields, cast to strings/numbers, or enable `sanitizeFilter`.

## [16. Sorting, limit, skip](../../mongodb-notes/02-crud/016-sorting-limit-skip.md)

**Q. Tricky interview question**

```javascript
db.m.find().limit(2).skip(1).sort({ p: -1 })
```

**A.** Chain order is irrelevant: it runs sort (p desc: e,c,b,a/d...), then skip(1), then limit(2) -> the 2nd and 3rd highest, `c(30)` and `b(20)`. Programming-order intuition ("limit first") is wrong.

**Q1. What does `sort({a:1})` do with missing fields?**

**A.** Documents without the field sort as `null` — before real values in ascending order.

**Q2. Is sort stable?**

**A.** Not guaranteed for ties; add `_id` as a last key.

**Q3. Memory limit for sort?**

**A.** 100 MB for in-memory blocking sort; beyond that error, unless `allowDiskUse: true` (or use an index).

**Q4. Why is skip slow for deep pages?**

**A.** The server still scans and discards all skipped docs; cost is O(skip).

**Q5. How does an index help sort?**

**A.** If index key order matches sort order (or its exact reverse), documents come pre-ordered, no SORT stage.

## [17. countDocuments vs estimatedDocumentCount](../../mongodb-notes/02-crud/017-countdocuments-vs-estimateddocumentcount.md)

**Q. Tricky interview question**

Q: On a sharded cluster the estimated count is higher than reality. Why?

**A.** Orphaned documents (left on a shard after a chunk migration or failed cleanup) are included in metadata counts. `countDocuments` goes through the aggregation path that filters orphans, so it is accurate.

**Q1. Which is faster?**

**A.** `estimatedDocumentCount` (metadata, O(1)).

**Q2. Why was `count()` deprecated?**

**A.** It could return inaccurate results (orphans, unclean shutdown) when used with a filter; the new methods have clear semantics.

**Q3. Can `countDocuments` use an index?**

**A.** Yes; with a matching index it counts index keys without fetching documents.

**Q4. Can you count in a transaction?**

**A.** Use `countDocuments`.

**Q5. How to count distinct values?**

**A.** Aggregation `$group` by the field then `$count`, or `distinct()` for small cardinality.

## [18. updateOne and updateMany](../../mongodb-notes/02-crud/018-updateone-and-updatemany.md)

**Q. Tricky interview question**

Q: `updateOne({n:"zz"}, {$set:{p:1}})` run twice. What are the two results?

**A.** If the doc does not exist, the first run (with upsert) inserts it: upsertedCount 1. A second identical run returns `matchedCount: 1, modifiedCount: 0` (verified), because nothing needed to change. Matched is not modified.

**Q1. updateOne vs replaceOne?**

**A.** `updateOne` modifies fields via operators; `replaceOne` swaps the entire document (keeping `_id`).

**Q2. Is updateMany atomic?**

**A.** Each document update is atomic, the whole operation is not. Use a transaction for all-or-nothing.

**Q3. What does upsert build?**

**A.** A doc from equality conditions in the filter, plus operators applied; `$setOnInsert` fields only on insert.

**Q4. How to update the first doc by order?**

**A.** `findOneAndUpdate` with `sort`; `updateOne` has no sort option on 8.0 (newer versions may add one).

**Q5. How to avoid duplicate upserts?**

**A.** Unique index and retry on E11000.

## [19. Update Operators — $set, $unset, $inc, $rename](../../mongodb-notes/02-crud/019-update-operators-set-unset-inc-rename.md)

**Q. Tricky interview question**

Q: `$inc: { count: 1 }` on a document that has no `count`. Result?

**A.** The field is created with value 1 (`$inc` on a missing field behaves like `$set` to the increment). If `count` were a string, the update errors out.

**Q1. Difference between `$set` and replacing a document?**

**A.** `$set` touches only named fields; replacement swaps the whole doc except `_id`.

**Q2. Is `$inc` atomic and safe for concurrency?**

**A.** Yes, per document.

**Q3. What happens when `$rename` target already exists?**

**A.** Target value is overwritten by the source value, and the source field is removed.

**Q4. Can `$rename` move to nested paths?**

**A.** Yes, e.g. `{$rename: {"a": "meta.a"}}` (not for array elements).

**Q5. How to set a field to current time?**

**A.** `$currentDate: { updatedAt: true }` or `$set: { updatedAt: new Date() }`.

## [20. Array Update Operators — $push, $pull, $addToSet, $pop](../../mongodb-notes/02-crud/020-array-update-operators-push-pull-addtoset-pop.md)

**Q. Tricky interview question**

Q: `$pull: { t: "x" }` on `["x","y","x"]` – how many x are removed?

**A.** Both. `$pull` removes ALL matching elements, giving `["y"]` (plus whatever else). `$pop` removes only one end element. Verified above: after pull the array was `['y','z']`.

**Q1. `$push` vs `$addToSet`?**

**A.** `$push` always appends; `$addToSet` appends only when the exact value is absent.

**Q2. Does `$addToSet` check objects field order?**

**A.** Yes – embedded documents must match exactly, including field order.

**Q3. How to remove by index?**

**A.** Set element to null with `$unset: {"t.1": 1}` then `$pull: {t: null}`; or use `$pop` for ends.

**Q4. How to keep latest N items?**

**A.** `$push` with `$each` and `$slice: -N` (add `$sort` to order by a field first).

**Q5. Update one element in an array of objects?**

**A.** Positional `$`, filtered positional `$[id]` with `arrayFilters`, or `$[]` for all.

## [21. Positional Operators — $, $[], arrayFilters](../../mongodb-notes/02-crud/021-positional-operators.md)

**Q. Tricky interview question**

Order has `items: [ {sku:"a", qty:1}, {sku:"a", qty:5} ]`. You run:
```javascript
db.orders.updateOne({ "items.sku": "a" }, { $set: { "items.$.qty": 0 } })
```
How many elements change, and how would you change both?

**A.** Only one** — the first element (`qty:1` becomes `0`), because `$` stores the position of the first match only. To change both use `$[]` (all elements) or `$[x]` with `arrayFilters: [{ "x.sku": "a" }]`. A second subtlety: with two array conditions in the filter (`"items.sku":"a", "items.qty":5`) the `$` position may refer to a different element than you expect — use `$elemMatch` in the filter when the conditions must apply to the **same** element.

**Q1. Difference between `$`, `$[]` and `$[identifier]`?**

**A.** `$` updates the first element that matched the query filter. `$[]` updates all elements of the array. `$[identifier]` updates all elements that satisfy the matching condition defined in `arrayFilters`.

**Q2. Why does `$` fail when the array is not in the query?**

**A.** `$` is just a placeholder for "the index found while matching". If the filter does not reference the array, no index is recorded, so MongoDB throws "The positional operator did not find the match needed from the query".

**Q3. Can you use `$` with `upsert: true`?**

**A.** No — `$` cannot be used together with an upsert that inserts, because a newly inserted document has no matched array position. Use `$push`/`$set` of the whole array, or `arrayFilters` where valid, and test the insert path separately.

**Q4. How do you update elements in nested arrays?**

**A.** Use multiple filtered positional operators, e.g. `parcels.$[p].lines.$[l].done`, with one `arrayFilters` entry for each label (`p` and `l`). `$` can only be used for one level.

**Q5. Why prefer positional operators to read-modify-write in application code?**

**A.** They run atomically inside the server on a single document, avoid an extra network trip, and remove the lost-update race that happens when two clients read the same document and write back different versions.

## [22. replaceOne and findOneAndUpdate](../../mongodb-notes/02-crud/022-replaceone-and-findoneandupdate.md)

**Q. Tricky interview question**

```javascript
db.jobs.findOneAndUpdate({ s: "queued" }, { $set: { s: "running" } })
```
Two documents match. Which one is updated, and what is returned?

**A.** Without `sort` the choice follows natural order (typically insertion order, but **not guaranteed**) — so always specify `sort` when the choice matters. The call returns the **pre-update** document unless `returnDocument: "after"` is passed. Another trap: in driver v5 and older the result was `{ value, ok, lastErrorObject }`; in v6 it is the document itself (or `null`).

**Q1. What is the difference between `replaceOne` and `updateOne`?**

**A.** `updateOne` modifies fields using update operators (`$set`, `$inc` ...) and leaves the other fields intact. `replaceOne` takes a plain document and replaces everything except `_id`; unmentioned fields are removed.

**Q2. Why is `findOneAndUpdate` preferred over `findOne` + `updateOne` for queues?**

**A.** It is atomic on the single document: the match and the write happen under one lock/operation, so two concurrent workers can never claim the same document.

**Q3. How do you get the updated document back?**

**A.** Pass `returnDocument: "after"` (older drivers used `new: true` / `returnNewDocument: true`). The default is `"before"`.

**Q4. Can `findOneAndUpdate` update many documents?**

**A.** No, only one — the first match in the sort order. Use `updateMany` for multiple documents (it cannot return them).

**Q5. Is `replaceOne` atomic? What about `_id`?**

**A.** Yes, a single-document write is atomic. `_id` cannot change; if the replacement omits `_id` the old one is kept, and if it contains a different one the operation fails.

## [23. upsert in MongoDB](../../mongodb-notes/02-crud/023-upsert-in-mongodb.md)

**Q. Tricky interview question**

```javascript
db.s8.updateMany({ q: 1 }, { $set: { w: 1 } }, { upsert: true })
```
The collection is empty. How many documents are inserted?

**A.** One**. `updateMany` with `upsert: true` inserts a single document `{ q: 1, w: 1 }` when nothing matches (real result: `upsertedCount: 1`). If several documents already match, all are updated and nothing is inserted. A second trap: an upsert whose filter uses a field with a unique index conflicting with your update can raise error 11000.

**Q1. What does `upsert: true` do?**

**A.** Updates the matching document, or inserts a new one built from the filter's equality conditions and the update if no document matches.

**Q2. How do you set a field only when inserting?**

**A.** Use `$setOnInsert`. It is ignored when an existing document is updated.

**Q3. Is upsert atomic and race-safe?**

**A.** The single operation is atomic on one document, but without a unique index two concurrent upserts for the same key may both insert. With a unique index one fails with E11000 and can be retried as an update.

**Q4. What does the result look like?**

**A.** `matchedCount`, `modifiedCount`, `upsertedCount` and `upsertedId` (present only when an insert happened).

**Q5. What gets copied from the filter into the new document?**

**A.** Only top-level equality conditions (including `$eq`, and dotted fields). Range operators, `$in` with several values and multi-clause `$or` are not copied.

## [24. deleteOne, deleteMany and findOneAndDelete](../../mongodb-notes/02-crud/024-deleteone-deletemany-findoneanddelete.md)

**Q. Tricky interview question**

```javascript
db.carts.deleteOne({ u: "a" })
```
Three carts belong to user "a". Which one is deleted?

**A.** Just **one** — the first match in the query plan's order (usually the earliest inserted when using a collection scan, but **not guaranteed**). If the choice matters (oldest, highest priority) use `findOneAndDelete` with a `sort`, or delete by `_id`. Also remember: `deleteOne` on a **sharded** collection requires the shard key (or `_id`) in the filter.

**Q1. Difference between `deleteOne` and `deleteMany`?**

**A.** `deleteOne` removes at most one (the first match); `deleteMany` removes all matches. Both return `{ acknowledged, deletedCount }`.

**Q2. What does `findOneAndDelete` give that `deleteOne` does not?**

**A.** It returns the removed document and supports `sort` and `projection`, atomically — handy for queues, audit logs and "pop" semantics.

**Q3. What is the difference between `deleteMany({})` and `drop()`?**

**A.** `deleteMany({})` deletes documents one by one (oplog entry per document) and keeps the collection with its indexes; `drop()` removes the collection and its indexes at once and is much faster for large collections.

**Q4. How can you implement an undo for deletes?**

**A.** Soft-delete with a `deletedAt`/`isDeleted` flag (and filter on it), move documents into an archive collection, or rely on backups/point-in-time restore. MongoDB has no built-in recycle bin.

**Q5. How do you auto-delete expired data?**

**A.** Create a TTL index (`createIndex({ expiresAt: 1 }, { expireAfterSeconds: 0 })`); a background task removes expired documents about every 60 seconds.

## [25. bulkWrite — Bulk Operations](../../mongodb-notes/02-crud/025-bulkwrite-bulk-operations.md)

**Q. Tricky interview question**

```javascript
// _id 1,2,3 exist. What is inserted and what is the error count?
db.items.bulkWrite([
  { insertOne: { document: { _id: 50 } } },
  { insertOne: { document: { _id: 1  } } },   // duplicate
  { insertOne: { document: { _id: 51 } } }
]);
```

**A.** With the default **ordered** mode, `_id: 50` IS inserted (it ran before the failure), `_id: 1` fails with E11000, and `_id: 51` is **never attempted**. Result: `insertedCount: 1`, 1 write error, and the error is thrown (`MongoBulkWriteError`). In **unordered** mode both 50 and 51 would be inserted (`insertedCount: 2`) with 1 error. The trap: people think "all or nothing" - it is neither.

**Q1. What is the difference between `insertMany`, `updateMany` and `bulkWrite`?**

**A.** `insertMany` only inserts many documents. `updateMany` applies **one** update to all docs matching **one** filter. `bulkWrite` mixes **different** operation types, each with its own filter/update, in one request.

**Q2. Ordered vs unordered bulk — when to choose which?**

**A.** Ordered (default) when operations depend on one another or you want to stop at first error. Unordered when operations are independent (imports, syncs): the server can continue after errors and may be faster since it can parallelise.

**Q3. Is `bulkWrite` atomic?**

**A.** Each individual operation is atomic on a single document, but the bulk as a whole is not a transaction. Earlier successful ops are not rolled back. Use a multi-document transaction (replica set or sharded cluster) for all-or-nothing.

**Q4. What happens if the array has more than 100,000 operations?**

**A.** The driver automatically splits it into multiple batches (limits: `maxWriteBatchSize` 100,000 and the max BSON message size). You still call `bulkWrite` once, but the result aggregates all batches. In practice chunk to 500-5,000 for memory and clearer error handling.

**Q5. How do you report which rows failed?**

**A.** Catch `MongoBulkWriteError`; `e.writeErrors` is an array where each item has `index` (position in your ops array), `code` (e.g. 11000) and `errmsg`. `e.result` has counts of what succeeded.

## [26. Cursors and Iteration](../../mongodb-notes/02-crud/026-cursors-and-iteration.md)

**Q. Tricky interview question**

```javascript
db.nums.find().limit(3).skip(2).sort({ n: -1 })
// Which docs come back for n = 1..10?
```

**A.** `n = 8, 7, 6`. The order you **chain** modifiers is irrelevant — the server always applies **sort first, then skip, then limit**. Sorted descending: 10,9,8,7,6,...; skip 2 drops 10 and 9; limit 3 keeps 8,7,6. (Contrast with an aggregation pipeline, where stage order is exactly what you write.)

**Q1. What does `find()` return?**

**A.** A cursor (a lazy iterator over the result set), not an array. The query is sent when you first iterate; documents arrive in batches via `getMore` using a server-side cursor id.

**Q2. What is the default batch size and the limit on a batch?**

**A.** The first batch returns up to 101 documents; subsequent batches are limited by 16 MiB of data. `batchSize(n)` overrides the document count per batch (it does not limit total results - `limit()` does).

**Q3. What happens to an idle cursor?**

**A.** The server closes it after 10 minutes of inactivity (`cursorTimeoutMillis`), and the next `getMore` fails with `CursorNotFound`. Process fast, or use `noCursorTimeout` carefully (and then you MUST close it, otherwise it leaks).

**Q4. `countDocuments` vs `estimatedDocumentCount` vs `cursor.count()`?**

**A.** `countDocuments(filter)` runs an aggregation and is accurate (supports filter). `estimatedDocumentCount()` reads collection metadata - very fast but no filter and can be off after unclean shutdown/in sharded clusters with orphans. `cursor.count()` is deprecated/removed in modern drivers.

**Q5. Why is `skip()` bad for pagination?**

**A.** The server still scans and discards `skip` documents, so page 10,000 is far slower than page 1. Prefer keyset pagination: filter by the last seen indexed value (`_id` or a sorted key) and `limit`.

## [27. Write Concern and Read Concern](../../mongodb-notes/02-crud/027-write-concern-and-read-concern.md)

**Q. Tricky interview question**

```javascript
// 3-node replica set. Primary applies the write, then crashes before replicating.
db.orders.insertOne({ _id: 1 }, { writeConcern: { w: 1 } });  // returned success
// After failover, does the order exist?
```

**A.** Probably **no**. `w:1` is acknowledged by the primary alone; if it dies before a secondary copies the write, the new primary lacks it and when the old primary rejoins the write is **rolled back** (saved to a rollback file). The client saw success, so data was silently lost. With `w:"majority"` the write survives any failover because a majority (which must overlap the next election's majority) holds it. This is exactly why the default became `majority` in MongoDB 5.0.

**Q1. What are the components of a write concern?**

**A.** `w` (acks required: number, `"majority"`, or a tag set), `j` (wait for journal), `wtimeout` (ms before a write concern error is returned). Example: `{ w: "majority", j: true, wtimeout: 5000 }`.

**Q2. What does `wtimeout` expiry mean — is the write undone?**

**A.** No. The write may well be applied on the primary and may replicate later; you only learn that the requested acknowledgement was not reached in time. Design retries to be idempotent.

**Q3. Explain the read concern levels.**

**A.** `local` = newest data on that node (may roll back). `available` = like local with no orphan filtering in sharded clusters (lowest latency). `majority` = data acknowledged by a majority (rollback-safe). `linearizable` = guarantees you see every majority-acked write that completed before the read (primary only, needs `maxTimeMS`). `snapshot` = consistent point-in-time snapshot, used inside transactions.

**Q4. What is the default write concern in MongoDB 5.0+?**

**A.** Implicit default is `w: "majority"` (unless an arbiter or other constraint makes the "majority of data-bearing voting members" unsafe, in which case it falls back to `w:1`). Before 5.0 it was `w:1`. Check with `getDefaultRWConcern`.

**Q5. How do you get "read your own writes" with secondary reads?**

**A.** Use a causally consistent session (`startSession({ causalConsistency: true })`) together with `majority` read and write concerns; the driver passes `afterClusterTime` so a secondary waits until it has caught up to your write.
