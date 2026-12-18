# Query Operators Q&A

## Important scenario Q&A

**Q. A query is supposed to find absent fields only but returns explicit nulls too. How do you fix it?**

**A.** Express field existence separately from value equality. Test present-null, missing and normal values before changing the production filter.

## [28. Comparison Operators ($eq, $gt, $in, $nin)](../../mongodb-notes/03-query-operators/028-comparison-operators.md)

**Q. Tricky interview question**

```javascript
db.dishes.find({ rating: { $ne: 4.5 } })   // dishes: rating 4.5, 4.7, missing, null
```

**A.** Returns **three** documents (4.7, missing, null) — only the one with `4.5` is excluded. `$ne` is "not equal", and a missing field or `null` is certainly "not 4.5". Verified output: `["Chicken Biryani","Masala Dosa","Gulab Jamun"]`. Related trap: `{ rating: { $gt: 4 } }` returns only the two numeric ratings; null and missing are never "greater than 4" because of type bracketing. Also, `$ne` cannot use an index efficiently (it must scan nearly the whole index).

**Q1. What is type bracketing in comparisons?**

**A.** Range operators (`$gt`, `$lt`, `$gte`, `$lte`) only compare values within the same BSON type bracket (all numbers together, all strings together...). So `{ x: { $gt: 5 } }` never returns a document where `x` is the string "9". `$eq`/`$in` match by exact type/value (numeric types like int/long/double compare equal by value).

**Q2. Difference between `$in` and `$or`?**

**A.** For one field they are equivalent; `$in` is shorter, and the optimiser treats it as multiple index point lookups. `$or` is needed when different fields are involved.

**Q3. What does `{ field: null }` match?**

**A.** Documents where the field is `null` **or missing**. To match only explicit null use `{ field: { $type: "null" } }`; to match only missing use `{ field: { $exists: false } }`.

**Q4. How do comparison operators behave on array fields?**

**A.** The condition is true if **any element** meets it. With multiple conditions on one array field (`{ $gt:90, $lt:95 }`) different elements may satisfy different conditions; use `$elemMatch` to require one element to satisfy all.

**Q5. Can `$nin` / `$ne` use indexes?**

**A.** They can use an index but are not selective (they match almost everything), so the planner often scans the full index or collection. Prefer positive conditions (`$in`) when possible.

## [29. Logical Operators ($and, $or, $not, $nor)](../../mongodb-notes/03-query-operators/029-logical-operators.md)

**Q. Tricky interview question**

```javascript
db.dishes.find({ $nor: [ { veg: true }, { stock: 0 } ] })
// dishes: Paneer(veg,stock10) Biryani(non-veg,stock0) Dosa(veg,25) Jamun(veg,7)
```

**A.** Returns **nothing** (verified: `[]`). `$nor` returns documents that fail **every** clause: not veg AND stock not 0. Biryani fails the veg clause (good) but matches `stock: 0` (so it is excluded). All others are veg. A common wrong answer is "Biryani" — mixing up `$nor` with `$or` on negations. Remember `$nor [A,B]` = `NOT A AND NOT B`.

**Q1. When do you need an explicit `$and`?**

**A.** When the same field or the same operator must appear twice (e.g. two `$or` clauses, or `tags: "a"` and `tags: "b"`), because object keys must be unique. For different fields the implicit AND of a normal filter object is enough.

**Q2. How does `$or` use indexes?**

**A.** Each branch is planned independently; if **every** branch can use an index, MongoDB unions the index scans (OR stage). If any branch has no usable index, the whole query becomes a collection scan.

**Q3. Difference between `$not` and `$nor`?**

**A.** `$not` negates one operator expression on one field (`{ f: { $not: {...} } }`). `$nor` is a top-level operator taking an array of whole filters and returns documents matching none of them.

**Q4. Does `$not` match documents without the field?**

**A.** Yes. `{ price: { $not: { $gt: 200 } } }` matches docs with price <= 200 and also docs where price is missing, null or a non-numeric type.

**Q5. What is the evaluation order inside `$and` / `$or`?**

**A.** The query planner decides; do not rely on order or short-circuiting. Put selective, indexed conditions in the query shape (compound index) rather than counting on clause order.

## [30. Element Operators ($exists, $type)](../../mongodb-notes/03-query-operators/030-element-operators.md)

**Q. Tricky interview question**

