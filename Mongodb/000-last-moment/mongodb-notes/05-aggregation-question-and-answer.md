# Aggregation Q&A

## Important scenario Q&A

**Q. A pipeline suddenly produces more sales rows after a join. What did you count?**

**A.** Compare cardinality before and after lookup and unwind. Ensure join keys match the intended grain, then test no-match and multi-match inputs.

## [53. Aggregation Pipeline — Introduction](../../mongodb-notes/05-aggregation/053-aggregation-pipeline-introduction.md)

**Q. Tricky interview question**

```javascript
db.orders.aggregate([
  { $group: { _id: "$city", n: { $sum: 1 } } },
  { $match: { status: "paid" } }
])
```

**A.** Returns an **empty array**. After `$group`, documents only contain `_id` and `n`; the original `status` field is gone, so `$match` on `status` matches nothing. Each stage sees only the output of the previous stage. Move `$match` before `$group`.

**Q1. What is an aggregation pipeline?**

**A.** An ordered array of stages that transform documents; each stage's output is the next stage's input.

**Q2. Why put `$match` first?**

**A.** Only leading stages can use indexes, and filtering early reduces the documents later stages process.

**Q3. `find()` vs `aggregate()`?**

**A.** `find` filters/projects/sorts; `aggregate` additionally groups, joins (`$lookup`), reshapes, unwinds arrays and computes expressions.

**Q4. What is the `$group` stage's `_id`?**

**A.** The grouping key expression (`"$city"`, a compound object, or `null` for one group over all documents).

**Q5. How to handle large aggregations?**

**A.** Filter early, project only needed fields, use indexes, and pass `{ allowDiskUse: true }` for memory-heavy stages (100 MB per stage limit).

## [54. $match and $project](../../mongodb-notes/05-aggregation/054-match-and-project.md)

**Q. Tricky interview question**

Q: What does `db.orders.aggregate([{ $project: { total: "$amount" } }])` return, and does `_id` appear?

**A.** Yes, `_id` appears by default. The output is `{ _id: 1, total: 450 }` and so on: `amount` is renamed to `total` and `_id` is kept unless you write `_id: 0`. A second trap: `$match` cannot take aggregation expressions like `{ $gt: ["$a", "$b"] }` directly; wrap them in `$expr`.

**Q1. How is `$match` different from `find()`?**

**A.** Same query operators, but `$match` is a pipeline stage, so its output feeds later stages. Inside `$match` you cannot use aggregation expressions directly (use `$expr` for that).

**Q2. Why put `$match` first?**

**A.** It reduces the document count early and can use indexes. The optimizer also moves `$match` earlier when it can, but you should not rely on it.

**Q3. Difference between `$project` and `$addFields`?**

**A.** `$project` controls the exact output shape (inclusion drops everything else). `$addFields`/`$set` keeps all existing fields and only adds or overwrites.

**Q4. Can `$project` create nested fields?**

**A.** Yes: `{ $project: { "name.first": 1 } }` or `{ $project: { loc: { city: "$city" } } }`.

**Q5. Does `$project` reduce memory use?**

**A.** Yes, later stages handle smaller documents, and MongoDB can even infer needed fields and skip loading the rest from disk (dependency analysis).

## [55. $group and Accumulators ($sum, $avg, $push)](../../mongodb-notes/05-aggregation/055-group-and-accumulators.md)

**Q. Tricky interview question**

Q: Order 6 (Meera) is pending, so she is not delivered. What does `{ $match: {status:"delivered"} }, { $group: {_id:"$customer", ...} }` return for Meera?

**A.** Nothing. `$group` only sees documents that survive `$match`, so Meera has no group. If you want a row of 0 for every customer, group first and use a conditional sum: `{ $sum: { $cond: [{ $eq: ["$status","delivered"] }, "$amount", 0] } }`. Real result: Meera gets `delivered: 0`.

**Q1. What is required in `$group`?**

**A.** The `_id` field (the key). Everything else is optional and must be an accumulator.

