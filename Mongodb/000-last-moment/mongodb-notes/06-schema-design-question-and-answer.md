# Schema Design Q&A

## Important scenario Q&A

**Q. A customer's address is embedded in both the account and every order. What should updates change?**

**A.** Define whether each copy is live or a historical snapshot. Keep independently meaningful snapshots, and test that an update preserves the invoice record.

## [69. Schema Design Philosophy — Model for Access Patterns](../../mongodb-notes/06-schema-design/069-schema-design-philosophy-model-for-access-patterns.md)

**Q. Tricky interview question**

"Should we embed or reference?" — an interviewer gives you: users have profiles (read on every request), 3 addresses, and 10 years of orders (read rarely, 500 orders avg). What do you say?

**A.** Profile and addresses are 1:few, read with the user, small and bounded: **embed**. Orders are 1:many with growth and are read on a separate screen with pagination and independent updates: **reference** (`orders.userId` + index `{ userId: 1, createdAt: -1 }`). If the home screen shows the last 3 orders, apply the **Subset pattern**: embed those 3 in the user doc (or their summaries) and keep the full history in `orders`. The key sentence: *"It depends on the access pattern, cardinality, size growth, and update frequency"*, then show you decide using those four factors.

**Q1. What is the core rule of MongoDB schema design?**

**A.** Data that is accessed together should be stored together; design for the application's read/write patterns, not for normalization. Each decision is a trade-off between read speed (fewer reads, duplication) and write cost/consistency.

**Q2. Does "schemaless" mean no schema design?**

**A.** No. Collections don't force a shape, but your app code always assumes one. Good design (plus `$jsonSchema` validation) decides performance, correctness and how cheaply you can evolve it.

**Q3. Which four factors decide embed vs reference?**

**A.** (1) Are they read together? (2) Cardinality and growth - bounded or unbounded? (3) Update frequency / independent updates; (4) Atomicity needs - one document gives single-doc atomic updates. Plus the 16 MB doc limit.

**Q4. Is duplication allowed in MongoDB?**

**A.** Yes, deliberately - e.g. storing a customer name inside an order (Extended Reference). You pay at write time (update copies) to save a join at read time. Duplicate fields that rarely change.

**Q5. How do you handle schema change over time?**

**A.** Add a `schemaVersion` field, write new-format docs immediately, migrate old ones lazily or in batches, and keep code able to read both until done (note 74).

## [70. Embedding vs Referencing](../../mongodb-notes/06-schema-design/070-embedding-vs-referencing.md)

**Q. Tricky interview question**

A `students` collection embeds a copy of each course (`{ courseId, title, syllabus }`). The course title is edited. What breaks, and what's the fix?

**A.** Each student has their own copy, so `updateMany` must touch every student enrolled, and until it finishes (non-atomic across documents without a transaction) readers see mixed old/new titles; missed copies stay stale forever. Fix: keep only `courseId` (reference) and `$lookup` the title, or embed only stable fields (Extended Reference: `{ courseId, title }`) accepting that a title change triggers a background `updateMany({ "courses.courseId": id }, { $set: { "courses.$[c].title": newTitle } }, { arrayFilters: [{ "c.courseId": id }] })`. Duplicate only what rarely changes.

**Q1. Give three situations where embedding is right.**

**A.** (1) 1:1 data (profile + address), (2) 1:few bounded lists (phone numbers, order line items), (3) data that must be read together or updated atomically with its parent.

**Q2. When is referencing right?**

**A.** Unbounded 1:many (reviews, events), data shared across many parents (many-to-many), large rarely-needed data (documents, history), or data updated independently at high frequency.

**Q3. How many references should an array of ids hold?**

**A.** Keep it bounded (hundreds, not millions). For N:N where one side is small (student has ≤ 50 courseIds) store ids on that side; for unbounded, store the reference on the "many" side (`review.restaurantId`) — "reference from the many to the one."

**Q4. `$lookup` vs `populate()`?**

**A.** `$lookup` joins inside the database in one aggregation round trip; Mongoose `populate()` runs a second query and stitches in the app. `populate` is simpler for simple cases; `$lookup` is better for filtering/aggregating on joined data.

**Q5. How does embedding affect atomicity and write amplification?**