```javascript
db.p.find({ price: { $type: "number" } })
```
Documents: `price: 100`, `price: "250"`, `price: [10, "x"]`. Which match?

**A.** `100` matches and so does `[10, "x"]` (because the array **contains** a number), but `"250"` does not. Real output ids: `[1,4,5,6]`. Takeaway: `$type` applies per array element; to test the field being an array use `$type: "array"`, and note that `"number"` covers int, long, double and decimal.

**Q1. Does `$exists: true` match a field with value `null`?**

**A.** Yes. `$exists` only checks presence of the key, so `{ note: null }` documents match `$exists: true`.

**Q2. How do you find documents where a field is explicitly null but not missing?**

**A.** `{ f: { $type: "null" } }` (or `{ f: { $exists: true, $eq: null } }`). `{ f: null }` alone also matches missing fields.

**Q3. Can `$type` accept multiple types?**

**A.** Yes: `{ f: { $type: ["string", "double"] } }` matches any listed type. The alias `"number"` covers all numeric types.

**Q4. Does `$exists: false` use an index?**

**A.** A regular index stores `null` for missing fields, so `$exists: false` still needs to examine documents; use a sparse/partial index or a different design for hot queries.

**Q5. What is the difference between the `$type` query operator and the `$type` aggregation operator?**

**A.** The query operator filters documents by field type. The aggregation expression `{ $type: "$f" }` returns the type name as a string (`"missing"` if absent), used in `$project`/`$group`.

## [31. Evaluation Operators ($regex, $expr, $mod)](../../mongodb-notes/03-query-operators/031-evaluation-operators.md)

**Q. Tricky interview question**

```javascript
db.u.find({ $expr: { $gt: ["$spent", "$budget"] } })
// vs
db.u.find({ spent: { $gt: "$budget" } })
```
Do they return the same documents?

**A.** No. The first returns documents whose `spent` is greater than their own `budget` (here `_id` 1). The second compares `spent` with the **literal string** `"$budget"`; because numbers sort before strings in BSON comparison order and `$gt` is type-bracketed, no numeric `spent` matches, so it returns nothing. Field-to-field comparison requires `$expr`.

**Q1. What is `$expr` and why do we need it?**

**A.** It lets the query language use aggregation expressions, enabling field-vs-field comparisons and computed conditions inside `find`.

**Q2. Does `$regex` use indexes?**

**A.** Yes, when the pattern is a case-sensitive prefix match (`^abc`), MongoDB scans a bounded range. Case-insensitive or unanchored patterns still use the index but scan all of its keys.

**Q3. What do the regex options `i`, `m`, `s`, `x` do?**

**A.** `i` ignores case, `m` makes `^`/`$` match at line breaks, `s` lets `.` match newline, `x` ignores whitespace and comments in the pattern.

**Q4. Explain `$mod`.**

**A.** `{ field: { $mod: [divisor, remainder] } }` matches when `field % divisor == remainder`. Divisor cannot be zero.

**Q5. Why is `$where` discouraged compared to `$expr`?**

**A.** `$where` runs JavaScript on the server for every document, cannot use indexes, is slower and a security risk; `$expr` uses native aggregation expressions (and `$where` is disabled on Atlas free tiers / with `--noscripting`).

## [32. Array Query Operators ($all, $elemMatch, $size)](../../mongodb-notes/03-query-operators/032-array-query-operators.md)

**Q. Tricky interview question**

```javascript
db.s.find({ "items.sku": "a", "items.qty": { $gt: 2 } })
db.s.find({ items: { $elemMatch: { sku: "a", qty: { $gt: 2 } } } })
```
Document 2 is `items: [ {sku:"a", qty:1}, {sku:"b", qty:5} ]`. Is it returned by each?

**A.** First: yes. Second: no.** In the first query each condition may be satisfied by a **different** element (`sku:"a"` by element 0, `qty > 2` by element 1). In the second, `$elemMatch` forces both conditions onto the **same** element. Real output: first `[1,2]`, second `[1]`.

**Q1. Difference between `$in` and `$all`?**

**A.** `$in` matches if the field equals/contains **any** listed value (OR). `$all` requires the array to contain **every** listed value (AND), regardless of order and extra elements.

**Q2. When is `$elemMatch` necessary?**

**A.** When two or more conditions must hold for the **same array element**, especially on arrays of subdocuments.

**Q3. Can `$size` compare lengths (`> 3`)?**

