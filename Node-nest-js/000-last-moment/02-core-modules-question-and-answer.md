# Core Modules Q&A

## Important scenario Q&A

**Q. A file export grows memory with a slow client. Which stream behavior should change?**

**A.** Respect backpressure with pipeline or pause writes until the consumer can accept more. Test a throttled client and verify bounded memory.

## [31. fs Module — File System](../02-core-modules/31-fs-module-file-system.md)

**Q1. What's the difference between `fs.readFile`, `fs.readFileSync`, and `fs.promises.readFile`?**

**A.** `fs.readFileSync` is synchronous — blocks the entire event loop until the read completes, returning the data directly (or throwing on error). `fs.readFile` is callback-based async — doesn't block, but requires a callback `(err, data) => {}`. `fs.promises.readFile` (or `require('fs/promises')`) is Promise-based async — doesn't block, returns a Promise usable with `.then()`/`await`, generally preferred in modern code for cleaner error handling via try/catch.

**Q2. Why is using `fs.readFileSync` dangerous in a web server?**

**A.** Because Node.js is single-threaded for JS execution — any synchronous, blocking operation (including sync file I/O) freezes the ENTIRE process, meaning no other incoming HTTP requests can be processed until that one disk read finishes. In a server handling many concurrent users, this creates severe throughput bottlenecks and latency spikes. Sync methods are acceptable only in startup/one-time scripts where nothing else needs to run concurrently (e.g., CLI tools, build scripts).

**Q3. How do you check if a file exists without reading its content?**

