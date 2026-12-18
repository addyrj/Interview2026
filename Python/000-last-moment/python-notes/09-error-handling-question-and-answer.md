# Error Handling Q&A

## Important scenario Q&A

**Q. An exception handler returns a generic success value. Why is that harmful?**

**A.** It loses the failure contract. Catch expected exceptions narrowly, preserve the cause and translate errors at the appropriate boundary.

## [261. Exceptions — Complete Guide](../../python-notes/09-error-handling/261-exceptions-complete.md)

**Q1. What is the Python exception hierarchy?**

**A.** Root: `BaseException` → `SystemExit`, `KeyboardInterrupt`, `GeneratorExit`, and `Exception`. All user-facing exceptions inherit from `Exception`. `Exception` → `ArithmeticError` (ZeroDivisionError, OverflowError), `LookupError` (KeyError, IndexError), `ValueError`, `TypeError`, `OSError` (FileNotFoundError, PermissionError), `RuntimeError` (RecursionError). Custom exceptions should subclass `Exception` (or a more specific subclass), never `BaseException` directly.

**Q2. What is exception chaining with `raise ... from ...`?**

**A.** `raise NewException("message") from original_exception` attaches `original_exception` as `__cause__` (explicit chain) or `__context__` (implicit chain). When printed, Python shows "The above exception was the direct cause of the following exception." Use it when: you catch a low-level exception (DB error, HTTP error) and re-raise as a domain-specific exception. Preserves the root cause for debugging. `raise NewError() from None` hides the chain (suppresses context).

**Q3. When should you use `assert` vs `raise`?**

**A.** `assert condition, message` raises `AssertionError` if condition is False. Assertions are for: **internal invariants** — things that should never be False in correct code (e.g., `assert isinstance(result, list)`). `raise` is for: **runtime conditions** — things that can fail with correct code (missing file, bad user input, network error). NEVER use `assert` for user input validation — assertions are disabled with `python -O` flag. Use `raise ValueError/TypeError` for user-facing errors.

**Q4. How do you create a custom exception with additional data?**

**A.** Subclass `Exception` and override `__init__`: `class ValidationError(Exception): def __init__(self, field, message): self.field = field; super().__init__(message)`. Inherit from a domain base exception (`AppError`) for easy catch-all: `except AppError`. Add data as attributes — available after catching: `except ValidationError as e: print(e.field)`. Can also add `__str__` for custom display, but calling `super().__init__(msg)` handles basic str representation.

**Q5. What is the difference between `except Exception as e: raise` and `except Exception as e: raise e`?**

**A.** `raise` (no argument) re-raises the current exception with the **original traceback** — the traceback shows the original location where the exception was raised. `raise e` raises the exception again but with a **new traceback starting from the current line** — the original traceback is lost. Always use `raise` (bare) when you want to propagate an exception unchanged. Use `raise NewException() from e` to wrap it in a new exception while preserving the chain.

**Q. Tricky interview question**

**Q**: What is the order of execution in `try/except/else/finally`? What if `except` block also raises an exception?

**A.** 1. `try` block runs
2. If exception: `except` runs → then `finally` runs (NOT `else`)
3. If no exception: `else` runs → then `finally` runs
4. `finally` ALWAYS runs — even after `return` inside `try`/`except`

If `except` block raises a new exception: the new exception propagates. `finally` still runs. The original exception is lost (unless `raise ... from original` was used). If `finally` itself raises: original exception is lost.

## [262. try / except / else / finally](../../python-notes/09-error-handling/262-try-except-else-finally.md)

**Q1. When does `else` run?**

**A.** Only when the `try` block finished without an exception (and without `return`, `break` or `continue`).

**Q2. Does `finally` run if `try` has `return`?**

**A.** Yes. The return value is computed, `finally` runs, then the function returns.

**Q3. Can `try` exist without `except`?**

**A.** Yes, `try/finally` is valid and is the manual form of a context manager. `try` needs at least one of `except` or `finally`.

**Q4. Order of multiple `except` blocks?**

**A.** Top to bottom, first match wins. Put specific exceptions before general ones.

