# 336. Parallel Tool Execution

Run independent read-only lookups concurrently with a limit. Allocate timeouts and define partial success.

## Interview practice

Test that one timeout does not discard completed evidence.

[Related lessons](../../16-caching/)

## Runnable Python example

This offline example preserves a completed lookup when its peer times out.

```python
import asyncio


async def lookup(value: str, delay: float) -> str:
    await asyncio.sleep(delay)
    return value


async def main() -> None:
    results = await asyncio.gather(
        asyncio.wait_for(lookup("rule-42", 0), timeout=1),
        asyncio.wait_for(lookup("rule-19", 2), timeout=0.01),
        return_exceptions=True,
    )
    assert results[0] == "rule-42"
    assert isinstance(results[1], TimeoutError)


asyncio.run(main())
```