**A.** Single-document writes are atomic (even across nested fields), so no transaction needed. But the whole document may be rewritten/oplogged more than the changed field, so very large documents with frequent small updates are costly.

## [71. One-to-One, One-to-Many, Many-to-Many Modeling](../../mongodb-notes/06-schema-design/071-one-to-one-one-to-many-many-to-many-modeling.md)

**Q. Tricky interview question**

In `students.courseIds` you index the array. A student has 3 courses. How many index entries does that one document create, and what does `db.students.find({ courseIds: ["c1","c2"] })` match?

**A.** A **multikey index** creates one entry **per array element** (3 entries). The query `{ courseIds: ["c1","c2"] }` is an **exact array match**: it matches only documents where `courseIds` is exactly `["c1","c2"]` in that order (or contains that array as an element). To find students enrolled in *both* use `{ courseIds: { $all: ["c1","c2"] } }`, and for *either*, `{ courseIds: { $in: ["c1","c2"] } }`.

**Q1. What are the three kinds of one-to-N?**

**A.** One-to-few (embed an array), one-to-many (array of references or `parentId` on children), one-to-squillions (always `parentId` on the child, never an array on the parent) — based on how large N can grow.

**Q2. How do you model many-to-many in MongoDB?**

**A.** Put an array of ids on the side with the smaller, bounded count (add a multikey index) or, if both sides are unbounded, use a junction collection with a unique compound index and an index on each direction.

**Q3. Where should the foreign key live in a 1:N relationship?**

**A.** On the "many" (child) side when N is large (`review.restaurantId`); in the parent as an array only when N is bounded and you usually read children from the parent.

**Q4. How is a 1:1 relationship modeled when part of it is big?**

**A.** Embed the small, hot fields in the main doc and move the large/rare part (e.g. KYC document scans) to another collection keyed by the same `_id` or referencing it — read it only when needed.

**Q5. How do you keep a many-to-many consistent when deleting a course?**

**A.** With the array approach, `updateMany({ courseIds: id }, { $pull: { courseIds: id } })` (ideally in a transaction if both collections must change atomically); with a junction collection, `deleteMany({ courseId: id })`.

## [72. Schema Design Patterns — Bucket, Outlier, Computed](../../mongodb-notes/06-schema-design/072-schema-design-patterns-bucket-outlier-computed.md)

**Q. Tricky interview question**

In the Bucket upsert `{ sensorId, hour, count: { $lt: 100 } }`, the 101st reading in the same hour arrives. What happens, and what race could occur?

**A.** The filter no longer matches the full bucket (`count` is 100), so `upsert: true` **creates a second bucket** for the same `(sensorId, hour)`, seeded with the filter's equality fields plus the update operators. That's intended: one hour may have several buckets, so queries must fetch *all* buckets in the hour (`find({ sensorId, hour })`). Race: two concurrent first-readings could create two buckets for an hour (no unique index fits since multiple buckets per hour are allowed), which is harmless for reads. To avoid unbounded duplicates add a `bucketSeq` or use a unique index on `(sensorId, hour, seq)`. For pure time series on 5.0+, consider native **time series collections** (`createCollection` with `timeseries`) which do bucketing for you.

**Q1. Why bucket instead of one document per reading?**

**A.** Fewer documents and index entries (smaller indexes and working set), faster range queries (one doc read returns many points), and ability to store precomputed aggregates per bucket. Cost: more complex writes/updates, and individual-point queries need `$unwind`.

**Q2. When use the Outlier pattern?**

**A.** When a small fraction of documents is far larger than the rest (celebrity followers, viral products) and you don't want the whole schema to bend to the worst case. Flag them (`has_extras`) and handle with different code/collection.

**Q3. What is the Computed pattern's main risk?**

**A.** Staleness/drift: the stored value can diverge from the source data (failed update, bug). Mitigate with atomic `$inc`, update pipelines, transactions when needed, and periodic reconciliation.

**Q4. Are time series collections a replacement for manual bucketing?**

**A.** In most cases yes (MongoDB 5.0+): `db.createCollection("m", { timeseries: { timeField: "ts", metaField: "sensorId", granularity: "minutes" } })` does bucketing, compression and special indexes automatically. Manual bucketing still helps for custom bucket logic or older versions.