**Q5. What is `except (A, B) as e`?**

**A.** One handler for several types, written as a tuple. `e` is only available inside that block.

**Q. Tricky interview question**

**Q**: What is the output?

```python
def f() -> int:  # which value is returned?
    try:  # try block
        return 1  # tries to return 1
    finally:  # finally runs before the return completes
        print("cleanup")  # side effect


def g() -> int:  # finally overrides
    try:  # try
        return 1  # pending return value
    finally:  # finally has its own return
        return 2  # overrides the pending return


def h() -> str:  # loop + else interplay
    for i in range(3):  # loop
        try:  # try
            if i == 1:  # at i == 1
                continue  # continue still runs finally
        finally:  # finally
            print("f", i)  # prints for 0,1,2
    return "end"  # done


print(f())  # cleanup then 1
print(g())  # 2
print(h())  # f0 f1 f2 end
```

**A.**

```
cleanup
1
2
f 0
f 1
f 2
end
```
`finally` runs before the pending `return 1` completes, so "cleanup" prints first. In `g()` the `return 2` inside `finally` replaces the earlier return value. `continue` inside `try` still triggers `finally` each time.

## [263. Exception Hierarchy](../../python-notes/09-error-handling/263-exception-hierarchy.md)

**Q1. What is the root of all exceptions?**

**A.** `BaseException`. User code should normally catch `Exception` or a subclass, not `BaseException`.

**Q2. Why is `KeyboardInterrupt` not an `Exception`?**

**A.** So that a normal `except Exception` does not swallow Ctrl+C, `sys.exit()` (`SystemExit`) or `GeneratorExit`. These are control-flow signals, not errors.

**Q3. How do you see the parents of an exception?**

**A.** `ValueError.__mro__` or `inspect.getmro`. Children: `cls.__subclasses__()`.

**Q4. Why define one base exception for your app?**

**A.** Callers can catch all your errors with one `except AppError` and framework handlers can be registered once.

**Q5. What are the common mid-level parents?**

**A.** `OSError` (files, network), `LookupError` (`KeyError`, `IndexError`), `ArithmeticError` (`ZeroDivisionError`, `OverflowError`), `ValueError` (and `UnicodeError`).

**Q. Tricky interview question**

**Q**: What is the output?

```python
class A(Exception): pass  # parent
class B(A): pass  # child of A

for exc in (B("x"), A("y")):  # raise a child then a parent
    try:  # try
        raise exc  # raise it
    except B:  # catches only B
        print("B handler")  # for B
    except A:  # catches A and its children
        print("A handler")  # for A

try:  # wrong order trap
    try:  # inner try
        raise B()  # raise child
    except A:  # parent first -> catches B too
        print("A first")  # always wins
    except B:  # dead code, never runs
        print("B never")  # unreachable
except Exception:  # not needed
    pass  # nothing

print(issubclass(Exception, BaseException), issubclass(KeyboardInterrupt, Exception))  # True False
print(OSError is IOError, OSError is EnvironmentError)  # True True (aliases)
try:  # catch-all trap
    raise SystemExit(0)  # SystemExit is BaseException
except Exception:  # does not catch it
    print("caught")  # not printed
except BaseException as e:  # catches it
    print("BaseException got", type(e).__name__)  # printed
```

**A.**

```
B handler
A handler
A first
True False
True True
BaseException got SystemExit
```
The first loop: `B` is handled by `except B`, `A` by `except A`. In the wrong-order block `except A` also catches `B` instances, so `except B` is dead code. `KeyboardInterrupt` is not a subclass of `Exception`. `IOError` and `EnvironmentError` are just aliases of `OSError` (since 3.3). `SystemExit` is only caught by `BaseException`.

## [264. Built-in Exceptions](../../python-notes/09-error-handling/264-built-in-exceptions.md)

**Q1. `KeyError` vs `IndexError`?**

**A.** Both are `LookupError`. `KeyError` is for dict/mapping keys, `IndexError` for sequence positions.

**Q2. `TypeError` vs `ValueError`?**

