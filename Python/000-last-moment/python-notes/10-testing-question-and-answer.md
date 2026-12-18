# Testing Q&A

## Important scenario Q&A

**Q. Mocked tests pass but production parsing fails. Which test is missing?**

**A.** Run an integration test with realistic raw payloads through the actual parser. Use mocks for external services while keeping the contract under test real.

## [276. Testing in Python — Overview](../../python-notes/10-testing/276-testing-in-python-overview.md)

**Q1. pytest vs unittest?**

**A.** `unittest` is in the standard library and class-based. `pytest` needs installing but has plain asserts, fixtures, parametrize and plugins; it also runs unittest tests.

**Q2. What is a fixture?**

**A.** A function marked `@pytest.fixture` that provides setup (and teardown after `yield`) and is injected into tests by parameter name.

**Q3. What is the testing pyramid?**

**A.** Many fast unit tests, fewer integration tests, very few slow end-to-end tests.

**Q4. What is mocking and when should you avoid it?**

**A.** Replacing a dependency with a fake. Avoid over-mocking: tests that mock everything verify the mocks, not the behaviour.

**Q5. What is coverage?**

**A.** The percentage of lines executed by tests (`pytest --cov`). It shows untested code but does not prove tests are good.

**Q. Tricky interview question**

**Q**: What is the output?

```python
import pytest, sys  # imports

state: list[int] = []  # shared mutable state (bad idea)


def test_one() -> None:  # first test
    state.append(1)  # mutates shared state
    assert len(state) == 1  # passes alone


def test_two() -> None:  # second test
    state.append(2)  # mutates again
    assert len(state) == 1  # fails when run after test_one!


def test_float() -> None:  # float comparison
    assert 0.1 + 0.2 == pytest.approx(0.3)  # approx is the right tool


def test_bad_float() -> None:  # naive comparison
    assert 0.1 + 0.2 == 0.3  # fails


if __name__ == "__main__":  # run
    code = pytest.main([__file__, "-q", "--no-header", "-p", "no:cacheprovider", "--tb=no"])  # short output
    print("exit code", int(code))  # 1 = some failed
```

**A.**

```
.F.F                                                                     [100%]
=========================== short test summary info ============================
FAILED q.py::test_two - assert 2 == 1
FAILED q.py::test_bad_float - assert (0.1 + 0.2) == 0.3
2 failed, 2 passed in 0.00s
exit code 1
```
`test_one` passes. `test_two` fails with `assert 2 == 1` because the shared list already holds the value from `test_one`: tests must be independent. `pytest.approx` handles floating point error, so `test_float` passes while `test_bad_float` fails (`0.1 + 0.2 == 0.30000000000000004`). Two failed and two passed, exit code 1.

## [277. unittest — Complete Guide](../../python-notes/10-testing/277-unittest-complete-guide.md)

**Q1. What is the difference between a failure and an error in `unittest`?**

**A.** A failure means an assertion (`assertEqual`, ...) did not hold (AssertionError). An error means the test crashed with any other exception (for example `KeyError` inside the code or in `setUp`). Both make the run fail, but errors usually point to a bug in code or test setup.

**Q2. What is the difference between `setUp` and `setUpClass`?**

**A.** `setUp` runs before every test method, so each test gets a fresh state. `setUpClass` is a `@classmethod` that runs once for the whole class, good for expensive things like starting a DB connection. State created in `setUpClass` is shared, so tests must not modify it.

**Q3. How does `unittest` find tests?**

**A.** It collects methods starting with `test` in `TestCase` subclasses. `python -m unittest discover` searches the current directory for files matching `test*.py` (pattern changeable with `-p`) and imports them. `python -m unittest module.Class.test_method` runs one test.

**Q4. What is `subTest` for?**

**A.** It runs many inputs inside one test method and reports each input separately, without stopping at the first failure. It is the unittest version of parametrization.

**Q5. How do you decide between `unittest` and `pytest`?**

**A.** `unittest` needs nothing installed and is standard in the stdlib and Django. `pytest` has less boilerplate (plain `assert`), fixtures, parametrize, and plugins. pytest can also run `unittest` test classes, so migrating is easy.

**Q. Tricky interview question**

```python
# What will this output?
import unittest

class T(unittest.TestCase):
    def setUp(self) -> None:
        self.n = 0

    def test_a(self) -> None:
        self.n += 1
        self.assertEqual(self.n, 1)

    def test_b(self) -> None:
        self.n += 1
        self.assertEqual(self.n, 1)

    def test_c(self) -> None:
        with self.subTest(i=1):
            self.assertEqual(1, 2)
        with self.subTest(i=2):
            self.assertEqual(2, 2)

unittest.main(argv=["x"], exit=False)
```

**A.** `test_a` and `test_b` both pass. `unittest` creates a NEW instance of the class for every test method and runs `setUp` each time, so `self.n` is always 0 at the start. `test_c` is reported as a FAILURE (failures=1) because `subTest(i=1)` failed, but the second subTest still runs (a normal assertion would stop at the first failure). Final line: `FAILED (failures=1)`.

## [278. pytest — Complete Guide](../../python-notes/10-testing/278-pytest.md)

**Q1. What is the difference between `@pytest.fixture` scope levels?**

**A.** `function` (default): new fixture instance per test function. `class`: one instance per test class. `module`: one instance for all tests in the file. `session`: one instance for the entire test run. Higher scope = more reuse = faster (for expensive setup). Mutable state should always use `function` scope to prevent test interdependence.