**Q5. How do you do an average over a bucket collection?**

**A.** Store `sum` and `count` in each bucket (Computed inside Bucket), then `$sum` them across buckets and divide; never average the per-bucket averages unless counts are equal.

## [73. Schema Design Patterns — Subset, Extended Reference, Polymorphic](../../mongodb-notes/06-schema-design/073-schema-design-patterns-subset-extended-reference-polymorphic.md)

**Q. Tricky interview question**

`$push: { recentReviews: { $each: [x], $slice: 2 } }` versus `$slice: -2` — which keeps the newest items?

**A.** A **positive** `$slice: 2` keeps the **first** 2 elements of the array after the push, so the new item `x` (appended at the end) would be dropped as soon as the array has 2 items already — the array freezes on the oldest reviews. **Negative** `-2` keeps the **last** 2, i.e. the newest. In our test, with `[a, b]` plus `d` and `$slice: -2`, the result was `[b, d]`. If you want newest-first order, add `$position: 0` with a positive `$slice`.

**Q1. What's the trade-off of the Subset pattern?**

**A.** Reads of the hot data get faster and the working set shrinks, but each write must update two places (the parent subset and the full collection) and there is duplication. Use transactions (or accept eventual consistency) if both must agree.

**Q2. How is Extended Reference different from plain referencing?**

**A.** Plain referencing stores only the id and requires a join. Extended Reference stores the id plus selected fields from the target, eliminating the join for the common case at the cost of duplication and fan-out updates.

**Q3. When is an Extended Reference copy *correct* never to update?**

**A.** When it is a historical snapshot: invoices, orders (price at purchase, shipping address at that time) must keep what was true then. No fan-out needed.

**Q4. How do you do polymorphism safely?**

**A.** A `type` discriminator field, indexes on it, `$jsonSchema` `oneOf` validation (or Mongoose discriminators), and application code branching on `type`.

**Q5. Why isn't polymorphic collection a problem in MongoDB but awkward in SQL?**

**A.** Documents within a collection can have different fields, so related variants share one collection and index set; SQL needs nullable columns, a table-per-type or EAV.

## [74. Schema Versioning + Migrations](../../mongodb-notes/06-schema-design/074-schema-versioning-migrations.md)

**Q. Tricky interview question**

During your migration an old app instance (still on v1 code) saves a document that your job already upgraded to v2. What can go wrong and how do you prevent it?

**A.** The old instance does `replaceOne`/`save()` with its stale v1 copy, **overwriting the v2 document** (new fields lost, `schemaVersion` gone) — a lost update. Prevent it by (1) rolling out the "reads both, writes v2" code to **all instances before** starting the data migration, (2) using targeted `$set` updates instead of whole-document replaces, and (3) optimistic concurrency (filter on `schemaVersion`/a `__v` field), so the stale write matches 0 documents and the app retries. This is why the sequence is expand → write-new → migrate → contract.

**Q1. Why add a `schemaVersion` field?**

**A.** It tells code which shape a document has, lets migrations target only old documents (idempotent), and lets you monitor progress. Without it you must infer shape from field existence.

**Q2. Lazy vs bulk migration?**

**A.** Lazy upgrades documents on access: no big job, but cold documents stay old forever. Bulk (batch job) guarantees completion and consistent shape but costs load. Most teams combine both: lazy plus a background sweep.

**Q3. What is an update with an aggregation pipeline?**

**A.** `updateMany(filter, [ {$set:...}, {$unset:...} ])` (4.2+). Stages can reference existing field values (`"$phone"`, `$split`), which the classic `$set` operator cannot — ideal for field restructuring.

**Q4. How do you migrate without downtime?**

**A.** Expand/contract: deploy dual-read code, start writing the new shape, migrate in small throttled batches, verify counts, then remove the old path. Optionally run the migration in a replica set secondary-friendly time window.

**Q5. Can schema validation help during migration?**

**A.** Yes: begin with `validationAction: "warn"` and `validationLevel: "moderate"` to log/allow existing invalid docs, then switch to `strict`/`error` once all documents are v2 (see note 75).

## [75. Schema Validation ($jsonSchema)](../../mongodb-notes/06-schema-design/075-schema-validation-jsonschema.md)

**Q. Tricky interview question**