**A.** `TypeError`: object has the wrong type for the operation. `ValueError`: type is fine but the value is not acceptable.

**Q3. What does `NotImplementedError` mean?**

**A.** A method placeholder that a subclass must override. It is not the same as `NotImplemented` (a return value used by operators).

**Q4. Which errors come from the OS?**

**A.** `OSError` and children: `FileNotFoundError`, `PermissionError`, `FileExistsError`, `TimeoutError`, `ConnectionError`.

**Q5. What is `StopIteration`?**

**A.** Raised by `next()` when an iterator is exhausted. `for` loops catch it for you. Inside generators it becomes `RuntimeError` (PEP 479).

**Q. Tricky interview question**

**Q**: What is the output?

```python
d: dict[str, int] = {"a": 1}  # sample dict
try:  # KeyError message
    d["b"]  # missing
except KeyError as e:  # catch
    print(str(e), repr(e.args))  # note the extra quotes

print(isinstance(KeyError(), LookupError), isinstance(StopIteration(), Exception))  # True True
try:  # int vs float strings
    int("3.5")  # ValueError (not 3)
except ValueError as e:  # catch
    print("ValueError:", e)  # message

try:  # unpack error
    a, b = [1, 2, 3]  # too many values
except ValueError as e:  # ValueError, not TypeError
    print(e)  # message

try:  # TypeError for non-iterables
    for _ in 5:  # int is not iterable
        pass  # nothing
except TypeError as e:  # catch
    print(e)  # message
print(ZeroDivisionError.__mro__[1].__name__)  # parent is ArithmeticError
```

**A.**

```
'b' ('b',)
True True
ValueError: invalid literal for int() with base 10: '3.5'
too many values to unpack (expected 2)
'int' object is not iterable
ArithmeticError
```
`str(KeyError('b'))` keeps the quotes because KeyError shows `repr` of the key. `StopIteration` is a normal `Exception`. `int('3.5')` raises `ValueError` (it does not truncate). Unpacking the wrong number of items is `ValueError`, while iterating an int is `TypeError`. `ZeroDivisionError` inherits from `ArithmeticError`.

## [265. Custom Exceptions](../../python-notes/09-error-handling/265-custom-exceptions.md)

**Q1. Why inherit from `Exception` and not `BaseException`?**

**A.** `BaseException` is for system-exiting events (`KeyboardInterrupt`, `SystemExit`). A bare `except Exception` should not swallow those, so app errors go under `Exception`.

**Q2. Why create an app-level base exception?**

**A.** One `except AppError` catches everything your code raises on purpose, while real bugs (`TypeError`, `KeyError`) still propagate. It also gives one place to add shared fields like `code`.

**Q3. How do you attach extra data?**

**A.** Store it in `__init__` as attributes (`self.code`) and pass the human message to `super().__init__`. Keep it JSON-friendly if it goes to an API.

**Q4. Should the name end in `Error`?**

**A.** By convention yes for error conditions (`ValidationError`), and plain names for non-errors. PEP 8 recommends the `Error` suffix.

**Q5. Where should custom exceptions live?**

**A.** In a small module like `exceptions.py` in the package so every layer (service, repository, API) imports from the same place and avoids circular imports.

**Q. Tricky interview question**

**Q**: What is the output?

```python
class E(Exception):
    def __init__(self, msg, code):
        self.msg = msg
        self.code = code

e = E("boom", 42)
print(e.args, str(e))
try:
    raise E("bad", 7)
except E as err:
    print(err.msg, err.code)
```

**A.**

```
('boom', 42) ('boom', 42)
bad 7
```
`BaseException.__new__` stores all constructor arguments in `args` before `__init__` runs, so `args` is filled even though `super().__init__` was never called. With two args, `str(e)` is the tuple text `('boom', 42)`. With one arg it would be just that arg. Calling `super().__init__(msg)` explicitly is still the clean way.

## [266. Exception Chaining (raise from)](../../python-notes/09-error-handling/266-exception-chaining-raise-from.md)

**Q1. Difference between `__cause__` and `__context__`?**