**A.** Use `fs.access(path)` (throws if inaccessible/doesn't exist, resolves if it does) or `fs.stat(path)` (throws `ENOENT` if missing, otherwise returns metadata). Avoid the deprecated pattern of `fs.exists()` (removed due to race conditions — checking existence then acting on it separately is inherently racy; better to just attempt the operation and handle the `ENOENT` error if it fails, a pattern sometimes called "ask forgiveness, not permission").

**Q4. What does `{ recursive: true }` do in `fs.mkdir()`?**

**A.** It makes `fs.mkdir()` create ALL missing parent directories in the path, not just the final one, AND doesn't throw an error if the directory already exists (unlike the default behavior, which throws `ENOENT` if parents are missing, or `EEXIST` if the target already exists). This makes `fs.mkdir(path, { recursive: true })` idempotent and safe to call unconditionally, a very common production pattern ("ensure this directory exists" without needing a separate existence check first).

**Q5. How would you safely process a very large file without loading it entirely into memory using `fs`?**

**A.** Don't use `fs.readFile`/`readFileSync` (they load the WHOLE file into RAM). Instead use `fs.createReadStream(path)`, which reads the file in small chunks (default 64KB), emitting `'data'` events per chunk — memory usage stays constant regardless of file size. Pair with `.pipe()` or the `stream.pipeline()` utility to process/transform/write the data chunk by chunk (covered in depth in the Streams topic).

**Q. Tricky interview question**

```javascript
const fs = require('fs');

fs.writeFile('./a.txt', 'first', () => {
  console.log('write 1 done');
});
fs.writeFile('./a.txt', 'second', () => {
  console.log('write 2 done');
});

// What does a.txt contain after both callbacks fire?
```

**A.** The final content is **unpredictable** — it could be `"first"` OR `"second"` depending on which async write operation's underlying OS call completes LAST, since both `writeFile` calls target the SAME file concurrently with no ordering guarantee between them (Node dispatches both to the libuv thread pool, and their completion order is not fixed by call order). This is why concurrent, unsynchronized writes to the same file are dangerous — in production code needing ordered writes, use a single sequential write (`await` each one before starting the next) or `fs.createWriteStream()` with proper queuing, or append operations where ordering matters less.

## [32. fs.readFile vs fs.readFileSync](../02-core-modules/32-fs.readfile-vs-fs.readfilesync.md)

**Q1. When is it actually acceptable to use `fs.readFileSync`?**

**A.** At application STARTUP, before the server starts accepting any traffic (e.g., loading a config file, SSL certificate, or static lookup table that must exist for the app to even begin). At this point, nothing else is competing for the main thread, so blocking briefly has zero practical cost. It's also fine in short-lived CLI scripts/build tools that don't need to serve concurrent requests. It should almost NEVER be used inside a request handler of a running server.

**Q2. What mechanism allows `fs.readFile` to be non-blocking if JavaScript itself is single-threaded?**

**A.** Node.js uses **libuv**, a C library that maintains a small thread pool (default size 4, configurable via `UV_THREADPOOL_SIZE`) separate from the main JS thread. File system operations (along with some crypto and DNS operations) are offloaded to this thread pool. The main JS thread stays free to run other JS code, and once a thread pool worker finishes the file read, it notifies the main thread's event loop to run your callback — giving the ILLUSION of true concurrency even though JS itself only ever executes on one thread at a time.

**Q3. What happens if you call `fs.readFileSync` on a non-existent file vs. `fs.readFile`?**

**A.** `fs.readFileSync` THROWS a synchronous exception immediately — you must wrap it in `try/catch` or it crashes the process (`uncaughtException`). `fs.readFile`'s callback receives an `err` object as its first argument instead of throwing — you check `if (err) { ... }` inside the callback. The Promise-based `fs.promises.readFile` REJECTS the Promise, catchable via `.catch()` or `try/catch` with `await`. All three ultimately report the same underlying error (`ENOENT`), just through different error-propagation mechanisms matching their calling convention.

**Q4. Does `fs.readFileSync` ever make sense for performance reasons over `fs.readFile`?**

**A.** For a single, one-off operation in isolation with nothing else running concurrently, the raw disk I/O time is roughly the same either way — sync isn't inherently "slower" at reading the actual bytes. The performance DIFFERENCE only matters in context: if other work (other requests, timers) needs to run DURING that read, sync blocks it all while async doesn't. So "performance" here is really about SYSTEM THROUGHPUT and responsiveness under concurrent load, not the raw speed of one isolated read.

**Q5. How would you read multiple files in parallel efficiently?**

**A.** Use `Promise.all()` with `fs.promises.readFile()` calls: `const [a, b, c] = await Promise.all([fs.promises.readFile('a.txt'), fs.promises.readFile('b.txt'), fs.promises.readFile('c.txt')]);`. This dispatches all three reads to the thread pool CONCURRENTLY rather than sequentially (which `await`-ing each one individually in a loop would do), significantly reducing total wait time when reading many independent files. Sync methods have no equivalent — they're inherently sequential, one at a time, each fully blocking before the next starts.

**Q. Tricky interview question**

```javascript
const fs = require('fs');

console.log('1');
fs.readFile(__filename, () => console.log('2')); // reading THIS file itself
console.log('3');
setTimeout(() => console.log('4'), 0);
console.log('5');
```

**A.** Output is **`1`, `3`, `5`, `2`, `4`** (the order of `2` and `4` can occasionally vary slightly depending on system timing, but `2` typically comes before `4` for a tiny file since file I/O via the thread pool can resolve faster than even a 0ms timer in some cases — though this isn't strictly guaranteed). The key insight: all SYNCHRONOUS code (`1`, `3`, `5`) runs first, in order, before the event loop even considers any pending callbacks. `fs.readFile`'s callback is a POLL-phase callback, `setTimeout`'s is a TIMERS-phase callback — both are async and queued, but which one the engine happens to be ready to fire first depends on how long the actual file read takes vs. the timer delay. This demonstrates that async callback ordering between DIFFERENT types of operations is not always deterministic, unlike `process.nextTick` vs Promises which have strict ordering.

## [33. fs.writeFile + fs.appendFile](../02-core-modules/33-fs.writefile-and-fs.appendfile.md)

**Q1. What's the actual difference at the OS/syscall level between `writeFile` and `appendFile`?**

**A.** Both ultimately call the same underlying file-open syscall but with different default `flag` values. `writeFile` defaults to `'w'` (open for writing, truncate existing content to zero length first). `appendFile` defaults to `'a'` (open for writing, position the cursor at the END of existing content, never truncate). Both create the file if it doesn't already exist. You can override either's default flag explicitly to get the other's behavior, proving they're variations of the same core operation.

**Q2. Is `fs.writeFile` atomic — i.e., if the process crashes mid-write, is the file guaranteed to be either fully old or fully new content?**

**A.** No — `writeFile` is NOT atomic by itself. If the process crashes partway through writing, the file can be left in a TRUNCATED, PARTIALLY-WRITTEN state (old content wiped, new content incomplete). For true atomicity, write to a temporary file first, then use `fs.rename()` to move it into the final location — rename operations are atomic on virtually all filesystems (the OS swaps the file reference instantly, no partial-state window).

**Q3. Why is calling `fs.appendFileSync` repeatedly in a loop considered bad practice for high-volume logging?**

**A.** Each call to `appendFileSync`/`appendFile` independently opens a file descriptor, performs the write, and closes the descriptor — this open/close overhead is cheap for occasional calls but adds up significantly under high-frequency logging (thousands of log lines per second). A persistent `fs.createWriteStream(path, { flags: 'a' })`, opened ONCE and reused across many `.write()` calls, avoids this repeated overhead and also internally batches/buffers writes more efficiently.

**Q4. What does the `'wx'` flag do, and when would you use it?**

**A.** `'wx'` means "write, but FAIL if the file already exists" (as opposed to plain `'w'` which silently truncates/overwrites). It's useful for preventing accidental double-writes or race conditions — e.g., creating a lock file, or ensuring you don't silently clobber an existing user-uploaded file with the same name. The write throws an `EEXIST` error instead of proceeding, forcing the calling code to explicitly handle the "already exists" case.

**Q5. How would you safely write JSON data to a file, ensuring valid JSON even if the write is interrupted?**

**A.** Serialize the FULL object to a string first (`JSON.stringify(data, null, 2)`), write it entirely to a TEMPORARY file path, then atomically `fs.rename()` the temp file to the final target path. This guarantees that the final file either contains the complete, valid old JSON or the complete, valid new JSON — never a half-written, syntactically broken JSON file, which could happen if you wrote directly to the target path and the process crashed mid-write.

**Q. Tricky interview question**

```javascript
const fs = require('fs');

fs.writeFileSync('./data.txt', 'A');
fs.writeFileSync('./data.txt', 'B', { flag: 'a' });
console.log(fs.readFileSync('./data.txt', 'utf8')); // ?
```

**A.** Prints **`"AB"`**. Even though we're calling `writeFileSync` (not `appendFile`) the SECOND time, the explicit `{ flag: 'a' }` option OVERRIDES the function's default behavior and forces append mode instead of truncate mode. This shows that `writeFile`/`writeFileSync` and `appendFile`/`appendFileSync` are actually the SAME underlying operation with just different DEFAULT flags (`'w'` vs `'a'`) — you can make `writeFile` behave like append (or vice versa, making `appendFile` truncate with `{ flag: 'w' }`) by explicitly overriding the `flag` option. Many engineers assume these are fundamentally different APIs when they're really just different default configurations of the same syscall-level operation.

## [34. fs.mkdir + fs.rmdir + fs.unlink](../02-core-modules/34-fs.mkdir-and-fs.rmdir-and-fs.unlink.md)

**Q1. What's the difference between `fs.rmdir` and `fs.unlink`?**

**A.** `fs.rmdir()` removes a DIRECTORY (and by default, only if it's EMPTY — pass `{ recursive: true }` or use `fs.rm` to delete non-empty ones). `fs.unlink()` removes a single FILE — it cannot remove directories at all, throwing `EISDIR` if you try. They operate on fundamentally different filesystem entry types and are not interchangeable.

**Q2. What does `fs.rm()` offer over the older `fs.rmdir()`/`fs.unlink()`?**

**A.** `fs.rm()` (added Node 14.14+) is a UNIFIED delete API that works for both files and directories in one call, with a `recursive` option for deleting directory trees (like Unix `rm -rf`) and a `force` option that suppresses errors if the target doesn't exist at all (useful for idempotent cleanup code that shouldn't fail just because something was already removed). It's now the recommended modern replacement, with `rmdir`/`unlink` still available for more fine-grained, type-specific control.

**Q3. Why does `fs.mkdir({ recursive: true })` matter for both error prevention AND idempotency?**

**A.** Two separate problems it solves at once: (1) without it, creating `./a/b/c` fails with `ENOENT` if `a` or `a/b` don't already exist — `recursive: true` creates ALL missing intermediate directories automatically. (2) Without it, calling `mkdir` on an ALREADY-EXISTING directory throws `EEXIST` — `recursive: true` makes this a silent no-op instead, letting you call "ensure this directory exists" unconditionally without a separate existence check.

**Q4. How would you safely delete an entire temporary job folder after processing, even if an error occurred mid-job?**

**A.** Wrap the processing logic in `try/catch/finally`, and put the cleanup call (`fs.rm(workDir, { recursive: true, force: true })`) in the `finally` block — this guarantees cleanup runs whether the job succeeded or threw an error, preventing orphaned temp folders from accumulating on disk over time regardless of failure paths.

**Q5. What error code would you check to distinguish "directory not empty" from "directory doesn't exist" when calling `fs.rmdir`?**

**A.** `ENOTEMPTY` means the directory exists but still contains files/subdirectories (can't remove without `recursive: true`/`fs.rm`). `ENOENT` means the path doesn't exist at all. Checking `err.code` lets you branch logic appropriately — e.g., treating "already gone" (`ENOENT`) as a successful no-op in idempotent cleanup code, while treating `ENOTEMPTY` as a real problem requiring recursive deletion or manual intervention.

**Q. Tricky interview question**

```javascript
const fs = require('fs/promises');

async function run() {
  await fs.mkdir('./test-dir');
  await fs.mkdir('./test-dir'); // called again, same path
}
run().catch(err => console.log(err.code));
```

**A.** Prints **`"EEXIST"`**. The SECOND `fs.mkdir('./test-dir')` call fails because the directory already exists and `{ recursive: true }` was NOT passed — without it, `mkdir` is strict and throws if the target already exists. This is a common gotcha: many engineers assume `mkdir` is naturally idempotent (safe to call repeatedly), but it's only idempotent when `{ recursive: true }` is explicitly passed — that option changes BOTH behaviors (creating missing parents AND silently succeeding if the final directory already exists).

## [35. fs.watch — File Watcher](../02-core-modules/35-fs.watch-file-watcher.md)

**Q1. Why is `fs.watch` considered unreliable across different operating systems?**

**A.** `fs.watch` is a thin wrapper around EACH OS's native file-notification mechanism — inotify (Linux), FSEvents (macOS), ReadDirectoryChangesW (Windows) — and these systems have different capabilities and quirks. For example, recursive directory watching (`{ recursive: true }`) works on macOS and Windows but is NOT reliably supported on Linux. Event firing frequency and whether the `filename` argument is populated also vary by platform. This inconsistency is why most production tooling uses the `chokidar` package, which normalizes these differences into one predictable API.

**Q2. What's the difference between `fs.watch` and `fs.watchFile`?**

**A.** `fs.watch` uses OS-native file-system events (fast, low overhead, but platform-inconsistent). `fs.watchFile` uses POLLING — it periodically checks the file's stats (`stat`) at a configurable interval and compares timestamps to detect changes. Polling is slower to detect changes and uses more CPU over time, but is more PREDICTABLE and consistent across platforms/network filesystems (NFS) where native OS events sometimes don't fire reliably. Choose `watchFile` when consistency matters more than speed, or on network drives where `fs.watch` may silently fail to detect changes.

**Q3. Why should you always debounce `fs.watch` callbacks in production code?**

**A.** A single logical file save can trigger MULTIPLE raw filesystem events (truncate+write, metadata update, or editor-specific save-via-temp-file-then-rename patterns), causing the callback to fire 2-3+ times for what the user considers "one save." Debouncing (delaying the actual reaction by a short window and collapsing repeated triggers within that window into one execution) avoids redundant, expensive work like re-parsing a config file or restarting a process multiple times unnecessarily.

**Q4. How do you properly clean up an `fs.watch` watcher?**

**A.** Keep a reference to the `FSWatcher` instance returned by `fs.watch()`, and call `.close()` on it once you no longer need to watch (e.g., in a shutdown handler, or when a temporary watch's purpose is fulfilled). An unclosed watcher holds an open OS-level file handle/descriptor and can prevent the Node process from exiting naturally, since active watchers count as "pending work" keeping the event loop alive.

**Q5. When would you prefer the `chokidar` npm package over raw `fs.watch`?**

**A.** Whenever you need: reliable recursive directory watching across ALL platforms (not just macOS/Windows), built-in debouncing/stability thresholds (waiting for a file to "settle" before firing, useful for large file writes), ignoring patterns (e.g., skip `node_modules`, `.git`), and consistent behavior regardless of the underlying OS's native quirks. Essentially any production-grade file-watching feature (dev server hot-reload, build tools, sync utilities) should use `chokidar` rather than relying on `fs.watch` directly.

**Q. Tricky interview question**

```javascript
const fs = require('fs');
fs.writeFileSync('./watched.txt', 'initial');

const watcher = fs.watch('./watched.txt', (eventType, filename) => {
  console.log(eventType, filename);
});

fs.writeFileSync('./watched.txt', 'updated'); // one logical "save"
// How many times might the callback fire, and why?
```

**A.** It can fire **more than once** (commonly twice) for what looks like a single logical write. This is because many editors/OS filesystem layers perform a write as multiple discrete operations under the hood (e.g., truncate + write content, or write to a temp file + rename), and each discrete operation can independently trigger a filesystem-level notification. `fs.watch`'s event granularity is tied to low-level OS events, not to the application-level concept of "one save" — which is exactly why production code DEBOUNCES the callback (waits a short delay, collapsing bursts of events into a single reaction) rather than reacting to every raw fire immediately.

## [36. fs Promises API](../02-core-modules/36-fs-promises-api.md)

**Q1. Is `fs.promises` faster than the callback-based `fs` API?**

**A.** No — they're both built on the EXACT same underlying libuv thread-pool mechanism for non-blocking I/O. `fs.promises` is purely a different ERGONOMIC layer (returns Promises instead of accepting callbacks) over identical performance characteristics. The benefit is code READABILITY and error-handling consistency (via `try/catch` and `async/await`), not raw speed.

**Q2. How do you import the Promise-based fs API?**

**A.** Two equivalent ways: `const fs = require('fs/promises')` (dedicated submodule path, cleanest, recommended for new code) or `const fs = require('fs').promises` (accessing the `.promises` property on the main `fs` module, older but still fully supported). Both give access to the same set of Promise-returning methods.

**Q3. Why would you use `Promise.all()` with `fs.promises` methods instead of sequential `await` calls?**

**A.** When multiple file operations are INDEPENDENT of each other (don't need each other's results to proceed), awaiting them one-by-one in sequence wastes time — each `await` fully blocks before the next operation even starts, even though they could run concurrently. `Promise.all([op1, op2, op3])` dispatches all three to the thread pool AT ONCE, and the total wait time becomes roughly the duration of the SLOWEST operation rather than the SUM of all operations — a significant performance improvement for I/O-heavy code.

**Q4. How does error handling differ between callback-based `fs.readFile` and `fs.promises.readFile`?**

**A.** Callback-based: errors arrive as the FIRST argument to the callback (`(err, data) => {...}`), requiring an explicit `if (err) { ... }` check in every single callback. Promise-based: errors REJECT the returned Promise, which either triggers a surrounding `try/catch` block (with `await`) or a chained `.catch()` handler — this integrates naturally with standard JavaScript error-handling patterns and allows ONE `try/catch` to cover MULTIPLE sequential operations instead of needing a separate check at every nested callback level.

**Q5. Can you still access the original callback-based API if you've imported `fs/promises`?**

**A.** Not from the SAME import — `require('fs/promises')` only exposes the Promise-based methods. To use BOTH styles in the same file, you'd need two separate requires: `const fs = require('fs')` (callback/sync methods) and `const fsPromises = require('fs/promises')` (Promise methods), using whichever variable matches the style you need in context. Mixing both unnecessarily in the same logical operation is discouraged (see Common Mistakes above) for code clarity.

**Q. Tricky interview question**

```javascript
const fs = require('fs/promises');

async function run() {
  try {
    await fs.readFile('./does-not-exist.txt', 'utf8');
  } catch (err) {
    console.log('Caught:', err.code);
  }
  console.log('Continuing after error...');
}
run();
```

**A.** Prints **`"Caught: ENOENT"`** then **`"Continuing after error..."`**. Unlike the callback API (where an error is just the first argument to the callback and doesn't stop execution automatically), a rejected Promise from `await` THROWS inside the `async function` — meaning it's caught by a surrounding `try/catch` just like a synchronous error would be, and execution continues normally AFTER the catch block, rather than crashing the whole process. This demonstrates why Promise-based fs is often preferred: error handling unifies with standard JS `try/catch` semantics instead of a separate callback-first-argument convention.

## [37. path Module — Complete Guide](../02-core-modules/37-path-module-complete-guide.md)

**Q1. What's the key difference between `path.join()` and `path.resolve()`?**

**A.** `path.join()` concatenates path segments using the correct separator and normalizes the result, but does NOT guarantee an absolute path — if all inputs are relative, the result is relative. `path.resolve()` ALWAYS returns an absolute path — it processes segments from right to left, stopping as soon as an absolute segment is found, or falling back to `process.cwd()` if none of the segments are absolute. Use `join` for building a path from known pieces; use `resolve` when you specifically need a guaranteed absolute path.

**Q2. How does `path` help prevent path traversal security vulnerabilities?**

**A.** `path.basename(userInput)` strips any directory components (including `../` sequences) from user-supplied input, leaving just the final filename segment — this prevents a malicious filename like `../../etc/passwd` from navigating outside an intended directory. Additionally, resolving both the intended base directory and the final constructed path with `path.resolve()` and checking that the final path still `.startsWith()` the base directory provides a second layer of defense against more creative traversal attempts.

**Q3. What does `path.parse()` return, and when is it more useful than `basename`/`dirname`/`extname` individually?**

**A.** `path.parse(p)` returns an object `{ root, dir, base, ext, name }` containing ALL the decomposed pieces of a path in one call. It's more efficient and readable than calling `basename`, `dirname`, and `extname` separately when you need multiple pieces at once — e.g., renaming a file while keeping its directory: `path.join(parsed.dir, 'new-name' + parsed.ext)`.

**Q4. Why does Node provide `path.sep` and `path.win32`/`path.posix` namespaces?**

**A.** `path.sep` gives the CURRENT platform's separator character (`/` on POSIX systems, `\` on Windows) — useful when you need the raw separator rather than using `join`/`resolve`. `path.win32` and `path.posix` give explicit access to EITHER style regardless of the actual running platform — useful for tools that need to process paths for a target OS different from the one they're currently running on (e.g., a cross-compilation tool generating Windows-style paths while running on a Linux CI server).

**Q5. Is `path.normalize()` the same as `path.resolve()`?**

**A.** No — `path.normalize(p)` cleans up a path (collapses `..`/`.` segments, removes redundant/duplicate slashes) but does NOT make a relative path absolute; if you give it a relative path, you get back a cleaned-up RELATIVE path. `path.resolve(p)` does the same cleanup AND converts the result into an absolute path (relative to `cwd()` if needed). Normalize is about tidying a path's FORM; resolve is about guaranteeing its ABSOLUTENESS.

**Q. Tricky interview question**

```javascript
const path = require('path');
console.log(path.join('/a', '/b'));      // ?
console.log(path.resolve('/a', '/b'));   // ?
```

**A.** `path.join('/a', '/b')` prints **`"/a/b"`** — `join` simply concatenates segments with the separator and normalizes, treating later segments as relative continuations even if they look absolute. `path.resolve('/a', '/b')` prints **`"/b"`** — `resolve` processes arguments RIGHT TO LEFT, and as soon as it hits an ABSOLUTE path segment (`/b` starts with `/`), it STOPS there, discarding everything to its left, because an absolute path doesn't need anything before it to be meaningful. This difference (join = simple concatenation; resolve = right-to-left absolute resolution) is one of the most common path-module interview traps.

## [38. path.join vs path.resolve](../02-core-modules/38-path.join-vs-path.resolve.md)

**Q1. If you call `path.join('a', 'b')` and `path.resolve('a', 'b')` from the SAME working directory, how do the outputs differ?**

**A.** `path.join('a', 'b')` returns the plain relative string `"a/b"`. `path.resolve('a', 'b')` returns an ABSOLUTE path by prepending the current working directory: e.g., `"/Users/dev/project/a/b"`. They look related but `resolve`'s output is always a full, absolute filesystem path while `join`'s stays exactly as relative (or absolute) as its inputs were.

**Q2. Why does `path.resolve()` process arguments right-to-left?**

**A.** Because it's modeling the real-world behavior of sequential `cd` commands run backward from an absolute anchor: if the LAST (rightmost) segment happens to already be absolute, everything before it is irrelevant — you'd end up in that absolute location regardless of what came before. This mirrors how command-line shells interpret absolute paths: an absolute path always "wins" and ignores anything preceding it, which is exactly the semantic `resolve` reproduces programmatically.

**Q3. Does `path.join()` ever return an absolute path?**

**A.** Yes, but ONLY if one of its OWN input segments was already absolute — `join` doesn't manufacture absoluteness from nothing (unlike `resolve`, which actively prepends `cwd()` when needed). `path.join('/a', 'b')` returns `"/a/b"` (absolute, because the first input was). `path.join('a', 'b')` returns `"a/b"` (stays relative, because neither input was absolute). `join` simply preserves and concatenates whatever absoluteness was already present in its inputs.

**Q4. In what scenario would `path.resolve()`'s dependency on `process.cwd()` cause a real bug?**

**A.** If code assumes `path.resolve('config.json')` always points to the SAME location regardless of how/where the script is launched — but a user runs the script from a different directory (`cd /tmp && node /app/script.js`), `path.resolve('config.json')` resolves to `/tmp/config.json`, NOT the expected `/app/config.json`. The bug-safe pattern is anchoring explicitly to `__dirname` (`path.resolve(__dirname, 'config.json')`) when you want a path FIXED relative to the source file, reserving plain `path.resolve(relativeInput)` only for cases where you genuinely WANT `cwd`-relative behavior (like CLI tools processing user-supplied relative paths).

**Q5. How would you combine `join` and `resolve` together correctly in one function?**

**A.** Common pattern: `path.resolve(path.join(baseDir, subfolder, filename))` — though often just `path.resolve(baseDir, subfolder, filename)` achieves the same since `resolve` accepts multiple segments like `join` does. The key design decision is choosing `resolve` specifically when you need a GUARANTEED absolute result (e.g., for security path-traversal checks, or passing to an external tool/API that requires absolute paths), and `join` when you're simply assembling path pieces that should preserve whatever relative/absolute nature they started with.

**Q. Tricky interview question**

```javascript
const path = require('path');
process.chdir('/home/user'); // simulate running the script from this directory

console.log(path.resolve('a', 'b'));         // ?
console.log(path.resolve('/a', 'b'));        // ?
console.log(path.resolve('a', '/b'));        // ?
console.log(path.join('a', '/b'));           // ?
```

**A.** 1. `path.resolve('a', 'b')` → **`"/home/user/a/b"`** — no absolute segment found, so `process.cwd()` is prepended.
2. `path.resolve('/a', 'b')` → **`"/a/b"`** — first segment is already absolute, used as the anchor.
3. `path.resolve('a', '/b')` → **`"/b"`** — processing right to left, `/b` is absolute, so `'a'` is completely discarded.
4. `path.join('a', '/b')` → **`"a/b"`** — join NEVER discards anything; it just concatenates all segments with the separator and normalizes, treating `/b` as a continuation, not a reset point.

This set of examples captures the FULL essential difference: `resolve` is right-to-left, absolute-seeking, and `cwd`-dependent when nothing is absolute; `join` is pure left-to-right concatenation with normalization, never discarding segments, never touching `cwd`.

## [39. os Module](../02-core-modules/39-os-module.md)

**Q1. How is `os` module information commonly used in Node.js clustering?**

**A.** `os.cpus().length` returns the number of logical CPU cores available, which is the standard input for the `cluster` module's worker-spawning logic (`for (let i = 0; i < os.cpus().length; i++) cluster.fork();`). Since Node.js JS execution is single-threaded per process, spawning one worker process per core lets a Node application actually utilize ALL available CPU cores for request handling, since each worker runs in its own OS process with its own event loop.

**Q2. What's the difference between `os.uptime()` and `process.uptime()`?**

**A.** `os.uptime()` returns how long the ENTIRE operating system/machine has been powered on and running, in seconds — unrelated to any specific application. `process.uptime()` returns how long the CURRENT Node.js process has been running since it started — resets to zero every time the app restarts/crashes/redeploys. Confusing the two gives wildly incorrect "how long has my app been up" metrics, especially on long-running servers that have been on for months while the app itself restarts frequently during deploys.

**Q3. Why might `os.freemem()` not be a perfectly reliable indicator of how much memory is "actually available" for your application?**

**A.** Operating systems use "free" memory for disk caching and other OS-level purposes that can be immediately reclaimed when an application needs it — so a low `freemem()` reading doesn't necessarily mean memory is truly scarce; much of it could be reclaimable cache. For more accurate application-level memory pressure, many production systems instead monitor the Node process's OWN memory usage via `process.memoryUsage()` (heap used, RSS) combined with container/cgroup-level memory limits (common in Docker/Kubernetes) rather than relying solely on the host OS's raw free memory figure.

**Q4. Why does `os.loadavg()` return `[0, 0, 0]` on Windows?**

**A.** "Load average" is a POSIX/Unix-specific concept (tracking the average number of processes waiting for CPU time over 1/5/15 minute windows) that Windows doesn't natively expose in the same way. Node's `os.loadavg()` simply has no real data source to report from on Windows, so it always returns zeros there — code relying on this metric for health monitoring needs a platform check or an alternative Windows-compatible metric.

**Q5. How would you use the `os` module to determine the correct cross-platform location to store a CLI tool's config file?**

**A.** Use `os.homedir()` to get the user's home directory correctly on any OS (`/home/user` on Linux, `/Users/user` on macOS, `C:\Users\user` on Windows), then build a config path with `path.join(os.homedir(), '.mytool', 'config.json')`. For temporary/scratch files that don't need to persist, use `os.tmpdir()` similarly — both avoid hardcoding platform-specific paths that would break when the tool runs on a different OS than it was developed on.

**Q. Tricky interview question**

```javascript
const os = require('os');
const cluster = require('cluster');

if (cluster.isPrimary) {
  console.log('CPUs:', os.cpus().length);
  for (let i = 0; i < os.cpus().length; i++) {
    cluster.fork();
  }
}
```

**A.** This spawns ONE worker process PER LOGICAL CPU core reported by `os.cpus().length` — on an 8-core machine (or a 4-core machine with hyperthreading showing 8 logical cores), it forks 8 worker processes. The "trick" interviewers probe: `os.cpus().length` counts LOGICAL cores (including hyperthreaded/SMT virtual cores), NOT physical cores — so a 4-physical-core CPU with hyperthreading reports 8, and spawning 8 workers may NOT yield 2x the real parallel throughput of 4 workers, since hyperthreaded cores share physical execution resources. This is why some high-performance Node deployments deliberately spawn FEWER workers than `os.cpus().length` suggests, benchmarking actual throughput rather than blindly trusting the logical core count.

## [40. http Module — Create Server](../02-core-modules/40-http-module-create-server.md)

**Q1. What are `req` and `res` in a raw Node.js `http.createServer()` callback?**

**A.** `req` is an instance of `http.IncomingMessage` — it's a READABLE STREAM representing the incoming request, exposing properties like `method`, `url`, `headers`, and emitting `'data'`/`'end'` events as the body streams in. `res` is an instance of `http.ServerResponse` — a WRITABLE STREAM used to construct and send the response, via `writeHead()`, `write()`, and `end()`. Both are built on Node's Streams API, which is why body parsing requires manually handling stream events in raw `http`.

**Q2. Why doesn't raw `http.createServer()` provide `req.body` or routing like Express does?**

**A.** The core `http` module is intentionally LOW-LEVEL — it only handles the raw protocol mechanics (parsing headers, exposing the body as a stream, sending responses). Parsing specific body formats (JSON, form data, multipart uploads) and providing declarative routing (`app.get()`, `app.post()`) are APPLICATION-LEVEL conveniences that vary by use case, which is exactly the gap frameworks like Express fill — they're built ON TOP of `http`, adding middleware chains, routers, and convenience methods (`res.json()`, `res.send()`) while `http.createServer(app)` still does the actual low-level listening underneath.

**Q3. Is Express's `app.listen()` different from `http.createServer().listen()`?**

**A.** Not fundamentally — `app.listen(port)` is essentially a convenience wrapper that internally does `http.createServer(app).listen(port)`. The Express `app` itself is a request-handler FUNCTION compatible with `http.createServer()`'s expected callback signature `(req, res) => {...}` — Express just adds a lot of logic (routing, middleware) inside that function before eventually calling the equivalent of `res.end()`.

**Q4. How would you stream a large response using raw `http` without loading everything into memory first?**

**A.** Call `res.write(chunk)` multiple times as data becomes available (e.g., piping a file read stream directly: `fs.createReadStream(path).pipe(res)` — since `res` is itself a Writable stream, it's pipe-compatible with any Readable source), then call `res.end()` once all data has been sent. This is identical to how Express/any Node HTTP-based framework streams large responses (e.g., file downloads, video streaming) under the hood.

**Q5. What happens if you call `res.writeHead()` after already sending some data with `res.write()`?**

**A.** It throws an error — **`Error: Can't set headers after they are sent`** (or, more precisely here, after the response has started flushing). Headers must be set BEFORE any body data is written, because HTTP's wire format requires headers to come first in the response. This is a very common real-world bug source — e.g., calling `res.json()` in Express after already sending a partial response elsewhere in error-handling code triggers exactly this error.

**Q. Tricky interview question**

```javascript
const http = require('http');

const server = http.createServer((req, res) => {
  res.end('Hello');
  res.end('World'); // called a second time
});

server.listen(3000);
// What happens when you request this?
```

**A.** The client receives **only `"Hello"`** — and the SECOND `res.end('World')` call throws an error: **`Error: write after end`**. Once `res.end()` is called, the HTTP response is considered COMPLETE and the underlying stream is closed for writing — any further attempt to write or end again is invalid and Node throws (which, if unhandled, could crash the process via an unhandled error event on the response stream). This demonstrates that `res` behaves like a Writable stream with a definite lifecycle: write any number of times, but `end()` exactly once, as the final action.

## [41. https Module](../02-core-modules/41-https-module.md)

**Q1. What's the fundamental difference between `http` and `https` modules in terms of API usage?**

**A.** The request/response handling API (`req`, `res`, `writeHead`, `write`, `end`, routing logic) is essentially IDENTICAL between the two. The core difference is that `https.createServer()` requires a `key`/`cert` (TLS credentials) as its first argument, and the underlying transport is encrypted via TLS/SSL. For CLIENT requests, `https.get`/`https.request` work the same way as their `http` counterparts but connect over an encrypted channel and validate server certificates by default.

**Q2. Why do many production Node.js apps never directly call `https.createServer()`, even though all their traffic is encrypted?**

**A.** Because TLS termination is commonly delegated to a reverse proxy or load balancer (Nginx, AWS ALB/ELB, Cloudflare) sitting in front of the Node application. The proxy handles the public-facing HTTPS connection (certificate management, renewal, encryption/decryption), then forwards plain `http` traffic to the Node app over a private, trusted internal network. This simplifies certificate management (one place to configure/renew certs instead of per-app) and often provides better performance for TLS handling at the infrastructure layer.

**Q3. What does `rejectUnauthorized: false` do, and why is it dangerous in production?**

**A.** It disables TLS certificate verification for outbound HTTPS requests — the client will accept ANY certificate presented by the server, including self-signed, expired, or fraudulent ones, without validating them against trusted Certificate Authorities. This completely defeats the purpose of TLS's identity-verification guarantee, opening the connection to man-in-the-middle attacks where an attacker could intercept and impersonate the real server. It should ONLY ever be used for local development/testing against self-signed certs, never in production code calling real external services.

**Q4. How would you generate a self-signed certificate for local HTTPS development?**

**A.** Using OpenSSL: `openssl req -nodes -new -x509 -keyout key.pem -out cert.pem -days 365` generates a private key (`key.pem`) and a self-signed certificate (`cert.pem`) valid for 365 days. These can be passed directly to `https.createServer({ key, cert }, handler)`. Browsers/curl will show a security warning (or require `-k`/`--insecure` flags) since the cert isn't signed by a trusted CA — this is expected and acceptable for LOCAL development only.

**Q5. Does using `https` instead of `http` impact performance?**

**A.** Yes, slightly — TLS adds computational overhead for the initial handshake (negotiating encryption, exchanging/verifying certificates) and ongoing encryption/decryption of data. Modern hardware and optimized TLS implementations (session resumption, HTTP/2 multiplexing which requires TLS in practice) minimize this overhead significantly, making it negligible for the vast majority of applications relative to the massive security benefit. The performance cost is virtually always worth paying — plain `http` for public-facing production traffic is considered unacceptable practice today regardless of minor speed differences.

**Q. Tricky interview question**

```javascript
// Scenario: A Node.js app behind an AWS Application Load Balancer (ALB).
// The ALB terminates HTTPS and forwards plain HTTP to the app on port 3000.
// The app itself uses: app.listen(3000); (plain http, not https)
// Is any part of this setup "insecure"?
```

**A.** It depends on the NETWORK BOUNDARY, not just the app's own code. If the connection between the ALB and the Node app travels over a PRIVATE network (e.g., inside an AWS VPC, not traversing the public internet), this setup is considered SECURE in practice — the public-facing, potentially-hostile network segment (client ↔ ALB) IS encrypted via HTTPS at the ALB, and the internal, trusted network segment (ALB ↔ app) doesn't strictly need its OWN encryption since it's not exposed to external attackers. This is called "TLS termination at the edge" and is an extremely common, architecturally sound production pattern — it does NOT mean the overall system is insecure, even though the Node app itself never directly handles TLS. (For stricter compliance requirements — e.g., PCI-DSS in some configurations — end-to-end encryption even on internal networks may still be mandated, requiring mTLS between the proxy and app.)

## [42. url Module](../02-core-modules/42-url-module.md)

**Q1. What's the difference between the legacy `url.parse()` and the modern WHATWG `URL` class?**

**A.** `url.parse()` (legacy, deprecated since Node 11) returns a plain object with a RAW, unparsed query string (`.query` is just a string like `"a=1&b=2"` unless you pass a second `true` argument to parse it, which then uses the older `querystring` module internally). The WHATWG `URL` class is the modern, spec-compliant, browser-matching standard — it provides `.searchParams` as a proper `URLSearchParams` object with built-in get/set/getAll methods, consistent encoding/decoding behavior, and is the recommended approach for all new code.

**Q2. Why does `new URL('/path')` throw an error, and how do you fix it?**

**A.** The WHATWG `URL` constructor requires a string that's either a FULLY QUALIFIED URL (with protocol and host) or a relative string ACCOMPANIED by a `base` argument to resolve against. A bare path like `/path` has no way to determine protocol/host on its own, so `new URL('/path')` throws `TypeError: Invalid URL`. The fix: `new URL('/path', 'https://example.com')`, supplying an appropriate base — this is the standard pattern for parsing `req.url` from an incoming HTTP request, which only contains path+query, never protocol+host.

**Q3. How do `URLSearchParams.get()` and `.getAll()` differ when a query parameter is repeated?**

**A.** `.get('key')` returns ONLY the first occurrence's value as a single string, silently ignoring any additional repeated values. `.getAll('key')` returns an ARRAY of ALL values for that key, in order. This matters for query strings like `?color=red&color=blue` (common in multi-select filter UIs) — using `.get()` here would silently lose the second value, while `.getAll()` correctly captures both.

**Q4. How would you safely build a URL with user-supplied values that might contain special characters (spaces, `&`, `=`, non-ASCII)?**

**A.** Use `URLSearchParams.set()`/`.append()` rather than manually concatenating strings — `URLSearchParams` automatically handles percent-encoding for ALL special characters correctly (spaces become `%20` or `+`, `&`/`=` within values get escaped so they don't corrupt the query string structure, non-ASCII characters are UTF-8 percent-encoded). Manual string concatenation (`'?q=' + userInput`) risks producing malformed or exploitable URLs if `userInput` contains characters with special meaning in URL syntax.

**Q5. Is `req.url` in an Express/http handler a full URL or just a path?**

**A.** Just the PATH and QUERY STRING portion (e.g., `/search?q=shoes`) — it never includes the protocol, hostname, or port, because that information is implicit from the connection the client already established to reach the server. To construct a full `URL` object from it (e.g., for logging the complete requested URL, or building an absolute link), you must supply a base derived from `req.headers.host`: `new URL(req.url, \`http://${req.headers.host}\`)`.

**Q. Tricky interview question**

```javascript
const { URL } = require('url');

const myUrl = new URL('https://example.com/search?tag=a&tag=b&tag=c');
console.log(myUrl.searchParams.get('tag'));       // ?
console.log(myUrl.searchParams.getAll('tag'));     // ?
console.log(Object.fromEntries(myUrl.searchParams)); // ?
```

**A.** `.get('tag')` returns **`"a"`** (only the FIRST matching value — `.get()` never returns multiple values, even if the key is repeated). `.getAll('tag')` returns **`["a", "b", "c"]`** (ALL values for that repeated key, as an array). `Object.fromEntries(myUrl.searchParams)` returns **`{ tag: "c" }`** — this is a subtle trap: `Object.fromEntries` iterates the entries and, since a plain object can only have ONE value per key, each subsequent `tag` entry OVERWRITES the previous one, leaving only the LAST value (`"c"`), silently losing `"a"` and `"b"`. This demonstrates why naively converting `URLSearchParams` with repeated keys to a plain object loses data — you must use `.getAll()` explicitly when a parameter can legitimately repeat (e.g., multi-select filters).

## [43. querystring Module](../02-core-modules/43-querystring-module.md)

**Q1. What's the difference between `querystring` module and `URLSearchParams`?**

**A.** `querystring` is Node-specific, older, and slightly faster for simple string<->object conversion. `URLSearchParams` is a web standard (also available in browsers), works with the `URL` class, supports iteration (`for...of`), and has methods like `.getAll()`, `.append()`, `.set()`. Modern Node.js code generally prefers `URLSearchParams` for new projects; `querystring` is kept for legacy compatibility.

**Q2. Does `querystring.parse()` decode URL-encoded characters automatically?**

**A.** Yes. `qs.parse('name=Rahul%20Kumar')` automatically decodes `%20` to a space, giving `{ name: 'Rahul Kumar' }`. It uses `decodeURIComponent`-style decoding internally (with a custom, faster decoder for performance).

**Q3. How does `querystring.parse()` handle duplicate keys?**

**A.** Duplicate keys are collected into an array in the order they appear: `qs.parse('tag=a&tag=b')` → `{ tag: ['a', 'b'] }`. A single occurrence stays a plain string, not a single-element array — this inconsistency is a common source of bugs (code must check `Array.isArray()` before using the value).

**Q4. Why would Express.js code rarely call `querystring` directly?**

**A.** Express automatically parses the query string from the request URL into `req.query` using its own configurable query parser (`qs` npm package by default, which is a superset with nested-object support like `a[b]=1`). Developers only reach for the raw `querystring`/`URLSearchParams` modules when building outgoing URLs, working outside Express, or needing to manually inspect `req.url`.

**Q5. What does `querystring.stringify()` do with array and object values?**

**A.** Arrays are stringified as repeated keys: `qs.stringify({ tags: ['a', 'b'] })` → `'tags=a&tags=b'`. Nested objects are NOT supported natively — they get coerced to strings like `[object Object]`, which is usually wrong; for nested data, use the `qs` npm package (`qs.stringify({ a: { b: 1 } })` → `'a%5Bb%5D=1'`) or send JSON in the body instead.

**Q. Tricky interview question**

```javascript
const qs = require('querystring');
console.log(qs.parse('a=1&a=2&b=3'));
console.log(qs.parse(''));
console.log(qs.stringify({ a: undefined, b: null, c: 1 }));
```

**A.** `qs.parse('a=1&a=2&b=3')` → `{ a: [ '1', '2' ], b: '3' }` (repeated key becomes an array, single key stays a string). `qs.parse('')` → `{}` (empty object, not null/undefined). `qs.stringify({ a: undefined, b: null, c: 1 })` → `'a=&b=&c=1'` — `undefined` and `null` are stringified as empty strings, NOT omitted from the output (unlike `JSON.stringify` which drops `undefined` keys).

## [44. crypto Module — Hashing + Encryption](../02-core-modules/44-crypto-module-hashing-and-encryption.md)

**Q1. Why shouldn't you hash passwords with a single SHA-256 call?**

**A.** SHA-256 is designed to be FAST (gigabytes/sec), which is great for checksums but terrible for passwords — attackers with GPUs/ASICs can try billions of password guesses per second against a leaked hash. Password hashing needs an intentionally SLOW, memory-hard function like `scrypt`, `pbkdf2`, or `bcrypt` (via npm) that costs attackers significant time/memory per guess, making brute-forcing impractical even with leaked hashes.

**Q2. What's the difference between hashing and encryption?**

**A.** Hashing is one-way — you cannot recover the original input from a hash (used for passwords, checksums, integrity verification). Encryption is two-way — data encrypted with a key can be decrypted back to the original using the correct key (used for protecting data you need to read later, like card numbers, PII at rest, or data in transit).

**Q3. What is HMAC and where is it used in real systems?**

**A.** HMAC (Hash-based Message Authentication Code) combines a hash function with a secret key to produce a signature that proves both data integrity (data wasn't altered) AND authenticity (sender knows the secret). Used in: webhook signature verification (Razorpay, Stripe, GitHub), JWT signing (`HS256` algorithm), API request signing (AWS Signature V4).

**Q4. Why use a unique salt per user when hashing passwords?**

**A.** Without a salt, two users with the same password get identical hashes — letting an attacker who cracks one password instantly know everyone else's with that hash (and precomputed "rainbow tables" become effective). A unique random salt per user ensures identical passwords produce completely different hashes, forcing attackers to brute-force each password individually instead of once for all users.

**Q5. What's the difference between symmetric (AES) and asymmetric (RSA) encryption, and when would you use each?**

**A.** Symmetric encryption (AES) uses the SAME key to encrypt and decrypt — fast, ideal for large data (encrypting a database field, a file). The challenge is securely sharing that key. Asymmetric encryption (RSA/ECC) uses a public key to encrypt and a private key to decrypt — slower, ideal for key exchange, digital signatures, and small payloads (e.g. HTTPS handshake uses RSA/ECC to securely exchange an AES session key, then uses AES for the actual data transfer — a hybrid approach used everywhere on the web).

**Q. Tricky interview question**

```javascript
const crypto = require('crypto');
const h1 = crypto.createHash('sha256').update('password123').digest('hex');
const h2 = crypto.createHash('sha256').update('password123').digest('hex');
console.log(h1 === h2);

const s1 = crypto.randomBytes(16).toString('hex');
const s2 = crypto.randomBytes(16).toString('hex');
console.log(s1 === s2);
```

**A.** `h1 === h2` → `true` — hashing is **deterministic**: the same input with the same algorithm always produces the same output (no randomness involved). `s1 === s2` → `false` (virtually always) — `randomBytes` generates cryptographically secure random data, so two calls produce different values. This is exactly why plain hashing of passwords is insecure without a per-user random **salt** — identical passwords produce identical hashes, letting attackers spot duplicate passwords across accounts; adding a unique salt per user breaks this pattern.

## [45. events Module — EventEmitter](../02-core-modules/45-events-module-eventemitter.md)

**Q1. What's the difference between `on()` and `once()`?**

**A.** `on(event, listener)` registers a listener that fires EVERY time the event is emitted, for the emitter's entire lifetime (until explicitly removed). `once(event, listener)` registers a listener that fires only on the FIRST emission, then Node automatically removes it — useful for things that logically happen once, like a "ready" or "connected" event.

**Q2. What happens if you `emit('error')` with no `'error'` listener attached?**

**A.** Node.js treats this as an unhandled exception and CRASHES the process (throws the error synchronously up the call stack, and if nothing catches it, the process exits). This is a deliberate safety mechanism to force developers to handle errors from EventEmitter-based APIs (like streams) rather than silently swallowing them.

**Q3. Is `EventEmitter` synchronous or asynchronous?**

**A.** `emit()` is SYNCHRONOUS — it calls all registered listeners in order, one after another, on the same tick, before `emit()` itself returns. If a listener throws, it propagates up through `emit()` immediately. This differs from Promises/callbacks which are inherently async. If you need async behavior, each listener must handle its own async logic internally (e.g., using `setImmediate` or by returning/awaiting a Promise independently).

**Q4. What is the default max listener limit and why does it exist?**

**A.** By default, `EventEmitter` warns (via a `MaxListenersExceededWarning`) if more than 10 listeners are added for a single event on one emitter. This isn't a hard limit — it's a leak-detection heuristic, since adding listeners repeatedly in a loop (forgetting to clean up) is a common source of memory leaks. You can raise it with `emitter.setMaxListeners(n)` if your use case genuinely needs more listeners.

**Q5. Name 3 built-in Node.js APIs that are built on top of `EventEmitter`.**

**A.** (1) **Streams** — `Readable`/`Writable` emit `'data'`, `'end'`, `'error'`, `'finish'`. (2) **HTTP server** — `http.Server` emits `'request'`, `'connection'`, `'close'`. (3) **`process`** global object — emits `'exit'`, `'uncaughtException'`, `'unhandledRejection'`. Also: `net.Socket`, `child_process` (`'exit'`, `'message'`), and `fs.watch()`.

**Q. Tricky interview question**

```javascript
const EventEmitter = require('events');
const emitter = new EventEmitter();

emitter.on('data', () => console.log('Listener A'));
emitter.emit('data');
emitter.on('data', () => console.log('Listener B'));
emitter.emit('data');
```

**A.** Output is `Listener A`, then `Listener A` followed by `Listener B`. The first `emit('data')` only triggers Listener A because Listener B hasn't been registered yet. `emit()` calls whatever listeners are CURRENTLY registered at the moment it's called — it's not "subscribe once, fire for all future and past emits." This matters in real systems: if you emit an event before all your service listeners have finished registering during app startup, some listeners silently miss that event forever (no queuing/buffering happens).

## [46. EventEmitter — Complete Guide](../02-core-modules/46-eventemitter-complete-guide.md)

**Q1. What's the difference between `emitter.once(event, fn)` and `EventEmitter.once(emitter, event)`?**

**A.** `emitter.once(event, fn)` is the INSTANCE method — registers a callback-style listener that fires once. `EventEmitter.once(emitter, event)` is a STATIC module-level function (Node 11+) that returns a PROMISE resolving with an array of the event's emitted arguments on the next occurrence — designed for `await`-based flows instead of callbacks. They solve the same "listen once" problem with different async styles.

**Q2. How do you safely debug a suspected EventEmitter memory leak in production?**

**A.** Use `emitter.eventNames()` to list all events with active listeners, then `emitter.listenerCount(eventName)` for each to find abnormally high counts (the default warning threshold is 10). Periodically logging/alerting on these counts (e.g. in a health-check endpoint or interval) surfaces leaks before they degrade performance. The root cause is almost always listeners added repeatedly (in a loop, on every request) without a matching `removeListener`/`once`.

**Q3. What does `prependListener()` do and when would you use it?**

**A.** It adds a listener to the FRONT of the internal listener array for an event, so it executes before previously-registered listeners (normal `on()` appends to the end). Rarely needed, but useful when a cross-cutting concern (e.g. a validation or logging listener) must run before business-logic listeners regardless of registration order.

**Q4. What does `events.on(emitter, eventName)` (the async iterator helper) let you do that regular listeners can't?**

**A.** It converts an EventEmitter's event stream into an `AsyncIterable`, letting you use `for await (const [data] of events.on(emitter, 'event'))` to process events sequentially with normal control flow (`break`, `continue`, `try/catch`, `await` inside the loop body) — much cleaner than manually managing callback-based listener state for sequential/ordered async event processing.

**Q5. Does calling `removeAllListeners()` with no arguments affect listeners for the `'error'` event too?**

**A.** Yes — `removeAllListeners()` with no argument removes ALL listeners for ALL events, including `'error'`. This is dangerous: if the emitter later emits an `'error'` event with no listener attached, it crashes the process. Best practice: always pass a specific event name to `removeAllListeners(eventName)` unless you are fully tearing down the emitter and know no further events (especially errors) will occur.

**Q. Tricky interview question**

```javascript
const EventEmitter = require('events');
const emitter = new EventEmitter();

emitter.on('x', () => console.log('A'));
emitter.on('x', () => {
  console.log('B');
  emitter.emit('x'); // emitting from WITHIN a listener
});
emitter.on('x', () => console.log('C'));

emitter.emit('x');
```

**A.** Output is `A`, `B`, `A`, `B`, `C`, `C` — wait, let's trace carefully: first `emit('x')` calls listeners in order: A logs "A", then B logs "B" and immediately calls `emitter.emit('x')` again (nested, synchronous) — this NESTED emit runs to completion first: A, B (which emits AGAIN — but JS doesn't infinite loop here because each nested emit completes fully)... Actually the real answer: nested emits called from within a listener execute fully (A, B, C) before returning control to continue the outer loop, and this repeats every time B fires until stack/logic stops it. In this exact example (B always re-emits unconditionally), it causes **infinite recursion and a stack overflow** (`RangeError: Maximum call stack size exceeded`). The key lesson: emitting the SAME event from within one of its own listeners, without a guard/base-case, causes unbounded recursion — a classic EventEmitter gotcha.

## [47. Streams](../02-core-modules/47-streams.md)

**Q1. What are the 4 types of streams in Node.js?**

**A.** (1) **Readable**: source of data — `fs.createReadStream()`, `http.IncomingMessage`, `process.stdin`. Emits `data`, `end`, `error`. (2) **Writable**: destination — `fs.createWriteStream()`, `http.ServerResponse`, `process.stdout`. Has `write()`, `end()` methods. (3) **Duplex**: both readable and writable — TCP socket (`net.Socket`), WebSocket. Data can flow both ways. (4) **Transform**: duplex that modifies data — `zlib.createGzip()` (compress), `zlib.createGunzip()` (decompress), `crypto.createCipheriv()` (encrypt). Data goes in one end, modified data comes out the other.

**Q2. What is the difference between `pipe()` and `pipeline()`?**

**A.** `pipe()`: connects streams, but on error the piped streams are NOT automatically destroyed — memory leaks. Also doesn't return a Promise. `pipeline()` (Node 10+, `require('stream')`): properly destroys all streams in the chain on error, preventing leaks. Returns a callback-based function (promisify with `util.promisify`). Best practice: always use `pipeline()` over `pipe()` in production code. `pipe()` is fine for simple scripts where you don't care about cleanup.

**Q3. What is `highWaterMark` in streams?**

**A.** `highWaterMark` is the buffer size threshold (in bytes for binary streams, number of objects for object mode). For Readable: if internal buffer reaches `highWaterMark`, `read()` returns `null` and stops reading from source. For Writable: if buffer exceeds `highWaterMark`, `write()` returns `false` (trigger backpressure). Default: 64KB for bytes, 16 for object mode. Increase for: high-throughput network streams (less chunk overhead). Decrease for: memory-constrained environments, many concurrent streams.

**Q4. What is `objectMode` in streams?**

**A.** By default, streams work with `Buffer` and `string` data. `objectMode: true` allows any JavaScript value (objects, arrays, numbers) to flow through the stream. Each `push()` in objectMode emits one object as one `data` event, regardless of size. Required when: Transform stream outputs objects (e.g., parsing CSV → JavaScript objects), or when connecting database cursor → JSON transform → HTTP response. Caveat: `highWaterMark` means number of objects (not bytes) in objectMode.

**Q5. How do you stream database results to an HTTP response?**

**A.** Use the database driver's streaming/cursor API. For Mongoose: `Model.find().cursor()`. For TypeORM: `createQueryBuilder().stream()`. For pg: `pg-query-stream`. Then pipe the cursor → transform stream (convert to CSV/JSON) → HTTP response. Pattern:
```javascript
const cursor = Order.find().cursor();
res.setHeader('Content-Type', 'text/csv');
cursor.pipe(csvTransformStream).pipe(res);
```
This way, you never load all records into memory — each row flows from DB → CSV transform → response buffer → client. Memory stays constant regardless of result set size.

**Q. Tricky interview question**

**Q: What is backpressure in streams and how does Node.js handle it?**

**A.** Backpressure occurs when a Writable stream (destination) is slower than a Readable stream (source) — the buffer fills up and data would be lost or memory would spike. Node.js handles this in two ways: (1) **`pipe()`** automatically: when `writable.write(chunk)` returns `false` (buffer full), `pipe` calls `readable.pause()`. When writable emits `'drain'` (buffer drained), `pipe` calls `readable.resume()`. (2) **Manual**: call `readable.pause()` when `writable.write()` returns `false`, resume on `'drain'` event. This ensures the fast producer doesn't overwhelm the slow consumer — key for memory-safe large file processing.

## [48. Readable Streams](../02-core-modules/48-readable-streams.md)

**Q1. What are the two modes of a Readable stream and how do you switch between them?**

**A.** Paused mode** (default): you pull data explicitly via `stream.read()` when the `'readable'` event fires. **Flowing mode**: data is pushed automatically via `'data'` event listeners, `.pipe()`, or calling `.resume()`. Attaching a `'data'` listener or calling `.pipe()`/`.resume()` switches a stream from paused to flowing; calling `.pause()` switches back.

**Q2. What's the difference between `highWaterMark` behavior for a Readable in object mode vs byte mode?**

**A.** In byte/string mode (default), `highWaterMark` is a byte count (default 64KB, 16KB for `net.Socket`) — the internal buffer holds up to that many bytes before `.read()` stops pulling more from the underlying resource. In `objectMode: true`, `highWaterMark` counts the NUMBER of objects (default 16) rather than bytes, since object sizes vary and byte-counting doesn't make sense.

**Q3. How do you implement a custom Readable stream, and what's the role of `_read()`?**

**A.** Extend `stream.Readable` and implement the `_read(size)` method. Node calls `_read()` internally whenever its internal buffer needs more data (consumer is ready for more). Inside `_read()`, you call `this.push(chunk)` to supply the next piece of data, or `this.push(null)` to signal that the stream has ended (no more data will come).

**Q4. Can you iterate a Readable stream with `for await...of`? How does that work internally?**

**A.** Yes — since Node 10, Readable streams implement `Symbol.asyncIterator`, making them async-iterable. `for await (const chunk of readableStream)` pulls chunks one at a time, pausing the loop until each chunk is available, and automatically handles backpressure (it won't pull faster than the loop processes). It's functionally similar to listening for `'data'` events but with cleaner sequential control flow (works naturally with `try/catch`, `break`).

**Q5. What happens to a Readable stream if you never attach a `'data'` listener or call `.pipe()`/`.resume()`?**

**A.** It stays in **paused mode** indefinitely and never emits data automatically — the underlying resource (file descriptor, socket) still gets opened, but no reading occurs until you explicitly call `.read()` or switch to flowing mode. This is intentional — it gives you full control over when/how fast to consume, useful when you need precise backpressure control rather than Node's automatic flow management.

**Q. Tricky interview question**

```javascript
const fs = require('fs');
const stream = fs.createReadStream('./sample.txt');

console.log('Before listener');
stream.on('data', (chunk) => console.log('Got chunk'));
console.log('After listener');
```

**A.** Output order is `Before listener`, `After listener`, then (asynchronously, later) `Got chunk` — potentially multiple times. Reading from disk is ASYNCHRONOUS, so even though you attach the `'data'` listener synchronously, actual chunk reading happens on a later tick (after I/O completes via libuv's thread pool). This demonstrates that attaching a listener doesn't instantly trigger it — the stream only starts flowing once it has data ready AND at least one `'data'` listener registered, and that data delivery is always asynchronous, never reads happen synchronously inline in your code.

## [49. Writable Streams](../02-core-modules/49-writable-streams.md)

**Q1. What does it mean when `.write()` returns `false`, and what should you do?**

**A.** It means the internal buffer has reached or exceeded `highWaterMark` — the Writable's destination (disk, network, downstream consumer) can't keep up with incoming data. You should STOP calling `.write()` and wait for the `'drain'` event, which fires once the buffer has emptied below the threshold, signaling it's safe to resume writing. Ignoring this and writing anyway still works (Node buffers it) but risks unbounded memory growth under sustained high throughput.

**Q2. What's the difference between the `'finish'` and `'close'` events on a Writable stream?**

**A.** `'finish'` fires when `.end()` has been called AND all buffered data has been successfully flushed to the underlying system (e.g. written to disk) — it means "there's no more data to write." `'close'` fires when the underlying resource (file descriptor, socket) is actually closed, which happens after `'finish'` and may include additional cleanup. For file streams, `'finish'` usually fires before `'close'`.

**Q3. How do you implement a custom Writable stream?**

**A.** Extend `stream.Writable` and implement `_write(chunk, encoding, callback)` (for single chunks) or `_writev(chunks, callback)` (for batched writes, an optimization Node may use internally). Inside `_write`, process the chunk (write to disk, insert into DB, etc.) and call `callback()` on success or `callback(err)` on failure — this callback is what drives the stream's internal state machine and backpressure signaling.

**Q4. Why does `res` in an Express/HTTP handler behave like a Writable stream?**

**A.** `http.ServerResponse` (which `res` is an instance of, with Express extensions) EXTENDS Node's `Writable` stream class. This is why you can call `res.write(chunk)` to send partial data and `res.end()` to finish the response — and why you can `.pipe()` a Readable (like a file stream) directly into `res`, letting Node handle chunked transfer encoding and backpressure between the file read speed and the client's network receive speed automatically.

**Q5. What's the purpose of the `_final(callback)` method in a custom Writable?**

**A.** `_final()` is called automatically when `.end()` is invoked and all previously buffered writes have completed, but BEFORE the `'finish'` event fires. It's the ideal place for final cleanup logic that depends on ALL writes being done — e.g., flushing a remaining batch buffer, closing a database transaction, or writing a trailing footer to a file — ensuring this logic runs exactly once, at the right time, not interleaved with regular `_write()` calls.

**Q. Tricky interview question**

```javascript
const { Writable } = require('stream');

const writable = new Writable({
  write(chunk, encoding, callback) {
    console.log('Writing:', chunk.toString());
    callback();
  }
});

writable.write('A');
writable.write('B');
writable.end('C');
console.log('After end() call');
```

**A.** Output is `Writing: A`, `Writing: B`, `Writing: C`, then `After end() call` is printed LAST relative to the writes — wait, actually since `_write` here is synchronous (calls `callback()` immediately), all three writes process synchronously in order BEFORE `end()` returns, so the actual order is: `Writing: A`, `Writing: B`, `Writing: C`, `After end() call`. The key insight: `.end(chunk)` both writes the final chunk AND signals no more writes will come — it's equivalent to `.write(chunk)` followed by `.end()`. If `_write` were async (used `setTimeout` before `callback()`), `'After end() call'` would print FIRST because `.end()` doesn't block — it queues the final write and returns immediately; `'finish'` fires only once all queued writes genuinely complete.

## [50. Transform Streams](../02-core-modules/50-transform-streams.md)

**Q1. What's the difference between a Duplex stream and a Transform stream?**

**A.** A Duplex stream has independent Readable and Writable sides — what you write and what you read are UNRELATED (e.g. a TCP socket: you write a request, read a completely different response). A Transform stream is a SPECIALIZED Duplex where the readable side's output is DERIVED from the writable side's input — data written in gets algorithmically transformed and comes out the readable side (e.g. gzip: input=raw bytes, output=compressed bytes of the SAME data).

**Q2. What is `_flush()` used for in a Transform stream, and when is it called?**

**A.** `_flush(callback)` is called exactly once, after all data has been written to the stream (i.e., after `.end()` is called and all `_transform()` calls have completed) but before the readable side signals `'end'`. It's used for emitting any final buffered/aggregated output — e.g., flushing a leftover incomplete line in a CSV parser, writing a trailing gzip footer, or appending a summary line (like a total count).

**Q3. Can a Transform stream emit more or fewer chunks than it receives?**

**A.** Yes — there's no 1:1 requirement between calls to `_transform()` and calls to `this.push()`. A single `_transform()` call can push zero times (filtering out data), once (typical 1:1 mapping), or multiple times (splitting one input chunk into several output chunks) — this is how filter, batch, and line-splitting transforms work.

**Q4. How do you build a transform that converts a stream of JS objects to JSON lines, and vice versa?**

**A.** Objects → JSON lines: set `objectMode: true` (or `writableObjectMode: true` with `readableObjectMode: false`), and in `_transform`, call `callback(null, JSON.stringify(obj) + '\n')`. JSON lines → objects: buffer incoming string chunks, split on `'\n'`, keep the last (possibly incomplete) line as leftover for the next chunk, `JSON.parse()` each complete line, and `push()` the resulting object with `objectMode: true` set on the output side.

**Q5. Why is chaining multiple Transform streams via `.pipe()` memory-efficient compared to doing the same transformations with regular functions on a fully-loaded buffer?**

**A.** Each Transform in the chain only ever holds roughly one `highWaterMark`'s worth of data (default 16KB-64KB) at any moment — as soon as a chunk is transformed and pushed downstream, it can be garbage collected from the upstream buffer once consumed. Doing the same work with `Buffer.from(wholeFile)` + array methods requires the ENTIRE dataset in memory at every step, multiplied by however many transformation stages you have (each creating a full copy).

**Q. Tricky interview question**

```javascript
const { Transform } = require('stream');

const doubler = new Transform({
  transform(chunk, encoding, callback) {
    this.push(chunk);
    this.push(chunk); // pushing TWICE per input chunk
    callback();
  }
});

let output = '';
doubler.on('data', (d) => (output += d));
doubler.on('end', () => console.log(output));
doubler.write('A');
doubler.end();
```

**A.** Output is `AA`. A `_transform()` call doesn't have to call `push()` exactly once — you can call it 0, 1, or many times per input chunk. Here, writing `'A'` once triggers TWO `push(chunk)` calls, so the readable side emits `'A'` twice, concatenating to `'AA'`. This demonstrates that Transform streams don't guarantee a 1:1 mapping between input and output chunks — this flexibility is exactly what makes line-splitting, batching, and filtering transforms possible (push less than 1 chunk per input, or more than 1).

## [51. Pipe + Pipeline](../02-core-modules/51-pipe-and-pipeline.md)

**Q1. What's the single biggest reason to prefer `pipeline()` over `.pipe()` in production code?**

**A.** Automatic, guaranteed cleanup of ALL streams in the chain when ANY stream errors. `.pipe()` leaves other streams in the chain open on error (file descriptor leaks, dangling connections) because it only handles the happy-path data flow and `'end'` event, not `'error'` propagation across the chain. `pipeline()` wires this up automatically via `.destroy()` calls on every stream, which is critical for long-running servers that process many files/requests over time.

**Q2. How do you convert `pipeline()`'s callback style into something you can `await`?**

**A.** Two options: (1) `const pipelineAsync = require('util').promisify(require('stream').pipeline);` then `await pipelineAsync(...)`. (2) Node 15+ ships a built-in Promise version: `const { pipeline } = require('stream/promises'); await pipeline(...)` — this is the modern, preferred approach, requiring no manual `promisify`.

**Q3. Does `.pipe()` return the source or the destination stream, and why does that matter?**

**A.** `.pipe()` returns the DESTINATION stream. This is what enables chaining: `a.pipe(b).pipe(c)` works because `a.pipe(b)` returns `b`, and `.pipe(c)` is then called on `b`. If it returned the source, you couldn't chain multiple transforms this way — you'd need separate statements for each pipe.

**Q4. Can `pipeline()` take more than 2 arguments (more than one intermediate Transform)?**

**A.** Yes — `pipeline()` accepts any number of streams: `pipeline(readable, transform1, transform2, transform3, writable, callback)`. Each stream is piped into the next in order, and the whole chain shares unified error handling and cleanup, regardless of how many stages there are.

**Q5. What happens if you call `pipeline()` with only a Readable and no Writable destination?**

**A.** As of Node 14+, `pipeline()` can consume a Readable with no destination for side-effect-only processing, but typically pipeline requires at least a source and a destination. If you just want to drain/consume a Readable without a real destination, you'd typically pipe it to a no-op Writable, or better, use `for await (const chunk of readable) {}` to consume it directly without needing `pipeline()` at all.

**Q. Tricky interview question**

```javascript
const { pipeline } = require('stream');
const { Readable, Writable } = require('stream');

const source = Readable.from(['chunk1', 'chunk2']);
const dest = new Writable({
  write(chunk, encoding, callback) {
    if (chunk.toString() === 'chunk2') {
      return callback(new Error('Simulated failure on chunk2'));
    }
    console.log('Wrote:', chunk.toString());
    callback();
  }
});

pipeline(source, dest, (err) => {
  console.log('Pipeline finished. Error:', err ? err.message : 'none');
});
```

**A.** Output is `Wrote: chunk1`, then `Pipeline finished. Error: Simulated failure on chunk2`. `chunk1` is written successfully and logged, but when `chunk2` arrives, the Writable's `_write` calls `callback(new Error(...))`, which `pipeline()` catches — it destroys BOTH the source and destination streams and invokes the final callback with that error. Note that `chunk1` was already written/logged before the failure — `pipeline()` doesn't roll back prior writes; it only ensures proper cleanup and surfaces the error cleanly, it is NOT transactional.

## [52. Buffer — Complete Guide](../02-core-modules/52-buffer-complete-guide.md)

**Q1. What's the difference between `Buffer.alloc(size)` and `Buffer.allocUnsafe(size)`?**

**A.** `Buffer.alloc(size)` creates a new buffer of the given size, zero-filled (all bytes set to `0x00`) — safe but marginally slower due to the zeroing step. `Buffer.allocUnsafe(size)` creates a buffer WITHOUT initializing its memory — faster, but the buffer may contain leftover data from previously used (and freed) memory, which is a security risk if that stale data is sensitive and you don't fully overwrite it before reading/sending it.

**Q2. Why is `Buffer` memory allocated outside the V8 heap?**

**A.** V8's JavaScript heap has a configurable but ultimately limited size (historically ~1.5-4GB depending on Node version/flags), and it's optimized for small, garbage-collected JS objects, not large binary blobs. Buffer memory is allocated separately (via Node's C++ bindings, outside V8's managed heap) so large binary data (file contents, network buffers) doesn't pressure or fragment the JS heap, and Buffers can be freed/managed more directly without triggering expensive JS garbage collection cycles for large allocations.

**Q3. Does `buffer.slice(start, end)` copy memory? What about `Buffer.concat()`?**

**A.** `slice()` does NOT copy — it returns a new Buffer object that's a VIEW into the same underlying memory, so mutations through the slice affect the original and vice versa. `Buffer.concat([buf1, buf2, ...])` DOES copy — it allocates a brand new buffer and copies the bytes from each input buffer into it, so mutating the inputs afterward does NOT affect the concatenated result.

**Q4. How do you correctly determine the byte length of a UTF-8 string that contains multi-byte characters (e.g. Hindi, emoji)?**

**A.** Use `Buffer.byteLength(str, 'utf8')` — NOT `str.length`, which counts UTF-16 code units (JavaScript's internal string representation), not UTF-8 bytes. A single emoji or Devanagari character can take 2-4 bytes in UTF-8 while counting as 1-2 in `str.length`, so byte-length calculations for network protocols, headers (`Content-Length`), or storage limits must use `Buffer.byteLength()`.

**Q5. Why would you choose to send binary data as a raw `Buffer` in an HTTP response instead of base64-encoding it?**

**A.** Base64 encoding increases the data size by about 33% (every 3 bytes become 4 base64 characters) and adds CPU overhead for encoding/decoding on both ends. Sending the raw `Buffer` directly (e.g. `res.send(buffer)` with the correct `Content-Type`) is more efficient for binary file downloads (images, PDFs, videos). Base64 is only necessary when binary data must be embedded within a text-based format, like JSON (`data:image/png;base64,...`) or XML, where raw bytes can't be represented directly.

**Q. Tricky interview question**

```javascript
const buf = Buffer.from('abc');
const view = buf.slice(0, 2);
view[0] = 90; // 'Z'

console.log(buf.toString());
console.log(view.toString());
console.log(buf === view);
```

**A.** Output is `Zbc`, `Zb`, `false`. `slice()` does NOT copy memory — it returns a new Buffer object that's a VIEW into the SAME underlying memory as the original. So mutating `view[0]` also changes `buf`'s first byte, since they point to the same bytes. However, `buf === view` is `false` because they're different Buffer OBJECTS (different wrappers), even though they share the same underlying memory region. This is a classic gotcha — many developers assume `slice()` behaves like `Array.prototype.slice()` (which copies), but Buffer's `slice()` explicitly does NOT, for performance reasons (avoiding unnecessary memory copies for large binary data).

## [53. Buffer vs Stream](../02-core-modules/53-buffer-vs-stream.md)

**Q1. What's the fundamental tradeoff between using a Buffer-based API (`readFile`) versus a Stream-based API (`createReadStream`)?**

**A.** Buffer-based APIs are simpler to use (no event handling, just await the full result) but memory usage scales linearly with data size, and there's a hard upper limit on Buffer size. Stream-based APIs keep memory usage roughly constant (bounded by `highWaterMark`) regardless of total data size, and allow processing to start before all data arrives (lower latency to first byte) — at the cost of more complex code (event handling or `pipeline()`/async iteration).

**Q2. Is there a maximum size for a single Buffer in Node.js?**

**A.** Yes — `buffer.constants.MAX_LENGTH` defines the maximum size (historically around 2^31-1 bytes, ~2GB, though this has been raised on 64-bit systems in newer Node versions to roughly 4GB region). This hard limit is a key reason very large files (videos, big datasets) MUST use streaming — they can exceed what a single Buffer can even hold, independent of how much RAM the machine has.

**Q3. How would you compute a SHA-256 hash of a 10GB file without running out of memory?**

**A.** Use a stream: `fs.createReadStream(path)` piped (or iterated) through `crypto.createHash('sha256')` — call `hash.update(chunk)` for each incoming chunk (hash functions are designed to process data incrementally), and call `hash.digest('hex')` once the stream ends. This computes the full file's hash while never holding more than one chunk (default 64KB) in memory at a time.

**Q4. When would you deliberately choose `multer.memoryStorage()` (Buffer) over `multer.diskStorage()` (stream-to-disk) for file uploads?**

**A.** When uploads are known to be small and bounded (e.g., profile pictures capped at a few MB) AND you need the file's bytes immediately available in memory for further processing (e.g., resizing an image with `sharp`, or uploading directly to S3 without writing to local disk first). You'd always pair this with an explicit `limits.fileSize` to prevent abuse — accepting arbitrary large uploads into memory is a denial-of-service risk.

**Q5. Can you convert between a Buffer and a Stream, and why would you need to?**

**A.** Yes, both directions: `Readable.from(buffer)` wraps an existing in-memory Buffer as a Readable stream (useful when you already have data in memory but need to feed it into a `.pipe()`/`pipeline()` chain expecting a stream, e.g. for testing). Conversely, accumulating stream chunks with `Buffer.concat(chunks)` after collecting them in an array turns streamed data into a single Buffer (only safe when you know the total size is bounded and reasonably small).

**Q. Tricky interview question**

```javascript
const fs = require('fs');

// Attempting to read a 3GB file
fs.readFile('./huge-video.mp4', (err, data) => {
  if (err) {
    console.log('Error:', err.message);
  } else {
    console.log('Read', data.length, 'bytes');
  }
});
```

**A.** Depending on available system memory and the Node.js version/Buffer size limits, this either (a) crashes with an out-of-memory error, or (b) throws `RangeError: "size" argument must not be larger than 2147483647` style errors because Buffers have a maximum allocatable size (historically `buffer.constants.MAX_LENGTH`, close to 2GB on many platforms, though raised over time). The lesson: `fs.readFile()`/`readFileSync()` is fundamentally unsuitable for very large files — regardless of available RAM, there are hard limits on single-Buffer allocation size, making `fs.createReadStream()` the only correct approach for files that could be gigabytes in size.

## [54. zlib Module — Compression](../02-core-modules/54-zlib-module-compression.md)

**Q1. What's the difference between gzip, deflate, and brotli?**

**A.** Deflate** is the underlying compression ALGORITHM (LZ77 + Huffman coding). **Gzip** is a FILE FORMAT that wraps deflate-compressed data with a header/footer (checksums, metadata) — it's the most widely supported compression format for HTTP and files. **Brotli** is a newer algorithm (developed by Google) that generally achieves better compression ratios than gzip, especially for web content, and is supported by all modern browsers, but has slightly higher CPU cost for compression (decompression is comparable or faster).

**Q2. Why should you never use `zlib.gzipSync()` inside an Express route handler for large payloads?**

**A.** `gzipSync()` is a BLOCKING, synchronous call that runs entirely on the main thread — for large data, this can take tens to hundreds of milliseconds, during which the event loop is frozen and CANNOT process any other incoming requests, timers, or I/O callbacks. The async `zlib.gzip(data, callback)` (or stream-based `createGzip()`) offloads the compression work appropriately and keeps the server responsive to other clients.

**Q3. How does HTTP content negotiation for compression work (`Accept-Encoding`/`Content-Encoding`)?**

**A.** The client sends an `Accept-Encoding` header listing algorithms it supports, e.g. `Accept-Encoding: gzip, deflate, br`. The server picks one it also supports, compresses the response body with it, and sets `Content-Encoding: gzip` (or whichever was chosen) in the response headers so the client knows how to decompress it. If the client sends no `Accept-Encoding` or the server doesn't support any listed algorithm, the response is sent uncompressed.

**Q4. Why might compressing an already-compressed file (like a `.zip` or `.jpg`) be wasteful or even counterproductive?**

**A.** Compression algorithms work by finding and eliminating redundancy/patterns in data. Already-compressed formats have had most of their redundancy removed, so there's little left to compress — the gzip/brotli overhead (headers, framing) can actually make the "compressed" output slightly LARGER than the input, while also wasting CPU cycles on both the compressing and decompressing ends for zero or negative benefit.

**Q5. What's the tradeoff of using `zlib.constants.Z_BEST_COMPRESSION` (level 9) versus `Z_BEST_SPEED` (level 1)?**

**A.** Higher compression levels (closer to 9) spend more CPU time analyzing data for redundancy, producing smaller output at the cost of slower compression. Lower levels (closer to 1) compress faster but produce larger output. The right choice depends on context: real-time HTTP responses often use a middle level (or the library default, usually 6) to balance CPU cost against bandwidth savings; offline batch compression (e.g. nightly archival jobs) can afford `Z_BEST_COMPRESSION` since speed matters less than final storage size.

**Q. Tricky interview question**

```javascript
const zlib = require('zlib');

const data = Buffer.from('aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa'); // 65 'a's
const randomData = require('crypto').randomBytes(65); // 65 random bytes

const compressedRepeated = zlib.gzipSync(data);
const compressedRandom = zlib.gzipSync(randomData);

console.log('Repeated data: original', data.length, 'compressed', compressedRepeated.length);
console.log('Random data: original', randomData.length, 'compressed', compressedRandom.length);
```

**A.** The repeated `'a'` data compresses to a MUCH smaller size (often under 20 bytes) because gzip's compression algorithm (DEFLATE, based on LZ77 + Huffman coding) exploits REPETITION/PATTERNS in data. The random bytes, however, compress poorly — often ending up LARGER than the original (65 bytes → maybe 70-90 bytes) because truly random data has no patterns to exploit, and gzip's format overhead (headers, checksums) adds a few bytes without any compensating savings. This demonstrates a key principle: compression effectiveness depends entirely on data entropy — highly repetitive/structured data (text, JSON, logs) compresses well; already-random or already-compressed data (encrypted blobs, JPEGs, zip files) doesn't, and can even grow slightly.

## [55. child_process Module](../02-core-modules/55-childprocess-module.md)

**Q1. Why is `exec()` vulnerable to shell injection, and how does `spawn()` avoid this risk?**

**A.** `exec()` runs the command string through an actual shell (`/bin/sh` on Unix), which interprets special characters (`;`, `&&`, `|`, backticks) — if user input is concatenated into the command string, an attacker can inject additional shell commands. `spawn(command, args)` takes the command and its arguments as SEPARATE values (an array), and passes them directly to the OS's process-creation syscall without shell interpretation — arguments are treated as literal strings, not executable shell syntax, eliminating injection risk (unless you explicitly pass `{ shell: true }`).

**Q2. What's the difference between how `exec()` and `spawn()` handle output?**

**A.** `exec()` BUFFERS the entire stdout/stderr output in memory and delivers it all at once via the callback once the process exits — simple but risky for large output (default `maxBuffer` is 1MB, exceeding it throws an error). `spawn()` returns a `ChildProcess` with `stdout`/`stderr` as REAL Readable STREAMS — you process output incrementally as it arrives, with no inherent size limit, making it suitable for long-running processes or large output.

**Q3. What is `fork()` specifically designed for, and how does it differ from `spawn()`?**

**A.** `fork()` is a specialized version of `spawn()` exclusively for launching ANOTHER NODE.JS script (not arbitrary commands). It automatically sets up an IPC (inter-process communication) channel, letting the parent and child exchange structured JavaScript objects via `child.send(obj)` and `process.on('message', ...)` in the child — something plain `spawn()` doesn't provide (you'd only have raw stdin/stdout pipes). It's commonly used to offload CPU-intensive JS work to a separate process while retaining easy message-passing.

**Q4. How do you properly terminate a child process, and what's the difference between `SIGTERM` and `SIGKILL`?**

**A.** Call `child.kill(signal)` — default signal is `SIGTERM`, which asks the process to terminate GRACEFULLY (it can catch this signal and clean up before exiting). `SIGKILL` forcibly terminates immediately with NO chance for cleanup — use it only when the process isn't responding to `SIGTERM` (e.g., `child.kill('SIGKILL')` as a last resort after a timeout). Always prefer `SIGTERM` first to allow graceful shutdown (closing file handles, flushing buffers).

**Q5. Why would you offload CPU-intensive work to a child process instead of just doing it directly in your Express route handler?**

**A.** Node.js's event loop is SINGLE-THREADED — any synchronous CPU-intensive code (image processing, complex calculations, video encoding) running directly in a route handler blocks the ENTIRE event loop, meaning NO other requests (even unrelated ones) can be processed until that code finishes. Offloading to a child process (via `spawn()` for external tools, or `fork()`/`worker_threads` for JS computation) runs that work on a separate OS process/thread, keeping the main event loop free to handle other concurrent requests.

**Q. Tricky interview question**

```javascript
const { exec } = require('child_process');

console.log('Before exec');
exec('sleep 1 && echo "done"', (err, stdout) => {
  console.log('Exec callback:', stdout.trim());
});
console.log('After exec');
```

**A.** Output order is `Before exec`, `After exec`, then (after ~1 second) `Exec callback: done`. `exec()` is ASYNCHRONOUS — it spawns the child process and returns immediately, continuing to execute the rest of the synchronous code (`console.log('After exec')`) WITHOUT waiting for the command to finish. The callback only fires once the shell command completes (after the 1-second sleep), demonstrating that `child_process` methods don't block Node's event loop — the main process stays fully responsive while the child process runs independently in the background.

## [56. exec vs spawn vs fork](../02-core-modules/56-exec-vs-spawn-vs-fork.md)

**Q1. If you need to run `grep | wc -l` style shell pipelines, which function should you use and why?**

**A.** `exec()` (or `spawn()` with `{ shell: true }`) — because pipe (`|`) syntax is a SHELL feature, not something the OS process-creation API understands natively. `exec()` runs your command string through an actual shell (`/bin/sh`), which interprets the pipe and wires the two commands' stdout/stdin together before returning the final combined result.

**Q2. Why is `spawn()` generally considered safer than `exec()` for handling external/user input?**

**A.** `spawn(command, argsArray)` passes the command and each argument as SEPARATE values directly to the OS process-creation syscall, bypassing shell interpretation entirely (by default) — special shell characters (`;`, `&&`, backticks, `|`) in an argument are treated as a literal, inert string, not executable syntax. `exec(commandString)` concatenates everything into one string that a REAL shell parses, so any unsanitized user input embedded in that string can inject additional commands.

**Q3. What unique capability does `fork()` provide that neither `exec()` nor `spawn()` offers directly?**

**A.** A built-in, automatic IPC (inter-process communication) channel specifically for exchanging structured JavaScript objects between parent and child — `child.send(obj)` on one side and `process.on('message', fn)` on the other, with Node handling the serialization/deserialization. `spawn()` only gives you raw stdin/stdout/stderr pipes (text/binary streams); you'd have to manually serialize/parse JSON yourself to pass structured data, and even then it's less ergonomic than `fork()`'s native message passing.

**Q4. Can you use `fork()` to run a Python script or a shell command?**

**A.** No — `fork()` is specifically hardcoded to spawn a NEW NODE.JS PROCESS running the given JavaScript module path (it sets `execPath` to the current Node binary internally). For non-Node programs (Python scripts, shell commands, compiled binaries), you must use `spawn()` or `exec()`/`execFile()` instead.

**Q5. What's the practical difference in memory/output handling between `exec()` and `spawn()` when a command produces 500MB of output?**

**A.** `exec()` would almost certainly FAIL — it buffers the ENTIRE output in memory before calling the callback, and the default `maxBuffer` is only 1MB (configurable, but even raising it to 500MB+ risks memory pressure and defeats streaming benefits). `spawn()` handles this gracefully because `child.stdout` is a real Readable STREAM — you process data incrementally as it arrives (writing to a file, piping elsewhere, or processing chunk by chunk), never needing to hold all 500MB in memory simultaneously.

**Q. Tricky interview question**

```javascript
const { spawn } = require('child_process');

const child = spawn('echo hello && echo world'); // single string, not array args!
child.stdout.on('data', (d) => console.log(d.toString()));
child.on('error', (err) => console.log('Error:', err.message));
```

**A.** This triggers an `'error'` event, NOT the expected shell behavior. Because `spawn()` does NOT use a shell by default, it tries to execute a single "command" literally named `'echo hello && echo world'` (the entire string as ONE executable name) — there's no such executable, so it fails with something like `Error: spawn echo hello && echo world ENOENT`. To get shell features with `spawn()`, you must explicitly pass `{ shell: true }` as an option, OR split into `spawn('echo', ['hello'])` and `spawn('echo', ['world'])` as separate calls, OR just use `exec()` instead, which runs through a shell naturally. This is the most common `spawn()` gotcha — forgetting it has no shell parsing unless explicitly enabled.

## [57. cluster Module](../02-core-modules/57-cluster-module.md)

**Q1. How does `cluster` allow multiple worker processes to listen on the SAME port without a "port already in use" error?**

**A.** The PRIMARY process actually creates and holds the listening socket (or on most platforms, uses the OS's `SO_REUSEPORT` capability). When a worker calls `.listen(port)`, Node's cluster internals intercept this and either have the primary pass the socket handle to the worker (round-robin scheduling, the default on most platforms) or let the OS itself distribute incoming connections across workers bound to the same port. Either way, you don't manually manage port conflicts — `cluster` handles it transparently.

**Q2. If `cluster` doesn't share memory between workers, how do you handle data that needs to be consistent across all workers (e.g., a rate-limiting counter, cached session data)?**

**A.** Use an external, shared data store accessible by all workers equally — most commonly Redis (fast, supports atomic operations useful for counters/rate-limits) or a database. In-memory objects/variables in Node are per-process; cluster workers are fully separate OS processes with independent memory, so any state needing cross-worker consistency must live outside any single worker's process memory.

**Q3. What happens to in-flight requests on a worker when it crashes, and how should you handle this for graceful degradation?**

**A.** In-flight requests on the CRASHED worker are lost (the connection drops, client sees a connection reset/error) — there's no built-in request retry or failover for requests already assigned to that worker. The primary process should listen for the `'exit'` event and immediately fork a replacement worker to restore capacity for FUTURE requests. For truly zero-downtime handling of the crash itself, you'd typically pair `cluster` with a reverse proxy/load balancer that can retry failed requests on a different backend, or rely on client-side retry logic.

**Q4. Why might you choose PM2's cluster mode over using Node's `cluster` module directly?**

**A.** PM2 (a process manager) wraps `cluster`-like functionality with additional production features out of the box: automatic restart on crash with configurable backoff, zero-downtime reloads (`pm2 reload`), built-in logging/monitoring, and a simple CLI (`pm2 start app.js -i max`) instead of writing custom primary/worker branching logic yourself. Many teams prefer PM2 in production because it reduces the amount of custom cluster-management code they need to write and maintain.

**Q5. Does `cluster` help with I/O-bound workloads (e.g., many concurrent database queries) the same way it helps CPU-bound workloads?**

**A.** It helps SOMEWHAT (more processes = more concurrent event loops = more connections handled in parallel, and isolates one slow/blocked worker from affecting others), but the benefit is most dramatic for CPU-bound code, since a SINGLE Node process's event loop can only use one CPU core — CPU-bound synchronous work on one worker doesn't block other workers at all. For purely I/O-bound work, a single well-tuned Node process (with its naturally async, non-blocking I/O model) can already handle a very high number of concurrent connections, so clustering mainly adds resilience and CPU parallelism rather than solving an I/O bottleneck directly.

**Q. Tricky interview question**

```javascript
const cluster = require('cluster');

if (cluster.isPrimary) {
  let counter = 0;
  cluster.fork();
  cluster.fork();

  setInterval(() => console.log('Primary counter:', counter), 2000);
} else {
  let counter = 0;
  // Simulate each worker incrementing its own counter
  setInterval(() => { counter++; process.send({ counter }); }, 1000);
}
```

**A.** The primary's `counter` variable NEVER changes (stays at `0` forever) even though messages are sent via `process.send()`, because the primary code never attaches a `.on('message', ...)` listener to actually receive and act on those messages — but more fundamentally, even if it did listen, each WORKER maintains its OWN independent `counter` (separate memory space, separate process) — there is no shared memory between primary and workers, or between workers themselves. This illustrates the critical cluster/multi-process principle: variables are never automatically shared across processes; all cross-process state must be explicitly passed via IPC messages (`send()`/`on('message')`) or stored in an external shared system (Redis, a database).

## [58. worker_threads Module](../02-core-modules/58-workerthreads-module.md)

**Q1. What's the fundamental architectural difference between `worker_threads` and `child_process`/`cluster`?**

**A.** `worker_threads` creates multiple THREADS within the SAME operating system process — they share the same PID, can share memory via `SharedArrayBuffer`, and have lower startup/memory overhead. `child_process`/`cluster` creates entirely separate OS PROCESSES, each with its own PID, completely independent memory space, and higher overhead per instance — all cross-process communication requires serialization (even via IPC).

**Q2. How do you share data between the main thread and a worker thread, and what are the two approaches?**

**A.** (1) **Message passing** (default, most common): `worker.postMessage(data)` / `parentPort.postMessage(data)` — data is STRUCTURED-CLONED (a deep copy is made), safe but has copying overhead for large data. (2) **Shared memory**: using `SharedArrayBuffer` passed via `workerData` or `postMessage` — both threads get a VIEW into the exact same underlying memory block, with zero copying, but requires `Atomics` operations for safe concurrent read/write to avoid race conditions.

**Q3. Why would you use a worker pool instead of creating a new `Worker` for every task?**

**A.** Creating a `Worker` has real startup cost — initializing a new V8 isolate and event loop takes measurable time (milliseconds), which adds up under high request volume if done per-task. A worker pool (keeping a fixed number of long-lived workers that receive tasks via messages and report results) amortizes this startup cost across many tasks, giving much better throughput for repeated/frequent CPU-bound work — this is the pattern libraries like `piscina` and `workerpool` implement.

**Q4. When should you choose `worker_threads` over `cluster` for a given problem?**

**A.** Choose `worker_threads` when: the work is CPU-bound JavaScript computation (not just "handle more HTTP connections"), you need to share large binary data efficiently (via `SharedArrayBuffer`) without copying, or you want lower per-instance overhead than full OS processes. Choose `cluster` when: you primarily want to scale HTTP request handling across CPU cores for a stateless server, and process-level isolation (one crashed worker/process doesn't affect others' memory at all) is more important than low overhead or shared memory.

**Q5. Does using `worker_threads` eliminate the need to worry about blocking the event loop?**

**A.** No — it moves the CPU-intensive work OFF the main thread's event loop (good!), but the worker thread ITSELF still has its own single event loop that can be blocked by synchronous CPU-heavy code running inside it. The benefit is that blocking the WORKER's event loop doesn't affect the MAIN thread (or other workers) — but within that worker, the same single-threaded, non-blocking-is-better principles still apply if the worker needs to handle multiple tasks concurrently.

**Q. Tricky interview question**

```javascript
const { Worker, isMainThread } = require('worker_threads');

if (isMainThread) {
  console.log('Main thread, PID:', process.pid);
  const worker = new Worker(__filename);
} else {
  console.log('Worker thread, PID:', process.pid);
}
```

**A.** Both lines print the SAME PID (`process.pid`) for main thread and worker thread! This is a key distinction from `child_process`/`cluster`: worker threads run within the SAME operating system PROCESS as the main thread — they are genuinely THREADS (lighter-weight), not separate processes. Only the `cluster`/`child_process` modules create new OS processes with distinct PIDs. This is exactly why `worker_threads` has lower overhead than `cluster` for spinning up parallel execution contexts, and why `SharedArrayBuffer`-based true memory sharing is possible (threads within one process can share memory; separate processes cannot without IPC/shared OS resources).

## [59. cluster vs worker_threads](../02-core-modules/59-cluster-vs-workerthreads.md)

**Q1. If your app's bottleneck is "too many concurrent HTTP requests overwhelming one Node process," which should you use — `cluster` or `worker_threads`?**

**A.** `cluster` — it creates multiple independent server processes, each with its own event loop, all sharing the same listening port, effectively multiplying your request-handling CAPACITY across CPU cores. `worker_threads` doesn't directly help with "more concurrent requests" because it's designed for offloading specific computations, not for running multiple independent HTTP listeners.

**Q2. If your app's bottleneck is "one specific calculation (e.g., image resizing) takes 2 seconds and blocks everything else," which should you use?**

**A.** `worker_threads` — move JUST that CPU-intensive calculation to a worker thread so it doesn't block the main thread's event loop, letting the server continue handling OTHER unrelated requests concurrently while the calculation runs in the background. `cluster` wouldn't directly fix this either — a single request handled by one cluster worker would still block THAT worker's event loop for the duration of the synchronous computation, unless combined with `worker_threads` inside that worker.

**Q3. Can `cluster` workers share memory the way `worker_threads` can with `SharedArrayBuffer`?**

**A.** No — `cluster` workers are entirely separate OS processes with completely independent memory spaces; there is no equivalent of `SharedArrayBuffer` across processes in core Node.js. Any state that must be consistent across cluster workers requires an external shared store (Redis, a database) or explicit message-passing via the cluster IPC channel (which still requires serialization, not true shared memory).

**Q4. What's the overhead difference between `cluster.fork()` and `new Worker()`, and why does it matter?**

**A.** `cluster.fork()` creates a new OS PROCESS — this involves OS-level process creation overhead (allocating a new memory space, a new V8 instance, etc.) which is relatively expensive (milliseconds to tens of milliseconds, plus ongoing memory overhead per process). `new Worker()` creates a new THREAD within the existing process — still has V8 isolate initialization cost, but generally lighter than a full OS process. This matters for use cases needing many short-lived parallel tasks (worker pools) where process-per-task would be prohibitively expensive, making threads the better fit.

**Q5. In a well-architected production Node.js system, is it common to use BOTH `cluster` and `worker_threads` together? How?**

**A.** Yes, commonly. `cluster` (or an equivalent process manager/orchestrator like PM2 or Kubernetes) scales the number of INDEPENDENT SERVER INSTANCES across CPU cores/machines to handle request volume and provide process-level fault isolation. WITHIN each of those server instances/processes, `worker_threads` (often via a worker pool) handles specific CPU-intensive tasks (image processing, complex calculations, PDF generation) without blocking that particular process's own event loop — the two techniques operate at different layers and compose naturally.

**Q. Tricky interview question**

```javascript
// Scenario: A Node.js app runs with `cluster` (4 worker processes), and EACH
// cluster worker ALSO spins up 2 worker_threads for heavy computation.
// How many separate "execution contexts" (processes + threads) exist in total?
```

**A.** 1 primary process + 4 cluster worker processes, and each of those 4 worker processes additionally has 2 `worker_threads` running within it (plus each process's own main thread) — so: 1 (primary) + 4 (cluster workers, each itself a process with its own main thread) + 4×2 (worker_threads, 8 total) = 5 OS processes total, with 4 of those processes each containing 3 threads (1 main + 2 workers) = 12 total threads across those 4 processes, plus the primary's own thread = 13 threads overall, across 5 processes. This illustrates that `cluster` and `worker_threads` operate at DIFFERENT levels and compose cleanly: cluster multiplies PROCESSES, worker_threads multiplies THREADS within each process — they're not mutually exclusive, and many production systems use exactly this layered approach.

## [60. util Module](../02-core-modules/60-util-module.md)

**Q1. What does `util.promisify()` require of the function it wraps?**

**A.** The function must follow Node's standard "error-first callback" convention: the LAST parameter must be a callback function shaped as `(err, result) => {}`, where `err` is `null`/`undefined` on success. `promisify()` returns a new function that, when called (without the callback), returns a Promise that resolves with `result` or rejects with `err`. Functions with non-standard callback shapes (multiple result arguments, two separate success/error callbacks) need custom handling via `util.promisify.custom` or a manual Promise wrapper.

**Q2. How does `util.inspect()` differ from `JSON.stringify()` for debugging objects?**

**A.** `util.inspect()` can represent values `JSON.stringify()` cannot handle well or at all — functions, `undefined`, `Symbol`, circular references (it detects and marks them as `[Circular]` instead of throwing), class instances with their constructor name shown, and `Map`/`Set` contents. `JSON.stringify()` throws on circular references, silently drops `undefined`/function values, and produces output meant for data interchange, not human debugging readability (though `console.log()` uses `util.inspect()`-like formatting internally, not JSON).

**Q3. What's the practical use of `util.callbackify()`, and when would you need it?**

**A.** It converts a modern `async` function into one that accepts a traditional Node-style `(err, result)` callback as its last argument — the reverse of `promisify()`. Useful when you've written new code using `async/await` but need to pass that function into an OLDER API or library that expects a callback-style function (e.g., an older framework's plugin/hook system that hasn't been updated to support Promises).

**Q4. Why would a library author use `util.deprecate()` instead of just removing an old function immediately?**

**A.** `util.deprecate()` allows a GRACEFUL migration path — existing consumers of the old function keep working (no breaking change), but they see a console warning informing them the function will eventually be removed/changed, giving them time to migrate to the new API at their own pace. Immediately removing a function would be a breaking change that could crash dependent applications without warning.

**Q5. Give an example of a `util.types` check that's more reliable than a native JavaScript operator for the same purpose.**

**A.** `util.types.isAsyncFunction(fn)` reliably detects if a function was declared with the `async` keyword, something that's awkward to check natively (checking `fn.constructor.name === 'AsyncFunction'` works but is fragile/stringly-typed). Similarly, `util.types.isArrayBuffer(val)` or `util.types.isDate(val)` provide canonical, engine-level checks that work correctly even for values originating from different VM contexts/realms (e.g., objects passed across the `vm` module's sandboxes), where `instanceof` checks can incorrectly return `false` due to different global prototype chains.

**Q. Tricky interview question**

```javascript
const util = require('util');

function myCallbackFn(a, b, callback) {
  setTimeout(() => callback(null, a + b), 10);
}

const myAsyncFn = util.promisify(myCallbackFn);

myAsyncFn(2, 3).then(console.log);
console.log('This line runs first or second?');
```

**A.** `'This line runs first or second?'` prints FIRST, then (after ~10ms) `5` prints. `util.promisify()` wraps the callback-style function, but the underlying function still executes ASYNCHRONOUSLY (via `setTimeout`) — calling `myAsyncFn(2, 3)` returns a PENDING Promise immediately and execution continues past it to the next synchronous line. The `.then(console.log)` callback only runs once the Promise resolves, which happens later on the event loop's timer phase. This demonstrates that `promisify()` changes the API SHAPE (callback → Promise) but doesn't change the underlying TIMING/behavior of the wrapped function — it's still asynchronous exactly as before, just exposed through a different interface.

## [61. readline Module](../02-core-modules/61-readline-module.md)

**Q1. Why does `readline` exist when you could technically listen for `'data'` events on `process.stdin` directly?**

**A.** Raw `'data'` events deliver ARBITRARY CHUNKS of a stream — a chunk might contain a partial line, multiple lines, or split a line across two chunks (e.g., if the user types "hello" and the terminal buffers it in two pieces). `readline` internally buffers incoming data and correctly reassembles/splits it into COMPLETE LINES (handling `\n`, `\r\n`), firing `'line'` events only when a full line is available — saving you from writing this buffering/splitting logic yourself, which is easy to get wrong at chunk boundaries.

**Q2. How do you use `readline` to process a large file line-by-line, and why is this more memory-efficient than `fs.readFileSync().split('\n')`?**

**A.** Pair `readline.createInterface({ input: fs.createReadStream(filePath) })` with either the `'line'` event or `for await (const line of rl)`. This processes the file INCREMENTALLY via streaming — only one line's worth of data needs to be in memory at a time (plus internal buffering). `fs.readFileSync(path).split('\n')` loads the ENTIRE file into memory first, then creates an array of ALL lines simultaneously — for a multi-gigabyte log file, this could exhaust available memory, while the streaming `readline` approach keeps memory usage roughly constant.

**Q3. What does `rl.question(query, callback)` do, and how would you convert it to work with `async/await`?**

**A.** `rl.question()` prints the `query` string to the output and waits for the user to type a response and press Enter, then invokes `callback(answer)` with what they typed. It's inherently callback-based; to use it with `async/await`, wrap it in a Promise: `function ask(rl, q) { return new Promise(resolve => rl.question(q, resolve)); }`, then `const answer = await ask(rl, 'Name? ');` — this is a common pattern for building sequential, multi-step interactive CLI wizards cleanly.

**Q4. Why does a Node.js script using `readline.createInterface({ input: process.stdin })` not exit immediately after the script's main code finishes running?**

**A.** An open readline interface on `process.stdin` keeps a reference/listener active on stdin, which Node's event loop considers "work to do," keeping the process ALIVE waiting for more input. The process will only exit naturally once `rl.close()` is called explicitly, or `process.stdin` reaches EOF (e.g., piped input ends, or Ctrl+D is pressed in an interactive terminal) which triggers readline's internal close and the `'close'` event.

**Q5. Can `readline` be used with any Readable stream, or only `process.stdin`?**

**A.** Any Readable stream — `readline.createInterface({ input: someReadableStream })`. This is commonly used with `fs.createReadStream(filePath)` to process text files line-by-line (logs, CSVs), or even with a stream representing network data, as long as it's a valid Node.js Readable stream. `process.stdin` is just the most common use case because it's specifically for interactive terminal input, but the module is general-purpose for any line-oriented text stream.

**Q. Tricky interview question**

```javascript
const readline = require('readline');
const rl = readline.createInterface({ input: process.stdin });

console.log('Script started');
rl.on('line', (line) => {
  console.log('Got line:', line);
  if (line === 'exit') rl.close();
});
rl.on('close', () => {
  console.log('Readline closed');
  process.exit(0);
});
```

**A.** `'Script started'` prints IMMEDIATELY (synchronous). Then the process WAITS (doesn't exit) for input from stdin — if run interactively, it waits for the user to type lines; if piped (`echo "a\nexit" | node script.js`), it processes each line as it arrives. Each typed line triggers `'Got line: ...'`. Typing `'exit'` calls `rl.close()`, which triggers the `'close'` event, printing `'Readline closed'` and explicitly exiting. The key lesson: an open `readline.Interface` on `process.stdin` keeps the Node.js EVENT LOOP ALIVE (the process won't exit naturally) until the interface is closed or stdin reaches EOF — this is why explicit `rl.close()` calls (or piping EOF) are necessary for scripts to terminate.

## [62. timer Module (setTimeout, setInterval, setImmediate)](../02-core-modules/62-timer-module-settimeout-setinterval-setimmediate.md)

**Q1. Does `setTimeout(fn, 0)` run immediately (synchronously)?**

**A.** No — even with a 0ms delay, `setTimeout` always schedules the callback to run ASYNCHRONOUSLY, in the next iteration of the event loop's timer phase, AFTER the current synchronous code finishes AND after the microtask queue (Promises, `process.nextTick`) has been fully drained. It never runs synchronously, regardless of the delay value.

**Q2. What's the difference between `setImmediate()` and `setTimeout(fn, 0)`?**

**A.** Both schedule a callback to run "as soon as possible" asynchronously, but they execute in DIFFERENT event loop phases: `setImmediate()` runs in the CHECK phase (right after the current POLL/I/O phase). `setTimeout(fn, 0)` runs in the TIMERS phase (at the start of the next loop iteration). When called from WITHIN an I/O callback, `setImmediate()` is GUARANTEED to fire first (since check comes right after poll). When called from the TOP-LEVEL/main module (not inside I/O), the order between them is NOT guaranteed and can vary based on system performance.

**Q3. Why can `setInterval` callbacks "pile up" or overlap, and how do you prevent it?**

**A.** `setInterval` schedules a new invocation every `intervalMs` REGARDLESS of whether the previous invocation's callback has finished — if the callback does async work (a DB query, an API call) that takes LONGER than the interval, multiple invocations can end up running concurrently, potentially causing race conditions or resource exhaustion. Prevent it with a guard flag (`if (running) return;`) or by using a recursive `setTimeout` pattern instead, which only schedules the NEXT call after the current one finishes.

**Q4. What is `process.nextTick()`, and how does its priority compare to `setImmediate()` and Promise callbacks?**

**A.** `process.nextTick()` schedules a callback to run at the very END of the current operation, BEFORE the event loop continues to any other phase — it has the HIGHEST priority among Node's async scheduling mechanisms. Priority order (highest to lowest): `process.nextTick()` callbacks → Promise `.then()`/microtask callbacks → `setTimeout`/`setInterval` (timers phase) → I/O callbacks (poll phase) → `setImmediate()` (check phase) → close callbacks. Excessive use of `process.nextTick()` recursively can starve the event loop (I/O never gets a chance to run), which is why it should be used sparingly.

**Q5. How would you implement a Promise-based delay function, and does Node provide one built-in?**

**A.** Manually: `function delay(ms) { return new Promise(resolve => setTimeout(resolve, ms)); }`, then `await delay(1000);`. Node 15+ provides this built-in via `require('timers/promises')`: `const { setTimeout } = require('timers/promises'); await setTimeout(1000);` — functionally identical but standardized and avoids reinventing the wrapper in every project.

**Q. Tricky interview question**

```javascript
console.log('1');

setTimeout(() => console.log('2'), 0);

Promise.resolve().then(() => console.log('3'));

process.nextTick(() => console.log('4'));

console.log('5');
```

**A.** Output is `1`, `5`, `4`, `3`, `2`. Here's why: `1` and `5` are SYNCHRONOUS code, running immediately before anything async. Among the async callbacks, Node processes the **microtask queue** (which includes `process.nextTick` callbacks AND Promise `.then()` callbacks) BEFORE moving to the next **macrotask** (timer) phase. Within the microtask queue, `process.nextTick()` callbacks are processed BEFORE Promise callbacks (Node-specific prioritization) — so `4` (nextTick) prints before `3` (Promise.then). Only after the ENTIRE microtask queue drains does Node proceed to the timer phase, firing the `setTimeout` callback, printing `2` LAST — even though it was scheduled with a `0`ms delay, it still waits behind all microtasks.

## [63. assert Module](../02-core-modules/63-assert-module.md)

**Q1. What's the difference between `assert.equal()` and `assert.strictEqual()`?**

**A.** `assert.equal(a, b)` uses loose (`==`) comparison, which performs type coercion before comparing (e.g., `'5' == 5` is `true`). `assert.strictEqual(a, b)` uses strict (`===`) comparison with NO type coercion — values must be the same type AND value to pass. `strictEqual` is universally recommended because loose equality can silently pass tests/checks that should actually fail due to a type mismatch, hiding real bugs.

**Q2. When would you use `assert` in application code versus using a dedicated testing framework like Jest or Mocha?**

**A.** `assert` (the core module) is best for: quick scripts/tooling without wanting an external dependency, and INTERNAL runtime invariant checks within application logic ("this condition should always be true if the rest of the code is correct — if not, something is seriously broken"). Dedicated frameworks (Jest, Mocha + Chai) are better for actual TEST SUITES — they provide test runners, better reporting, mocking, snapshot testing, and nicer assertion syntax (`expect(x).toBe(y)`), which `assert` alone doesn't offer; many frameworks use `assert`-like logic under the hood but wrap it in much richer tooling.

**Q3. What's the difference between `assert.deepEqual()` and `assert.deepStrictEqual()`?**

**A.** Both recursively compare the structure/contents of objects/arrays for equality, but `deepEqual()` uses loose comparison rules for individual values (so `{ a: 1 }` and `{ a: '1' }` would be considered equal), while `deepStrictEqual()` also checks that types match at every level (so that same comparison would FAIL) AND additionally checks that the objects have the same prototype/constructor. `deepStrictEqual()` is the recommended default for the same reason `strictEqual()` is preferred over `equal()`.

**Q4. How do you test that an async function properly rejects/throws using the `assert` module?**

**A.** Use `await assert.rejects(asyncFunctionCall(), expectedErrorOrMatcher)` — it awaits the given Promise and asserts that it REJECTS, optionally verifying the rejection reason matches a given error class, regex, or object shape. There's a corresponding `assert.doesNotReject()` to verify a Promise resolves successfully (doesn't reject) — both are async-aware counterparts to the synchronous `assert.throws()`/`assert.doesNotThrow()`.

**Q5. Is it a good practice to use `assert()` for validating user-supplied HTTP request data? Why or why not?**

**A.** Generally NO — `assert` throws an `AssertionError` with a stack trace and a format meant for developer-facing diagnostics, not a clean, user-friendly HTTP error response. For user input validation, use a dedicated schema-validation library (Joi, Zod, express-validator, class-validator) that integrates with your HTTP error-response conventions (consistent JSON error shapes, field-level messages, proper status codes). Reserve `assert` for INTERNAL invariants — conditions that reflect bugs in YOUR OWN code if violated, not conditions that depend on external/user input that's expected to sometimes be invalid.

**Q. Tricky interview question**

```javascript
const assert = require('assert');

console.log('Test 1:');
try {
  assert.equal(0, false); // loose equality
  console.log('Passed');
} catch (err) { console.log('Failed:', err.message); }

console.log('Test 2:');
try {
  assert.strictEqual(0, false); // strict equality
  console.log('Passed');
} catch (err) { console.log('Failed:', err.message); }
```

**A.** Test 1 prints `'Passed'` and Test 2 prints `'Failed: ...'`. `assert.equal()` uses LOOSE (`==`) comparison semantics — JavaScript's `==` operator coerces `false` to `0` for comparison, so `0 == false` is `true`, and the assertion passes. `assert.strictEqual()` uses STRICT (`===`) comparison — no type coercion occurs, and since `0` (a number) and `false` (a boolean) are different TYPES, `0 === false` is `false`, causing the assertion to throw. This demonstrates exactly why `strictEqual`/`deepStrictEqual` are recommended over their loose counterparts — loose equality's implicit coercion can mask real bugs (type mismatches) that strict equality correctly catches.

## [64. dns Module](../02-core-modules/64-dns-module.md)

**Q1. What is the difference between `dns.lookup()` and `dns.resolve()`?**

**A.** `dns.lookup()` uses the OS's native resolver (`getaddrinfo` in C), which checks `/etc/hosts`, NSS config, and OS DNS cache — it runs inside libuv's **thread pool** because `getaddrinfo` is a blocking syscall. `dns.resolve()` (and `resolve4`/`resolve6`/`resolveMx` etc.) use the **c-ares** library to send DNS queries directly over the network, completely bypassing `/etc/hosts` and OS cache — these do NOT use the thread pool, they're event-loop driven I/O. Use `lookup()` for general hostname resolution; use `resolve*()` for detailed DNS records or when you need to avoid OS-level caching quirks.

**Q2. Why does `dns.lookup()` use the thread pool but `dns.resolve4()` doesn't?**

**A.** `getaddrinfo()` (used by `lookup`) is a synchronous OS-level function with no async variant on most platforms, so Node must run it on a worker thread (from libuv's default 4-thread pool) to avoid blocking the event loop. `resolve4()` uses the c-ares library, which has native async socket-based DNS resolution — so it can use the normal event loop (poll phase) without needing a separate thread.

**Q3. How would you speed up DNS resolution for a service making thousands of outbound calls per second?**

**A.** (1) Implement an in-memory TTL-based cache (like the `DnsCache` class) so repeated lookups to the same hostname don't hit the network every time. (2) Prefer `dns.resolve4()`/`resolve6()` over `dns.lookup()` for bulk/high-throughput cases since they avoid the thread pool bottleneck (only 4 threads by default). (3) Increase `UV_THREADPOOL_SIZE` if still using `lookup()` heavily. (4) Use connection pooling (keep-alive) so you're not re-resolving DNS on every request anyway.

**Q4. What does `dns.resolve4()` with `{ ttl: true }` option return?**

**A.** It returns objects like `{ address: '1.2.3.4', ttl: 300 }` instead of plain IP strings — the `ttl` field tells you how many seconds the DNS record is valid for, per the DNS server's response. This is useful for building a cache that respects the actual DNS TTL rather than using an arbitrary fixed cache duration.

**Q5. Can DNS resolution failures crash a Node.js app?**

**A.** Only if not handled. `dns.lookup()`/`resolve()` calls that fail pass an `Error` as the first callback argument (e.g., `ENOTFOUND`, `ETIMEOUT`) — if you don't check `err` or don't catch rejected promises, an unhandled promise rejection can crash the process (in newer Node versions, unhandled rejections terminate the process by default). Always wrap DNS calls in try/catch (with the promises API) or check the `err` parameter in callbacks, and have a fallback/retry strategy for transient DNS failures.

**Q. Tricky interview question**

```javascript
const dns = require('dns');

console.log('start');

dns.lookup('localhost', (err, address) => {
  console.log('lookup:', address);
});

dns.resolve4('localhost', (err, addresses) => {
  console.log('resolve4 err:', err ? err.code : null);
});

console.log('end');
```

**A.** Output is `start`, `end`, then `lookup: 127.0.0.1`, then `resolve4 err: ENOTFOUND`. Explanation: `dns.lookup('localhost')` checks the OS resolver which knows `localhost` maps to `127.0.0.1` via `/etc/hosts` or OS-level config — it succeeds. `dns.resolve4('localhost')` sends an actual DNS query over the network/c-ares, bypassing `/etc/hosts` — `localhost` isn't a real DNS record so it fails with `ENOTFOUND`. This is the classic trap: `resolve*()` functions don't consult the hosts file.

## [65. net Module](../02-core-modules/65-net-module.md)

**Q1. What is the difference between `net` and `http` modules?**

**A.** `net` is the low-level TCP module — raw sockets, no concept of requests/responses/headers; you decide the wire protocol. `http` is built ON TOP of `net` — it adds HTTP-specific parsing (status lines, headers, chunked encoding) and gives you `req`/`res` objects. Use `net` for custom protocols, database-style connections, or performance-critical internal services; use `http` for anything that needs to speak the HTTP protocol (REST APIs, web servers).

**Q2. Why does TCP not preserve message boundaries, and how do you handle that in Node?**

**A.** TCP is a byte-stream protocol — it guarantees ordered, reliable delivery of BYTES, not messages. The OS/network can merge or split your `write()` calls arbitrarily. To send discrete messages, you implement **application-level framing**: either a delimiter (like `\n` for line-based protocols) or a length-prefix header (send message length first, then read exactly that many bytes) — as shown in the advanced example's `sendFramed`/buffer-accumulation logic.

**Q3. What events does a `net.Socket` emit, and what do they mean?**

**A.** `'connect'` — connection established (client side). `'data'` — bytes received (Buffer chunk). `'end'` — other side called `socket.end()` (no more data coming, but socket can still write). `'close'` — socket fully closed (fires after 'end' and local close). `'error'` — connection error (e.g., `ECONNRESET`, `ECONNREFUSED`, `ETIMEDOUT`) — MUST be handled or it can crash the process. `'timeout'` — fires if `socket.setTimeout(ms)` was set and no activity occurred.

**Q4. Why do database drivers like `mysql2` or `pg` use `net` instead of `http`?**

**A.** Databases don't speak HTTP — they have their own optimized binary wire protocols (MySQL protocol, PostgreSQL protocol) designed for low latency and high throughput, with persistent connections, prepared statements, and binary row encoding. HTTP's text-based headers and request/response-per-call model would add unnecessary overhead for thousands of queries per second. So drivers use `net.createConnection()` to open a raw TCP socket and then implement the database's specific protocol on top of it.

**Q5. How would you detect and clean up idle/dead TCP connections in a Node server?**

**A.** Use `socket.setTimeout(ms)` — if no data is sent/received within that window, Node emits a `'timeout'` event (note: this does NOT automatically close the socket, you must call `socket.end()` or `socket.destroy()` yourself). Also track connection count via `server.getConnections()` and consider implementing application-level heartbeats/pings for long-lived connections (common in WebSocket-like protocols) to detect half-open connections that the OS hasn't noticed yet.

**Q. Tricky interview question**

```javascript
const net = require('net');
const server = net.createServer((socket) => {
  socket.write('A');
  socket.write('B');
  socket.write('C');
  socket.end();
});
server.listen(7000, () => {
  const client = net.createConnection({ port: 7000 }, () => {});
  let received = '';
  client.on('data', (chunk) => { received += chunk; });
  client.on('end', () => console.log('Received:', received));
});
```

**A.** Output is `Received: ABC` — but it is NOT guaranteed to come as three separate `'data'` events. TCP may deliver `'A'`, `'B'`, `'C'` as ONE chunk `'ABC'`, or as multiple chunks in any split (`'AB'` + `'C'`, etc.), because TCP is a **byte stream with no message boundaries**. The Nagle algorithm and OS buffering can merge small writes. This is exactly why real protocols need framing (length-prefix, delimiters, or a well-known format like HTTP's `\r\n\r\n`).
