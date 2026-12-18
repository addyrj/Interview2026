# Mongoose Nodejs Q&A

## Important scenario Q&A

**Q. An API call succeeds with direct MongoDB queries but fails through Mongoose. What might differ?**

**A.** Compare the actual filter, casting, schema validation and session propagation. Reproduce with a typed fixture and capture the generated database operation.

## [81. MongoDB Native Driver with Node.js](../../mongodb-notes/07-mongoose-nodejs/081-mongodb-native-driver-with-nodejs.md)

**Q. Tricky interview question**

**Q:** `insertMany([a, b, c], { ordered: true })` where `b` violates a unique index. What is in the collection afterwards, and what changes with `ordered: false`?

**A.** With the default `ordered: true` the server stops at the first error: `a` is inserted, `b` fails, `c` is **never attempted**, so only `a` exists. With `ordered: false` the server continues past the failure: `a` and `c` are inserted and `b` is reported in the `writeErrors` of the thrown `MongoBulkWriteError`. In our run, `insertMany([dupNaan, Roti], { ordered: false })` threw code 11000 and still inserted 1 document (`Roti`). Neither mode rolls back what already succeeded; for all-or-nothing you need a transaction.

**Q1. What does `MongoClient` represent and how many should an app have?**

**A.** A client represents connections to a deployment (standalone/replica set/sharded cluster), including a pool per server and background monitoring. One per process is the rule; share it across requests.

**Q2. Is `client.connect()` mandatory?**

**A.** Not in modern driver versions (it connects lazily on the first operation), but calling it at startup surfaces bad URIs and network errors immediately instead of on the first user request.

**Q3. What is a cursor and why not always `toArray()`?**

**A.** `find()` returns a lazy cursor that fetches in batches. `toArray()` loads all results in memory, which is dangerous for large results. Use `for await (const doc of cursor)` or `limit()`/pagination.

**Q4. How do you detect duplicate-key errors?**

**A.** Catch the error and check `err.code === 11000` (a `MongoServerError`). For bulk writes the error is a `MongoBulkWriteError` which still carries `code: 11000` and `result.insertedCount`.

**Q5. Native driver vs Mongoose?**

**A.** Native: thin, faster, no schema, you validate yourself, full access to every feature immediately. Mongoose: schemas, validation, middleware, populate, casting, at the cost of hydration overhead and an extra abstraction. Mongoose uses the native driver underneath.

## [82. Mongoose Basics — Connect + Schema + Model](../../mongodb-notes/07-mongoose-nodejs/082-mongoose-basics-connect-schema-model.md)

**Q. Tricky interview question**

**Q:** You define `mongoose.model('Person', schema)`. In MongoDB Compass you cannot find a collection called `Person`. Why, and how do you control the name?

**A.** Mongoose **pluralizes and lowercases** the model name: `Person` -> `people` (it uses an inflection library, so irregular words are handled), `User` -> `users`. Our test printed `collection: users`. To control the name either pass it as the third argument, `mongoose.model('Person', schema, 'persons')`, or set `new Schema({...}, { collection: 'persons' })`. Beware that in dev a typo in the model name quietly creates a brand-new empty collection instead of an error.

**Q1. What are Schema, Model and Document in Mongoose?**

**A.** A **Schema** declares fields, types, validators, indexes and hooks. A **Model** is the compiled class tied to a collection, used for queries (`User.find`). A **Document** is an instance of a Model representing one record, with methods like `save()` and `toObject()`.

**Q2. What is strict mode?**

**A.** By default (`strict: true`) fields not in the schema are silently dropped on save/update (our `extra` field vanished). `strict: 'throw'` raises an error instead; `strict: false` stores them.

**Q3. What does `timestamps: true` do?**

**A.** Adds `createdAt` and `updatedAt` Date fields and keeps `updatedAt` current on saves and update operations.

**Q4. What is `__v`?**

**A.** The version key, used by Mongoose for optimistic concurrency on array modifications. You can disable with `versionKey: false` (e.g., for time-series collections).

**Q5. Why does Mongoose buffer commands and what are the risks?**

