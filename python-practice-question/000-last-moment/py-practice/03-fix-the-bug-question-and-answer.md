# Fix The Bug Q&A

## Important scenario Q&A

**Q. A function removes entries while iterating and skips some. How do you fix the bug?**

**A.** Build a filtered result or iterate over a stable copy if in-place mutation is required. Test adjacent removable entries.

## [Q121. Fix mutable default argument bug](../../py-practice/03-fix-the-bug/121-fix-mutable-default-argument-bug.md)

**Q.**

This function should return a fresh list each call, but data leaks between calls. Find and fix the bug.

```python
def add_item(item, bucket=[]):   # BUG
    bucket.append(item)
    return bucket

print(add_item("a"))   # ['a']
print(add_item("b"))   # expected ['b'], but prints ['a', 'b']
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================
# Symptom (buggy version):
def add_item(item, bucket=[]):          # the [] is created once and stored in __defaults__
    bucket.append(item)                 # mutates the shared list
    return bucket                       # returns the shared list

print(add_item("a"))                    # Output: ['a']
print(add_item("b"))                    # Output: ['a', 'b']   <- BUG: leaked state
print(add_item.__defaults__)            # Output: (['a', 'b'],)  <- the default itself changed

# Fix: use None as sentinel and create the list inside the function
def add_fixed(item, bucket=None):       # Step 1: immutable default
    if bucket is None:                  # Step 2: no list passed in?
        bucket = []                     # Step 3: create a NEW list per call
    bucket.append(item)                 # add item
    return bucket                       # return it

# ============================================
# TEST CASES
# ============================================
print(add_fixed("a"))                   # Expected: ['a']
print(add_fixed("b"))                   # Expected: ['b']
print(add_fixed("c", ["x"]))            # Expected: ['x', 'c']
print(add_fixed.__defaults__)           # Expected: (None,)
```

`None` is immutable, so the default never changes; a new list is built inside the body on every call. `__defaults__` proves the old default object was mutated in place.
हिंदी: `None` default रखो और list function के अंदर बनाओ — हर call पर नई list मिलती है।

## [Q122. Fix late binding closure bug](../../py-practice/03-fix-the-bug/122-fix-late-binding-closure-bug.md)

**Q.**

We want three functions returning 0, 1, 2, but all return 2. Fix it.

```python
funcs = []
for i in range(3):
    funcs.append(lambda: i)      # BUG
print([f() for f in funcs])      # expected [0, 1, 2], got [2, 2, 2]
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================
# Symptom (buggy):
funcs = []                                   # list of callbacks
for i in range(3):                           # i is ONE variable, rebound each iteration
    funcs.append(lambda: i)                  # lambda reads i at call time
print([f() for f in funcs])                  # Output: [2, 2, 2]  <- BUG
print(i)                                     # Output: 2  (module-level i; inside a function it would be one shared closure cell)

# Fix: bind the current value as a default argument (evaluated NOW)
funcs = [lambda i=i: i for i in range(3)]    # i=i snapshots the value per lambda

# ============================================
# TEST CASES
# ============================================
print([f() for f in funcs])                  # Expected: [0, 1, 2]
```

Default arguments are evaluated when the lambda is created, so each lambda stores its own copy of `i`. Without it, all lambdas read the same variable, which holds the final value.
हिंदी: `i=i` default बनाते समय value सुरक्षित कर लेता है, इसलिए हर lambda का अपना `i` होता है।

## [Q123. Fix missing await bug](../../py-practice/03-fix-the-bug/123-fix-missing-await-bug.md)

**Q.**

`user` should be a dict but behaves like a weird object, and Python prints a warning. Fix it.

```python
async def fetch_user(uid):
    await asyncio.sleep(0.01)        # simulated I/O
    return {"id": uid, "name": f"user{uid}"}

async def main():
    user = fetch_user(1)             # BUG
    print(user["name"])
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================
import asyncio                                        # event loop + sleep

async def fetch_user(uid: int) -> dict:
    await asyncio.sleep(0.01)                         # simulated I/O
    return {"id": uid, "name": f"user{uid}"}          # result

async def buggy() -> None:
    user = fetch_user(1)                              # BUG: no await -> coroutine object, never runs
    print(type(user).__name__)                        # Output: coroutine
    print(user)                                       # Output: <coroutine object fetch_user at 0x...>  (address varies)
    # stderr: RuntimeWarning: coroutine 'fetch_user' was never awaited

async def buggy2() -> None:
    user = fetch_user(1)                              # still a coroutine
    try:
        print(user["name"])                           # indexing a coroutine
    except TypeError as e:
        print("TypeError:", e)                        # Output: TypeError: 'coroutine' object is not subscriptable

async def fixed() -> None:
    user = await fetch_user(1)                        # FIX: await runs it and returns the dict
    print(user["name"])                               # use the result

# ============================================
# TEST CASES
# ============================================
asyncio.run(buggy())                                  # Expected: coroutine / <coroutine object ...> (+ RuntimeWarning on stderr)
asyncio.run(buggy2())                                 # Expected: TypeError: 'coroutine' object is not subscriptable
asyncio.run(fixed())                                  # Expected: user1
```

`await` suspends the caller until the coroutine finishes and gives back its return value. Forgetting it leaves a never-started coroutine (and the "never awaited" warning when it is garbage collected).
हिंदी: `await` coroutine को चलाकर उसका result देता है; भूलने पर काम कभी होता ही नहीं।

