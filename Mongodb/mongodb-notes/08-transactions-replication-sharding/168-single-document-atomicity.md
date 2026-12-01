# 168. Single Document Atomicity

## Concept

A single-document write is atomic. Conditions in the update can enforce a state transition without an extra read.

## Interview practice

Use a stock predicate and decrement in one update. Treat zero matched rows as the expected insufficient-stock outcome.

[Reference](https://www.mongodb.com/docs/manual/core/transactions/)

## Conditional update exercise

Given a fixture inventory collection with one `demo-item` record and an integer `available` field, run this statement against a disposable database. With an initial quantity of one, two attempts should yield one matched write in total.

```javascript
const result = db.inventory.updateOne(
  { _id: "demo-item", available: { $gte: 1 } },
  { $inc: { available: -1 } },
);
print(result.matchedCount);
```

The filter and update operate on one document. If reserving stock must also create a separate reservation record, use a transaction or redesign the storage model around that invariant.