**A.** Before the connection is ready Mongoose queues operations so you can define models and call methods early. If the connection never succeeds, the queued operations time out (about 10 seconds) with a buffering timeout error. Connect first or handle the failure explicitly.

## [83. Mongoose Validation and Custom Validators](../../mongodb-notes/07-mongoose-nodejs/083-mongoose-validation-and-custom-validators.md)

**Q. Tricky interview question**

**Q:** `required: true` on a String field: does `name: ''` pass? What about `name: null`, `name: undefined`, and for a Number field `age: 0`?

**A.** For String, `required` fails on `undefined`, `null` and the **empty string** `''` (Mongoose treats an empty string as missing for strings). For Number, `0` **passes** (it is a valid number, `required` only fails for `null`/`undefined`/`NaN`). For arrays, `required` passes even when the array is empty unless you add your own length validator. Mongoose also will not run validators (other than `required`) when the value is `undefined`, so `min`/custom validators only run on provided values.

**Q1. When does validation run?**

**A.** Automatically before `save()` (and `create`), per document in `insertMany`, and when you call `validate()` manually. It does not run on update queries unless `runValidators: true` is set, and not on `bulkWrite` / `Model.collection` raw writes.

**Q2. How do you write a cross-field validator?**

**A.** Use `validate: { validator: function (v) { ... this.otherField ... } }` with a regular function so `this` is the document. In update validators `this` is the query, so cross-field checks need `context`-aware tricks or doing the check in app code / `pre('findOneAndUpdate')` hook.

**Q3. What is in a `ValidationError`?**

**A.** `err.name === 'ValidationError'`, `err.message`, and `err.errors`, an object keyed by path where each entry has `message`, `kind`, `path`, `value`. Use it to build field-level API errors.

**Q4. Are Mongoose validators a substitute for database-level validation?**

**A.** No. They only protect writes that go through Mongoose. For defence in depth add MongoDB `$jsonSchema` validation on the collection (topic 75) so other clients/services cannot write invalid data.

**Q5. Difference between `unique` and a validator?**

**A.** `unique` creates a database index and the failure is a driver error code 11000 at write time; a validator is an application-level check that throws `ValidationError` before the write. Only the index is race-safe.

## [84. Mongoose Middleware (hooks)](../../mongodb-notes/07-mongoose-nodejs/084-mongoose-middleware-hooks.md)

**Q. Tricky interview question**

**Q:** You added `schema.pre('find', ...)` to hide soft-deleted users. Why does `User.findOne({ _id })` and `User.findById(id)` still return deleted users?

**A.** `pre('find')` only fires for the `find` operation. `findOne`, `findById` (which calls `findOne`), `countDocuments`, `findOneAndUpdate` etc. have their own hook names. Register a regex hook instead, `schema.pre(/^find/, fn)`, to cover every method starting with "find", and add `countDocuments`/`aggregate` explicitly. Remember `aggregate` needs its own `pre('aggregate')` that prepends a `$match`, since aggregation pipelines bypass query middleware. We verified that `pre('aggregate')` made the count 1 instead of 2.

**Q1. What is the order of events on `doc.save()`?**

**A.** `pre('validate')` -> validators -> `post('validate')` -> `pre('save')` -> DB write -> `post('save')`. We measured the order `validate, save` for `create()`.

**Q2. Document vs query middleware, what is `this`?**

**A.** In document middleware `this` is the document, in query middleware it is the Query object (`this.getFilter()`, `this.where()`, `this.set()`), and in aggregate middleware it is the Aggregate (`this.pipeline()`). For `updateOne`/`deleteOne` both forms exist; pick with `{ document, query }` options.

**Q3. How do you abort an operation from a pre hook?**

**A.** Throw an error (or return a rejected promise). In Mongoose 9 there is no `next(err)`; older callback-style hooks used `next(err)`.

**Q4. Does `insertMany` run `pre('save')`?**

**A.** No. It fires `insertMany` and `validate` per doc only (verified). `bulkWrite` fires no document middleware at all. If you rely on hashing/slug creation in `save`, use `create`/`save` or replicate the logic in `pre('insertMany')`.

**Q5. Where would you put soft-delete filtering?**

