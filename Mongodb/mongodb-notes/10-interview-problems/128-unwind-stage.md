# 128. $unwind Stage

## Concept

Unwind turns each array element into a row, changing cardinality.

## Interview practice

Use { $unwind: { path: "$items", preserveNullAndEmptyArrays: true } } and compare arrays with two values, empty arrays and missing fields.

[Reference](https://www.mongodb.com/docs/manual/reference/mql/aggregation-stages/)