**A.** `__cause__` is set explicitly by `raise ... from`. `__context__` is set automatically to the exception being handled when a new one is raised. Both appear in tracebacks with different wording.

**Q2. What does `from None` do?**

**A.** It sets `__cause__ = None` and `__suppress_context__ = True`, so the traceback shows only the new exception. The old one remains in `__context__`.

**Q3. When should you chain?**

**A.** Whenever you translate a low-level error into a domain error at a layer boundary, so logs keep the root cause.

**Q4. Does chaining work with `finally` or `with`?**

**A.** Yes. If a new exception is raised while handling another (even inside `finally`), `__context__` is set automatically.

**Q5. How to print the full chain?**

**A.** `traceback.print_exception(exc)` or `logging.exception(...)` inside the `except` block; both include the chain.

**Q. Tricky interview question**

**Q**: What is the output?

```python
try:
    try:
        1 / 0
    except ZeroDivisionError as e:
        raise ValueError("bad") from e
except ValueError as v:
    print(type(v.__cause__).__name__, type(v.__context__).__name__)
    print(v.__cause__ is v.__context__)

try:
    try:
        1 / 0
    except ZeroDivisionError:
        raise ValueError("bad")
except ValueError as v:
    print(v.__cause__, type(v.__context__).__name__, v.__suppress_context__)
```

**A.**

```
ZeroDivisionError ZeroDivisionError
True
None ZeroDivisionError False
```
With `from e`, Python sets `__cause__` and the context is the same object. Without `from`, `__cause__` is `None` but `__context__` is set automatically, and `__suppress_context__` is `False` so the traceback still prints the context.

## [267. Suppressing Exceptions](../../python-notes/09-error-handling/267-suppressing-exceptions.md)

**Q1. Is `except Exception: pass` acceptable?**

**A.** Almost never. It hides real bugs. Catch the narrowest type, keep the try block tiny, and log.

**Q2. What is the difference between `except:` and `except Exception:`?**

**A.** Bare `except:` also catches `KeyboardInterrupt` and `SystemExit` (BaseException). `except Exception` does not.

**Q3. How can a `finally` block suppress an exception?**

**A.** A `return`, `break` or `continue` inside `finally` cancels the active exception. Avoid it.

**Q4. Is suppression the same as handling?**

**A.** No. Handling means recovering (retry, fallback, default). Suppressing means ignoring because the outcome is already acceptable.

**Q5. What is the cleaner modern way to suppress?**

**A.** `contextlib.suppress(FileNotFoundError)` as a context manager (next topic).

**Q. Tricky interview question**

**Q**: What is the output?

```python
def f() -> str:
    try:
        return "try"
    finally:
        print("cleanup")

def g() -> str:
    for _ in range(1):
        try:
            raise ValueError("x")
        finally:
            return "swallowed"

print(f())
print(g())
```

**A.**

```
cleanup
try
swallowed
```
`finally` runs before `f` returns, so "cleanup" prints first. In `g`, a `return` inside `finally` discards the in-flight `ValueError`: the exception is silently suppressed. This is an accidental suppression and a classic trap (Python 3.14 warns about it via PEP 765, but earlier versions stay silent).

## [268. contextlib.suppress](../../python-notes/09-error-handling/268-contextlib-suppress.md)

**Q1. Is suppress the same as try/except/pass?**

**A.** Functionally yes for the listed types. It is shorter and states the intent. It is slightly slower to set up, which rarely matters.

**Q2. Does code after the failing line continue?**

**A.** No. The rest of the with block is skipped; execution continues after the block.

**Q3. Can suppress be used with async code?**

**A.** Yes, inside `async def` you can wrap `await` calls in a normal `with suppress(...)`. It is a sync context manager but works around awaits.

**Q4. Is it reusable?**

**A.** Yes. A `suppress` instance is reusable and reentrant (it keeps no per-use state).

**Q5. When is `suppress` a bad idea?**

**A.** When the error matters, needs logging, or the block has many statements. Then use explicit `try/except`.

**Q. Tricky interview question**

**Q**: What is the output?