**Q2. `$push` vs `$addToSet`?**

**A.** `$push` keeps all values including duplicates, in input order. `$addToSet` keeps unique values and gives no order guarantee.

**Q3. How do you count documents per group?**

**A.** `{ $sum: 1 }`. (`$count` accumulator also exists in 5.0+ as `{ $count: {} }`.)

**Q4. Can `$group` use an index?**

**A.** Only in special cases (`$first`/`$last` after a `$sort` that matches an index, or `$group` on a distinct pattern). Normally it scans, so `$match` first.

**Q5. What if `$group` exceeds 100 MB of RAM?**

**A.** Stages are limited to 100 MB by default; use `{ allowDiskUse: true }` (on by default for the server in recent versions via `allowDiskUseByDefault`) to spill to disk.

## [56. $sort, $limit, $skip in Pipelines](../../mongodb-notes/05-aggregation/056-sort-limit-skip.md)

**Q. Tricky interview question**

Q: Two orders have the same amount. You paginate with only `$sort: {amount: -1}`. What can go wrong?

**A.** Ties have no guaranteed order, so the same document can appear on two pages or be missed. Fix by adding a unique second key: `{ amount: -1, _id: 1 }`.

**Q1. What does `$sort` + `$limit` do internally?**

**A.** The optimizer coalesces them into a top-k sort that holds only `limit` documents in memory.

**Q2. When can `$sort` use an index?**

**A.** When it is at the start of the pipeline, or after a `$match`, and the index key order matches the sort. Stages like `$group` or `$project` that change fields break this.

**Q3. `$skip` vs range pagination?**

**A.** `$skip` is simple but O(n) in the offset; range pagination filters by last seen key and stays fast.

**Q4. What is the sort memory limit?**

**A.** 100 MB per blocking stage unless disk use is allowed.

**Q5. How do you get a global top-N and per-group top-N?**

**A.** Global: `$sort` + `$limit`. Per group: `$group` with `$topN`/`$push` + `$slice`, or `$setWindowFields` (5.0+).

## [57. $unwind](../../mongodb-notes/05-aggregation/057-unwind.md)

**Q. Tricky interview question**

Q: Order 1 has amount 450 and 2 items. After `$unwind: "$items"` and `$group: {_id:null, t:{$sum:"$amount"}}` what is the contribution of order 1?

**A.** 900 (450 counted twice) because unwind duplicated the order once per item. This is the classic double-counting bug. Compute totals before `$unwind`, or group by `_id` first.

**Q1. What does `$unwind` do to an array of N elements?**

**A.** Produces N documents; the field holds one element in each.

**Q2. What happens to a non-array value?**

**A.** Since 3.2 a non-array, non-null, non-missing operand is treated as a single-element array.

**Q3. How to keep documents with empty arrays?**

**A.** `preserveNullAndEmptyArrays: true`.

**Q4. How can you avoid unwind for simple array math?**

**A.** Use array expressions: `$size`, `$filter`, `$map`, `$reduce`, `$sum` on arrays, which avoid multiplying documents.

**Q5. How does `$unwind` pair with `$lookup`?**

**A.** `$lookup` returns an array; `$unwind` turns it into a single embedded object (inner-join behaviour when empties are dropped).

## [58. $lookup — Joins in MongoDB](../../mongodb-notes/05-aggregation/058-lookup-joins.md)

**Q. Tricky interview question**

Q: `$lookup` then `$unwind` on `cust`. Order 6 had no customer. Is it in the output?

**A.** No. `$lookup` keeps it with `cust: []`, but `$unwind` drops empty arrays by default, turning the left join into an inner join. Add `preserveNullAndEmptyArrays: true` to keep it.

**Q1. Is `$lookup` a left or inner join?**

**A.** Left outer. Unmatched input documents stay with an empty array.

**Q2. When to use the pipeline form?**

**A.** For non-equality conditions, multiple join keys, or filtering/projecting the joined side before it is attached.

