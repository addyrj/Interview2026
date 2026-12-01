# Python asyncio practice

Use the linked exercises to practise scheduling, cancellation, and bounded concurrency. Prefer controlled delays or events in tests. Check returned values, raised exceptions, and whether spawned tasks have settled.

हिंदी में · हर async exercise में देखें कि timeout, error और cancellation के बाद tasks कैसे साफ़ होते हैं।

## Scheduling and concurrency limits

Draw the task timeline. Explain the difference between awaiting each coroutine in sequence and starting work concurrently before joining it.

- [201 · Run coroutines sequentially](../07-async-challenges/201-run-coroutines-sequentially.md)
- [202 · Run coroutines in parallel](../07-async-challenges/202-run-coroutines-in-parallel.md)
- [203 · Limit concurrent coroutines (Semaphore)](../07-async-challenges/203-limit-concurrent-coroutines-semaphore.md)

## Retries, timeouts, cancellation, and errors

Distinguish a failed operation from a cancelled task. Identify who owns cleanup and compare TaskGroup failure handling with gather.

- [204 · Retry a failed coroutine](../07-async-challenges/204-retry-a-failed-coroutine.md)
- [205 · Timeout a coroutine](../07-async-challenges/205-timeout-a-coroutine.md)
- [206 · Cancel a task](../07-async-challenges/206-cancel-a-task.md)
- [207 · Chain async operations](../07-async-challenges/207-chain-async-operations.md)
- [208 · Handle multiple async errors (gather / TaskGroup)](../07-async-challenges/208-handle-multiple-async-errors-gather-taskgroup.md)

## Async composition and timing

Write down which operations depend on previous results, which can overlap, and which outstanding tasks need cancellation when the result is decided.

- [209 · Async reduce](../07-async-challenges/209-async-reduce.md)
- [210 · Async map with limit](../07-async-challenges/210-async-map-with-limit.md)
- [211 · Waterfall async execution](../07-async-challenges/211-waterfall-async-execution.md)
- [212 · Race with fallback](../07-async-challenges/212-race-with-fallback.md)
- [213 · Polling with async/await](../07-async-challenges/213-polling-with-async-await.md)
- [214 · Debounce an async function](../07-async-challenges/214-debounce-an-async-function.md)

## Sharing work and applying backpressure

Measure active work and queue size separately. Check that each successful queue get has exactly one task_done, including handled failures.

- [215 · Memoize an async function](../07-async-challenges/215-memoize-an-async-function.md)
- [216 · Producer-consumer with asyncio.Queue](../07-async-challenges/216-producer-consumer-with-asyncio-queue.md)
- [217 · Batch API calls](../07-async-challenges/217-batch-api-calls.md)
- [218 · Cache API responses](../07-async-challenges/218-cache-api-responses.md)

## Network cancellation and streaming

Test that connection and stream cleanup runs when the consumer stops early. Check memory with an input larger than the chunk size.

- [219 · Cancel an in-flight HTTP request](../07-async-challenges/219-cancel-an-in-flight-http-request.md)
- [220 · Stream large data with async generators](../07-async-challenges/220-stream-large-data-with-async-generators.md)

## Rebuild the fundamentals

For gather, race, all-settled, first success, and worker pool exercises, write down the result and failure contract before starting.

- [091 · Implement asyncio.gather](../02-implement-build/091-implement-asyncio-gather.md)
- [092 · Implement race (first completed)](../02-implement-build/092-implement-race-first-completed.md)
- [093 · Implement all-settled](../02-implement-build/093-implement-all-settled.md)
- [094 · Implement any (first success)](../02-implement-build/094-implement-any-first-success.md)
- [095 · Implement async worker pool](../02-implement-build/095-implement-async-worker-pool.md)