**A.** No, it accepts only an exact number. Use `$expr` with `{ $gt: [{ $size: "$arr" }, 3] }`, an `"arr.3": {$exists:true}` check, or maintain a counter field.

**Q4. What does `{ tags: ["a","b"] }` (array literal) do?**

**A.** It matches documents whose `tags` is exactly `["a","b"]` (same order, same length), or arrays that contain that array as an element. It is not "contains a and b" — that is `$all`.

**Q5. Do array operators use indexes?**

**A.** A multikey index (one entry per element) supports equality, `$all` and `$elemMatch` (on the first/most selective value). `$size` can't use an index for the length.

## [33. Querying Nested Documents + Dot Notation](../../mongodb-notes/03-query-operators/033-querying-nested-documents.md)

**Q. Tricky interview question**

```javascript
db.c.find({ address: { city: "Pune", pin: 411001 } })
```
Two Pune customers have the same city and pin. Do both match?

**A.** Neither** in our data. Document 1 has an extra `geo` field, and document 2 stores `pin` before `city`. Whole-subdocument queries are **exact, order-sensitive matches** (real output `[]`; `{ pin: 411001, city: "Pune" }` returns only doc 2). The robust form is `{ "address.city": "Pune", "address.pin": 411001 }`, which returns `[1,2]`.

**Q1. What is dot notation and where can it be used?**

**A.** A way to address inner fields (`"a.b.c"`) and array positions (`"arr.0"`) in queries, projections, updates, index definitions and aggregation field paths.

**Q2. Why does `{ address: { city: "Pune" } }` fail on documents with more address fields?**

**A.** Querying with an embedded document is an exact equality match on the whole sub-document: all fields, values and field order must be the same.

**Q3. Does `$set: { "address.city": "Goa" }` work when `address` is missing?**

**A.** Yes, MongoDB creates the `address` object with that field.

**Q4. How do you index a nested field?**

**A.** `createIndex({ "address.city": 1 })`. Compound indexes can mix top-level and nested fields; `explain()` shows `IXSCAN`.

**Q5. What is the risk of putting `req.query.city` directly into the filter?**

**A.** Operator (NoSQL) injection — `?city[$ne]=x` can become `{ $ne: "x" }` and return everything. Cast to string or validate with a schema.

## [34. Querying Arrays of Documents](../../mongodb-notes/03-query-operators/034-querying-arrays-of-documents.md)

**Q. Tricky interview question**

```javascript
db.o.find({ "items.sku": "pizza", "items.qty": { $gt: 1 } })
```
Order 2 is `items: [ {pizza, qty:1}, {fries, qty:4} ]`. Does it match, and why?

**A.** Yes**. The first condition is satisfied by element 0 (`pizza`), the second by element 1 (`fries`, qty 4). Plain dotted conditions are evaluated independently across the array. Use `$elemMatch` to force both conditions on one element. Real outputs: dotted `[1,2]`, `$elemMatch` `[1]`.

**Q1. How do you query a field inside an array of subdocuments?**

**A.** Use dot notation: `{ "items.sku": "pizza" }` matches if any element has that value.

**Q2. What does `$elemMatch` add?**

**A.** It requires all its conditions to be satisfied by one and the same array element.

**Q3. How do you return only matching elements?**

**A.** Positional projection `{ "items.$": 1 }` or projection `$elemMatch` return the first match; aggregation `$filter` returns all matches in array form, `$unwind` + `$match` returns them as separate documents.

**Q4. What is a multikey index?**

**A.** An index on an array field (or a field inside array subdocuments) that stores one key per array element, letting `"items.sku"` queries use an index. A compound multikey index can include at most one array field.

**Q5. Why is `{ items: { sku: "coke", qty: 1 } }` unreliable?**

**A.** It is an exact subdocument match — all fields and their order must match, and Mongoose's auto `_id` per subdocument breaks it.

## [35. Projection Operators ($slice, $elemMatch)](../../mongodb-notes/03-query-operators/035-projection-operators.md)

**Q. Tricky interview question**

```javascript
db.p.find({}, { comments: { $slice: 1 }, t: 1, _id: 0 })
db.p.find({}, { comments: { $slice: 1 } })
```
Why do the two results differ in shape?