## [Q124. Fix blocking call inside async code](../../py-practice/03-fix-the-bug/124-fix-blocking-call-inside-async-code.md)

**Q.**

Five "concurrent" handlers take 1 second in total instead of 0.2s, and other tasks freeze meanwhile. Find the bug and fix it (also handle a legacy sync library you cannot change).

```python
async def handler(n):
    time.sleep(0.2)      # BUG
    return n
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================
import asyncio, time                                   # stdlib

async def handler_blocking(n: int) -> int:
    time.sleep(0.2)                                    # BUG: blocks the whole event loop
    return n

async def handler_fixed(n: int) -> int:
    await asyncio.sleep(0.2)                           # FIX 1: non-blocking, yields to the loop
    return n

def legacy_blocking_call(n: int) -> int:
    time.sleep(0.2)                                    # e.g. requests.get / sync DB driver
    return n

async def handler_thread(n: int) -> int:
    return await asyncio.to_thread(legacy_blocking_call, n)   # FIX 2: run sync code in a worker thread

async def timed(label, fn):
    start = time.perf_counter()                        # start clock
    res = await asyncio.gather(*(fn(i) for i in range(5)))    # 5 concurrent handlers
    print(f"{label}: {res} took {time.perf_counter() - start:.1f}s")

# ============================================
# TEST CASES
# ============================================
async def main():
    await timed("blocking  ", handler_blocking)        # Expected: blocking  : [0, 1, 2, 3, 4] took 1.0s
    await timed("asyncio   ", handler_fixed)           # Expected: asyncio   : [0, 1, 2, 3, 4] took 0.2s
    await timed("to_thread ", handler_thread)          # Expected: to_thread : [0, 1, 2, 3, 4] took 0.2s
asyncio.run(main())                                    # timings vary slightly per machine

# Heartbeat proof: a background task should tick every 0.1s
async def heartbeat(ticks: list, t0: float):
    for _ in range(4):
        ticks.append(round(time.perf_counter() - t0, 1))   # record time
        await asyncio.sleep(0.1)

async def run(block_fn):
    t0 = time.perf_counter(); ticks: list = []
    hb = asyncio.create_task(heartbeat(ticks, t0))     # start heartbeat
    await asyncio.sleep(0)                             # let it start
    await block_fn()                                   # the 0.5s job
    await hb
    return ticks

async def block_bad(): time.sleep(0.5)                 # freezes the loop
async def block_good(): await asyncio.to_thread(time.sleep, 0.5)   # loop stays free

async def m2():
    print("blocking ticks:", await run(block_bad))     # Expected: [0.0, 0.5, 0.6, 0.7]  <- gap!
    print("to_thread ticks:", await run(block_good))   # Expected: [0.0, 0.1, 0.2, 0.3]
asyncio.run(m2())
```

`asyncio.sleep` hands control back to the loop so other tasks run meanwhile; `to_thread` moves blocking work to a thread so the loop stays responsive. With `time.sleep` the heartbeat could not tick for 0.5s.
हिंदी: `await` loop को खाली करता है; `time.sleep` पूरे loop को सुला देता है।

## [Q125. Fix thread race condition](../../py-practice/03-fix-the-bug/125-fix-thread-race-condition.md)

**Q.**

Four threads each increment a shared counter. The final total is sometimes less than expected. Fix the race condition.

```python
counter = 0
def worker(n):
    global counter
    for _ in range(n):
        tmp = counter        # read
        counter = tmp + 1    # write (another thread may have changed it in between)
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================
import threading, time                                   # stdlib

counter = 0                                              # shared state

def run(worker, n=2000, threads=4):
    global counter
    counter = 0                                          # reset
    ts = [threading.Thread(target=worker, args=(n,)) for _ in range(threads)]  # create threads
    for t in ts: t.start()                               # start all
    for t in ts: t.join()                                # wait for all
    return counter

def worker_bad(n: int) -> None:
    global counter
    for _ in range(n):
        tmp = counter                                    # read
        time.sleep(0)                                    # yield GIL -> widens the race window (makes bug reproducible)
        counter = tmp + 1                                # write a possibly STALE value

lock = threading.Lock()                                  # ONE shared lock

def worker_fixed(n: int) -> None:
    global counter
    for _ in range(n):
        with lock:                                       # FIX: only one thread in this block at a time
            tmp = counter                                # read
            time.sleep(0)                                # even with a forced switch...
            counter = tmp + 1                            # ...no one else can interleave

# ============================================
# TEST CASES
# ============================================
print("buggy:", [run(worker_bad) for _ in range(3)], "expected 8000")
# Expected: values well below 8000, e.g. [2004, 2000, 2028]  (varies every run)
print("fixed:", [run(worker_fixed) for _ in range(3)])
# Expected: [8000, 8000, 8000]  (always)
```

The lock makes read-modify-write one indivisible step, so no thread can overwrite another's update. I added `time.sleep(0)` only to force switches: a plain `counter += 1` loop of 800,000 increments did NOT lose updates in my CPython 3.13.3 run, but it is still not guaranteed safe (switch timing is version-dependent and free-threaded builds make it worse).
हिंदी: Lock से read-modify-write एक साथ होता है, इसलिए कोई update खोता नहीं।

## [Q126. Fix mutating list while iterating](../../py-practice/03-fix-the-bug/126-fix-mutating-list-while-iterating.md)

**Q.**

Remove all even numbers from the list. The code runs without error but some evens stay. Fix it.

