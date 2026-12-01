# 50 Python interview questions to revise first

This shortlist balances language behavior, implementation, async and backend work, performance, and DSA. For a mock interview, pick one question from each group and explain your reasoning aloud before checking the solution.

हिंदी में · हर group से एक सवाल चुनकर solution देखे बिना अपना तरीका समझाएँ।

## Language behavior

Predict the result before comparing with the linked explanation. Pay particular attention to aliases, scope, and evaluation order.

- [001 · Mutable default argument output](../01-output-questions/001-mutable-default-argument-output.md)
- [002 · Late binding closure in loop output](../01-output-questions/002-late-binding-closure-in-loop-output.md)
- [003 · is vs == output](../01-output-questions/003-is-vs-equals-output.md)
- [005 · List multiplication aliasing ([[0]]*3) output](../01-output-questions/005-list-multiplication-aliasing-output.md)
- [006 · Shallow copy vs deepcopy output](../01-output-questions/006-shallow-copy-vs-deepcopy-output.md)
- [010 · sorted() vs list.sort() return value output](../01-output-questions/010-sorted-vs-list-sort-return-value-output.md)
- [012 · Dict keys 1, 1.0, True collision output](../01-output-questions/012-dict-keys-1-1.0-true-collision-output.md)
- [016 · Short-circuit and/or return values output](../01-output-questions/016-short-circuit-and-or-return-values-output.md)
- [025 · Generator exhaustion output](../01-output-questions/025-generator-exhaustion-output.md)
- [032 · Diamond problem MRO output](../01-output-questions/032-diamond-problem-mro-output.md)
- [038 · Decorator stacking order output](../01-output-questions/038-decorator-stacking-order-output.md)
- [042 · try/except/else/finally order output](../01-output-questions/042-try-except-else-finally-order-output.md)

## Implementation

Start from a blank file. State what happens for empty input and justify the work done in the worst case.

- [055 · Remove duplicates from list (keep order)](../02-implement-build/055-remove-duplicates-from-list-keep-order.md)
- [059 · Deep flatten a list](../02-implement-build/059-deep-flatten-a-list.md)
- [064 · Group list by key](../02-implement-build/064-group-list-by-key.md)
- [072 · Deep merge two dicts](../02-implement-build/072-deep-merge-two-dicts.md)
- [083 · Implement memoize decorator](../02-implement-build/083-implement-memoize-decorator.md)
- [089 · Implement retry decorator with backoff](../02-implement-build/089-implement-retry-decorator-with-backoff.md)
- [099 · Implement LRU cache](../02-implement-build/099-implement-lru-cache.md)
- [103 · Implement binary search](../02-implement-build/103-implement-binary-search.md)
- [106 · Implement merge sort](../02-implement-build/106-implement-merge-sort.md)
- [119 · Implement a context manager class](../02-implement-build/119-implement-a-context-manager-class.md)

## Async and backend

Explain what happens on validation failure, timeout, cancellation, and shutdown. Trace who owns each resource.

- [202 · Run coroutines in parallel](../07-async-challenges/202-run-coroutines-in-parallel.md)
- [203 · Limit concurrent coroutines (Semaphore)](../07-async-challenges/203-limit-concurrent-coroutines-semaphore.md)
- [205 · Timeout a coroutine](../07-async-challenges/205-timeout-a-coroutine.md)
- [206 · Cancel a task](../07-async-challenges/206-cancel-a-task.md)
- [208 · Handle multiple async errors (gather / TaskGroup)](../07-async-challenges/208-handle-multiple-async-errors-gather-taskgroup.md)
- [216 · Producer-consumer with asyncio.Queue](../07-async-challenges/216-producer-consumer-with-asyncio-queue.md)
- [220 · Stream large data with async generators](../07-async-challenges/220-stream-large-data-with-async-generators.md)
- [221 · Build CRUD endpoints](../08-fastapi-web-questions/221-build-crud-endpoints.md)
- [222 · Dependency injection example](../08-fastapi-web-questions/222-dependency-injection-example.md)
- [223 · Pydantic validation example](../08-fastapi-web-questions/223-pydantic-validation-example.md)

## Python design and performance

Give one concrete use case and one trade-off. Compare data-structure or concurrency choices against a representative workload.

- [246 · dataclasses — 5 examples](../09-pythonic-features/246-dataclasses-5-examples.md)
- [247 · typing: Protocol, TypedDict, Literal](../09-pythonic-features/247-typing-protocol-typeddict-literal.md)
- [253 · contextlib — 3 examples](../09-pythonic-features/253-contextlib-3-examples.md)
- [264 · Strategy pattern](../10-design-patterns/264-strategy-pattern.md)
- [276 · Measure function performance (timeit)](../11-performance/276-measure-function-performance-timeit.md)
- [279 · Generators vs lists](../11-performance/279-generators-vs-lists.md)
- [281 · list vs deque vs set lookups](../11-performance/281-list-vs-deque-vs-set-lookups.md)
- [298 · The GIL](../12-interview-classics/298-the-gil.md)
- [299 · Threading vs multiprocessing vs asyncio](../12-interview-classics/299-threading-vs-multiprocessing-vs-asyncio.md)
- [304 · Pass by object reference](../12-interview-classics/304-pass-by-object-reference.md)

## DSA patterns

For each problem, give a simple baseline, an improved solution, an invariant, and time and space complexity.

- [D001 · Two Sum](../13-dsa-problems/01-arrays-strings/D001-two-sum.md)
- [D006 · Merge Intervals](../13-dsa-problems/01-arrays-strings/D006-merge-intervals.md)
- [D025 · Longest Substring Without Repeating Characters](../13-dsa-problems/03-sliding-window/D025-longest-substring-without-repeating-characters.md)
- [D032 · Reverse Linked List](../13-dsa-problems/04-linked-list/D032-reverse-linked-list.md)
- [D042 · Valid Parentheses](../13-dsa-problems/05-stack-queue/D042-valid-parentheses.md)
- [D058 · Binary Tree Level Order Traversal](../13-dsa-problems/06-trees/D058-binary-tree-level-order-traversal.md)
- [D066 · Course Schedule (topological sort)](../13-dsa-problems/07-graphs/D066-course-schedule-topological-sort.md)
- [D074 · Coin Change](../13-dsa-problems/08-dynamic-programming/D074-coin-change.md)