```python
from contextlib import suppress  # import

def f() -> str:  # what is returned?
    with suppress(ValueError):  # suppress ValueError
        int("x")  # raises
        return "inside"  # skipped because of the error
    return "after"  # reached

print(f())  # after

try:  # outer guard so the script can finish
    with suppress(Exception):  # suppress normal errors only
        raise KeyboardInterrupt  # not an Exception subclass!
except KeyboardInterrupt:  # escapes suppress
    print("KeyboardInterrupt not suppressed")  # proof
```

**A.**

```
after
KeyboardInterrupt not suppressed
```
The `return 'inside'` never runs because `int('x')` fails first; `suppress` swallows the error and execution resumes after the `with` block, so `f()` returns `after`. `KeyboardInterrupt` is a `BaseException`, so `suppress(Exception)` does not stop it. (Also: `suppress` can handle `ExceptionGroup` members since Python 3.12.)

## [269. warnings Module](../../python-notes/09-error-handling/269-warnings-module.md)

**Q1. DeprecationWarning vs FutureWarning?**

**A.** `DeprecationWarning` is for developers (hidden by default outside `__main__`/tests). `FutureWarning` is for end users of apps and shown by default.

**Q2. What does `stacklevel` do?**

**A.** It chooses which stack frame the warning is attributed to. 2 = the caller of your function.

**Q3. How to turn warnings into errors?**

**A.** `warnings.simplefilter('error')`, `python -W error`, or `pytest -W error`.

**Q4. How to test that a warning is raised?**

**A.** `with pytest.warns(DeprecationWarning):` or `warnings.catch_warnings(record=True)`.

**Q5. Is `catch_warnings` thread safe?**

**A.** No. It modifies global state. Use it in tests, not in concurrent production code.

**Q. Tricky interview question**

**Q**: What is the output?

```python
import warnings  # module

def f() -> None:  # emits a warning
    warnings.warn("careful", UserWarning)  # same line every time

warnings.simplefilter("default")  # default action: once per location
with warnings.catch_warnings(record=True) as w:  # capture
    warnings.simplefilter("default")  # once per location
    for _ in range(3):  # call three times
        f()  # same location
    print("default:", len(w))  # one only
with warnings.catch_warnings(record=True) as w:  # capture again
    warnings.simplefilter("always")  # every time
    for _ in range(3):  # three calls
        f()  # warns each time
    print("always:", len(w))  # three
print(issubclass(DeprecationWarning, Exception), issubclass(UserWarning, Warning))  # True True
```

**A.**

```
default: 1
always: 3
True True
```
With the `default` action each unique location warns once, so three calls from one place give 1; `always` gives 3. Warnings are classes: `DeprecationWarning` inherits from `Warning`, which inherits from `Exception`, which is why `simplefilter('error')` can raise them.

## [270. Assertion (assert statement)](../../python-notes/09-error-handling/270-assertion-assert-statement.md)

**Q1. assert vs raise?**

**A.** `assert` is for impossible states (bugs) and tests; `raise` is for expected failures such as bad user input.

**Q2. What does `python -O` do?**

**A.** Sets `__debug__` to False and removes assert statements and `if __debug__:` blocks at compile time.

**Q3. What exception does assert raise?**

**A.** `AssertionError`, a normal `Exception`.

**Q4. How does pytest improve assert?**

**A.** It rewrites assert to show both sides of comparisons and diffs of lists/dicts.

**Q5. Can you add a message?**

**A.** Yes: `assert cond, 'message'`. The message expression is only evaluated when the assert fails.

**Q. Tricky interview question**

**Q**: What is the output?

```python
x = 0  # sample value
try:  # test 1
    assert x, "x is falsy"  # 0 is falsy
except AssertionError as e:  # catch
    print("1:", e)  # message

try:  # test 2
    assert (x > 5, "never fails")  # tuple is truthy
    print("2: passed (bug!)")  # reached
except AssertionError:  # not raised
    print("2: failed")  # not printed

try:  # test 3
    assert [] == [], "equal"  # passes
    assert [1] == [1.0]  # passes (1 == 1.0)
    assert None is None  # passes
    assert "" or 0 or [], "all falsy"  # fails
except AssertionError as e:  # catch
    print("3:", e)  # message
print(issubclass(AssertionError, Exception))  # True
```