**Q2. What is `conftest.py`?**

**A.** `conftest.py` is a special pytest file for shared fixtures and plugins. Fixtures defined there are automatically available to all tests in the same directory and all subdirectories — no import needed. You can have multiple `conftest.py` files at different directory levels. Used for: shared fixtures (DB connections, clients), custom marks, pytest hooks.

**Q3. What is the difference between `MagicMock` and `AsyncMock`?**

**A.** `MagicMock` is for regular (synchronous) functions and methods. `AsyncMock` is for async functions — `await mock_func()` needs an `AsyncMock`, otherwise it returns a coroutine object instead of the expected return value. Use `AsyncMock` for mocking `async def` functions in async tests.

**Q4. How do you test that a function raises an exception?**

**A.** `with pytest.raises(ExceptionType) as exc_info:` — place the code that should raise inside the block. `exc_info.value` gives the exception instance. `exc_info.type` gives the exception class. Add `match="pattern"` to also assert the error message: `pytest.raises(ValueError, match="must be positive")`. Without `match`, any `ValueError` passes.

**Q5. What is `@pytest.mark.parametrize` and why use it?**

**A.** `@pytest.mark.parametrize("arg1,arg2,...", [(v1,v2,...), ...])` runs the same test function with multiple input combinations. pytest reports each case separately with its parameters. Benefits: eliminates copy-pasted test functions, makes test coverage explicit, each case has its own pass/fail status. The parameter string `"a,b,expected"` maps by position to each tuple.

**Q. Tricky interview question**

```python
import pytest

@pytest.fixture
def setup(tmp_path):
    file = tmp_path / "test.txt"
    file.write_text("hello")
    yield file
    # cleanup runs here — but tmp_path is managed by pytest automatically

def test_file_exists(setup):
    assert setup.exists()

def test_file_content(setup):
    assert setup.read_text() == "hello"
```
Question: Does `setup` create one file for both tests or one for each test?

