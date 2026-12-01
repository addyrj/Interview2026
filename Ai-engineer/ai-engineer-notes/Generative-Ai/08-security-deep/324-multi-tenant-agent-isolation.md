# 324. Multi-tenant Agent Isolation

Enforce tenant isolation across storage, queues, traces, caches and tool credentials.

## Interview practice

Run equal thread IDs under two tenants and confirm they cannot read each other's results.

[Related lessons](../../17-guardrails/) · [Reference](https://genai.owasp.org/llm-top-10/)

## Runnable Python example

Use the tenant from authenticated context, with an opaque run ID as the second key.

```python
runs = {("tenant-a", "run-1"): "private result"}


def read_run(authenticated_tenant: str, run_id: str) -> str | None:
    return runs.get((authenticated_tenant, run_id))


assert read_run("tenant-a", "run-1") == "private result"
assert read_run("tenant-b", "run-1") is None
```