**A.**

```
1: x is falsy
2: passed (bug!)
3: all falsy
True
```
Case 1: `0` is falsy so the message prints. Case 2: `assert (cond, msg)` is a non-empty tuple, always truthy, so it wrongly passes (Python 3.13 even warns `SyntaxWarning: assertion is always true`). Case 3: `[1] == [1.0]` passes, but `"" or 0 or []` evaluates to `[]` (falsy), so the final assert fails with its message.

## [271. Logging Errors Properly](../../python-notes/09-error-handling/271-logging-errors-properly.md)

**Q1. `logger.exception` vs `logger.error(exc_info=True)`?**

**A.** Same output. `exception()` is just `error()` with `exc_info=True` and should be called inside an except block.

**Q2. Why use `%s` args instead of f-strings in logging?**

**A.** Formatting happens only if the level is enabled, and log systems can group records by the unformatted template.

**Q3. Where should you log an error?**

**A.** Once, where you handle it (usually the boundary: request handler, job runner). Lower layers raise.

**Q4. Why not use `print` for errors?**

**A.** No levels, no timestamps, no handlers, not configurable and often lost in production.

**Q5. What should never be logged?**

**A.** Passwords, tokens, card numbers, personal data (PII). Log ids instead.

**Q. Tricky interview question**

**Q**: What is the output?

```python
import logging, sys  # imports
logging.basicConfig(stream=sys.stdout, level=logging.INFO, format="%(levelname)s %(message)s")  # setup
log = logging.getLogger("t")  # logger

try:  # first error
    1 / 0  # error
except ZeroDivisionError:  # catch
    log.info("A: info keeps no traceback")  # no traceback
    log.error("B: error without exc_info")  # no traceback
    log.exception("C: exception has traceback")  # traceback

log.warning("D: lazy %s formatting", "args")  # args formatted only if emitted
log.exception("E: outside except block")  # no active exception
```

**A.**

```
INFO A: info keeps no traceback
ERROR B: error without exc_info
ERROR C: exception has traceback
Traceback (most recent call last):
  File "/app/q.py", line 6, in <module>
    1 / 0  # error
    ~~^~~
ZeroDivisionError: division by zero
WARNING D: lazy args formatting
ERROR E: outside except block
NoneType: None
```
`log.info` and `log.error` record only the message; `log.exception` (ERROR level) also appends the active traceback, so only C shows one. The lazy `%s` style formats only if the record is emitted. Calling `log.exception` with no active exception prints `NoneType: None`, a sign you used it outside `except`.

## [272. Error Handling Best Practices](../../python-notes/09-error-handling/272-error-handling-best-practices.md)

**Q1. EAFP vs LBYL?**

**A.** EAFP: try it and handle the exception (Pythonic, race-free). LBYL: check first with `if`. Use LBYL when the check is cheap and failure is common.

**Q2. When should you re-raise?**

**A.** When you only add logging or cleanup. Use bare `raise` to keep the original traceback.

**Q3. What does `raise ... from e` do?**

**A.** Sets `__cause__` so the traceback shows "The above exception was the direct cause". `from None` hides the original.

**Q4. Which errors are safe to retry?**

**A.** Transient ones: timeouts, connection resets, HTTP 429/503. Never validation or permission errors. Add backoff and a limit; make the operation idempotent.

**Q5. Where should errors be translated to HTTP?**

**A.** At one boundary (exception handlers), not inside every endpoint.

**Q. Tricky interview question**

**Q**: What is the output?

```python
def a() -> None:  # swallow with pass
    try:  # try
        raise ValueError("lost")  # error
    except Exception:  # too broad
        pass  # silent failure

print(a())  # None, error vanished

def b() -> None:  # raise vs raise e
    try:  # inner
        raise ValueError("orig")  # error
    except ValueError as e:  # catch
        raise RuntimeError("wrapped") from e  # keeps the cause chain

try:  # call
    b()  # raises RuntimeError
except RuntimeError as e:  # catch
    print(repr(e), "|", repr(e.__cause__))  # cause preserved

def c() -> int:  # EAFP vs LBYL
    d: dict[str, int] = {}  # empty dict
    try:  # EAFP: ask forgiveness
        return d["k"]  # KeyError
    except KeyError:  # handle
        return -1  # default

print(c())  # -1
```