You change an existing collection's validator with `collMod`. Do existing documents that violate the new rules get rejected or removed?

**A.** No. Validation only runs on **inserts and updates**, never retroactively. Existing invalid documents stay in place and are still readable. With `validationLevel: "strict"`, any later **update** to such a document must produce a valid result (otherwise error 121) — so you can't even change an unrelated field until you fix the invalid one. With `"moderate"`, updates to already-invalid documents are skipped from validation (we verified updating the "Warned" doc succeeded), while new inserts and updates to valid docs are still checked.

**Q1. How is `$jsonSchema` different from Mongoose schema validation?**

**A.** Mongoose validates in the Node app and only for writes that go through Mongoose. `$jsonSchema` is enforced by `mongod` for every client (shell, other services, imports). Use both: Mongoose for friendly errors, the DB validator as the safety net.

**Q2. What error does a failed validation return?**

**A.** `MongoServerError` with `code: 121` ("Document failed validation") and, since 5.0, `errInfo.details` listing `schemaRulesNotSatisfied`, the failing property, operator and `consideredValue`.

**Q3. `validationLevel` strict vs moderate?**

**A.** `strict` applies to all inserts and updates. `moderate` applies to inserts and to updates of documents that already satisfy the validator; existing invalid docs can still be updated. `off` disables validation.

**Q4. How do you add validation to an existing collection?**

**A.** `db.runCommand({ collMod: "products", validator: { $jsonSchema: {...} }, validationLevel: "moderate", validationAction: "warn" })`, check violators with `$nor: [{ $jsonSchema }]`, fix, then tighten to strict/error.

**Q5. Can a validator enforce uniqueness or cross-document rules?**

**A.** No. It checks one document at a time. Uniqueness needs a unique index; cross-document consistency needs application logic or transactions. You can compare fields within the same document using `$expr` in a query validator.

## [76. Tree Structures in MongoDB](../../mongodb-notes/06-schema-design/076-tree-structures-in-mongodb.md)

**Q. Tricky interview question**

You store `path: ",Food,Indian,Biryani,"` and query descendants of "Indian" with `{ path: /^,Food,Indian,/ }`. After renaming the category "Indian" to "Desi", what must you do?

**A.** Rename affects every descendant's stored `path` (they each contain ",Indian,"). You must rewrite the prefix for the node itself and all nodes below it, ideally with a single `updateMany({ path: /^,Food,Indian,/ }, [ { $set: { path: { $replaceOne: { input: "$path", find: ",Food,Indian,", replacement: ",Food,Desi," } } } } ])`, plus the node's own `_id` handling (since `_id` is immutable, use a separate `name` field and an opaque id, not the name, as `_id`/path segment). This is the main cost of Materialized Path/Ancestors: **cheap reads, expensive subtree rewrites**. Using stable ids (not display names) in `path` avoids rename rewrites entirely.

**Q1. Which tree model would you use for a comment thread?**

**A.** Parent References plus a materialized path (or ancestors). Display "all replies to a comment" by prefix match and children by `parent`; sort by path for threaded order. For reddit-scale, also limit depth and paginate by subtree.

**Q2. What does `$graphLookup` do and what are its limits?**

**A.** It performs a recursive search over a collection, following `connectFromField → connectToField` from `startWith`. It supports `maxDepth`, `depthField` and `restrictSearchWithMatch`. Limits: 100 MB memory (no disk spill) and output document limit of 16 MB; it needs an index on `connectToField` for speed.

**Q3. Compare Parent Reference vs Array of Ancestors.**

**A.** Parent: simplest, cheapest moves and writes, slow ancestor/descendant queries. Ancestors: one query gets all descendants (`ancestors: X`) or the full path, but a subtree move updates every descendant and arrays take space.

**Q4. Why use stable ids rather than names in a path?**

**A.** Names change; ids don't. A path of ids never needs a rewrite on rename; only a move changes it.

**Q5. How would you fetch a whole subtree in one query?**

**A.** With ancestors: `find({ ancestors: nodeId })`; with materialized path: anchored regex prefix; with parent refs: `$graphLookup`.

## [77. Anti-Patterns — Unbounded Arrays, Massive Documents](../../mongodb-notes/06-schema-design/077-anti-patterns-unbounded-arrays-massive-documents.md)