**Q3. Does `$lookup` scale?**

**A.** With an index on `foreignField` it is fine for moderate use. It is not a replacement for good schema design; embed data that is read together.

**Q4. `$lookup` vs Mongoose `populate`?**

**A.** `$lookup` is one server-side aggregation; `populate` issues an extra query and merges in Node.

**Q5. Can you join across databases?**

**A.** No, `from` must be in the same database (cross-database needs app code).

## [59. $addFields and $set](../../mongodb-notes/05-aggregation/059-addfields-and-set.md)

**Q. Tricky interview question**

Q: In the Basic example, why is `gst` 22.5 and not 23.0 even though `amount` is overwritten to 460 in the same stage?

**A.** Expressions in one stage evaluate against the input document, so `gst` uses the original 450 (450 x 0.05 = 22.5). To use the new amount, put the overwrite in a later stage.

**Q1. Difference between `$addFields` and `$set`?**

**A.** None. `$set` is an alias introduced in 4.2.

**Q2. `$addFields` vs `$project`?**

**A.** `$addFields` keeps everything and adds; `$project` defines the whole output shape.

**Q3. How to remove fields?**

**A.** `$unset: ["a","b"]` or `$project` with 0.

**Q4. Does `$addFields` change stored documents?**

**A.** No, it only changes pipeline output. Persist with `$merge`/`$out` or a pipeline update.

**Q5. How to add to an array?**

**A.** `{ $set: { tags: { $concatArrays: ["$tags", ["new"]] } } }`.

## [60. $facet — Multiple Pipelines](../../mongodb-notes/05-aggregation/060-facet.md)

**Q. Tricky interview question**

Q: A `$facet` with a `$match` that finds nothing: what does `total: [{ $count: "n" }]` return?

**A.** An empty array `[]`, not `[{ n: 0 }]`, because `$count` emits no document for empty input. So `total[0].n` throws; use `total[0]?.n ?? 0`. Also, `$facet` always outputs exactly one document even for empty input.

**Q1. What problem does `$facet` solve?**

**A.** Several aggregations on the same input in one pass and one round trip, e.g. results + counts.

**Q2. Can sub-pipelines use indexes?**

**A.** No. Only the stages before `$facet` can; facet input is the already-selected stream.

**Q3. What stages are disallowed inside?**

**A.** `$facet` (nested), `$out`, `$merge`, and a few others like `$collStats`, `$indexStats`, `$geoNear`.

**Q4. How is output shaped?**

**A.** One document, field per facet, each an array.

**Q5. Alternative if the output is too large?**

**A.** Run separate queries/aggregations, or use `$setWindowFields`/`$group` to compute metadata together with rows.

## [61. $bucket and $bucketAuto](../../mongodb-notes/05-aggregation/061-bucket-and-bucketauto.md)

**Q. Tricky interview question**

Q: In `$bucketAuto` with 3 buckets, is the upper value of each bucket inclusive?

**A.** No, each bucket is [min, max) except the LAST one, whose max is inclusive. That is why 230 appears as `max` of bucket 1 but belongs to bucket 2, and 890 (the max) is included in the last. Also bucket counts can be unequal if there are many duplicate values, because equal values are never split across buckets.

**Q1. `$bucket` vs `$bucketAuto`?**

**A.** `$bucket` uses your boundaries; `$bucketAuto` picks boundaries for evenly distributed counts.

**Q2. What is the `_id` of a `$bucket` output document?**

**A.** The inclusive lower boundary of the bucket (or the `default` label).

**Q3. What happens to out-of-range values?**

**A.** They go to `default`, or the stage errors if none is given.

**Q4. Can bucket on an expression?**

**A.** Yes, `groupBy` accepts any expression, e.g. `{ $year: "$ts" }` or `{ $size: "$items" }`.

**Q5. Equivalent to `$group`?**

**A.** A `$group` with a `$switch` on ranges.