```python
nums = [1, 2, 2, 3, 4, 4, 5, 6]
for n in nums:
    if n % 2 == 0:
        nums.remove(n)       # BUG
print(nums)                  # expected [1, 3, 5]
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================
nums = [1, 2, 2, 3, 4, 4, 5, 6]            # input

# Symptom (buggy):
buggy = nums.copy()                         # work on a copy to keep nums intact
for n in buggy:                             # iterator index moves 0,1,2,...
    if n % 2 == 0:                          # even?
        buggy.remove(n)                     # shifts items left -> next one skipped
print(buggy)                                # Output: [1, 2, 3, 4, 5]   <- BUG: 2 and 4 survive

# Trace on [1, 2, 2, 3]: i=0 n=1 | i=1 n=2 -> remove -> list [1,2,3] | i=2 n=3 (the second 2 was skipped!)

# Fix: list comprehension builds a NEW list (clear and fast)
evens_removed = [n for n in nums if n % 2]  # keep odd numbers only

# ============================================
# TEST CASES
# ============================================
print(evens_removed)                        # Expected: [1, 3, 5]
inplace = nums.copy()                       # need to mutate the SAME list object?
inplace[:] = [n for n in inplace if n % 2 != 0]   # slice assignment keeps identity
print(inplace)                              # Expected: [1, 3, 5]
print(nums)                                 # Expected: [1, 2, 2, 3, 4, 4, 5, 6]  (original untouched)
```

The comprehension never touches the list being read, so no index shifting happens. Slice assignment `lst[:] = ...` is the way to filter "in place" while keeping other references valid.
हिंदी: नई list बनाओ (comprehension) — पुरानी list को loop के दौरान बदलो मत।

## [Q127. Fix Dict Changed Size During Iteration](../../py-practice/03-fix-the-bug/127-fix-dict-changed-size-during-iteration.md)

**Q.**

This function should remove all inactive users from a dict. Instead it crashes with `RuntimeError: dictionary changed size during iteration`. Find and fix the bug.

```python
# BUGGY CODE:
def drop_inactive_buggy(users: dict[str, bool]) -> dict[str, bool]:
    for name, active in users.items():  # iterating over a live view of the dict
        if not active:                  # inactive user found
            del users[name]             # ❌ dict size changes while iterating
    return users

drop_inactive_buggy({"a": True, "b": False, "c": True})  # RuntimeError
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================

def drop_inactive_buggy(users: dict[str, bool]) -> dict[str, bool]:
    for name, active in users.items():  # live view over the dict
        if not active:                  # inactive user
            del users[name]             # size changes -> iterator breaks
    return users                        # never reached on failure

try:
    drop_inactive_buggy({"a": True, "b": False, "c": True})  # run the buggy version
except RuntimeError as e:               # catch the crash
    print("Error:", e)                  # Expected: Error: dictionary changed size during iteration

# Step 1: iterate over a SNAPSHOT of the items, mutate the real dict
def drop_inactive(users: dict[str, bool]) -> dict[str, bool]:
    for name, active in list(users.items()):  # list() copies items first
        if not active:                        # inactive user
            del users[name]                   # safe: we are looping over the copy
    return users                              # return the cleaned dict

# ============================================
# TEST CASES
# ============================================
print(drop_inactive({"a": True, "b": False, "c": True}))  # Expected: {'a': True, 'c': True}
print(drop_inactive({}))                                  # Expected: {}
print(drop_inactive({"x": False}))                        # Expected: {}
```

`list(users.items())` makes a separate list, so deleting from `users` no longer affects the loop. CPython checks the dict size on every `next()` and raises `RuntimeError` if it changed. Changing only the VALUE of an existing key is allowed (size is the same).
हिंदी: copy पर loop चलाओ और original dict को modify करो — तब iterator नहीं टूटता।

## [Q128. Fix is vs == Comparison Bug](../../py-practice/03-fix-the-bug/128-fix-is-vs-equals-comparison-bug.md)

**Q.**

`is_admin` works in your tests with a literal `"admin"`, but returns `False` in production when the role comes from user input or a database. Find and fix the bug.

```python
# BUGGY CODE:
def is_admin_buggy(role: str) -> bool:
    return role is "admin"  # ❌ compares identity (memory address), not value
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================

def is_admin_buggy(role: str) -> bool:
    return role is "admin"  # noqa  # identity check (Python 3.12+ warns: SyntaxWarning)

def is_admin(role: str) -> bool:
    return role == "admin"  # Step 1: compare VALUES with ==

role_from_input = "".join(["ad", "min"])  # built at runtime -> a NEW str object

# ============================================
# TEST CASES
# ============================================
print(is_admin_buggy(role_from_input))  # Expected: False  (same text, different object)
print(is_admin(role_from_input))        # Expected: True
print(is_admin("admin"), is_admin("user"))  # Expected: True False

def is_none(x: object) -> bool:
    return x is None                    # ✅ correct use of `is`: singleton None

print(is_none(None), is_none(0), is_none(""))  # Expected: True False False
```

`==` calls `__eq__` and compares content; `is` compares `id()`. Only literals that CPython interns/caches happen to be the same object, so `is` "works" by accident in tests. Since 3.8 `x is "abc"` gives a SyntaxWarning for exactly this reason.
हिंदी: tests में `is` कभी-कभी चल जाता है (interning), production में fail होता है।

## [Q129. Fix Shadowing Built-ins Bug](../../py-practice/03-fix-the-bug/129-fix-shadowing-builtins-bug.md)