**A.**

```
None
RuntimeError('wrapped') | ValueError('orig')
-1
```
`a()` returns `None` and the `ValueError` disappears completely, which is the classic silent failure. `raise ... from e` stores the original in `__cause__`, so tools and logs show the full chain. EAFP ("easier to ask forgiveness") lets `c()` handle the missing key with `except KeyError`, which is also safe against race conditions.

## [273. Exception Groups (Python 3.11+)](../../python-notes/09-error-handling/273-exception-groups-python-3-11.md)

**Q1. What is `ExceptionGroup`?**

**A.** A built-in exception (3.11+) that wraps a non-empty sequence of exceptions. `BaseExceptionGroup` is the version that can hold `BaseException`s too.

**Q2. `except` vs `except*`?**

**A.** `except` matches the group object itself. `except*` matches the members by type and may run several clauses. You cannot mix them in one `try`.

**Q3. What happens to unmatched members?**

**A.** They are re-raised together as a new group when the `try` statement ends.

**Q4. Which stdlib features raise groups?**

**A.** `asyncio.TaskGroup` (3.11+), plus libraries built on it or similar designs such as anyio and Trio.

**Q5. How do you split a group manually?**

**A.** `group.split(ValueError)` returns (matching, rest); `group.subgroup(...)` returns only the matching part.

**Q. Tricky interview question**

**Q**: What is the output?

```python
try:  # case 1: normal except with a group
    raise ExceptionGroup("g", [ValueError(1)])  # group
except ValueError:  # does NOT match (group is not a ValueError)
    print("ValueError handler")  # not printed
except Exception as e:  # matches (group is an Exception)
    print("Exception handler:", type(e).__name__)  # printed

try:  # case 2: except* unhandled part keeps propagating
    try:  # inner
        raise ExceptionGroup("g", [ValueError(1), KeyError(2)])  # two types
    except* ValueError:  # handle only value errors
        print("handled ValueError")  # printed
except* KeyError as eg:  # the rest arrives here
    print("outer got", [type(x).__name__ for x in eg.exceptions])  # KeyError

try:  # case 3: ExceptionGroup needs a non-empty list
    ExceptionGroup("g", [])  # invalid
except ValueError as e:  # catch
    print("ValueError:", e)  # message
```

**A.**

```
Exception handler: ExceptionGroup
handled ValueError
outer got ['KeyError']
ValueError: second argument (exceptions) must be a non-empty sequence
```
Case 1: a group is not a `ValueError`, but it is an `Exception`, so only the second handler matches. Case 2: `except* ValueError` handles its part, and the remaining `KeyError` part propagates to the outer `except*`. Case 3: an empty list is rejected with `ValueError: second argument (exceptions) must be a non-empty sequence`.

## [274. ExceptionGroup Handling](../../python-notes/09-error-handling/274-exception-group-handling.md)

**Q1. What does a TaskGroup do when one task fails?**

**A.** It cancels the other tasks, waits for them, then raises an `ExceptionGroup` with all failures (cancellations are not included).

**Q2. `split` vs `subgroup`?**

**A.** `split` returns (matching, rest) pair; `subgroup` returns only the matching part. Both accept a type, tuple of types or a predicate and keep nesting.

**Q3. What are exception notes?**

**A.** `add_note('text')` (3.11+) stores strings in `__notes__`, shown after the traceback. Good for adding ids without wrapping the error.

**Q4. Can you handle a plain exception with `except*`?**

**A.** Yes, it is wrapped into an `ExceptionGroup` first, so the handler always sees a group.

**Q5. Is there a backport for Python < 3.11?**

**A.** Yes: the `exceptiongroup` package provides `ExceptionGroup` and a `catch()` helper (no `except*` syntax).