**A.** In `pre(/^find/)` plus `pre('countDocuments')` and `pre('aggregate')` hooks, with an escape hatch option (like `withDeleted`) for admin screens. Also remember populate runs `find` internally.

## [85. Mongoose Virtuals, Methods and Statics](../../mongodb-notes/07-mongoose-nodejs/085-mongoose-virtuals-methods-and-statics.md)

**Q. Tricky interview question**

**Q:** Your API returns `priceWithGst` correctly in `/items/:id` but the same field is `undefined` in `/items` (the list endpoint). Same schema. What changed?

**A.** The list endpoint uses `.lean()` for speed. `lean()` skips document hydration, so it returns plain objects from the driver: no virtuals, no instance methods, no getters, no defaults applied on read. Options: remove `lean()` (accept the hydration cost), compute the value in an aggregation (`$project` with `$round`/`$multiply`), use `mongoose-lean-virtuals`, or calculate it in a mapping function. The virtual never existed in MongoDB, which is exactly why lean results lack it.

**Q1. Virtual vs stored field, how to choose?**

**A.** Store data you must query/sort/index on or that is expensive to recompute. Use a virtual for cheap derived values that depend on stored fields and must always be current. A virtual cannot be indexed or used in `find` filters.

**Q2. `methods` vs `statics`?**

**A.** `methods` are available on documents (`this` = document) and operate on one record; `statics` are on the Model (`this` = Model) and typically run queries across many records. Query helpers are chainable pieces of a query.

**Q3. Why `id` appears in my JSON even though I never defined it?**

**A.** Mongoose adds an `id` virtual that returns `_id` as a string. Disable it with `{ id: false }` in schema options.

**Q4. How do you make setters/getters for stored fields (not virtual)?**

**A.** Use `get` / `set` options on a path: `{ type: Number, get: v => Math.round(v), set: v => v * 100 }`. Path getters apply on read (include with `toJSON: { getters: true }`).

**Q5. What is a populate virtual?**

**A.** A virtual with `ref`, `localField` and `foreignField` that lets `populate()` load documents referencing this one (e.g., `Department.staff` filled from `Employee.dept`) without storing an array of ids.

## [86. Mongoose Populate](../../mongodb-notes/07-mongoose-nodejs/086-mongoose-populate.md)

**Q. Tricky interview question**

**Q:** You call `Order.find({ status: 'PLACED' }).populate({ path: 'user', match: { city: 'Pune' } })`. You expected only Pune orders, but orders from other cities are still returned. Why?

**A.** `match` in populate filters only the **populated documents**, not the parent query. Orders whose user does not match still come back, with `user: null`. The parent query already ran before populate. To truly filter by user city, either (a) first query users in Pune and use `Order.find({ user: { $in: puneUserIds } })`, (b) filter the returned array in JS (`orders.filter(o => o.user)`), or (c) use an aggregation with `$lookup` + `$match`. This is a typical sign that populate is not a JOIN.

**Q1. How many queries does `populate` run for 100 orders?**

**A.** One for the orders plus one additional `find({ _id: { $in: [...] } })` per populated path (it batches ids; it is not N+1). Two populated paths => 3 queries total.

**Q2. Populate vs `$lookup`?**

**A.** `populate` is client-side (Mongoose), simple, works across databases/collections with multiple round trips. `$lookup` is server-side in one aggregation, can filter/group on joined data, but is harder to read, and cannot be used across databases and needs care with sharded collections. Choose populate for response shaping, `$lookup` for reporting.

**Q3. Should I reference or embed when I will always populate?**

**A.** If you always populate the same small, rarely changing data, embedding (or an extended-reference/snapshot with a few fields) is often better: one read, no extra queries. Reference when data is large, shared, unbounded or changes independently.

**Q4. How do you hide sensitive fields when populating?**

**A.** Pass a `select` string/object (`'name -_id'`), use `select: false` in the referenced schema (password), or `options: { select }`. Never return whole user docs.

**Q5. What does `perDocumentLimit` do?**

**A.** A normal `limit` in populate applies to the whole batched query, not per parent. `perDocumentLimit` makes Mongoose issue extra queries so each parent gets at most N populated children.