**Q.**

Code that worked yesterday now fails with `TypeError: 'list' object is not callable`. Someone added a variable earlier in the file. Find and fix the bug.

```python
# BUGGY CODE:
list = [3, 1, 2]  # ❌ module-level variable named after the built-in `list`

def unique(items: tuple[int, ...]) -> "list[int]":
    return sorted(list(set(items)))  # `list` is now our variable, not the type

unique((1, 1, 2))  # TypeError: 'list' object is not callable
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================

list = [3, 1, 2]  # ❌ shadows built-in list at module level

try:
    print(list("abc"))                  # call the "built-in"... it is a list now
except TypeError as e:                  # catch the crash
    print("TypeError:", e)              # Expected: TypeError: 'list' object is not callable

del list                                # Step 1: delete our name -> built-in visible again
print(list("abc"))                      # Expected: ['a', 'b', 'c']

# Step 2: real fix — use descriptive names, never built-in names
def stats(nums: list[int]) -> tuple[int, int]:
    positives = [n for n in nums if n > 0]   # NOT named `list`
    return len(positives), sum(positives)    # len and sum still work

# ============================================
# TEST CASES
# ============================================
print(stats([1, -2, 3]))    # Expected: (2, 4)
print(stats([]))            # Expected: (0, 0)

# The same trap with sum:
sum = 0                      # ❌ shadows built-in sum
try:
    print(sum([1, 2]))       # tries to call an int
except TypeError as e:       # catch
    print("TypeError:", e)   # Expected: TypeError: 'int' object is not callable
del sum                      # restore built-in sum
```

Name lookup goes Local -> Enclosing -> Global -> Built-in; your assignment creates a name in an earlier scope, so the built-in is never reached. `del name` removes yours and the built-in becomes visible again. Linters (ruff `A001`/`A002`) catch this automatically.
हिंदी: lookup LEGB order में होता है — तुम्हारा नाम पहले मिल जाता है, built-in तक पहुँचता ही नहीं।

## [Q130. Fix Too-Broad except Bug](../../py-practice/03-fix-the-bug/130-fix-too-broad-except-bug.md)

**Q.**

`parse_age` returns `0` for everything that goes wrong — a typo in the key, bad JSON, even passing `None`. The bugs are invisible. Find and fix the problem.

```python
# BUGGY CODE:
import json

def parse_age_buggy(raw: str) -> int:
    try:
        data = json.loads(raw)      # may raise JSONDecodeError / TypeError
        return data["age"]          # may raise KeyError
    except Exception:               # ❌ catches EVERYTHING, hides real bugs
        return 0                    # silent fallback
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================
import json                                    # std-lib JSON parser

def parse_age_buggy(raw: str) -> int:
    try:
        data = json.loads(raw)                 # parse text
        return data["age"]                     # read key
    except Exception:                          # ❌ too broad
        return 0                               # hides everything

print(parse_age_buggy('{"age": 30}'))          # Expected: 30
print(parse_age_buggy('{"nme": 30}'))          # Expected: 0  (typo hidden... or real missing key?)
print(parse_age_buggy(None))                   # Expected: 0  (a caller bug, silently ignored)

def parse_age(raw: str) -> int:
    try:
        data = json.loads(raw)                 # Step 1: parse
    except json.JSONDecodeError:               # Step 2: only the EXPECTED parse failure
        return 0                               # bad user input -> default
    try:
        return int(data["age"])                # Step 3: read + convert
    except KeyError:                           # only the expected missing-key case
        return 0                               # default when key is absent

# ============================================
# TEST CASES
# ============================================
print(parse_age('{"age": 30}'), parse_age('bad'), parse_age('{"x":1}'))  # Expected: 30 0 0
try:
    parse_age(None)                            # programmer error: wrong type
except TypeError as e:                         # now it is NOT hidden
    print("TypeError:", e)                     # Expected: TypeError: the JSON object must be str, bytes or bytearray, not NoneType
```

Narrow `except` clauses let unexpected errors propagate with a full traceback, so bugs get noticed and fixed. Keep each `try` body small so you know which line raised. If you really must catch broadly, log with `logger.exception(...)` and re-raise.
हिंदी: narrow except + छोटा try block — unexpected error ऊपर तक जाता है और दिख जाता है।

## [Q131. Fix Bare except Swallowing KeyboardInterrupt](../../py-practice/03-fix-the-bug/131-fix-bare-except-swallowing-keyboardinterrupt.md)

**Q.**

A long-running worker cannot be stopped with Ctrl+C — it just keeps going. Find and fix the bug.