**A.** One file per test** — `scope` defaults to `"function"`, so the fixture runs completely (setup, test, teardown) for each test. `tmp_path` is also a built-in pytest fixture with `scope="function"`, so each test gets its own temp directory. If `setup` used `scope="module"`, both tests would share the same file object (but `tmp_path` would still be function-scoped — they'd conflict!).

## [279. pytest Fixtures](../../python-notes/10-testing/279-pytest-fixtures.md)

**Q1. What are the fixture scopes and when do you use each?**

**A.** `function` (default, new for each test), `class`, `module`, `package`, `session`. Use wide scopes for expensive and read-only things (DB connection, loaded model, app), function scope for anything the test mutates.

**Q2. What does `conftest.py` do?**

**A.** pytest auto-loads it and makes its fixtures and hooks available to all tests in that directory and below, with no import. You can have one at the project root and more in sub-folders; a closer one overrides a farther one.

**Q3. How is teardown done in fixtures?**

**A.** Use `yield value` and put cleanup after it, or use `request.addfinalizer(fn)`. Teardown runs in reverse order of setup and still runs if the test fails (but not if setup before the yield crashed).

**Q4. What is a factory fixture?**

**A.** A fixture that returns a function so a test can create many objects with different arguments (`make_user("ria")`). Good when a test needs several objects of the same kind.

**Q5. What are `autouse=True` fixtures and the risks?**

**A.** They run for every test in their scope without being requested. Useful for resetting global state or freezing time, but they hide behaviour, so keep them few and documented.

**Q. Tricky interview question**

```python
# What will this output? (run with: pytest -s)
import pytest

@pytest.fixture(scope="module")
def m() -> None:
    print("M", end=" ")

@pytest.fixture
def f() -> None:
    print("F", end=" ")

@pytest.fixture(autouse=True)
def a() -> None:
    print("A", end=" ")

def test_1(f: None, m: None) -> None:
    print("T1", end=" ")

def test_2(m: None) -> None:
    print("T2", end=" ")
```

**A.** Higher-scoped fixtures are set up first, then autouse fixtures, then the rest in the order requested. Output (verified; pytest's own `.` progress dots are mixed in): `M A F T1 .A T2 .` i.e. `M A F T1 A T2`. `m` runs only once (module scope) and so appears only before test_1. `a` is autouse so it runs before each test, and `f` runs only for test_1. (Check the order with `pytest --setup-show` if unsure.)

## [280. pytest Marks](../../python-notes/10-testing/280-pytest-marks.md)

**Q1. What is the difference between `skip` and `xfail`?**

**A.** `skip` does not run the test at all. `xfail` runs it and expects it to fail; failure is reported as XFAIL (not a failure), and a pass is XPASS (a failure only when `strict=True`). Use skip for "cannot run here", xfail for "known bug".

**Q2. How do you run only some tests by label?**

**A.** `pytest -m "smoke"`, `pytest -m "not slow"`, `pytest -m "a and (b or c)"`. For names use `-k "login and not admin"`. Mark selection uses registered marks.

**Q3. Why register custom markers?**

**A.** Unregistered marks produce a `PytestUnknownMarkWarning`, and a typo creates a different mark silently. With `--strict-markers` an unknown mark is an error, which protects the CI filters.

**Q4. How do you apply a mark to a whole file or class?**

**A.** A class decorator marks every method in it. For a module, set `pytestmark = pytest.mark.slow` (or a list) at the top of the file.

**Q5. What does `skipif` evaluate and when?**

**A.** The condition is evaluated at import/collection time, so it must be a plain boolean (like `sys.platform == "win32"`). For decisions at run time (after fixtures) call `pytest.skip()` inside the test.

**Q. Tricky interview question**

```python
# What will pytest report for these 3 tests?
import pytest

@pytest.mark.xfail(strict=True)
def test_1() -> None:
    assert True

@pytest.mark.xfail
def test_2() -> None:
    assert True

@pytest.mark.skip
@pytest.mark.xfail
def test_3() -> None:
    assert False
```

**A.** `test_1` is FAILED: with `strict=True`, an unexpected pass (XPASS) is converted to a failure ("[XPASS(strict)]"). `test_2` is XPASS (non-strict, does not fail the run). `test_3` is SKIPPED, since `skip` wins and the body is never run. You can also set `xfail_strict = true` in `pytest.ini` to make strict the default.

## [281. pytest Parametrize](../../python-notes/10-testing/281-pytest-parametrize.md)

**Q1. What is the difference between parametrizing a test and parametrizing a fixture?**

**A.** `@pytest.mark.parametrize` varies the arguments of one test. A fixture with `params=[...]` makes every test that uses the fixture run once per param (good for running the whole suite on sqlite and postgres). Both can be combined; pytest creates the product.

**Q2. How do you give readable names to cases?**

**A.** Use `pytest.param(value, id="name")`, `ids=["a", "b"]`, or an `ids=callable` that returns a string for each value. Names show up in `-v` output and can be selected with `-k`.

**Q3. How do you mark just one row as expected to fail?**

**A.** `pytest.param(..., marks=pytest.mark.xfail(reason="..."))`. The other rows are not affected.

**Q4. Can parametrize values be computed at runtime (from a file or DB)?**

**A.** Values are computed at collection time, e.g. read a JSON file at module level and pass it to `parametrize`. For dynamic logic use the `pytest_generate_tests(metafunc)` hook and call `metafunc.parametrize(...)`.

**Q5. How is parametrize different from `unittest.subTest`?**

**A.** Parametrize creates real separate tests (separate ids, can be selected, marked, run in parallel). `subTest` reports sub-failures inside one test method and cannot be selected individually.

**Q. Tricky interview question**

```python
# How many tests are generated and what are their ids (first two)?
import pytest

@pytest.mark.parametrize("x", [1, 2, 3])
@pytest.mark.parametrize("y", ["a", "b"])
def test_t(x: int, y: str) -> None:
    pass
```

**A.** 6 tests (3 x 2). Decorators closest to the function are applied first, so the closest decorator (`y`) comes FIRST in the id, and the outer one (`x`) varies fastest. Verified ids are `test_t[a-1]`, `test_t[a-2]`, `test_t[a-3]`, `test_t[b-1]`, ... — `y` first in the id, then `x`. This is a common surprise: the id order follows the decorators from bottom to top, not the argument order. (Same effect is seen above in `test_product[10-1]`.)

## [282. pytest Plugins](../../python-notes/10-testing/282-pytest-plugins.md)

**Q1. How does pytest discover plugins?**

**A.** Through setuptools/pyproject entry points in the group `pytest11` (installed packages), `conftest.py` files, the `-p name` command-line option, and the `PYTEST_PLUGINS` environment variable. `pytest --trace-config` shows what was loaded.

**Q2. Which plugins do you use for a FastAPI project and why?**

**A.** `pytest-asyncio` (async tests), `pytest-cov` (coverage gate), `pytest-xdist` (parallel), `pytest-mock` (`mocker` fixture), `pytest-randomly` (order independence), sometimes `pytest-timeout` (hung tests) and `respx` or `pytest-httpx` (HTTP mocking).

**Q3. What is a hook in pytest?**

**A.** A function named `pytest_*` that pytest calls at a defined moment (add options, modify collected items, make a report). Plugins implement hooks; pluggy is the library that manages them. Example: `pytest_collection_modifyitems` edits the list of collected tests.

**Q4. conftest.py vs a published plugin: when to use which?**

**A.** `conftest.py` for project-specific fixtures and hooks. A published plugin (with the `pytest11` entry point) when the same behaviour is shared across many repositories.

**Q5. What problems come with `pytest-xdist`?**

**A.** Tests must be independent: shared databases, files, ports, and global state break. Session-scoped fixtures run once per worker, not once total. Output order is different. Use the `worker_id` fixture to separate resources.

**Q. Tricky interview question**

```python
# conftest.py
def pytest_collection_modifyitems(items):
    items.reverse()

# test_order.py
def test_a(): print("a")
def test_b(): print("b")
def test_c(): print("c")
```
Question: What order do the tests run in with plain `pytest -s`, and what happens if `pytest-randomly` is also installed?

**A.** Without randomly: `c`, `b`, `a` — `pytest_collection_modifyitems` can reorder the collected list in place. With `pytest-randomly` installed, it also reorders items (it shuffles using a seed printed in the header: `Using --randomly-seed=...`), and plugin hook order decides who wins; use `@pytest.hookimpl(trylast=True)` or `-p no:randomly` to control it. The lesson: tests must never depend on order.

## [283. Mocking — Complete Guide](../../python-notes/10-testing/283-mocking.md)

**Q1. What is the difference between `MagicMock` and `Mock`?**

**A.** `Mock` is the base class — supports basic mocking. `MagicMock` extends `Mock` with support for magic methods (`__len__`, `__iter__`, `__str__`, `__enter__`/`__exit__`, etc.). `len(mock)` works with `MagicMock` (returns 0), fails with `Mock`. `with mock:` works with `MagicMock` (supports context manager). Use `MagicMock` by default — it handles more cases. `AsyncMock` extends `MagicMock` to support `await` — use for async functions and context managers.

**Q2. What is `side_effect` and when do you use it?**

**A.** `mock.side_effect` overrides return value behavior. Options: (1) Exception class or instance: `mock.side_effect = ValueError("bad input")` — mock raises this. (2) Iterable: `mock.side_effect = [1, 2, 3]` — each call returns next value. (3) Callable: `mock.side_effect = lambda x: x * 2` — function is called with same args as mock. Use when: simulating failures, simulating different responses on repeated calls, or computing a dynamic return value. `return_value` is simpler for fixed returns; use `side_effect` for complex behavior.

**Q3. How do FastAPI `dependency_overrides` work for testing?**

**A.** `app.dependency_overrides` is a dict mapping original dependency function → replacement function. `app.dependency_overrides[get_db] = lambda: fake_db` tells FastAPI: "whenever `get_db` would be called, call `lambda: fake_db` instead." Works for the entire test session until cleared. Override with `lambda: value` for simple replacement. Override with a generator function for context-manager dependencies: `async def fake_db(): yield mock_session`. Always clear: `app.dependency_overrides.clear()` in fixture teardown (or `finally`).

**Q4. What is `patch.object()` and when is it needed?**

**A.** `patch.object(target, attribute)` patches `attribute` on `target` object directly — more targeted than `patch("module.path.attribute")`. Example: `with patch.object(user_service, "get_user", return_value=user):` patches the `get_user` method on the `user_service` instance. Use when: you have an instance and want to mock its method; path-based `patch` would be awkward. Also useful for mocking class methods: `patch.object(MyClass, "class_method", return_value=...)`.

**Q5. What is the difference between `assert_called_with` and `assert_called_once_with`?**

**A.** `assert_called_with(*args, **kwargs)`: asserts the **most recent** call had these args — doesn't care how many total calls. `assert_called_once_with(*args, **kwargs)`: asserts the mock was called **exactly once** AND with these args. Fail scenarios: called twice → `assert_called_once_with` fails; called once with wrong args → both fail; called twice with right args last → `assert_called_with` passes, `assert_called_once_with` fails. Use `assert_called_once_with` when the function should only be called once (avoid duplicates). Use `assert_any_call` to check if any of multiple calls matched.

**Q. Tricky interview question**

**Q**: What is `spec=` parameter in `MagicMock` and why should you use it?

**A.** `mock = MagicMock(spec=UserRepository)` creates a mock that **only allows attributes and methods that exist on `UserRepository`**. Without `spec=`: `mock.typo_method()` succeeds silently — your test passes even though you're testing the wrong method. With `spec=`: `mock.typo_method()` raises `AttributeError` — catches typos. Also works with `spec_set` (stricter — can't set attributes either). Best practice: always use `spec=` for important mocks. `create_autospec(UserRepository)` does the same but also preserves signatures.

## [284. unittest.mock](../../python-notes/10-testing/284-unittest-mock.md)

**Q1. What is the difference between `Mock` and `MagicMock`?**

**A.** `MagicMock` is a `Mock` with default implementations of magic (dunder) methods like `__len__`, `__iter__`, `__getitem__`, `__enter__`. Use it when the code uses `len(x)`, indexing, iteration, or `with x:`. `Mock` is simpler and raises on unsupported magic methods.

**Q2. What does `spec` / `autospec` give you?**

**A.** `spec=Cls` allows only attributes that exist on `Cls`. `create_autospec(Cls)` also copies method signatures, so wrong argument counts raise `TypeError`. This stops tests from passing against an API that does not exist.

**Q3. How do you check a call was made with certain arguments?**

**A.** `assert_called_with` (last call), `assert_called_once_with` (exactly one call), `assert_any_call`, `assert_has_calls([call(1), call(2)])` for sequences, `assert_not_called`. Inspect with `call_args`, `call_args_list`, `mock_calls`.

**Q4. How do you mock something async?**

**A.** Use `AsyncMock` (Python 3.8+). Awaiting it returns `return_value`, and `assert_awaited_once_with` checks awaits. `patch` auto-uses `AsyncMock` when the target is an `async def`.

**Q5. Is mocking always good?**

**A.** No. Mocks verify implementation details; too many make tests brittle (they break on refactor) and can hide real integration bugs. Mock external boundaries, use real objects or fakes (in-memory DB) for the rest, and add a few integration tests.

**Q. Tricky interview question**

```python
# What will this output?
from unittest.mock import Mock

m = Mock()
print(bool(m), m.x is m.x, m() is m())
m.return_value = 7
print(m(), m.x())
```

**A.** Line 1 is `True True True`. A `Mock` is truthy (a `MagicMock` too unless `__bool__` is set); attribute access returns the SAME child mock every time, and calling returns the same `return_value` object each call. Line 2 is `7` followed by a new Mock: `<Mock name='mock.x()' id='...'>`. Setting `m.return_value = 7` changes only `m()`; `m.x()` is a different child mock with its own `return_value`. (id varies per run.)

## [285. patch Decorator](../../python-notes/10-testing/285-patch-decorator.md)

**Q1. What is the "where to patch" rule?**

**A.** Patch the name in the namespace where the code under test looks it up. With `from x import y` in module `m`, patch `m.y`. With `import x` and `x.y()`, patch `x.y` (or `m.x.y`, same object). Patching the definition site does not change names that were already copied.

**Q2. In what ways can you use `patch`?**

**A.** As a decorator (mock passed as extra argument), a context manager (`with patch(...) as m`), a class decorator (applies to every `test*` method), or manually with `start()`/`stop()` (pair with `addCleanup`). `patch.object` and `patch.dict` patch an object attribute and a dictionary.

**Q3. What does `patch` replace the target with, by default?**

**A.** A `MagicMock` (or `AsyncMock` if the target is an `async def` function). You can pass `new=` for a custom replacement (then no argument is injected), `return_value=`, `side_effect=`, and `autospec=True` to keep the original signature.

**Q4. Why use `autospec=True`?**

**A.** A default mock accepts any call, so if the real function signature changes, the test still passes. `autospec=True` makes the mock check arguments against the real signature and raises `TypeError` for wrong calls.

**Q5. pytest `monkeypatch` or `patch`?**

**A.** `monkeypatch` (pytest fixture) is good for env vars, attributes, and simple replacements; it does not record calls. `patch`/`mocker.patch` returns a MagicMock that records calls and supports assertions. Use whichever the test needs; `pytest-mock`'s `mocker.patch` is the same as `patch` with automatic cleanup.

**Q. Tricky interview question**

```python
# util.py:      def now(): return "real"
# consumer.py:  import util
#               def show(): return util.now()
from unittest.mock import patch
import consumer

with patch("util.now", return_value="fake"):
    print(consumer.show())
```

**A.** `fake`. Here `consumer` does `import util` and calls `util.now()`, so it looks the name up on the `util` module object at call time — patching `util.now` works. The same patch fails with `from util import now` (that copies the reference into `consumer` at import time; verified: it prints `real`). The rule "patch where it is looked up" gives different targets for the two import styles.

## [286. Side Effects in Mocking](../../python-notes/10-testing/286-side-effects-in-mocking.md)

**Q1. What are the three kinds of `side_effect`?**

**A.** An exception (class or instance) is raised on every call; an iterable returns its next item each call (exception items are raised); a callable is called with the same arguments and its return value becomes the result (unless it returns `mock.DEFAULT`).

**Q2. How would you test that your code retries 3 times and then succeeds?**

**A.** Patch the network call with `side_effect=[Error, Error, good_response]`, patch `time.sleep`, then assert the final result, `call_count == 3`, and the sleep delays with `call_args_list`.

**Q3. How is `side_effect` different from `return_value`?**

**A.** `return_value` is a fixed answer for every call. `side_effect` can vary per call, raise errors, or compute from arguments. If a side_effect function returns something other than `DEFAULT`, it overrides `return_value`.

**Q4. How do you make an `AsyncMock` raise?**

**A.** `AsyncMock(side_effect=TimeoutError())`: awaiting it raises. A list works too: the first `await` returns the first item. `assert_awaited_*` methods check the awaits.

**Q5. What happens when the side_effect list runs out?**

**A.** The next call raises `StopIteration`. Inside generators/async code it can turn into `RuntimeError`, so give enough items or use a function or `itertools.cycle`.

**Q. Tricky interview question**

```python
# What will this output?
from unittest.mock import Mock

m = Mock(side_effect=[1, 2], return_value=99)
print(m(), m())
try:
    print(m())
except StopIteration:
    print("stop")
m.side_effect = None
print(m())
```

**A.** `1 2`, then `stop`, then `99`. The list side effect is used first (it beats `return_value`), the third call raises `StopIteration` because the list is exhausted, and after `m.side_effect = None` the mock falls back to `return_value`, so it prints `99`.

## [287. Testing Async Code](../../python-notes/10-testing/287-testing-async-code.md)

**Q1. Why does pytest need a plugin to test async code?**

**A.** A test function is called like a regular function and returns. For `async def`, calling returns a coroutine object that nobody runs. `pytest-asyncio` (or `anyio`'s pytest plugin) detects async tests and runs them in an event loop.

**Q2. Difference between `asyncio_mode = strict` and `auto`?**

**A.** In strict (default) you mark tests with `@pytest.mark.asyncio` and async fixtures with `@pytest_asyncio.fixture`; plain unmarked async tests are not handled by it. In auto mode all `async def` tests and fixtures are handled automatically, which is simpler for projects using only asyncio.

**Q3. How do you mock an async dependency?**

**A.** `AsyncMock`. `await mock()` returns `return_value`, or raises/produces values via `side_effect`. Check with `assert_awaited`, `assert_awaited_once_with`, `await_count`. `patch` creates an `AsyncMock` automatically if the target is an `async def`.

**Q4. How do you test FastAPI async endpoints?**

**A.** Either the sync `TestClient` (simple, runs the loop for you) or `httpx.AsyncClient(transport=ASGITransport(app=app))` inside an async test when you need to await other things or send concurrent requests. Override dependencies with `app.dependency_overrides`.

**Q5. How do you test timeouts without waiting?**

**A.** Wrap the call in `asyncio.timeout(0.05)` (3.11+) or `asyncio.wait_for(...)` and expect `TimeoutError`; or mock the slow dependency with `AsyncMock(side_effect=TimeoutError())`. Never call a real `sleep(10)` in a test.

**Q. Tricky interview question**

```python
# What will this output?
import asyncio

async def f() -> int:
    return 1

async def main() -> None:
    c = f()
    print(type(c).__name__)
    print(c == 1)
    print(await c)

asyncio.run(main())
```

**A.** `coroutine`, then `False`, then `1`. Calling an `async def` function does not run its body; it creates a coroutine object. Comparing that object with `1` is `False`. Only `await c` runs it and gives `1`. This is exactly what happens in a test when you forget `await`: the assertion compares a coroutine with a value, and Python only emits a `RuntimeWarning` if the coroutine is never awaited. (A related surprise: `assert coroutine_object` is always truthy, so such a test passes silently.)

## [288. Coverage.py](../../python-notes/10-testing/288-coverage-py.md)

**Q1. What does code coverage tell you, and what does it not?**

**A.** It tells you which lines/branches executed during tests. It does NOT tell you whether the tests assert the right things. Low coverage proves gaps; high coverage does not prove quality.

**Q2. Line (statement) vs branch coverage?**

**A.** Line coverage checks that a line ran. Branch coverage checks that both outcomes of each decision (if true / if false, loop entered / skipped) happened. Enable with `branch = True`; it is more honest.

**Q3. How do you enforce a minimum in CI?**

**A.** `coverage report --fail-under=80`, `fail_under = 80` in the config, or `pytest --cov=pkg --cov-fail-under=80`. The command returns a non-zero exit code when coverage is below the limit.

**Q4. How do you exclude code from coverage?**

**A.** `# pragma: no cover` on a line (or block), and `exclude_lines` / `omit` in config for patterns and files. Use sparingly: for type-checking-only blocks, `__main__` guards, and abstract methods.

**Q5. What is a reasonable target?**

**A.** Many teams use 80-90% total with branch coverage, and watch the trend and the coverage of new code (diff coverage with tools like Codecov). Core business logic should be near 100%; chasing 100% everywhere often adds low-value tests.

**Q. Tricky interview question**

```python
# Is this function 100% covered by the single test below? (line coverage, branch = False)
def sign(x: int) -> str:
    result = "non-negative"
    if x < 0:
        result = "negative"
    return result

def test_sign() -> None:
    assert sign(-5) == "negative"
```

**A.** Line coverage reports 100%, because every line ran (the `if` body ran, and `return` ran). But the case where `x >= 0` (the `if` is false and the body is skipped) was never tested. With `branch = True`, coverage reports a partial branch (`3->5` never taken, shown in the Missing column as `3->5`). This is why branch coverage matters, and why 100% line coverage never means "fully tested". To fix it, add `assert sign(3) == "non-negative"`.

## [289. TDD in Python](../../python-notes/10-testing/289-tdd-in-python.md)

**Q1. What are the three steps of TDD?**

**A.** Red (write a failing test), Green (write the minimum code to pass), Refactor (clean up with all tests green). Repeat in small steps.

**Q2. What are the benefits and the costs of TDD?**

**A.** Benefits: better design (small, decoupled units), a safety net for refactoring, fewer regressions, documentation by examples. Costs: slower start, requires discipline and skill, hard for exploratory work (UI, spikes), and tests tied to implementation details can be fragile.

**Q3. TDD vs writing tests after the code?**

**A.** Tests-after often mirror the code and skip edge cases. TDD tests the desired behaviour first. In practice many teams do TDD for core logic (pricing, validation, parsing) and test-after for glue or exploratory code. The key is that code ships with tests.

**Q4. How do you apply TDD to a FastAPI endpoint?**

**A.** Write the `TestClient` test first (status, response JSON, validation error cases), see it fail with 404/422, add the route and Pydantic model, then move rules into a service class with its own unit tests. Override dependencies for DB access.

**Q5. How do you keep TDD cycles fast?**

**A.** Run only the relevant tests (`pytest -x --lf`, `pytest path::test_name`, `-k`), keep unit tests free of network/DB, use `pytest-watch` or an IDE runner, and keep slow tests marked so they do not run on every save.

**Q. Tricky interview question**

```python
# A developer follows TDD. After "red" they write this test and code. Is this correct TDD?
def test_discount() -> None:
    assert discount(100, "TEN") == 90      # test written first, it passes on the first run

def discount(price: int, code: str) -> int:
    return 90                              # "simplest thing that works"
```
Question: What is wrong or right here?

**A.** Two points. (1) A test that passes on its FIRST run was never red, so you did not see it fail; run it before the function exists to prove it can fail. (2) Hard-coding `90` is a legitimate GREEN step in TDD ("fake it till you make it"), but the next step is a SECOND test (for example `discount(200, "TEN") == 180`) that forces a real implementation ("triangulation"). TDD says write the simplest code for the current tests, then add tests until the real rule is the simplest solution.

## [290. BDD with behave](../../python-notes/10-testing/290-bdd-with-behave.md)

**Q1. What is the difference between TDD and BDD?**

**A.** TDD is a developer practice driven by unit tests (red, green, refactor). BDD focuses on behaviour and shared language: scenarios in Given/When/Then written with business people, executed as acceptance tests. They complement each other: BDD scenarios on the outside, TDD unit tests inside.

**Q2. What is Gherkin and what keywords does it have?**

**A.** A plain-text format for specifications: `Feature`, `Background`, `Scenario`, `Scenario Outline` with `Examples`, and steps `Given` (context), `When` (action), `Then` (outcome), `And` / `But`. Tags start with `@`.

**Q3. How do steps share data in behave?**

**A.** Through the `context` object: attributes set in one step (`context.wallet`) are visible to later steps in the same scenario. Attributes added in a scenario are cleaned up after it; attributes set in `before_all` live for the whole run.

**Q4. What is a Scenario Outline?**

**A.** A scenario template with `<placeholders>` and an `Examples` table. behave runs it once per row, like `parametrize` in pytest.

**Q5. behave or pytest-bdd?**

**A.** `behave` is a standalone runner with its own conventions (features folder, environment.py, context). `pytest-bdd` runs Gherkin inside pytest, so you reuse fixtures, markers, parametrization, and plugins (coverage, xdist). Teams already on pytest often choose `pytest-bdd`.

**Q. Tricky interview question**

```gherkin
Scenario: Pay twice
  Given a wallet with balance 500
  When I pay 200
  And I pay 200
  Then the balance is 100
```
Question: With the step functions from this note, what happens, and which decorator does `And I pay 200` use?

**A.** `And` takes the keyword of the previous step, so `And I pay 200` is matched as a `@when` step (behave looks the text up among `when` steps). The two payments run (500 -> 300 -> 100) and `the balance is 100` passes. Note that in behave the step function is matched by TEXT and step type, not by the exact keyword, and `@step("...")` registers a function usable for any keyword. A common surprise: if the `Then` text is defined only with `@given`, behave reports it as an undefined step.

## [291. Property Based Testing (Hypothesis)](../../python-notes/10-testing/291-property-based-testing-hypothesis.md)

**Q1. What is a property in property based testing?**

**A.** A rule that must hold for all valid inputs, such as `decode(encode(x)) == x`, "output is sorted", or "applying twice equals once" (idempotence).

**Q2. What is shrinking?**

**A.** After a failure, Hypothesis simplifies the failing input step by step (smaller numbers, shorter lists) while it still fails, and reports the minimal one.

**Q3. Does Hypothesis replace normal unit tests?**

**A.** No. Use both. Example tests document specific business cases (`GST 18% on 100 = 118`); property tests explore the unknown. Use `@example(...)` to keep important fixed cases inside a property test.

**Q4. How do you make tests reproducible?**

**A.** Hypothesis stores failures in a local database and prints `@reproduce_failure` / seed info. In CI use `@settings(derandomize=True)` or a profile with a fixed seed.

**Q5. What are common properties to test?**

**A.** Round trip, idempotence, invariants (length preserved), commutativity, "oracle" comparison against a slow-but-simple implementation, and "never raises an unexpected exception".

**Q. Tricky interview question**

**Q**: Why does Hypothesis report `total=1, people=2` and not the first random failure it found?

```python
@given(st.integers(0, 10**6), st.integers(1, 20))
def test_split_sums(total, people):
    assert sum([total // people] * people) == total
```

**A.** Hypothesis found some big failing pair first (for example `total=912345, people=7`), then it SHRANK it: it keeps trying smaller values that still fail. The smallest failing input is `total=1, people=2` (1 // 2 = 0, sum = 0 != 1). Shrinking makes the bug report easy to understand. The failing case is also stored in `.hypothesis/examples` and re-run first next time, so the bug does not "disappear".

## [292. Performance Testing (locust)](../../python-notes/10-testing/292-performance-testing-locust.md)

**Q1. What is the difference between load, stress, spike and soak testing?**

**A.** Load = expected traffic. Stress = beyond capacity to find the breaking point. Spike = sudden jump in users. Soak = moderate load for many hours to find memory leaks.

**Q2. Why does locust use gevent?**

**A.** Gevent greenlets are cheap, so one process can simulate thousands of users that mostly wait for I/O. For more CPU use `--processes` or distributed mode (`--master` / `--worker`).

**Q3. What does `@task(3)` mean?**

**A.** The task has weight 3. If another task has weight 1, the first is chosen about three times as often.

**Q4. Which metrics matter most?**

**A.** RPS (throughput), p95/p99 latency, failure rate, and server side CPU, memory and DB connections.

**Q5. Can you run locust in CI?**

**A.** Yes. Use `--headless -u -r -t` and set `environment.process_exit_code` in a quitting listener so the pipeline fails when thresholds are broken.

**Q. Tricky interview question**

**Q**: Your locust test shows 200 ms median but 4 seconds at the 99th percentile. Average is only 300 ms. What does this mean and why is average a bad metric?

```python
# Think about this distribution of 100 requests:
latencies_ms: list[int] = [200] * 98 + [4000, 4000]  # 2 very slow requests
avg: float = sum(latencies_ms) / len(latencies_ms)  # mean
median: float = sorted(latencies_ms)[len(latencies_ms) // 2]  # middle value
print(round(avg), median)  # average vs median
```

**A.**

```
276 200
```
The average (276 ms) hides the 2% of users who wait 4 seconds. Percentiles (p95, p99) show the "tail". Tail latency is usually caused by a lock, a cold cache, garbage collection or one slow query. In an SLA you promise p95/p99, not the average.

## [293. Test Organization Best Practices](../../python-notes/10-testing/293-test-organization-best-practices.md)

**Q1. Where should you put tests, next to code or in a `tests/` folder?**

**A.** Usually a separate top-level `tests/` mirroring the app. It keeps the package clean. Co-located tests are fine for small libraries; consistency matters more.

**Q2. What is the test pyramid?**

**A.** Many fast unit tests, fewer API/integration tests, very few end-to-end tests. Lower layers are cheaper and more stable.

**Q3. How do you run only some tests?**

**A.** By path (`pytest tests/unit`), by keyword (`-k pricing`), by marker (`-m "not slow"`), or by node id (`file.py::test_name`).

**Q4. What is AAA?**

**A.** Arrange (set up data), Act (call the code), Assert (check result). Keeping the three parts visible makes tests readable.

**Q5. How do you keep tests fast?**

**A.** Prefer pure functions, fake slow dependencies with `dependency_overrides` or mocks, use wider fixture scopes for expensive setup, and run in parallel with `pytest-xdist` (`-n auto`).

**Q. Tricky interview question**

**Q**: Two folders `tests/unit/test_utils.py` and `tests/api/test_utils.py` exist, with no `__init__.py` files and default import mode. What happens when you run `pytest`?

```python
# tests/unit/test_utils.py   -> def test_one(): ...
# tests/api/test_utils.py    -> def test_two(): ...
# No __init__.py anywhere, default rootdir settings
```

**A.**

```
ERROR collecting tests/unit/test_utils.py
import file mismatch:
imported module 'test_utils' has this __file__ attribute: .../tests/api/test_utils.py
which is not the same as the test file we want to collect: .../tests/unit/test_utils.py
```
(Verified. With `--import-mode=importlib` both tests pass.)
In the default `prepend` import mode, pytest imports each test file as a top-level module named after the file. Two files with the same basename collide. Fixes: add `__init__.py` to the test folders (making them packages), give files unique names, or use `--import-mode=importlib`.

## [294. conftest.py](../../python-notes/10-testing/294-conftest-py.md)

**Q1. Can I have more than one conftest.py?**

**A.** Yes, one per directory. They are layered: outer loads first, inner can override.

**Q2. What is the difference between a fixture in conftest.py and one in the test file?**

**A.** A fixture in the test file is visible only in that file. In conftest it is shared with the whole folder tree.

**Q3. What are hooks like `pytest_addoption`?**

**A.** Functions with special names that pytest calls at specific moments (add CLI options, modify collected tests, report results). They are allowed in conftest.py or plugins, not in normal test files.

**Q4. Why not import fixtures from a helper module?**

**A.** It works only if you also import it into each test module, which linters flag as unused, and it bypasses pytest's discovery. If you need a plugin-like module, register it with `pytest_plugins = ["tests.fixtures.db"]` in the root conftest.

**Q5. Can `autouse=True` fixtures live in conftest?**

**A.** Yes. An autouse fixture in conftest runs for every test at that level and below, for example resetting a clock or clearing a cache.

**Q. Tricky interview question**

**Q**: Both `tests/conftest.py` and `tests/api/conftest.py` define a fixture named `user`. A test in `tests/api/` and another in `tests/` request `user`. Which version does each get?

```python
# tests/conftest.py        -> user() returns {"name": "root-user"}
# tests/api/conftest.py    -> user(user) returns {**user, "role": "api"}
# tests/test_root.py       -> def test_root_user(user): ...
# tests/api/test_u.py      -> def test_user(user): ...
```

**A.**

```
tests/test_root.py   -> {"name": "root-user"}
tests/api/test_u.py  -> {"name": "root-user", "role": "api"}
```
The closest conftest wins (override), and the inner fixture can still ask for the outer one by using the same name as an argument. Both tests pass (verified).

## [295. Fixtures Scope](../../python-notes/10-testing/295-fixtures-scope.md)

**Q1. What are the fixture scopes?**

**A.** `function` (default), `class`, `module`, `package`, `session`. Pytest 8+ also supports a dynamic scope: pass a callable that returns the scope name, based on config.

**Q2. What does `ScopeMismatch` mean?**

**A.** A wider-scope fixture asked for a narrower one, which could change between tests. Pytest refuses.

**Q3. When does teardown for a session fixture run?**

**A.** After the last test of the run, after narrower teardown. Teardown order is the reverse of setup.

**Q4. Does a wider scope always make tests faster?**

**A.** Only if setup is the bottleneck. It also risks hidden coupling between tests. Reset state per test (rollback, truncate) to keep both speed and isolation.

**Q5. How do you see when fixtures are created?**

**A.** `pytest --setup-show` prints SETUP and TEARDOWN lines with S, P, M, C, F letters for the scope.

**Q. Tricky interview question**

**Q**: How many times is each fixture created, and does `test_3` pass?

```python
# conftest.py: module_db is scope="module"; fn_item is function scope and appends "x" to module_db
# test_a.py: test_1 and test_2 request fn_item; test_2 asserts len(module_db) == 2
# test_b.py: test_3 asserts module_db == []
```

**A.**

```
session_cfg : 1 time (whole run)
module_db   : 2 times (once for test_a.py, once for test_b.py)
fn_item     : 2 times (test_1, test_2)
test_3      : passes, because test_b.py gets a brand new module_db
```
test_2 sees the list left by test_1 (length 2), which proves shared state. This is exactly why mutable data should not use a wide scope. (All verified with `--setup-show`; 6 passed.)
