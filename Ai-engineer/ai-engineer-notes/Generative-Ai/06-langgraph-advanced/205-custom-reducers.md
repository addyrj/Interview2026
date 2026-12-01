# 205. Custom Reducers

A custom reducer should encode the domain merge contract and handle parallel updates predictably.

## Interview practice

Merge evidence by stable ID and test collisions, duplicates and empty updates.

[Related lessons](../../11-langgraph/) · [Reference](https://docs.langchain.com/oss/python/langgraph/graph-api)

## Runnable Python example

Use a merge rule with deterministic conflict behavior. The fixture rejects different values for the same evidence ID.

```python
def merge_evidence(
    left: dict[str, str], right: dict[str, str]
) -> dict[str, str]:
    for key in left.keys() & right.keys():
        if left[key] != right[key]:
            raise ValueError(f"conflicting evidence: {key}")
    return left | right


assert merge_evidence({"a": "rule"}, {"b": "source"}) == {
    "a": "rule",
    "b": "source",
}
assert merge_evidence({"a": "rule"}, {"a": "rule"}) == {"a": "rule"}
try:
    merge_evidence({"a": "rule"}, {"a": "different"})
except ValueError:
    pass
else:
    raise AssertionError("conflicting evidence must fail")
```