```python
# BUGGY CODE:
def worker_buggy() -> str:
    n = 0                           # iteration counter
    while True:                     # long-running loop
        try:
            n += 1                  # do "work"
            if n > 5:               # finished normally
                return f"finished n={n}"
        except:                     # ❌ bare except also catches KeyboardInterrupt
            pass                    # Ctrl+C silently ignored
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================
import os, signal, time                          # to simulate Ctrl+C (SIGINT) deterministically

def worker_buggy() -> str:
    n = 0                                        # counter
    while True:                                  # loop
        try:
            n += 1                               # work
            if n == 3:                           # at iteration 3...
                os.kill(os.getpid(), signal.SIGINT)  # ...simulate the user pressing Ctrl+C
                time.sleep(0.05)                 # give the signal handler time to raise
            if n > 5:                            # normal finish
                return f"finished n={n}"
        except:  # noqa                          # ❌ swallows KeyboardInterrupt
            pass                                 # Ctrl+C ignored

print(worker_buggy())                            # Expected: finished n=6  (Ctrl+C was ignored!)

def worker() -> str:
    n = 0                                        # counter
    try:
        while True:                              # loop
            try:
                n += 1                           # work
                if n == 3:                       # simulate Ctrl+C again
                    os.kill(os.getpid(), signal.SIGINT)
                    time.sleep(0.05)             # let the signal be delivered
                if n > 5:                        # normal finish
                    return "finished"
            except Exception:                    # Step 1: only ordinary errors
                pass                             # KeyboardInterrupt is NOT caught here
    except KeyboardInterrupt:                    # Step 2: handle shutdown at the top level
        return f"stopped cleanly at n={n}"       # graceful exit

# ============================================
# TEST CASES
# ============================================
print(worker())                                                     # Expected: stopped cleanly at n=3
print(issubclass(KeyboardInterrupt, BaseException), issubclass(KeyboardInterrupt, Exception))  # Expected: True False
print(issubclass(SystemExit, Exception), issubclass(GeneratorExit, Exception))                 # Expected: False False
```

The hierarchy is `BaseException` -> (`Exception`, `KeyboardInterrupt`, `SystemExit`, `GeneratorExit`). `except Exception` skips the three "control-flow" exceptions, so the process can still be interrupted or exited. Catch `KeyboardInterrupt` once at the top level for graceful cleanup.
हिंदी: `KeyboardInterrupt`, `SystemExit` — `Exception` के child नहीं हैं, इसलिए `except Exception` इन्हें नहीं पकड़ता।

## [Q132. Fix File Not Closed Bug](../../py-practice/03-fix-the-bug/132-fix-file-not-closed-bug.md)

**Q.**

This function leaks a file handle whenever the file content is invalid (and written data may never reach the disk). Find and fix the bug.

```python
# BUGGY CODE:
def read_first_int_buggy(p: str) -> int:
    f = open(p)                  # open the file
    value = int(f.readline())    # ❌ raises ValueError on bad content
    f.close()                    # never reached when the line above raises
    return value                 # normal return
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================
import os, tempfile                                   # temp file for a safe demo

path = os.path.join(tempfile.mkdtemp(), "log.txt")    # a throw-away file path

def read_first_int_buggy(p: str) -> int:
    f = open(p)                                       # open
    value = int(f.readline())                         # ValueError on empty/bad line
    f.close()                                         # skipped on error -> leak
    return value                                      # normal return

open(path, "w").close()                               # create an EMPTY file (valid close)
try:
    read_first_int_buggy(path)                        # int('') fails
except ValueError as e:                               # catch it
    print("ValueError:", e)                           # Expected: ValueError: invalid literal for int() with base 10: ''
# (file handle from the buggy call stays open until it is garbage collected)

# Step 1: use a context manager — closes on success AND on exception
def read_first_int(p: str) -> int:
    with open(p) as f:                                # f is closed when the block exits
        return int(f.readline())                      # exception still propagates, file still closes

# Step 2: prove that writes need closing/flushing
f = open(path, "w")                                   # open for writing
f.write("data")                                       # goes to an in-memory buffer
print("closed?", f.closed, "| on disk:", repr(open(path).read()))  # Expected: closed? False | on disk: ''
f.close()                                             # flush + close
print("closed?", f.closed, "| on disk:", repr(open(path).read()))  # Expected: closed? True | on disk: 'data'

# ============================================
# TEST CASES
# ============================================
with open(path, "w") as g:                            # with-block closes automatically
    g.write("42\n")                                   # write a number
print(g.closed)                                       # Expected: True
print(read_first_int(path))                           # Expected: 42
```

`with` calls `f.__exit__()` (which closes the file) even if an exception is raised inside the block. CPython often closes an unreferenced file via refcounting, but that is an implementation detail — PyPy/other GCs may not, and buffered writes can be lost. Run with `python -X dev` to see `ResourceWarning: unclosed file`.
हिंदी: `with` exception पर भी file बंद करता है — CPython का auto-close भरोसे लायक नहीं।

## [Q133. Fix Circular Import Bug](../../py-practice/03-fix-the-bug/133-fix-circular-import-bug.md)

**Q.**

Importing `models_user` crashes with `ImportError: cannot import name 'User' from 'models_user'`. `User` creates `Order`s and `Order` stores its owner `User`. Find and fix the bug.

```python
# --- file: models_user.py (BUGGY) ---
from models_order import Order        # runs models_order.py first

class User:
    def __init__(self, name: str) -> None:
        self.name = name              # store the name
    def make_order(self, item: str) -> "Order":
        return Order(item, self)      # create an order for this user

# --- file: models_order.py (BUGGY) ---
from models_user import User          # models_user is only HALF loaded -> no User yet

class Order:
    def __init__(self, item: str, owner: User) -> None:
        self.item = item              # product name
        self.owner = owner            # the user who ordered

# --- file: main_bad.py ---
from models_user import User          # ImportError
```

**A.** Save the three blocks as separate files in the same directory, then run `python3.13 main.py`.