## [62. $count, $sortByCount](../../mongodb-notes/05-aggregation/062-count-and-sortbycount.md)

**Q. Tricky interview question**

Q: Does `$sortByCount: "$city"` need the `$`?

**A.** Yes, it takes an expression, so `"$city"` is a field path. `$count` is the opposite: it takes a plain output field NAME. Mixing them up is a frequent mistake. Also `$sortByCount` always names the count field `count`, you cannot rename it.

**Q1. What does `$sortByCount` expand to?**

**A.** `{ $group: { _id: <expr>, count: { $sum: 1 } } }` then `{ $sort: { count: -1 } }`.

**Q2. Difference between `countDocuments` and `estimatedDocumentCount`?**

**A.** `countDocuments(filter)` is exact and runs an aggregation; `estimatedDocumentCount()` uses collection metadata, is fast, and takes no filter.

**Q3. What if no documents reach `$count`?**

**A.** No output document.

**Q4. Can `$sortByCount` take an object expression?**

**A.** Yes, any expression: `{ $sortByCount: { $toLower: "$city" } }`. For a compound key use `{ $sortByCount: { $mergeObjects: [{ c: "$city" }, { s: "$status" }] } }` (a bare `{ city: "$city" }` object is rejected). Real output: `{ _id: { c: 'Mumbai', s: 'delivered' }, count: 3 }`.

**Q5. How to count array elements per group?**

**A.** `$unwind` first, or `$sum: { $size: "$items" }` inside `$group`.

## [63. $unionWith and $merge/$out](../../mongodb-notes/05-aggregation/063-unionwith-merge-out.md)

**Q. Tricky interview question**

Q: After `$unionWith`, in what order do documents appear?

**A.** The documents from the input pipeline first, then the documents from the unioned collection. No sort is applied, and the second part has no guaranteed internal order, so add `$sort` if you need one. Also `$unionWith` is not a join: it stacks rows, it does not match them.

**Q1. `$out` vs `$merge`?**

**A.** `$out` replaces the whole target collection; `$merge` upserts into it and can keep existing documents, merge fields or run a custom pipeline.

**Q2. Why must they be the last stage?**

**A.** They write results out and emit nothing for later stages.

**Q3. How do you build a materialized view?**

**A.** Run a pipeline ending in `$merge` on a schedule, reading from the small summary collection.

**Q4. Is `$unionWith` the same as `$lookup`?**

**A.** No. `$lookup` joins matching documents into an array; `$unionWith` appends all documents of another collection.

**Q5. Are `$merge`/`$out` allowed in `$facet` or transactions?**

**A.** Neither is allowed inside `$facet` (the server rejects `$out` there with an error, verified). In multi-document transactions they are restricted too, so check the docs for your version.

## [64. $graphLookup](../../mongodb-notes/05-aggregation/064-graphlookup.md)

**Q. Tricky interview question**

Q: What is `lvl` for the direct boss, 0 or 1?