**A.** In MongoDB 4.4+, `$slice` with an **inclusion** projection (`t: 1`) returns only `t` and the sliced `comments` (real output `{"t":"Phone","comments":["c1"]}`); alone it behaves like exclusion — **all other fields are returned** along with the sliced array (`variants` and `t` appear). Also `$slice` and `$elemMatch` projections apply to what is returned, not to matching: the filter still examines the full array.

**Q1. What are the forms of `$slice` in projection?**

**A.** `$slice: n` (first n), `$slice: -n` (last n), `$slice: [skip, limit]` (window).

**Q2. Difference between `$elemMatch` in the query and in the projection?**

**A.** In the query it filters which **documents** are returned (some element satisfies all conditions). In the projection it limits which **elements** of the array are returned (first matching one).

**Q3. What does the positional `$` projection return?**

**A.** The first array element matched by the query condition on that array. It requires the array field in the filter, and only one positional projection per query.

**Q4. How can you get all matching elements?**

**A.** Aggregation: `$filter` in `$project`/`$addFields`, or `$unwind` then `$match`.

**Q5. How can you keep an array at a fixed maximum size in storage?**

**A.** Use `$push` with `$each` and `$slice` (e.g. `$slice: -100` keeps the latest 100), optionally with `$sort`.

## [36. Text Search ($text) and Text Indexes](../../mongodb-notes/03-query-operators/036-text-search-and-text-indexes.md)

**Q. Tricky interview question**

```javascript
db.f.find({ $text: { $search: "the" } })
```
Documents contain "the" in several descriptions. How many are returned?

**A.** Zero** (real output `[]`). "the" is a stop word for the default English language, so it is not indexed and the search is empty. Switching the index language to `"none"` (`default_language: "none"`) disables stop words and stemming.

**Q1. How many text indexes can a collection have?**

**A.** Exactly one (it can cover multiple fields). A second `createIndex` with `"text"` fails with `IndexOptionsConflict`.

**Q2. How are search terms combined?**

**A.** Plain words are OR-ed; quoted phrases must match as phrases; a leading `-` negates a term.

**Q3. How does MongoDB rank results?**

**A.** `{ $meta: "textScore" }` — based on term frequency and the field weights set in the index; used in projection and sort.

**Q4. `$text` vs `$regex` vs Atlas Search?**

**A.** `$text` — indexed, stemming, stop words, scoring, whole words only. `$regex` — arbitrary patterns, only prefix-anchored regexes are fast. Atlas Search (Lucene) — fuzzy, autocomplete, facets, synonyms, better relevance; Atlas-only so not testable on a local `mongod`.

**Q5. Can `$text` be used in aggregation?**

**A.** Yes, but only in the first `$match` stage; the score is exposed with `{ $meta: "textScore" }`.

## [37. Regular Expressions in MongoDB](../../mongodb-notes/03-query-operators/037-regular-expressions-in-mongodb.md)

**Q. Tricky interview question**

```javascript
db.l.createIndex({ sku: 1 })
db.l.find({ sku: /^sku-/i })
```
Is the index used for a tight range scan?

**A.** No tight range.** The index exists and may be chosen, but because of the `i` flag MongoDB cannot build a prefix range, so it examines **all** keys (real run: keys 3, docs 3, versus a bounded `["SKU-","SKU.")` range for `/^SKU-/`). To get fast case-insensitive matching use a collation index with `strength: 1/2` (and query with the same collation) or store a normalised lowercase field. Also note the pattern `/^SKU-/` is only prefix-optimised when it is simple — `/^SKU-|^X/` isn't.

**Q1. How do you write a regex query?**

**A.** `{ f: /pattern/flags }` or `{ f: { $regex: "pattern", $options: "flags" } }`; in aggregation use `$regexMatch/$regexFind/$regexFindAll`.

**Q2. When does a regex use an index efficiently?**

**A.** For case-sensitive patterns anchored at the start with a literal prefix (`^abc`). Other patterns still scan all keys of the index.

**Q3. How do you do fast case-insensitive search?**

**A.** Create an index with a collation (`locale`, `strength: 1 or 2`) and run the query with the same collation, or maintain a normalised lowercase field; for words use `$text`/Atlas Search.

**Q4. How to avoid regex injection/ReDoS?**

**A.** Escape metacharacters, limit input length, avoid nested quantifiers, set `maxTimeMS`, and prefer anchored prefix searches.

**Q5. What is the difference between `$regex` and `$text`?**