```python
# ============================================
# SOLUTION  (3 files in the same folder)
# ============================================

# --- file: models_user.py (FIXED) ---
from __future__ import annotations         # type hints are not evaluated at runtime
from typing import TYPE_CHECKING           # flag that is False at runtime

if TYPE_CHECKING:                          # only type checkers (mypy/pyright) enter here
    from models_order import Order         # no runtime import -> no cycle

class User:
    def __init__(self, name: str) -> None:
        self.name = name                   # store the name
    def make_order(self, item: str) -> Order:
        from models_order import Order     # Step 1: lazy import at CALL time (both modules loaded by then)
        return Order(item, self)           # create the order

```

```python
# --- file: models_order.py (FIXED) ---
from __future__ import annotations         # postponed annotations
from models_user import User               # safe: models_user no longer imports us at top

class Order:
    def __init__(self, item: str, owner: User) -> None:
        self.item = item                   # product name
        self.owner = owner                 # owning user

```

```python
# --- file: main.py ---
from models_user import User               # works now

# ============================================
# TEST CASES
# ============================================
o = User("Aditya").make_order("book")      # create user then order
print(o.item, o.owner.name)                # Expected: book Aditya

# Before the fix (main_bad.py), the traceback ends with:
# ImportError: cannot import name 'User' from 'models_user' (consider renaming ... )
```

Python registers a module in `sys.modules` BEFORE finishing execution, so a cyclic `from x import Name` sees a partially built module without `Name`. The lazy import runs after both modules are fully loaded, and `TYPE_CHECKING` keeps type hints without a runtime import. The best long-term fix is a design change (extract shared code to a third module).
हिंदी: cycle में module आधा बना होता है — import को use के समय (function में) करो।

## [Q134. Fix __eq__ Without __hash__ Bug](../../py-practice/03-fix-the-bug/134-fix-eq-without-hash-bug.md)

**Q.**

After adding `__eq__` to `Point`, putting points in a set or using them as dict keys crashes with `TypeError: unhashable type: 'Point'`. Find and fix the bug.

```python
# BUGGY CODE:
class Point:
    def __init__(self, x: int, y: int) -> None:
        self.x, self.y = x, y                    # coordinates
    def __eq__(self, other: object) -> bool:     # ❌ defined __eq__ but no __hash__
        return isinstance(other, Point) and (self.x, self.y) == (other.x, other.y)

seen = {Point(1, 2)}   # TypeError: unhashable type: 'Point'
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================

class Point:
    def __init__(self, x: int, y: int) -> None:
        self.x, self.y = x, y                            # coordinates
    def __eq__(self, other: object) -> bool:             # equality by value
        return isinstance(other, Point) and (self.x, self.y) == (other.x, other.y)

print(Point.__hash__)                                    # Expected: None  (Python removed it)
try:
    seen = {Point(1, 2)}                                 # needs hash()
except TypeError as e:                                   # catch
    print("TypeError:", e)                               # Expected: TypeError: unhashable type: 'Point'

class PointOk:
    def __init__(self, x: int, y: int) -> None:
        self.x, self.y = x, y                            # coordinates
    def __eq__(self, other: object) -> bool:             # Step 1: equality by value
        return isinstance(other, PointOk) and (self.x, self.y) == (other.x, other.y)
    def __hash__(self) -> int:                           # Step 2: hash from the SAME fields
        return hash((self.x, self.y))                    # tuple hash combines both

# ============================================
# TEST CASES
# ============================================
s = {PointOk(1, 2), PointOk(1, 2), PointOk(3, 4)}        # duplicates collapse
print(len(s), PointOk(1, 2) in s)                        # Expected: 2 True
print({PointOk(1, 2): "a"}[PointOk(1, 2)])               # Expected: a  (lookup by equal key)
```

Sets/dicts find items by `hash()` first, then confirm with `==`. The rule: `a == b` implies `hash(a) == hash(b)`; hash the same fields that `__eq__` compares. That is why Python blocks hashing when you override only `__eq__`.
हिंदी: set/dict पहले hash देखते हैं फिर `==` — इसलिए दोनों methods एक ही fields पर होने चाहिए।

## [Q135. Fix Integer Division Bug](../../py-practice/03-fix-the-bug/135-fix-integer-division-bug.md)

**Q.**

A developer coming from Python 2 / C wrote these helpers. `average(3, 4)` should be `3.5` and 3 of 4 tasks done should be `75.0`%. Both are wrong. Find and fix the bug.

```python
# BUGGY CODE:
def average_buggy(a: int, b: int) -> int:
    return (a + b) // 2          # ❌ floor division drops the fraction

def percent_buggy(done: int, total: int) -> int:
    return done // total * 100   # ❌ 3 // 4 == 0, so the result is always 0 (until done == total)
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================

def average_buggy(a: int, b: int) -> int:
    return (a + b) // 2                  # floor division

def percent_buggy(done: int, total: int) -> int:
    return done // total * 100           # 3 // 4 -> 0, then * 100 -> 0

print(average_buggy(3, 4))               # Expected: 3     (should be 3.5)
print(percent_buggy(3, 4))               # Expected: 0     (should be 75.0)

def average(a: int, b: int) -> float:
    return (a + b) / 2                   # Step 1: true division -> float

def percent(done: int, total: int) -> float:
    return done / total * 100            # Step 2: divide with / first, then scale

# ============================================
# TEST CASES
# ============================================
print(average(3, 4))                     # Expected: 3.5
print(percent(3, 4))                     # Expected: 75.0
print(f"{percent(1, 3):.1f}")            # Expected: 33.3
print(round(percent(1, 3), 2))           # Expected: 33.33
print(type(4 / 2), type(4 // 2))         # Expected: <class 'float'> <class 'int'>
try:
    percent(1, 0)                        # division by zero
except ZeroDivisionError as e:           # catch it
    print("ZeroDivisionError:", e)       # Expected: ZeroDivisionError: division by zero
```