**Q. Tricky interview question**

"A document has an array of 10,000 small sub-documents. We only ever read the first 3. Is that a problem? Doesn't projection `{ items: { $slice: 3 } }` fix it?"

**A.** Projection (`$slice` in find) trims what's **sent to the client**, but MongoDB still loads the **whole document** into the WiredTiger cache and parses it on the server, so cache pressure and disk I/O remain; and every `$push` still rewrites/oplogs a growing document and updates a multikey index entry per element. It reduces network, not server work. Real fixes: Subset pattern (store only the 3 hot items in the parent, full set in another collection), or the Bucket pattern. Also the 16 MB limit still bites eventually.

**Q1. What is the maximum BSON document size and what happens at the limit?**

**A.** 16 MB (16,777,216 bytes). An insert or update that makes a document larger fails (our real error: code 10334 `BSONObj size ... is invalid`). For larger files use GridFS, which splits files into 255 KB (default) chunks in `fs.chunks`.

**Q2. Why are unbounded arrays harmful besides the size limit?**

**A.** Larger documents mean more cache usage, more disk I/O and larger oplog entries per update; multikey indexes get one entry per element; concurrent writers contend on the same document; reading a single element needs the whole document.

**Q3. How do you detect problem documents?**

**A.** `$bsonSize` and `$size` in an aggregation sorted descending; collection stats `avgObjSize`; Atlas Performance Advisor/Schema suggestions; slow-query logs showing large `docsExamined`/`responseLength`.

**Q4. What are other common MongoDB schema anti-patterns?**

**A.** Massive number of collections (thousands, each with indexes), unnecessary/duplicate indexes, unindexed reference fields used in `$lookup`, bloated documents, separating data that is always read together, case-insensitive regex queries without a collation index, and storing everything as strings.

**Q5. How would you convert an existing unbounded array to a separate collection online?**

**A.** Dual-write new items to the new collection, backfill old items in batches (`$unwind` + `$merge` into the new collection), switch reads, then `$unset` the array (schemaVersion helps: note 74).

## [78. Designing an E-commerce Schema (Flipkart style)](../../mongodb-notes/06-schema-design/078-ecommerce-schema-flipkart-style.md)

**Q. Tricky interview question**

**Q:** Why not store the whole order history inside the `users` document so "My Orders" is a single read?

**A.** Because it is an **unbounded array**. A heavy buyer accumulates thousands of orders, so the user document keeps growing (towards the 16 MB limit), every order write rewrites/relocates a larger document, the document is loaded entirely into the WiredTiger cache just to show the profile name, and you cannot efficiently paginate or index across all orders (e.g., "all orders in status SHIPPED" for ops). Keep `orders` as its own collection with index `{ userId: 1, placedAt: -1 }`; that is still one indexed query for "My Orders", but bounded per page. Rule: embed bounded and read-together; reference unbounded or independently queried.

**Q1. What is the Attribute Pattern and why use it for products?**

**A.** Instead of one field per attribute (`ram`, `storage`, `battery`, ...) which would need an index per field, store attributes as an array of `{k, v}` pairs and create one index on `{"attrs.k":1, "attrs.v":1}`. Filtering works with `$elemMatch` so key and value match the same element. It keeps documents polymorphic and indexes manageable.

**Q2. Should order line items embed or reference products?**

**A.** Embed a snapshot (name, price at purchase, qty) plus keep `productId` for navigation. Orders are historical records; they must not change when the product changes. The small duplication is intentional.

**Q3. How do you avoid overselling the last unit?**

**A.** Use a conditional atomic update `{ _id, stock: { $gte: qty } }` with `$inc`, and check whether `matchedCount` is 1. Single-document operations are atomic, so two concurrent buyers cannot both succeed for the last item. For multi-document consistency (stock + order + payment) use a transaction.

**Q4. Why keep `ratingAvg`/`ratingCount` on the product instead of computing from reviews each time?**

**A.** Computing needs an aggregation over possibly millions of reviews on every product page view. The Computed Pattern updates the numbers incrementally at write time (writes are rarer than reads), making reads O(1).

**Q5. Which indexes does this design need?**