## [87. Mongoose Aggregation + lean()](../../mongodb-notes/07-mongoose-nodejs/087-mongoose-aggregation-and-lean.md)

**Q. Tricky interview question**

**Q:** Why does `Order.find({ userId: idString })` return 4 orders while `Order.aggregate([{ $match: { userId: idString } }])` returns 0 for exactly the same data?

**A.** Mongoose **casts** query filters using the schema (it knows `userId` is an `ObjectId`, so the string is converted). The aggregation pipeline is sent to the server **as is**; Mongoose does not know which stage fields correspond to schema paths (fields change shape between stages), so a string `"65..."` is compared against an `ObjectId` and nothing matches. No error is raised. Fix: convert ids to `new mongoose.Types.ObjectId(id)` and date strings to `Date` yourself before building the pipeline. The same applies to numbers sent as strings.

**Q1. What does `lean()` do and when would you avoid it?**

**A.** It returns plain JS objects instead of Mongoose documents, skipping hydration, virtuals, getters/setters, change tracking and defaults on read. It is quicker and uses less memory for read-only responses. Avoid it when you need `save()`, virtuals, methods, or populate-virtual behaviour without extra plugins.

**Q2. Does `lean()` convert `_id` to a string?**

**A.** No. `_id` stays an `ObjectId` (we printed its constructor). JSON serialisation converts it to a string at response time.

**Q3. Which hooks run for `aggregate()`?**

**A.** Only `aggregate` middleware (`schema.pre('aggregate')`). `find`/`findOne` query hooks do not run, so soft-delete filters must be repeated for pipelines.

**Q4. How do you do pagination with a total count?**

**A.** `$facet` with a `rows` branch (`$sort`, `$skip`, `$limit`) and a `count` branch (`$count`) gives both in one query. Beware that `$facet` output is a single document (16 MB limit), so keep pages small. Alternatively run `countDocuments` and `find` in parallel.

**Q5. How do you debug a slow pipeline?**

**A.** `.explain('executionStats')`, check that the first `$match`/`$sort` uses an index (`IXSCAN`), move `$match` earlier, project fields early, and use `allowDiskUse` for large `$group`/`$sort` stages.

## [88. Mongoose Transactions and Sessions](../../mongodb-notes/07-mongoose-nodejs/088-mongoose-transactions-and-sessions.md)

**Q. Tricky interview question**

**Q:** Do you need a transaction for "decrement stock and create order" if both are in the same document?

**A.** No. Operations on a **single document** are atomic in MongoDB, even if they modify many fields and nested arrays. That is why good schema design (embedding things that change together) often removes the need for transactions. Transactions are for changes that must be atomic across **multiple documents or collections**, such as moving money between two accounts. They cost more (locks, snapshots, retry logic, a 60-second default lifetime), so use them where embedding or conditional atomic updates cannot give the guarantee.

**Q1. What do I need to run transactions locally?**

**A.** A replica set. For dev: `mongod --replSet rs0` then `rs.initiate()` (a one-node replica set is fine), and connect with `?replicaSet=rs0`. Standalone servers reject transactions.

**Q2. Difference between `session.withTransaction()` and manual `startTransaction/commitTransaction`?**

**A.** `withTransaction` wraps the callback and handles retry of transient errors and unknown commit results automatically. Manual control needs you to implement those retries and call `commitTransaction`/`abortTransaction` yourself.

**Q3. How do you roll back?**

**A.** Throw inside the `withTransaction` callback (or call `abortTransaction()` in manual mode). All changes made with that session are discarded; changes made without it are not.

**Q4. What are write conflicts?**

**A.** Two concurrent transactions modify the same document; the second gets a `WriteConflict` (a TransientTransactionError) and is retried by `withTransaction`. Keep transactions short and touch few documents to reduce conflicts.

**Q5. Are there alternatives to transactions?**

**A.** Yes: embed related data in one document, use conditional atomic updates (`{ stock: { $gte: n } }` with `$inc`), the saga/outbox pattern with idempotent steps, or two-phase-commit-like status fields. These scale better in distributed systems.

