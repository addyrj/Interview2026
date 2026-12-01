# 258. Tool Call Order Evaluation

Evaluate tool order with dependency constraints. Exact sequences are useful only when the order itself matters.

## Interview practice

Require authorization before retrieving private account information and allow independent lookups in either order.

[Related lessons](../../14-evaluation/)

## Runnable Python example

Check ordering at the boundary where a private resource would be used.

```python
def respects_authorization(events: list[str]) -> bool:
    authorized = False
    for event in events:
        if event == "authorization_granted":
            authorized = True
        elif event == "authorization_revoked":
            authorized = False
        elif event == "private_lookup" and not authorized:
            return False
    return True


assert respects_authorization(["authorization_granted", "private_lookup"])
assert not respects_authorization(["private_lookup", "authorization_granted"])
assert not respects_authorization(
    ["authorization_granted", "authorization_revoked", "private_lookup"]
)
```