**A.** `products {category, price}` for listing, `products {attrs.k, attrs.v}` for filters, `reviews {productId, userId}` unique, `reviews {productId, createdAt}` for pagination, `orders {userId, placedAt:-1}`. Follow ESR: equality fields, then sort, then range.

## [79. Designing a Food Delivery Schema (Zomato style)](../../mongodb-notes/06-schema-design/079-food-delivery-schema-zomato-style.md)

**Q. Tricky interview question**

**Q:** Two riders tap "Accept delivery" for the same order at the same millisecond. How do you guarantee only one gets it without transactions?

**A.** Put the condition in the filter of a **single-document atomic update**: `findOneAndUpdate({ _id, riderId: null }, { $set: { riderId } })`. MongoDB serializes writes to one document, so exactly one operation sees `riderId: null` and matches; the second finds `riderId` already set, matches nothing and returns `null` (or `matchedCount: 0`). No lock, no transaction needed. This works because both the check and the write happen inside the same document-level atomic operation, unlike "read, check in JS, write".

**Q1. Should menu items be embedded in the restaurant document?**

**A.** Usually no. Menus are large, change often (availability toggles), and a restaurant can have hundreds of items. A separate `menuItems` collection keeps writes small and avoids rewriting the hot restaurant doc. Small bounded pieces like `variants` are fine to embed.

**Q2. Which index supports "restaurants near me"?**

**A.** A `2dsphere` index on a GeoJSON field, queried with `$near`/`$geoNear` (sorted by distance) or `$geoWithin` (no sort). Coordinates are `[longitude, latitude]`.

**Q3. Why store `statusHistory` as an array inside the order?**

**A.** It is bounded (a handful of states), always read together with the order, and `$push` on it is atomic with the status change in the same update. It gives an audit trail for support disputes without another collection.

**Q4. Why snapshot item names and prices in the order?**

**A.** Menus change; an order is a historical fact. Snapshots keep invoices and refunds correct and avoid joining back to `menuItems`.

**Q5. How would you handle live rider location at scale?**

**A.** Do not update the order doc on every ping. Write pings to a **time-series collection** (next topic) keyed by `riderId`, and keep only the latest position on the rider document if the map needs it.

## [80. Time-Series Collections](../../mongodb-notes/06-schema-design/080-time-series-collections.md)

**Q. Tricky interview question**

**Q:** You created a time-series collection with `expireAfterSeconds: 86400`, yet a ping that is 25 hours old still shows up in queries. Is TTL broken?

**A.** Not necessarily. For time-series collections the TTL monitor deletes **whole buckets** only once *every* measurement in the bucket is older than the expiry (bucket max time span plus `expireAfterSeconds`). With a 1-hour bucket, a ping can remain visible up to about an hour longer than its age suggests. Also, the TTL background task runs roughly every 60 seconds, not instantly. So the guarantee is "eventually removed shortly after expiry", not "invisible at exactly 24:00:00". If you need exact cutoffs, filter on `ts` in your query as well.

**Q1. What are `timeField` and `metaField`?**

**A.** `timeField` is the BSON Date marking when the measurement happened (required). `metaField` is an optional field (object or scalar) identifying the source; it should change rarely. MongoDB groups measurements with the same meta and nearby times into one bucket.

**Q2. Why is a time-series collection smaller than a regular one?**

**A.** Measurements are stored in buckets with columnar-style compression, so the `_id` and per-document overhead are reduced and there is far less index data. Typical storage savings are large (often several times smaller) for regular data.

**Q3. Can you update or delete documents?**

**A.** Limited. You can delete (efficiently by `metaField` filter), and update only metaField values with multi-updates. You cannot update the `timeField` or measurement values in the general case (we saw `updateOne` rejected). Treat the data as append-only.

**Q4. How do you query only recent data fast?**

**A.** Filter on `ts` (and `meta` subfields) and add a compound secondary index such as `{ "meta.riderId": 1, ts: -1 }`. Aggregations with `$dateTrunc` or `$setWindowFields` downsample into minutes/hours.

**Q5. Time-series collection vs regular collection with TTL index?**

**A.** Regular + TTL deletes document by document (index maintenance cost), with bigger storage. Time-series expires whole buckets cheaply and stores compactly. Choose a regular collection if documents are mutable or have no natural time/meta structure.