**A.** 0. `depthField` counts hops starting at zero for the documents matched by `startWith`. In our output Mgr (Dev's direct boss) has lvl 0, VP 1, CEO 2. Also `maxDepth: 0` means a single hop (same as a `$lookup`). And cycles are safe: each document is visited once.

**Q1. What does `$graphLookup` do that `$lookup` cannot?**

**A.** Recursion with unknown depth: transitive closure over a link field.

**Q2. What are `connectFromField` and `connectToField`?**

**A.** `connectFromField` is read from each found document to produce the next search values; `connectToField` is the field in `from` that is matched against them.

**Q3. How to limit work?**

**A.** `maxDepth`, `restrictSearchWithMatch`, and indexing `connectToField`.

**Q4. Common schema choices for trees in MongoDB?**

**A.** Parent reference (works with `$graphLookup`), child references, materialized path, nested sets. `$graphLookup` suits parent references.

**Q5. Limits?**

**A.** Result array in the 16 MB doc limit, stage memory limit of 100 MB (spills to disk with `allowDiskUse`), and `from` cannot be sharded in older versions (allowed from 5.1).

## [65. $expr, $cond, $switch Expressions](../../mongodb-notes/05-aggregation/065-expr-cond-switch.md)

**Q. Tricky interview question**

Q: In `{ $cond: [ "$vip", "yes", "no" ] }` what happens if `vip` is missing, `0` or `null`?

**A.** `$cond` uses truthiness: `false`, `0`, `null`, `undefined` and a MISSING field are all treated as false, so the result is `"no"`. Any other value (including the string `"false"` and empty string) is true. Also, `$cond` evaluates only the chosen branch, so a per-document division like `$divide: ["$amount", 0]` in the unused branch will not raise an error (verified; a constant `$divide: [1, 0]` does fail at pipeline-optimization time).

**Q1. Why do we need `$expr`?**

**A.** Query operators compare fields to constants. `$expr` lets you use aggregation expressions: field-to-field comparisons, computed values and conditionals.

**Q2. `$cond` vs `$switch`?**

**A.** `$cond` is a two-way choice (can be nested); `$switch` reads better for three or more branches and supports `default`.

**Q3. Does `$expr` use indexes?**

**A.** Equality and range comparisons between a field and a constant can use indexes in recent versions, but field-to-field comparisons generally cannot. Check `explain()`.

**Q4. How do you make a conditional count?**

**A.** `{ $sum: { $cond: [ <test>, 1, 0 ] } }` inside `$group`. (`$sum` with `$cond` is the classic pivot trick.)

**Q5. How to default missing values?**

**A.** `{ $ifNull: ["$field", 0] }`.

## [66. Date and String Operators in Aggregation](../../mongodb-notes/05-aggregation/066-date-and-string-operators-in-aggregation.md)

**Q. Tricky interview question**

Order 1 has `placedAt = 2026-01-15T20:30:00Z`. What does `{ $dayOfMonth: "$placedAt" }` return, and what does it return with `timezone: "Asia/Kolkata"`?

**A.** Without a timezone it returns `15` (UTC). With `Asia/Kolkata` (UTC+05:30) the local time is `2026-01-16 02:00`, so it returns `16`. The stored value never changes — timezone only affects how the operator **reads** the instant. Also note that `$dayOfWeek` is 1-based with **Sunday = 1** (our test gave `5` = Thursday for 15 Jan 2026), unlike JavaScript's `getDay()` where Sunday = 0.

**Q1. How are dates stored in MongoDB and why does timezone matter in aggregation?**

**A.** As a 64-bit count of milliseconds since epoch (UTC). There is no timezone stored. Date operators default to UTC, so for local business days you pass `timezone: "Asia/Kolkata"` (Olson name or offset like `"+05:30"`); the Olson name handles DST correctly.

**Q2. `$dateToString` vs `$dateTrunc` for bucketing?**

**A.** `$dateToString` returns a string (good for labels/JSON). `$dateTrunc` (5.0+) returns a real Date rounded down to a unit (`day`, `week`, `month`, ...) with `binSize`, `timezone` and `startOfWeek` options — better for sorting, `$merge` into reports or time-series joins.

**Q3. Why prefer `$dateAdd`/`$dateDiff` over arithmetic on milliseconds?**

**A.** Months have different lengths and some timezones have DST, so "+30 days" or "+1 month" is not a fixed number of ms. These operators respect the unit and timezone. (`{$add: ["$date", 86400000]}` works for fixed durations but is easy to get wrong.)

**Q4. `$substr` vs `$substrBytes` vs `$substrCP`?**

**A.** `$substr` is deprecated alias of `$substrBytes` (counts UTF-8 bytes, can cut a Hindi/emoji character in half and error). `$substrCP` counts Unicode code points — the safe choice for text like "बेंगलुरु".

**Q5. Can a date/string expression use an index?**

**A.** Not when wrapped around the field (`$expr` with `$month`). Filter on the raw field with a range first (index-friendly), then compute. A `$project`/`$group` after the `$match` has no index concern.

## [67. Pipeline Performance Optimization](../../mongodb-notes/05-aggregation/067-pipeline-performance-optimization.md)

**Q. Tricky interview question**

You write `[ { $sort: { amount: -1 } }, { $match: { city: "Pune" } } ]`. Does MongoDB sort all 20,000 docs and then filter?

**A.** No. The optimizer **moves `$match` before `$sort`** (a filter does not depend on order), so only matching docs are sorted. `explain()` shows no separate `$match` stage — it was folded into the query layer. The same trick does not apply if the `$match` depends on a field created by an earlier `$project`/`$group`/`$addFields` — then it can only be pushed up to just after the stage that creates the field.

**Q1. Which stages can use indexes?**

**A.** Mainly a leading `$match` and `$sort` (and `$limit`/`$skip`/`$project` attached to them), `$geoNear`, `$text` inside `$match`, and `$lookup`'s foreign side. Once a transforming stage like `$group`, `$unwind` or `$addFields` runs, later stages work on in-memory/stream data.

**Q2. What is the 100 MB limit?**

**A.** Blocking stages (`$group`, `$sort`, `$bucket`...) have a memory budget per stage. When exceeded, with `allowDiskUse: true` (or server default on 6.0+) they spill to temporary files; otherwise the command errors. Spilling is slower than staying in RAM.

**Q3. What does `explain("executionStats")` tell you?**

**A.** The winning plan, and real counts: `totalKeysExamined`, `totalDocsExamined`, `nReturned`, `executionTimeMillis`. A healthy query has docsExamined close to nReturned; a `COLLSCAN` over a big collection is the red flag.

**Q4. How to speed up "count/sum" reports that run on every page load?**

**A.** Pre-aggregate: store running totals (Computed pattern), or write a nightly `$merge` into a summary collection (on-demand materialized view), and read that.

**Q5. `$project` early or late?**

**A.** Trimming fields early (when a stage like `$group` or `$lookup` follows) reduces data moved between stages. The optimizer also auto-detects needed fields (dependency analysis) so manual `$project` matters mostly before `$lookup` or when documents are huge.

## [68. Aggregation vs MapReduce](../../mongodb-notes/05-aggregation/068-aggregation-vs-mapreduce.md)

**Q. Tricky interview question**

If a key has only **one** emitted value, does MongoDB call `reduce` for it?

**A.** No. For a key with a single value the server skips `reduce` and uses that value directly as the result. That is exactly why `reduce` must return the **same shape** as the value passed to `emit` — otherwise keys with one value and keys with many values would have different output shapes. In the aggregation pipeline this problem doesn't exist: `$group` always runs its accumulators.

**Q1. Why was mapReduce deprecated?**

**A.** Aggregation covers its use cases with faster native operators, index use and optimizer rewrites. MapReduce's JS execution is slower, harder to maintain, and was the only feature needing server-side JS for ordinary analytics. Deprecated in 5.0; use `$group`/`$merge`.

**Q2. How do you replace `out: "collection"`?**

**A.** End the pipeline with `$merge` (insert/update/replace into an existing or new collection, even on sharded ones) or `$out` (replaces the entire target collection atomically).

**Q3. Difference between `$out` and `$merge`?**

**A.** `$out` overwrites the whole target collection. `$merge` upserts per document with `whenMatched`/`whenNotMatched` policies and can write into the same database/collection incrementally (e.g. daily rollups).

**Q4. Can aggregation do everything mapReduce did?**

**A.** Yes: `$group` for per-key fold, `$bucket`/`$bucketAuto`, `$unwind`+`$group` for "emit many per doc" patterns, `$accumulator` for custom folds, `$function` for custom expressions.

**Q5. Does an aggregation also have the 16 MB result limit?**

**A.** A single output *document* is limited to 16 MB (e.g., `$push` into one huge array fails), but the cursor returns any number of documents. `$merge`/`$out` write results without client transfer.