**Q. Tricky interview question**

**Q**: What is the output?

```python
eg = ExceptionGroup("g", [ValueError("a"), ValueError("b"), KeyError("c")])  # group

try:  # handle only part
    try:  # inner
        raise eg  # raise
    except* ValueError as inner:  # handles 2 values
        print("inner", len(inner.exceptions))  # 2
except* KeyError as outer:  # rest propagates
    print("outer", len(outer.exceptions))  # 1

try:  # mixing except and except* is illegal
    compile("try:\n pass\nexcept ValueError:\n pass\nexcept* KeyError:\n pass", "x", "exec")  # syntax check
except SyntaxError as e:  # caught
    print("SyntaxError:", e.msg)  # reason

try:  # return/break inside except* is illegal
    compile("def f():\n try:\n  pass\n except* ValueError:\n  return 1", "x", "exec")  # check
except SyntaxError as e:  # caught
    print("SyntaxError:", e.msg)  # reason

try:  # except* needs exception types, not BaseExceptionGroup
    raise ValueError("plain")  # a plain exception
except* ValueError as e:  # plain errors are wrapped into a group
    print(type(e).__name__, [str(x) for x in e.exceptions])  # ExceptionGroup ['plain']
```

**A.**

```
inner 2
outer 1
SyntaxError: cannot have both 'except' and 'except*' on the same 'try'
SyntaxError: 'break', 'continue' and 'return' cannot appear in an except* block
ExceptionGroup ['plain']
```
`except* ValueError` handles the two `ValueError`s (inner 2) and the `KeyError` remains, so the outer `except*` gets 1. Mixing `except` and `except*` in one `try` is a `SyntaxError`, and so is `return` inside `except*`. A plain (non-group) exception caught by `except*` is automatically wrapped in an `ExceptionGroup`.

## [275. Traceback Module](../../python-notes/09-error-handling/275-traceback-module.md)

**Q1. `print_exc` vs `format_exc`?**

**A.** `print_exc()` prints to stderr (or a file); `format_exc()` returns the same text as a string.

**Q2. How do you get structured frames?**

**A.** `traceback.extract_tb(exc.__traceback__)` returns `FrameSummary` objects with `filename`, `lineno`, `name`, `line`.

**Q3. Why use `TracebackException`?**

**A.** It is a lightweight copy that does not hold frames or local variables, so it is safe to store or send across threads.

**Q4. What does `limit` do?**

**A.** Limits the number of frames shown, for example `print_exception(e, limit=1)`.

**Q5. What is a reference cycle risk?**

**A.** Storing the exception in a local variable inside the frame it references can create a cycle holding frames alive. Python deletes `except ... as e` names at block end for this reason.

**Q. Tricky interview question**

**Q**: What is the output?

```python
import traceback  # module

def f() -> None:  # raises
    raise ValueError("x")  # error

try:  # case 1
    f()  # fail
except ValueError:  # catch
    s1 = traceback.format_exc()  # string
print(type(s1).__name__, s1.count("File"))  # str 2

print(traceback.format_exc())  # outside except -> no active exception

try:  # case 3
    try:  # inner
        f()  # fail
    except ValueError as e:  # catch
        raise RuntimeError("outer") from e  # chain
except RuntimeError as e:  # outer catch
    out = traceback.format_exception(e)  # full list
    print(any("direct cause" in x for x in out), out[-1].strip())  # True RuntimeError: outer

try:  # case 4
    f()  # fail
except ValueError as e:  # catch
    tb = e.__traceback__  # traceback object
print(tb.tb_frame.f_code.co_name, tb.tb_next.tb_frame.f_code.co_name)  # <module> f
```

**A.**

```
str 2
NoneType: None

True RuntimeError: outer
<module> f
```
`format_exc()` returns a `str`, and a traceback with two frames contains "File" twice. Outside an `except` block it returns `NoneType: None`. `format_exception(e)` on the outer error includes the chain text "direct cause". `tb.tb_frame` is the outermost frame (`<module>`) and `tb.tb_next` walks one frame deeper (`f`).