## [89. Mongoose Indexes and Performance](../../mongodb-notes/07-mongoose-nodejs/089-mongoose-indexes-and-performance.md)

**Q. Tricky interview question**

**Q:** Your explain output shows `IXSCAN` yet the query is still slow: `totalKeysExamined: 500000`, `nReturned: 20`. What is wrong?

**A.** An index was used, but it is **not selective for this query**: MongoDB walked 500,000 index entries to find 20 matching results. Typical causes: the compound index has the wrong order (range or low-cardinality field first), the query filters on a field that is only the second key without an equality on the first, or the sort field is not at the end so the server filters keys one by one. The ratio `nReturned / totalKeysExamined` (ideally near 1) is the health metric. Fix by reordering to ESR, adding a field that narrows the scan, or using a partial index. Verified contrast: our good query had keys 1000 = docs 1000 = returned 1000.

**Q1. What does `unique: true` really do in Mongoose?**

**A.** It builds a MongoDB unique index (`createIndex` with `unique`). It is not a Mongoose validator, so duplicates raise a MongoServerError with code 11000. Existing duplicate data makes the index build fail.

**Q2. How do you check whether a query uses an index?**

**A.** `.explain('executionStats')`. Look for `IXSCAN` vs `COLLSCAN` in `winningPlan`, then compare `totalKeysExamined`, `totalDocsExamined`, and `nReturned`. A `SORT` stage means an in-memory sort.

**Q3. What is a covered query?**

**A.** One where all returned and filtered fields are in the index, so MongoDB answers from the index alone (`totalDocsExamined: 0`, verified). Requires projecting out `_id` (unless in the index) and only selecting indexed fields.

**Q4. `syncIndexes()` vs `ensureIndexes()/init()`?**

**A.** `init()` only creates missing indexes. `syncIndexes()` also **drops** indexes in the database that are not in the schema, so use it deliberately (migrations), never blindly in a multi-service database.

**Q5. Why is `skip()` a problem for deep pagination?**

**A.** The server still walks past all skipped entries; `skip(100000)` is O(n). Use range-based (cursor) pagination: filter by the last seen indexed value with `limit()`.

## [90. MongoDB with Express — REST API CRUD](../../mongodb-notes/07-mongoose-nodejs/090-mongodb-with-express-rest-api-crud.md)

**Q. Tricky interview question**

Q: `GET /products/12345` throws `CastError` and returns 500. Why, and what is the cleanest fix?

**A.** `findById('12345')` tries to cast the string into an `ObjectId`, which needs 24 hex characters (or 12 bytes), so Mongoose throws `CastError` before even querying. Fix by validating with `mongoose.isValidObjectId(id)` and returning `400`, or by handling `err.name === 'CastError'` in the central error middleware. Note: a valid-looking but non-existing id is different — that returns `null` and must become `404`. Also beware that `isValidObjectId` accepts any 12-character string; use `ObjectId.isValid` plus a regex `/^[0-9a-f]{24}$/` if you need strictness.

**Q1. Which HTTP status codes should a CRUD API return?**

**A.** `201` for create (with the new resource), `200` for read/update, `204` for delete, `400` for validation/bad id, `404` for missing resource, `409` for duplicate unique key, `500` for unexpected server errors.

**Q2. PUT vs PATCH?**

**A.** `PUT` replaces the whole resource (`replaceOne`/`findOneAndReplace`, missing fields vanish); `PATCH` updates only given fields with `$set`. Most partial updates should be `PATCH`.

**Q3. Why `.lean()`?**

**A.** It skips building full Mongoose documents (getters, virtuals, `save()` method), returning plain JS objects. It is much faster and lighter on memory for read-only endpoints, but you lose virtuals and instance methods.

**Q4. Where should validation live — Mongoose or Express layer?**

**A.** Both have roles. Mongoose schema validators are the last line of defence (data integrity). A request-layer validator (Zod/Joi/express-validator) rejects bad input early, gives nicer error messages, and also protects fields that are not in the schema. Production APIs use both.

**Q5. How do you prevent NoSQL injection in an Express + Mongo API?**