`/` always returns a `float`; `//` returns the floor of the quotient (an `int` for int operands). Floor division of negatives rounds DOWN: `-7 // 2 == -4`, not `-3`. Python 2's `/` was integer division for ints — that habit causes this bug.
हिंदी: Python 3 में `/` हमेशा float है; `//` floor करता है, truncate नहीं।

## [Q136. Fix Float Equality Bug](../../py-practice/03-fix-the-bug/136-fix-float-equality-bug.md)

**Q.**

A checkout validator rejects a cart whose prices are `[0.1, 0.2]` when the expected total is `0.3`. Find and fix the bug.

```python
# BUGGY CODE:
def total_ok_buggy(prices: list[float], expected: float) -> bool:
    return sum(prices) == expected   # ❌ exact equality on floats
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================
import math                                        # isclose lives here

print(0.1 + 0.2 == 0.3)                            # Expected: False
print(0.1 + 0.2)                                   # Expected: 0.30000000000000004

def total_ok_buggy(prices: list[float], expected: float) -> bool:
    return sum(prices) == expected                 # exact comparison -> fragile

print(total_ok_buggy([0.1, 0.2], 0.3))             # Expected: False  (wrong!)

def total_ok(prices: list[float], expected: float) -> bool:
    # Step 1: compare with a tolerance instead of exact equality
    return math.isclose(sum(prices), expected, rel_tol=1e-9, abs_tol=1e-12)

# ============================================
# TEST CASES
# ============================================
print(total_ok([0.1, 0.2], 0.3))                   # Expected: True
print(total_ok([0.1, 0.2], 0.31))                  # Expected: False  (truly different)
print(math.isclose(0, 1e-12))                      # Expected: False (rel_tol alone fails near 0)
print(math.isclose(0, 1e-12, abs_tol=1e-9))        # Expected: True  (abs_tol fixes comparison to 0)
```

`0.1` can't be stored exactly in binary, so tiny rounding errors accumulate. `math.isclose(a, b, rel_tol, abs_tol)` checks the difference against a relative (and optional absolute) tolerance. Comparing with 0 needs `abs_tol`, since relative tolerance of 0 is 0.
हिंदी: tolerance के साथ compare करो; 0 से compare करते समय `abs_tol` जरूर दो।

## [Q137. Fix Off-by-One Slice Bug](../../py-practice/03-fix-the-bug/137-fix-off-by-one-slice-bug.md)

**Q.**

`last_n([1, 2, 3, 4, 5], 2)` should return `[4, 5]` but returns three items. Find and fix the bug.

```python
# BUGGY CODE:
def last_n_buggy(items: list[int], n: int) -> list[int]:
    return items[len(items) - n - 1:]   # ❌ start index is one too early
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================

def last_n_buggy(items: list[int], n: int) -> list[int]:
    return items[len(items) - n - 1:]        # starts at index len-n-1 -> one extra item

def last_n(items: list[int], n: int) -> list[int]:
    return items[-n:] if n > 0 else []       # Step 1: negative start counts from the end; guard n == 0

data = [1, 2, 3, 4, 5]                       # sample data

# ============================================
# TEST CASES
# ============================================
print(last_n_buggy(data, 2))                 # Expected: [3, 4, 5]  (wrong, has 3 items)
print(last_n(data, 2))                       # Expected: [4, 5]
print(last_n(data, 0))                       # Expected: []
print(last_n(data, 10))                      # Expected: [1, 2, 3, 4, 5]  (n larger than list is fine)
print(last_n([], 3))                         # Expected: []
print(data[0:3], data[:3], data[3:])         # Expected: [1, 2, 3] [1, 2, 3] [4, 5]
print(data[1:-1])                            # Expected: [2, 3, 4]
```

`items[-2:]` starts 2 from the end and runs to the end, so it yields exactly 2 items. Slices never raise `IndexError` — out-of-range bounds are clamped. `-0` equals `0`, so `items[-0:]` returns everything; that is why `n == 0` needs a guard.
हिंदी: slice कभी IndexError नहीं देता; `-0` का मतलब `0` है, इसलिए n=0 अलग से handle करो।

## [Q138. Fix Shared Class Variable State Bug](../../py-practice/03-fix-the-bug/138-fix-shared-class-variable-state-bug.md)

**Q.**

Two different shopping carts show each other's items. After `a.add("apple")`, `b.items` also contains `"apple"`. Find and fix the bug.

```python
# BUGGY CODE:
class CartBuggy:
    items: list[str] = []                # ❌ class attribute: ONE list shared by all instances
    def __init__(self, owner: str) -> None:
        self.owner = owner               # per-instance data
    def add(self, item: str) -> None:
        self.items.append(item)          # mutates the shared class-level list
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================

class CartBuggy:
    items: list[str] = []                    # one list stored on the class
    def __init__(self, owner: str) -> None:
        self.owner = owner                   # owner name
    def add(self, item: str) -> None:
        self.items.append(item)              # looks up `items` on the class -> shared

a, b = CartBuggy("A"), CartBuggy("B")        # two separate carts
a.add("apple")                               # add to cart A only
print(b.items, a.items is b.items)           # Expected: ['apple'] True   (bug: B has A's item)

class Cart:
    def __init__(self, owner: str) -> None:
        self.owner = owner                   # owner name
        self.items: list[str] = []           # Step 1: a NEW list per instance
    def add(self, item: str) -> None:
        self.items.append(item)              # mutates this instance's list only

# ============================================
# TEST CASES
# ============================================
a, b = Cart("A"), Cart("B")                  # two separate carts
a.add("apple")                               # add to cart A only
print(a.items, b.items, a.items is b.items)  # Expected: ['apple'] [] False
```