**A.** `$regex` matches arbitrary character patterns (no stemming, no ranking); `$text` matches stemmed whole words from a text index with relevance scoring.

## [38. Geospatial Queries (2dsphere, $near)](../../mongodb-notes/03-query-operators/038-geospatial-queries-2dsphere-near.md)

**Q. Tricky interview question**

```javascript
db.places.find({ loc: { $near: { $geometry: P } } }).sort({ name: 1 })
```

**A.** The `sort({ name: 1 })` **overrides** the automatic distance ordering, so you lose "nearest first" (and it can no longer stop early). `$near` already sorts by distance; do not add a sort unless you truly want another order. Also remember `$near` cannot be used inside `$match` of an aggregation pipeline (use `$geoNear` stage as the first stage instead).

**Q1. What is the order of coordinates in GeoJSON?**

**A.** `[longitude, latitude]`. Legacy coordinate pairs also store `[x, y]`, so longitude comes first in both cases.

**Q2. Difference between `2d` and `2dsphere` index?**

**A.** `2d` treats the plane as flat (legacy coordinate pairs, Euclidean distance). `2dsphere` supports GeoJSON on a sphere with correct Earth distances. Use `2dsphere` for real-world locations.

**Q3. `$near` vs `$geoWithin`?**

**A.** `$near` needs an index, sorts by distance and supports `$maxDistance`. `$geoWithin` just checks containment inside a shape, returns unsorted results, and is cheaper when order does not matter.

**Q4. When do you use `$geoNear`?**

**A.** When you need the computed distance in the output or need to chain further pipeline stages. It must be the first stage and needs a geo index.

**Q5. What units are used?**

**A.** Metres for GeoJSON `$maxDistance`/`$minDistance` and `$geoNear` distances; radians for `$centerSphere` (km divided by 6378.1 for Earth's radius).

## [39. distinct() and Query Patterns](../../mongodb-notes/03-query-operators/039-distinct-and-query-patterns.md)

**Q. Tricky interview question**

```javascript
db.orders.distinct("tags")   // documents: tags ["a","b"], ["b"], [], (missing)
```

**A.** `[ 'a', 'b' ]`. `distinct` flattens arrays and returns each unique element, not the arrays themselves. Empty arrays and missing fields add nothing. (Verified.)

**Q1. What does `distinct` do with array fields?**

**A.** It unwraps the array and returns unique elements across all documents, not unique arrays.

**Q2. What is the limit of `distinct`?**

**A.** The result must fit in one 16 MB BSON document. For high-cardinality fields use `$group`.

**Q3. `countDocuments` vs `estimatedDocumentCount`?**

**A.** `countDocuments(filter)` is accurate and runs an aggregation using the filter; `estimatedDocumentCount()` reads collection metadata, is very fast but takes no filter and can be slightly off (e.g., after unclean shutdown or in sharded clusters with orphans).

**Q4. Can `distinct` use an index?**

**A.** Yes. An index on the field lets MongoDB read unique keys from the index (DISTINCT_SCAN) instead of fetching documents.

**Q5. Why is `skip` pagination bad at scale?**

**A.** MongoDB still walks past all skipped documents, so deep pages are slow. Range pagination on an indexed field (`_id`) is O(page size).

## [40. Null and Missing Fields Gotchas](../../mongodb-notes/03-query-operators/040-null-and-missing-fields-gotchas.md)

**Q. Tricky interview question**

```javascript
db.u.find({ phone: null }).count()     // documents: "1", null, (missing), undefined
db.u.find({ phone: { $exists: false } }).count()
```

**A.** The first returns `3` (explicit null, missing, and `undefined` stored as null); the second returns `1` (only the missing one). The lesson: `null` equality is "null or missing", while `$exists: false` is strictly missing.

**Q1. Does `{ a: null }` match documents without `a`?**

**A.** Yes. It matches both `a: null` and a missing `a`.

**Q2. How do you match only documents where the field is explicitly null?**

**A.** `{ a: { $type: "null" } }` (BSON type 10).

**Q3. Does `$exists: true` exclude nulls?**

**A.** No. It only checks that the field is present; null is a present value.

**Q4. Why does a unique index fail on an optional field?**

**A.** Missing is indexed as `null`, so a second document without the field duplicates the first. Use `sparse: true` or a partial index with `$exists: true`.

**Q5. How is null sorted?**

**A.** Null and missing are lowest in ascending order, so they appear first.