**A.** Never pass raw `req.body`/`req.query` objects as filters (`{ email: { $ne: null } }` bypasses login). Cast to strings (`String(req.body.email)`), validate with a schema library, enable Mongoose `sanitizeFilter: true`, and whitelist fields.

## [91. MongoDB with Next.js (connection caching)](../../mongodb-notes/07-mongoose-nodejs/091-mongodb-with-nextjs-connection-caching.md)

**Q. Tricky interview question**

Q: "We cache the client in a module-level `let client` and it works in production, but in `next dev` Atlas shows connection counts growing every time I save a file. Why?"

**A.** HMR re-evaluates the module on each save, creating a fresh module scope, so `let client` is `undefined` again and a new `MongoClient` connects while the old one (still referenced by older module instances) keeps its sockets open. `global` is not reset by HMR, so the cache must live on `global` in development. In production there is no HMR, so module scope is fine. Also note that serverless freezes/destroys instances, so "one connection per process" still means one pool per concurrent instance, not one per app.

**Q1. Why can't you just use the Express pattern (connect once in `listen`) in Next.js?**

**A.** Next.js has no single long-lived server entry point; routes are separate modules/functions, often executed in different serverless instances. You need a lazy, idempotent "connect if not connected" helper.

**Q2. Why cache a promise rather than the connected client?**

**A.** To make concurrent first calls race-safe. All callers await the same in-flight promise, so only one connection attempt is made.

**Q3. What error do you get with `mongoose.model('Product', schema)` twice under HMR?**

**A.** `OverwriteModelError: Cannot overwrite 'Product' model once compiled`. Use `mongoose.models.Product || mongoose.model(...)`.

**Q4. How do you handle connection limits on Atlas with serverless?**

**A.** Keep `maxPoolSize` small, use `minPoolSize: 0`, cache the connection, size the cluster tier for peak concurrent instances, and consider a connection pooler/proxy or Atlas Data API-style layer if concurrency is extreme.

**Q5. Can `ObjectId` values be passed from a Server Component to a Client Component?**

**A.** No — they are not plain serializable objects. Convert with `_id.toString()` (or `JSON.parse(JSON.stringify(doc))`) before passing props.

## [92. Pagination in MongoDB — skip/limit vs Cursor-based](../../mongodb-notes/07-mongoose-nodejs/092-pagination-skip-limit-vs-cursor-based.md)

**Q. Tricky interview question**

Q: Why can the cursor filter `{ createdAt: { $lte: last.createdAt }, _id: { $lt: last._id } }` return wrong pages?

**A.** It requires BOTH conditions. A row with an *older* `createdAt` but a *larger* `_id` fails the `_id` test and is silently dropped. The `_id` comparison must apply only when `createdAt` is equal, hence the `$or`: `createdAt < t` OR (`createdAt == t` AND `_id < id`). Since a single sort key (`_id`) is monotonic in ObjectId generation time, many apps simply sort on `_id` alone and use `{_id: {$lt: last}}`, which is simpler but ties the order to insertion time, not to a business timestamp.

**Q1. Why does `skip(100000)` get slow?**

**A.** MongoDB cannot jump to an offset; it must traverse and discard 100,000 index entries (we measured 90,003 keys examined to return 3 rows). Cost is O(skip + limit).

**Q2. What are the downsides of cursor pagination?**

**A.** No "jump to page N", no total page count, and the cursor must be tied to a fixed sort. Going backwards needs a reversed query. Good for infinite scroll and APIs/exports, not for numbered pagination UIs.

**Q3. How do you paginate backwards?**

**A.** Reverse the comparison and sort (`$gt` + ascending), fetch `limit` rows, then reverse the array in application code.

**Q4. What index supports `find({merchantId}).sort({createdAt:-1,_id:-1})`?**

**A.** `{ merchantId: 1, createdAt: -1, _id: -1 }` — equality field first, then sort fields (ESR rule). This allows a bounded index scan with no in-memory sort.

**Q5. Is data consistent across pages?**

**A.** Cursor pagination is stable for inserts at the "top" (new items do not shift later pages). Neither technique gives a snapshot across requests — for that you need a snapshot read concern in a transaction or a fixed upper bound (`createdAt <= firstRequestTime`) carried in the cursor.