Attribute lookup checks the instance `__dict__` first, then the class. `self.items.append(...)` finds no instance attribute, so it mutates the class-level list. Assigning in `__init__` puts a fresh list in each instance's `__dict__`.
हिंदी: lookup पहले instance फिर class में होता है — instance में list न हो तो class वाली share होती है।

## [Q139. Fix Decorator Losing Metadata Bug](../../py-practice/03-fix-the-bug/139-fix-decorator-losing-metadata-bug.md)

**Q.**

After decorating `add` with `@log_buggy`, `add.__name__` is `"wrapper"`, the docstring is gone and `help()`/introspection/route registries break. Find and fix the bug.

```python
# BUGGY CODE:
def log_buggy(fn):
    def wrapper(*args, **kwargs):      # ❌ wrapper has its own name/doc/signature
        return fn(*args, **kwargs)     # call the original function
    return wrapper                     # callers now get `wrapper`, not `fn`

@log_buggy
def add(a: int, b: int) -> int:
    """Add two numbers."""
    return a + b
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================
import functools, inspect                       # wraps + signature inspection

def log_buggy(fn):
    def wrapper(*args, **kwargs):               # wrapper has its own identity
        """wrapper doc"""
        return fn(*args, **kwargs)              # delegate
    return wrapper                              # returns the wrapper

@log_buggy
def add(a: int, b: int) -> int:
    """Add two numbers."""
    return a + b                                # real work

print(add.__name__, add.__doc__)                # Expected: wrapper wrapper doc
print(inspect.signature(add))                   # Expected: (*args, **kwargs)

def log(fn):
    @functools.wraps(fn)                        # Step 1: copy __name__, __doc__, __module__, annotations, __dict__
    def wrapper(*args, **kwargs):
        return fn(*args, **kwargs)              # delegate to the original
    return wrapper                              # return the wrapper

@log
def add2(a: int, b: int) -> int:
    """Add two numbers."""
    return a + b                                # real work

# ============================================
# TEST CASES
# ============================================
print(add2.__name__, add2.__doc__)              # Expected: add2 Add two numbers.
print(inspect.signature(add2))                  # Expected: (a: int, b: int) -> int
print(add2.__wrapped__(1, 2), add2(1, 2))       # Expected: 3 3   (__wrapped__ = original function)
```

`@functools.wraps(fn)` runs `update_wrapper`, copying `__module__`, `__name__`, `__qualname__`, `__doc__`, `__annotations__` and updating `__dict__`, and sets `__wrapped__`. `inspect.signature` follows `__wrapped__`, so tools like FastAPI/pytest see the real parameters. Without it, decorated functions collide in registries (all named `wrapper`).
हिंदी: `wraps` name, doc, signature copy करता है और `__wrapped__` सेट करता है।

## [Q140. Fix Generator Resource Leak Bug](../../py-practice/03-fix-the-bug/140-fix-generator-resource-leak-bug.md)

**Q.**

This generator opens a resource and releases it after the loop. If the consumer stops early (only reads the first line, or crashes), the "close" step never runs. Find and fix the bug.

```python
# BUGGY CODE:
events: list[str] = []                  # records open/close for the demo

def read_lines_buggy(lines: list[str]):
    events.append("open")               # acquire the resource
    for line in lines:                  # produce lines one by one
        yield line                      # consumer may stop here forever
    events.append("close")              # ❌ only runs if the generator is fully exhausted
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================
from collections.abc import Iterator             # type for generators/iterators

events: list[str] = []                           # records open/close

def read_lines_buggy(lines: list[str]) -> Iterator[str]:
    events.append("open")                        # acquire
    for line in lines:                           # produce
        yield line                               # consumer may stop here
    events.append("close")                       # skipped on early stop

gen = read_lines_buggy(["a", "b", "c"])          # create generator
print(next(gen))                                 # Expected: a
print(events)                                    # Expected: ['open']
gen.close()                                      # consumer gives up early
print(events)                                    # Expected: ['open']   (no 'close' -> leak!)

events.clear()                                   # reset the log

def read_lines(lines: list[str]) -> Iterator[str]:
    events.append("open")                        # acquire
    try:
        yield from lines                         # Step 1: produce inside try
    finally:
        events.append("close")                   # Step 2: always runs (exhaustion, close(), error, GC)

# ============================================
# TEST CASES
# ============================================
g = read_lines(["a", "b", "c"])                  # create generator
print(next(g))                                   # Expected: a
print(events)                                    # Expected: ['open']
g.close()                                        # raises GeneratorExit inside at the yield
print(events)                                    # Expected: ['open', 'close']
```

`gen.close()` throws `GeneratorExit` at the paused `yield`, so a `finally` block runs; plain code after the loop does not. CPython also calls `close()` when an unreferenced generator is garbage-collected, but don't rely on that timing. Best practice: wrap with `contextlib.closing` or manage the resource in a `with` inside the generator.
हिंदी: `close()` generator में `GeneratorExit` डालता है — `finally` चलता है, loop के बाद वाला code नहीं।
