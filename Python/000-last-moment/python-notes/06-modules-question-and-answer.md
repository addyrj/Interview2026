# Modules Q&A

## Important scenario Q&A

**Q. A module runs a batch job when an API imports it. What boundary is missing?**

**A.** Move execution to an explicit entry point and keep module import free of that side effect. Verify import does not start work.

## [171. Modules + Packages — Complete Guide](../../python-notes/06-modules/171-modules-packages.md)

**Q1. What is `sys.modules`?**

**A.** A dict mapping module names to loaded module objects — Python's import cache. When you `import json`, Python checks `sys.modules` first — if found, returns the cached module (no re-execution). This is why importing the same module multiple times is cheap. `del sys.modules["json"]` forces a fresh import next time (rarely needed — used in testing).

**Q2. What is the difference between `__init__.py` and a namespace package?**

**A.** With `__init__.py`: traditional package — relative imports work, `__init__.py` code runs on package import. Without `__init__.py` (Python 3.3+ namespace package): allows splitting a package across multiple directories. For application code: always use `__init__.py`. Namespace packages are for distribution/plugin systems.

**Q3. What is `__all__` and what does it control?**

**A.** `__all__ = ["func1", "ClassA"]` is a list of names to export when someone does `from module import *`. Without `__all__`: `import *` exports all names that don't start with `_`. With `__all__`: only listed names are exported (even if others don't start with `_`). Best practice: define `__all__` in any module with a public API to make the interface explicit.

**Q4. How do relative imports work?**

**A.** Relative imports use dot notation. `from . import module` imports from the same package. `from .. import module` goes up one level. `from ..sibling import x` goes up one, then into sibling package. Only valid inside packages (files with a parent package). Cannot use relative imports in files run directly as scripts (`python myscript.py`) — only in files imported as part of a package.

**Q5. What is `__package__` and `__spec__`?**

**A.** `__package__` is the package name of the current module — used to resolve relative imports. If a file is run as a script: `__package__` is `None` or `""` — relative imports fail. `__spec__` contains module spec information including the module's origin (path), submodule search locations (for packages), and loader. Used by import machinery — rarely needed in application code, but useful in frameworks and tools.

**Q. Tricky interview question**

**Q**: `module_a.py` has `x = 10`. You import it in two files: `b.py` and `c.py`. If `b.py` does `module_a.x = 99`, does `c.py` see `x = 99`?

**A.** Yes!** Python caches imported modules in `sys.modules` — the same module object is shared. `b.py` modifying `module_a.x` changes the shared object. `c.py` importing `module_a` gets the cached version and sees `x = 99`. This is why mutable module-level state is dangerous in multi-module apps.

## [172. import Statement](../../python-notes/06-modules/172-import-statement.md)

**Q1. What happens when you import a module twice?**

**A.** The second time Python finds it in `sys.modules` and just binds the name; the module code does not run again.

**Q2. `import x` vs `from x import y`?**

**A.** `import x` binds the module, and you write `x.y`. `from x import y` binds `y` directly in your namespace (a copy of the reference at that moment). Both load the whole module the first time.

**Q3. How does Python find modules?**

**A.** Through `sys.meta_path` finders: built-in modules, frozen modules, then `sys.path` entries (script directory, `PYTHONPATH`, standard library, `site-packages`). Printing `sys.path` shows the order.

**Q4. How do circular imports fail and how do you fix them?**

**A.** Module `a` is in `sys.modules` but only partly executed when `b` asks for a name that `a` has not defined yet, giving `ImportError: cannot import name ... (partially initialized module)`. Fixes: restructure (shared third module), import inside functions, or `import a` and use `a.name` later.

**Q5. What is `__import__` and `importlib.import_module`?**

**A.** `import` statements call `__import__` internally. `importlib.import_module("pkg.mod")` is the clean way to import by string name (plugins, config-driven code). `importlib.reload(mod)` re-executes a module.

**Q. Tricky interview question**

```python
# What will this output?
import sys, math
from math import pi
math.pi = 3
print(pi, math.pi)
import os.path
print(os.sep == "/")
try: print(path)
except NameError as e: print("NameError", e)
import json
del json
import json
print('json' in sys.modules)
```

**A.** `3.141592653589793 3`, `True`, `NameError name 'path' is not defined`, `True`. `from math import pi` copied the value into our namespace, so later changing `math.pi` does not affect `pi`. `import os.path` binds only the top name `os`, so `path` is undefined. `del json` removes only our name; the module stays in `sys.modules`, so the second import is instant and does not re-run the file.

## [173. from X import Y](../../python-notes/06-modules/173-from-x-import-y.md)

**Q1. Does `from X import Y` import only Y and skip running X?**

**A.** No. The whole module X runs once (top to bottom) and is cached in `sys.modules`. Only the name Y is bound in your namespace.

**Q2. What error appears for a wrong name?**

**A.** `ImportError: cannot import name 'Y' from 'X'`. A missing module gives `ModuleNotFoundError` (a subclass of ImportError).

**Q3. Is `from X import Y` faster than `import X`?**

**A.** Not at import time; both run the module once. At call time `Y(...)` skips one attribute lookup (`X.Y`), a negligible gain.

**Q4. Why is `from X import *` discouraged?**

**A.** It pollutes the namespace, hides origins, breaks linters and can silently shadow names. Use it only with a curated `__all__` or in `__init__.py` re-exports.

**Q5. How do you import a submodule vs a name?**

**A.** `from package import submodule` works for both: Python first checks for an attribute, then tries to import `package.submodule` as a module.

**Q. Tricky interview question**

**Q**: What is the output? (module `m.py` contains `items = []` and `def add(x): items.append(x)`)

```python
from m import items, add
add(1)
print(items)
items = [99]
add(2)
print(items)
import m
print(m.items)
```

**A.**

```
[1]
[99]
[1, 2]
```
`items` is the same list object, so `add(1)` (which mutates, not rebinds) is visible. Then `items = [99]` rebinds only OUR name to a new list. `add(2)` still mutates the module's original list, so `m.items` is `[1, 2]`.

## [174. import as (alias)](../../python-notes/06-modules/174-import-as-alias.md)

**Q1. Does an alias import the module twice?**

**A.** No. The module is loaded once and cached in `sys.modules`. The alias is only another name for the same object.

**Q2. What does `import a.b.c as X` bind?**

**A.** The submodule `a.b.c` itself. Without `as`, `import a.b.c` binds only the top name `a`.

**Q3. Why is `import numpy as np` universal?**

**A.** A community convention: short, readable, and shown in every doc/tutorial, so everyone understands it.

**Q4. Can I alias at the same time as importing many names?**

**A.** Yes: `from math import sqrt as root, pi as PI`. Each item may have its own alias.

**Q5. How do aliases help with optional dependencies?**

**A.** `try: import orjson as json / except ImportError: import json` gives the same name to either module, so the rest of the code does not change.

**Q. Tricky interview question**

**Q**: What is the output?

```python
import os.path as p
import os
print(p is os.path, p.__name__)
import xml.etree.ElementTree as ET
print(ET.__name__)
import os.path
print("os" in dir(), "p" in dir())
```

**A.**

```
True posixpath
xml.etree.ElementTree
True True
```
`os.path` is just the `posixpath` module on macOS/Linux (`ntpath` on Windows), so the alias has that real name. `import a.b.c as X` binds the innermost module `c` (here `ElementTree`) to `X`, not the top package `xml`. The final `import os.path` binds the name `os`.

## [175. `__name__ == "__main__"`](../../python-notes/06-modules/175-name-equals-main.md)

**Q1. What is `__name__` when a module is imported?**

**A.** The module's dotted path, e.g. `"utils"` or `"shop.utils.money"`.

**Q2. Why use `sys.exit(main())` instead of just `main()`?**

**A.** The return value becomes the process exit code (0 = success). CI and shell scripts use it to detect failure.

**Q3. Is the guard required in every file?**

**A.** No. Only in files that should work both as import and script, or have executable side effects like starting a server.

**Q4. How does `python -m pkg.mod` differ from `python pkg/mod.py`?**

**A.** `-m` runs the module with the package context (`__package__` set, sys.path starts at the current directory), so relative imports work. Running the file path sets `sys.path[0]` to the file's folder and loses the package.

**Q5. With multiprocessing on macOS/Windows, why is the guard essential?**

**A.** Child processes re-import the main module ("spawn"). Without the guard they would re-run the startup code and fork endlessly or crash.

**Q. Tricky interview question**

**Q**: `a.py` contains the two lines below. What does `python a.py` print, and what does `import a` (from another file) print?

```python
print("a loaded, name =", __name__)
if __name__ == "__main__":
    import a
    print("done")
```

**A.**

```
a loaded, name = __main__
a loaded, name = a
done
```
Running `python a.py` executes the file as `__main__`. Inside, `import a` is a NEW import (the main script is stored as `__main__`, not `a`), so the file runs a second time with `__name__ == "a"`. That is why the same file can be loaded twice, under two names. During `import a` from outside, only `a loaded, name = a` prints.

## [176. `__init__.py`](../../python-notes/06-modules/176-init-py.md)

**Q1. Is `__init__.py` still required in Python 3?**

**A.** Not to import (namespace packages work without it since 3.3), but you should still add it for regular packages: tools, packaging and `__all__`/re-exports depend on it.

**Q2. When does `__init__.py` run?**

**A.** Once, the first time the package or any of its submodules is imported. Later imports reuse `sys.modules`.

**Q3. Does `import pkg` automatically import `pkg.sub`?**

**A.** No, unless `__init__.py` imports it. `pkg.sub` raises `AttributeError` until the submodule has been imported somewhere.

**Q4. What is a lazy `__getattr__` in `__init__.py`?**

**A.** PEP 562 lets a module define `__getattr__(name)` to build attributes on demand, delaying heavy imports until first use.

**Q5. Can `__init__.py` be empty?**

**A.** Yes, that is common and valid. It still marks the folder as a regular package.

**Q. Tricky interview question**

**Q**: Package `p` has `__init__.py` with `print("init")`, and `p/a.py` with `print("a")`. What prints?

```python
import p.a
import p.a
from p import a
```

**A.**

```
init
a
```
Importing `p.a` first imports `p` (prints `init`), then `a` (prints `a`). The next two imports are cache hits in `sys.modules`, so nothing prints again. The `__init__.py` always runs before any submodule.

## [177. Packages Structure](../../python-notes/06-modules/177-packages-structure.md)

**Q1. Module vs package?**

**A.** A module is one `.py` file. A package is a folder of modules (usually with `__init__.py`) and can nest sub-packages.

**Q2. Layered or feature-based structure?**

**A.** Small apps use layers (`api/models/services`). Large apps group by feature (`users/`, `orders/`, each with its own router/models/service) so a team owns a whole slice.

**Q3. Where do tests go?**

**A.** In a top-level `tests/` folder mirroring the package tree, not inside the package, so they are not shipped.

**Q4. What is `src/` layout?**

**A.** Put the package under `src/app/`. It forces you to install the package before importing it, which catches packaging bugs. Popular for libraries.

**Q5. How do I stop circular imports structurally?**

**A.** Keep dependencies one-directional between layers, put shared types in a low-level module (`core`/`schemas`), and import inside functions only as a last resort.

**Q. Tricky interview question**

**Q**: Layout: `app/main.py` contains `from services import pricing`, and `app/services/pricing.py` exists. You run `python app/main.py` from `app/`'s parent. What happens, and what if you run `python -m app.main`?

**A.**

```
python app/main.py   -> works only if `services` is found: sys.path[0] is app/ (the script's folder),
                        so `services` resolves. It breaks the moment you run from elsewhere
                        or import app.main from tests (ModuleNotFoundError: No module named 'services').
python -m app.main   -> sys.path[0] is the project root, `services` is NOT top-level
                        -> ModuleNotFoundError. The correct import is `from app.services import pricing`.
```
Script-path runs put the *script's folder* on `sys.path`; `-m` puts the *current directory*. Always import from the top package name (`app.`) so both work.

## [178. Relative vs Absolute Imports](../../python-notes/06-modules/178-relative-vs-absolute-imports.md)

**Q1. What do one, two and three leading dots mean?**

**A.** `.` the current package, `..` its parent, `...` the grandparent.

**Q2. Why does "attempted relative import with no known parent package" appear?**

**A.** The file ran as a script, so `__package__` is empty. Run it with `python -m package.module` or import it from another module.

**Q3. Which style does PEP 8 recommend?**

**A.** Absolute imports are recommended; explicit relative imports are acceptable in complex package layouts where absolute paths would be too verbose.

**Q4. Can a relative import go outside the top package?**

**A.** No: `ImportError: attempted relative import beyond top-level package`.

**Q5. Do relative imports work in `__init__.py`?**

**A.** Yes, and they are common there: `from .gateway import charge`.

**Q. Tricky interview question**

**Q**: File `shop/utils/money.py` has `from . import helpers`, and `shop/utils/helpers.py` exists. Another file does `from shop.utils.money import *`. What name is in `money`'s namespace, and is `helpers` also visible as `shop.utils.helpers`?

**A.**

```
money.helpers is the module  shop.utils.helpers   (same object)
```
`from . import helpers` imports the submodule `shop.utils.helpers` and binds the name `helpers` in `money`. Importing a submodule also sets it as an attribute on its parent package, so `shop.utils.helpers` works after that. Because `money` has no `__all__`, `import *` copies every public name, including the module `helpers`.

## [179. sys.path](../../python-notes/06-modules/179-sys-path.md)

**Q1. What is in `sys.path[0]`?**

**A.** The directory of the script being run. For `python -m pkg.mod` it is the current directory, and for `python -c` it is an empty string `''` (meaning the current directory).

**Q2. How do I add paths without code?**

**A.** Set the `PYTHONPATH` environment variable (colon-separated on Linux/macOS), or drop a `.pth` file in `site-packages`.

**Q3. Is `sys.path` checked before `sys.modules`?**

**A.** No. `sys.modules` (cache) is consulted first; `sys.path` is only searched on a cache miss.

**Q4. How do I stop Python adding the script folder?**

**A.** Run with `python -P` (3.11+) or `PYTHONSAFEPATH=1`, which avoids accidental shadowing from the cwd/script folder. Note that `python -I` (isolated mode) also ignores `PYTHONPATH` and the user site.

**Q5. What is `pip install -e .` doing to sys.path?**

**A.** It registers your project folder (via a `.pth` file or an import hook) in `site-packages`, so it is importable from anywhere while still editable.

**Q. Tricky interview question**

**Q**: You have a file `random.py` next to `main.py` containing `print("mine")`. `main.py` is:

```python
import random
print(random.randint(1, 6))
```
What happens?

**A.**

```
mine
AttributeError: module 'random' has no attribute 'randint'
```
(Python 3.13 adds a hint to the error: "consider renaming '.../random.py' since it has the same name as the standard library module named 'random' ...".)
`sys.path[0]` is the script's folder, searched before the standard library, so your own `random.py` shadows the stdlib one.

## [180. importlib](../../python-notes/06-modules/180-importlib.md)

**Q1. `import_module` vs `__import__`?**

**A.** `import_module` returns the module you named; `__import__` returns the top package unless `fromlist` is given. Docs recommend `import_module`.

**Q2. What does `importlib.reload` do exactly?**

**A.** Re-executes the module's source into the same module object. Existing references to old functions/classes stay unchanged, and `from m import x` names are not refreshed. Use it for development, not production hot-swap.

**Q3. How do I check a package is installed without importing it?**

**A.** `importlib.util.find_spec("name") is not None`. For installed distribution versions use `importlib.metadata.version("pkg")`.

**Q4. How do I load a `.py` file that is not on `sys.path`?**

**A.** `spec_from_file_location`, `module_from_spec`, then `spec.loader.exec_module(module)`.

**Q5. What is `importlib.resources` for?**

**A.** Reading data files shipped inside a package (`importlib.resources.files("pkg").joinpath("data.json").read_text()`), working even from zip installs.

**Q. Tricky interview question**

**Q**: What is the difference in the results?

```python
import importlib
a = __import__("os.path")
b = importlib.import_module("os.path")
print(a.__name__, b.__name__)
```

**A.**

```
os posixpath
```
`__import__("os.path")` returns the TOP-level package `os` (like `import os.path` binds `os`). `importlib.import_module("os.path")` returns the leaf module itself. That is the main reason to prefer `import_module`.

## [181. `__all__` Variable](../../python-notes/06-modules/181-all-variable.md)

**Q1. What does `__all__` change?**

**A.** Only the behaviour of `from module import *` (and what many tools consider public). It never blocks direct access.

**Q2. What if `__all__` is missing?**

**A.** `import *` takes all names not starting with `_`, including names the module itself imported.

**Q3. Does `__all__` work on packages?**

**A.** Yes. In `pkg/__init__.py`, `__all__` can also list submodule names, and `from pkg import *` will import those submodules.

**Q4. Does the underscore prefix hide a name?**

**A.** It is only a convention: `_name` is skipped by `import *` when there is no `__all__`, but `from m import _name` still works.

**Q5. Should application code (not libraries) use `__all__`?**

**A.** Optional. It is most valuable for libraries and `__init__.py` re-exports, and for making linters accept re-exports.

**Q. Tricky interview question**

**Q**: Module `m.py` has `__all__ = ["a"]`, plus `a = 1`, `b = 2`, `_c = 3`. What does this print?

```python
from m import *
print("a" in dir(), "b" in dir(), "_c" in dir())
from m import b, _c
print(b, _c)
import m
print(m.b)
```

**A.**

```
True False False
2 3
2
```
`import *` follows `__all__`, so only `a`. Explicit imports of `b` and `_c` and attribute access `m.b` always work: `__all__` is not enforcement.

## [182. Circular Imports — How to Fix](../../python-notes/06-modules/182-circular-imports-how-to-fix.md)

**Q1. Why does a circular import fail for `from a import A` but sometimes not for `import a`?**

**A.** `import a` only needs the module object, which exists in `sys.modules` already. `from a import A` needs attribute `A` immediately, and it may not be defined yet.

**Q2. Name four ways to fix a cycle.**

**A.** Extract shared code to a third module; import inside the function; use `import a` and access `a.A` later; use `TYPE_CHECKING` for annotation-only imports.

**Q3. What does `TYPE_CHECKING` do?**

**A.** `typing.TYPE_CHECKING` is `False` at runtime and `True` for type checkers, so imports under it are never executed, yet mypy/IDEs still see the types. Use string or `from __future__ import annotations` hints.

**Q4. Is a lazy (function-level) import slow?**

**A.** After the first call it is a `sys.modules` lookup, which is cheap but not free. Avoid it in hot loops.

**Q5. How do you find cycles in a big project?**

**A.** Run `python -X importtime`, tools like `pycycle` or `import-linter`, or write an AST graph check as in the advanced example.

**Q. Tricky interview question**

**Q**: `a.py` is `import b` then `x = 1`. `b.py` is `import a` then `print(a.x)`. What do `python a.py` and `python b.py` do?

**A.**

```
python a.py  ->  1
python b.py  ->  AttributeError: module 'a' has no attribute 'x'   (exact wording varies by version)
```
`python a.py`: the file runs as `__main__`. Its `import b` runs b, whose `import a` loads a FRESH copy of the file under the name `a` (the entry script is stored as `__main__`, not `a`). That copy imports the half-loaded `b`, then defines `x = 1`, finishes, and b prints `1`. `python b.py` is the mirror image, but now `print(a.x)` runs while `a` is still stuck on its first line `import b`, so `x` does not exist yet. The result depends on the entry point and line order, which is why cycles are fragile.

## [183. Standard Library Overview](../../python-notes/06-modules/183-standard-library-overview.md)

**Q1. How do you know whether a module is stdlib or third-party?**

**A.** Check `sys.stdlib_module_names`, or look where `module.__file__` lives: stdlib is under `lib/python3.x/`, third-party under `site-packages`.

**Q2. Name five stdlib modules you use daily.**

**A.** `pathlib`, `json`, `datetime`, `collections`, `logging` (also `typing`, `itertools`, `functools`, `asyncio`, `re`).

**Q3. `os.path` vs `pathlib`?**

**A.** `pathlib.Path` is the modern object-oriented API (`/` operator, `read_text`); `os.path` is older string-based functions. Prefer `pathlib`.

**Q4. Is the stdlib always better than a third-party package?**

**A.** No. `requests`/`httpx` beat `urllib`; `pytest` beats `unittest` for ergonomics; `pydantic` beats `dataclasses` for validation. Use stdlib first, then upgrade when you hit a real limit.

**Q5. Which stdlib parts changed recently?**

**A.** 3.11 added `tomllib`; 3.12 removed `distutils` and `asyncore`; 3.13 removed 19 "dead batteries" (`cgi`, `crypt`, `telnetlib`...) and added experimental free-threading and JIT builds.

**Q. Tricky interview question**

**Q**: What is the output?

```python
import sys
print("json" in sys.stdlib_module_names)
print("requests" in sys.stdlib_module_names)
print(sys.stdlib_module_names.__class__.__name__)
```

**A.**

```
True
False
frozenset
```
`sys.stdlib_module_names` (Python 3.10+) is a frozenset of top-level stdlib names. `requests` is third-party and needs `pip`. Removed modules differ by version: for example `distutils`, `imp` and `asynchat` were removed in Python 3.12, `cgi`, `telnetlib` and `pipes` in 3.13.

## [184. os Module + 186. pathlib — Complete Guide](../../python-notes/06-modules/184-os-pathlib.md)

**Q1. How do you load environment variables in a FastAPI app?**

**A.** Use Pydantic Settings (recommended): `from pydantic_settings import BaseSettings; class Settings(BaseSettings): db_url: str; api_key: str = Field(alias="OPENAI_API_KEY")`. Auto-reads from env vars, validates types, raises on missing required vars. Can also load from `.env` file: `model_config = SettingsConfigDict(env_file=".env")`. In production: set actual env vars (never `.env` file in Docker/K8s). Get instance: `settings = Settings()` — call once at module level, reuse everywhere.

**Q2. What does `Path(__file__).parent` give you?**

**A.** `__file__` is the absolute path to the current Python script being executed. `.parent` gives the directory containing that script. Example: if script is `/Users/priya/myapp/main.py`, then `Path(__file__).parent` = `/Users/priya/myapp`. Use it to build paths relative to your script — works regardless of what directory the script is run from. Very common in FastAPI: `templates_dir = Path(__file__).parent / "templates"`.

**Q3. What is the difference between `os.makedirs()` and `Path.mkdir()`?**

**A.** `os.makedirs("a/b/c")` creates all intermediate directories. Without `exist_ok=True`: raises `FileExistsError` if any directory already exists. `Path("a/b/c").mkdir(parents=True, exist_ok=True)`: `parents=True` creates intermediate dirs, `exist_ok=True` suppresses error if already exists. For idiomatic modern Python: `Path("a/b/c").mkdir(parents=True, exist_ok=True)`. Always use `exist_ok=True` in production — concurrent processes might create the same directory.

**Q4. How do you check free disk space with Python?**

**A.** `shutil.disk_usage("/")` returns `(total, used, free)` in bytes. Example: `total, used, free = shutil.disk_usage("/"); free_gb = free / (1024**3); print(f"Free: {free_gb:.1f} GB")`. For production monitoring: check in startup health check — alert if `free < threshold`. Use `psutil.disk_usage("/")` for more detailed info (percent used). Important for apps that write files: S3 upload queue, log rotation, temp file cleanup.

**Q5. What is `os.environ` vs `os.getenv()` vs `os.environ.get()`?**

**A.** `os.environ` is a dict-like object. `os.environ["KEY"]` raises `KeyError` if missing. `os.getenv("KEY")` = `os.environ.get("KEY")` — returns `None` if missing. `os.getenv("KEY", "default")` = `os.environ.get("KEY", "default")` — returns default if missing. Best practice: `os.getenv("KEY")` for optional vars, `os.environ["KEY"]` where absence is a bug (fail fast). In FastAPI: use Pydantic Settings — it validates all env vars at startup rather than failing at random runtime points.

**Q. Tricky interview question**

**Q**: What is the difference between `Path.glob("*.py")` and `Path.rglob("*.py")`?

**A.** `glob("*.py")` searches only in the **current directory** — one level deep. `rglob("*.py")` is **recursive** — searches the directory and ALL subdirectories. `rglob("*.py")` is equivalent to `glob("**/*.py")`. The `**` pattern means "any number of directories." Important: `rglob` can be slow on large directory trees. For very large trees, use `os.walk()` or limit depth manually.

## [185. sys Module](../../python-notes/06-modules/185-sys-module.md)

**Q1. What does `sys.exit()` actually do?**

**A.** It raises `SystemExit`. If uncaught, the interpreter exits: `None` or `0` means success, an int is the exit status, and any other object is printed to stderr with status 1.

**Q2. `sys.exit()` vs `os._exit()`?**

**A.** `sys.exit` unwinds the stack, runs `finally` blocks and `atexit` handlers. `os._exit` ends immediately with no cleanup (used in forked children).

**Q3. What is `sys.modules`?**

**A.** A dict of all loaded modules by name. It is the import cache; deleting an entry forces a re-import, and tests use it to patch modules.

**Q4. Why is the default recursion limit 1000?**

**A.** It protects the C stack from overflowing. Python-to-Python calls got cheaper in 3.11 and 3.12 changed how limits apply, but `RecursionError` is still the safety net. Prefer iteration over a huge limit.

**Q5. How do you check Python version or OS safely?**

**A.** `sys.version_info >= (3, 10)` (tuple comparison, never string compare "3.9" vs "3.10") and `sys.platform.startswith("linux")`.

**Q. Tricky interview question**

**Q**: What is the exit code of this script, and what prints?

```python
import sys
try:
    sys.exit(2)
except Exception:
    print("caught by Exception")
finally:
    print("cleanup")
```

**A.**

```
cleanup
```
and the process exit code is `2`. `SystemExit` inherits from `BaseException`, not `Exception`, so `except Exception` does NOT catch it. The `finally` block still runs (printing `cleanup`), then the interpreter exits with status 2. Also `KeyboardInterrupt` and `GeneratorExit` are `BaseException` subclasses.

## [186. pathlib Module](../../python-notes/06-modules/186-pathlib-module.md)

**Q1. Why prefer `pathlib` over `os.path`?**

**A.** One typed object, readable `/` joins, built-in read/write/glob/mkdir, correct separators on every OS, and methods chain nicely. `os.path` still works and returns plain strings, which some old libraries need.

**Q2. What is the difference between `Path` and `PurePath`?**

**A.** `PurePath` (and `PurePosixPath`, `PureWindowsPath`) only manipulates path text and never touches the disk. `Path` adds methods like `exists()` and `read_text()`. Use pure paths to handle another OS's paths.

**Q3. `resolve()` vs `absolute()`?**

**A.** `absolute()` just prepends the current directory. `resolve()` also removes `..` and follows symlinks. For security checks always use `resolve()`.

**Q4. How do you list files recursively?**

**A.** `Path.rglob("*.py")` or `glob("**/*.py")`. Since Python 3.12 there is also `Path.walk()`, which works like `os.walk`. Python 3.13 added `full_match()` and `Path.from_uri()` for newer pattern and URI needs.

**Q5. How do you write a file safely?**

**A.** Write to a temp file in the same folder, then call `replace()`; the rename is atomic, so readers never see a half written file.

**Q. Tricky interview question**

**Q**: What is the output?

```python
from pathlib import Path

p = Path("archive.tar.gz")
print(p.suffix, p.suffixes, p.stem)
print(Path("/a") / "/b" / "c")
print(Path("a/b/../c").parts, Path("a//b/./c"))
print(Path("") == Path("."), Path(".hidden").suffix == "")
```

**A.**

```
.gz ['.tar', '.gz'] archive.tar
/b/c
('a', 'b', '..', 'c') a/b/c
True True
```
`suffix` is only the last extension; use `suffixes` for all. An absolute right operand throws away everything before it. `Path` normalises double slashes and `.` but does NOT collapse `..` (that needs `resolve()`, because symlinks can make `..` mean something different). A file that only starts with a dot, like `.hidden`, has no suffix.

## [187. shutil Module](../../python-notes/06-modules/187-shutil-module.md)

**Q1. Difference between `copy`, `copy2` and `copyfile`?**

**A.** `copyfile` copies only content and needs a full file destination. `copy` adds permission bits and accepts a directory destination. `copy2` also preserves timestamps and as much metadata as possible.

**Q2. How does `shutil.move` work across disks?**

**A.** It first tries `os.rename`. If that fails (different filesystems), it copies the data with `copy2` and then deletes the source.

**Q3. How do you delete a read-only file during `rmtree` on Windows?**

**A.** Pass an error handler (`onexc` on 3.12+, `onerror` before) that does `os.chmod(path, stat.S_IWRITE)` and retries the failed function.

**Q4. How do you avoid loading a huge file into memory while copying?**

**A.** Use `shutil.copyfileobj(fin, fout, length=chunk_size)`. `copy`/`copyfile` already use fast OS level copying internally.

**Q5. Is `shutil.rmtree` safe against symlink attacks?**

**A.** On modern platforms it uses fd-based functions and does not follow symlinks to delete outside the tree, but never call it on a path built from raw user input; validate it first.

**Q. Tricky interview question**

**Q**: What is the output (`a.txt` and an empty folder `d/` exist in `base`)?

```python
import shutil
from pathlib import Path

print(Path(shutil.copy(base / "a.txt", base / "d")).relative_to(base))
shutil.copytree(base / "d", base / "d2")
try:
    shutil.copytree(base / "d", base / "d2")
except FileExistsError:
    print("FileExistsError")
(base / "e").mkdir()
print(Path(shutil.move(base / "a.txt", base / "e")).relative_to(base))
print(shutil.rmtree(base / "e"), (base / "e").exists())
```

**A.**

```
d/a.txt
FileExistsError
e/a.txt
None False
```
When the destination is an existing directory, `copy` and `move` put the file INSIDE it, keeping its name (not overwrite the directory). A second `copytree` to an existing target fails unless `dirs_exist_ok=True`. `rmtree` returns `None`. (Verified by running.)

## [188. glob Module](../../python-notes/06-modules/188-glob-module.md)

**Q1. `glob.glob` vs `glob.iglob`?**

**A.** `glob` builds a full list in memory. `iglob` returns an iterator and yields matches one by one, which is better for huge folders.

**Q2. Is `glob` a regex?**

**A.** No. It uses shell wildcard syntax (`*`, `?`, `[seq]`, `[!seq]`) via `fnmatch`. Curly braces like `{a,b}` are not supported.

**Q3. `glob.glob` or `Path.glob`?**

**A.** `glob.glob` returns strings, `Path.glob` returns `Path` objects and is relative to that path. Both are fine; `pathlib` is nicer in new code. `root_dir=` (3.10+) lets `glob.glob` search another folder without `chdir`.

**Q4. How do you match a file whose name contains `[` or `*`?**

**A.** Use `glob.escape(name)` before passing it as the pattern.

**Q5. What is new in Python 3.13 for glob?**

**A.** `glob.translate(pattern, recursive=..., include_hidden=...)` converts a glob pattern into a regular expression string.

**Q. Tricky interview question**

**Q**: Folder has `a.py`, `.b.py`, `c.txt` and a folder `d/` containing `e.py`. What is the output?

```python
import glob
print(sorted(glob.glob("*")))
print(sorted(glob.glob("**/*.py")))
print(sorted(glob.glob("**/*.py", recursive=True)))
print(sorted(glob.glob("[!a]*")))
```

**A.**

```
['a.py', 'c.txt', 'd']
['d/e.py']
['a.py', 'd/e.py']
['c.txt', 'd']
```
Hidden `.b.py` never appears because `*` does not match a leading dot. Without `recursive=True`, `**` is just `*`, so `**/*.py` means "one folder level, then .py" and misses `a.py`. With it, `**` also matches zero folders. `[!a]*` means "does not start with a", and `.b.py` is still hidden. (Verified by running.)

## [189. tempfile Module](../../python-notes/06-modules/189-tempfile-module.md)

**Q1. `TemporaryFile` vs `NamedTemporaryFile`?**

**A.** `TemporaryFile` may have no visible name on Unix (so nobody else can open it). `NamedTemporaryFile` has a real name in `.name`, so other code or processes can open it by path.

**Q2. Why can't I reopen a `NamedTemporaryFile` on Windows?**

**A.** While it is open, Windows blocks a second open. Python 3.12 added `delete_on_close=False`: you can close it, reopen by name, and it is deleted when the `with` block ends.

**Q3. When do I use `mkstemp` instead?**

**A.** When you need full control, for example the atomic-write pattern: create a temp file in the target folder, write, `fsync`, then `os.replace`. You must close and delete it yourself.

**Q4. What is `SpooledTemporaryFile`?**

**A.** A file kept in memory until it exceeds `max_size`, then moved to a real temp file. Great for variable-size uploads.

**Q5. Why create the temp file in the same folder as the final file?**

**A.** `os.replace` is atomic only inside one filesystem. `/tmp` is often a different mount (or RAM disk), so a cross-device rename fails or becomes copy+delete.

**Q. Tricky interview question**

**Q**: What is the output?

```python
import tempfile, os
from pathlib import Path

with tempfile.NamedTemporaryFile("w") as f:
    f.write("abc")
    print(Path(f.name).read_text() == "")
    f.flush()
    print(Path(f.name).read_text())
d = tempfile.mkdtemp()
print(os.path.isdir(d))
with tempfile.TemporaryDirectory() as t:
    pass
print(os.path.exists(t))
```

**A.**

```
True
abc
True
False
```
Before `flush()` the text is still in Python's buffer, so the file on disk is empty (for such a small write). `mkdtemp()` never deletes, so the folder stays until you remove it. `TemporaryDirectory` removes its folder when the `with` block ends. (Verified by running.)

## [190. json Module](../../python-notes/06-modules/190-json-module.md)

**Q1. `json.dumps` vs `json.dump`?**

**A.** `dumps` returns a string; `dump` writes to a file-like object. Same for `loads` (from string) and `load` (from file). The "s" means "string".

**Q2. How do you serialise a custom class or a datetime?**

**A.** Pass `default=func` to `dumps`; it receives unknown objects and returns something JSON can handle (string, dict, list). Or convert first with `dataclasses.asdict` / Pydantic `model_dump(mode="json")`.

**Q3. Why is `json` safer than `pickle`?**

**A.** JSON only builds basic data (dict, list, str, numbers). `pickle` can execute arbitrary code while loading, so never unpickle untrusted data.

**Q4. How do you read a very large JSON file?**

**A.** `json.load` loads everything into RAM. For huge data use JSON Lines (one object per line, read line by line) or a streaming parser like `ijson`.

**Q5. Does `json` keep key order?**

**A.** Yes. Since Python 3.7 dict keeps insertion order and `dumps` writes it in that order. `sort_keys=True` makes the output stable for hashing or diffs.

**Q. Tricky interview question**

**Q**: What is the output?

```python
import json
print(json.dumps({1: "a", True: "b", None: "c"}))
print(json.loads("[1, 2.0, true, null]"))
print(json.dumps((1, 2)), json.loads(json.dumps((1, 2))) == (1, 2))
print(json.loads('{"a": 1, "a": 2}'))
print(json.dumps("é"), json.dumps(float("inf")))
```

**A.**

```
{"1": "b", "null": "c"}
[1, 2.0, True, None]
[1, 2] False
{'a': 2}
"\u00e9" Infinity
```
`1` and `True` are the same dictionary key (`True == 1`), so the later value `"b"` wins and the keys are turned into strings. A tuple becomes an array and returns as a list, so the round trip is not equal to a tuple. Duplicate keys do not raise; the last one wins. Non-ASCII is escaped, and `Infinity` is written even though it is invalid JSON. (Verified by running.)

## [191. csv Module](../../python-notes/06-modules/191-csv-module.md)

**Q1. Why `newline=""` when opening CSV files?**

**A.** The `csv` module handles `\r\n` and newlines inside quoted cells itself. Without `newline=""`, Python's own translation corrupts them (blank rows on Windows, broken multi-line cells).

**Q2. `reader` vs `DictReader`?**

**A.** `reader` gives lists by position; `DictReader` gives dicts by header name, so code survives column re-ordering. Use `DictReader` for named columns.

**Q3. How do you handle a semicolon or tab separated file?**

**A.** `csv.reader(fh, delimiter=";")` or `"\t"`. `csv.Sniffer().sniff(sample)` can guess the delimiter, but explicit is safer.

**Q4. `csv` vs `pandas.read_csv`?**

**A.** `csv` streams plain rows with tiny memory and no dependencies, and gives you strings. `pandas` infers types and is great for analysis but loads data into a DataFrame (heavier).

**Q5. What is CSV injection?**

**A.** A cell that starts with `=`, `+`, `-` or `@` can be executed as a formula when opened in Excel. Sanitise user text before exporting (prefix with `'`).

**Q. Tricky interview question**

**Q**: What is the output?

```python
import csv, io
print(list(csv.reader(io.StringIO('a,"b,c",d\n'))))
print(list(csv.reader(io.StringIO('1,2\n\n3,4\n'))))
print(list(csv.DictReader(io.StringIO('x,y\n1\n1,2,3\n'))))
o = io.StringIO(); csv.writer(o).writerow([None, "", 0, "a\nb"]); print(repr(o.getvalue()))
```

**A.**

```
[['a', 'b,c', 'd']]
[['1', '2'], [], ['3', '4']]
[{'x': '1', 'y': None}, {'x': '1', 'y': '2', None: ['3']}]
',,0,"a\nb"\r\n'
```
A comma inside quotes is data, not a separator. A blank line becomes an empty list `[]` in `reader` (while `DictReader` skips fully blank rows). A short row gets `None` for missing columns (`restval`), and extra values are stored under the key `None` (`restkey`). `None` and `""` are both written as an empty field, and the default line ending of `writer` is `\r\n`. (Verified by running.)

## [192. datetime Module](../../python-notes/06-modules/192-datetime-module.md)

**Q1. Naive vs aware datetime?**

**A.** Naive has no `tzinfo`, so it is ambiguous. Aware knows its offset or zone. Naive and aware cannot be compared or subtracted. Best practice: store and process aware UTC, convert to local only for display.

**Q2. Why is `datetime.utcnow()` discouraged?**

**A.** It returns a naive datetime that looks like local time but is UTC. Since Python 3.12 it emits a `DeprecationWarning`. Use `datetime.now(timezone.utc)` (or `datetime.UTC` alias from 3.11).

**Q3. `timezone` vs `ZoneInfo`?**

**A.** `timezone` is a fixed offset (e.g. +05:30) and cannot know about DST. `ZoneInfo("Region/City")` uses the IANA database and handles DST rules and history.

**Q4. What does `datetime + timedelta(days=1)` do across a DST change?**

**A.** Within one `ZoneInfo`, arithmetic is wall-clock based: 12:00 stays 12:00 the next day even if only 23 real hours passed. Convert to UTC first when you need real elapsed time.

**Q5. How do you parse and print ISO 8601?**

**A.** `datetime.fromisoformat(s)` and `dt.isoformat()`. From Python 3.11, `fromisoformat` accepts most ISO 8601 forms including `Z`. For other formats use `strptime` / `strftime`.

**Q. Tricky interview question**

**Q**: What is the output?

```python
from datetime import date, datetime, timedelta
print(date(2025, 1, 31) + timedelta(days=30))
print(timedelta(hours=-1), timedelta(seconds=90000))
print((datetime(2025, 3, 1) - datetime(2025, 2, 1)).days)
print(datetime(2025, 1, 1).strftime("%y/%m/%d %j %A"))
try:
    date(2025, 2, 29)
except ValueError as e:
    print(e)
print(datetime.strptime("2025-1-5", "%Y-%m-%d").date())
```

**A.**

```
2025-03-02
-1 day, 23:00:00 1 day, 1:00:00
28
25/01/01 001 Wednesday
day is out of range for month
2025-01-05
```
`timedelta` stores days, seconds, microseconds, so `-1 hour` prints as `-1 day, 23:00:00`. January 31 plus 30 days is 2 March (February has 28 days in 2025). `strptime` accepts `1` and `5` for `%m` and `%d` without leading zeros. 2025 is not a leap year, so `Feb 29` is invalid. (Verified by running.)

## [193. time Module](../../python-notes/06-modules/193-time-module.md)

**Q1. `time.time()` vs `perf_counter()` vs `monotonic()`?**

**A.** `time()` is wall-clock time (for timestamps, may jump). `monotonic()` never goes back (timeouts, deadlines). `perf_counter()` has the best resolution for measuring short durations. Their zero points are undefined, so only compare differences.

**Q2. Does `time.sleep` block other threads?**

**A.** It blocks only the calling thread; other threads run (it releases the GIL). In asyncio it blocks the entire event loop, so use `asyncio.sleep`.

**Q3. How accurate is `time.sleep`?**

**A.** It sleeps at least the requested time, usually a bit more (scheduler delay). Do not use it for exact timing. A signal can interrupt it only in rare cases; since 3.5 it resumes unless the handler raises.

**Q4. When do you use `process_time`?**

**A.** To measure CPU effort of your own code, without time spent waiting (sleep, I/O). Wall time much bigger than CPU time means the code is waiting.

**Q5. `time` or `timeit` for benchmarking?**

**A.** `timeit` repeats the code many times and disables garbage collection to give a stable number. A single `perf_counter` measurement is fine for rough logging of long operations.

**Q. Tricky interview question**

**Q**: What is the output?

```python
import time
print(time.gmtime(0).tm_year, time.gmtime(0).tm_wday)
print(time.strftime("%j", time.gmtime(86400 * 59)))
print(type(time.time()), type(time.time_ns()))
print(time.sleep(0))
print(time.strftime("%H:%M", time.gmtime(3600 * 25)))
```

**A.**

```
1970 3
060
<class 'float'> <class 'int'>
None
01:00
```
The epoch is Thursday 1 January 1970, and `tm_wday` counts Monday as 0, so Thursday is 3. After 59 days it is 1 March 1970, which is day-of-year 060. `time_ns()` returns an integer, so there is no float rounding. `sleep` returns `None`. `strftime` shows only the clock part, so 25 hours wraps to `01:00`. (Verified by running.)

## [194. re Module (Regular Expressions)](../../python-notes/06-modules/194-re-module.md)

**Q1. `match` vs `search` vs `fullmatch`?**

**A.** `match` anchors at the start, `search` finds the first match anywhere, `fullmatch` requires the whole string to match. For validation prefer `fullmatch`.

**Q2. Greedy vs lazy quantifiers?**

**A.** `*`, `+`, `?` are greedy: they take as much as possible. Adding `?` (`*?`, `+?`) makes them lazy: as little as possible. `<.+>` on `<b>x</b>` matches everything; `<.+?>` matches `<b>`.

**Q3. What is catastrophic backtracking (ReDoS)?**

**A.** Patterns with nested or overlapping quantifiers like `(a+)+$` try an exponential number of ways on a failing input, freezing the CPU. Avoid nested quantifiers, bound the input length, and for untrusted patterns use a linear-time engine (like `re2`).

**Q4. Why compile a pattern?**

**A.** `re.compile` parses the pattern once. `re` also keeps an internal cache, so the speed gain is small, but a compiled, named pattern is clearer and reusable.

**Q5. How do I get named groups and use them in replacement?**

**A.** `(?P<name>...)`, read with `m.group("name")` or `m.groupdict()`, and use `\g<name>` in `re.sub` replacement strings.

**Q. Tricky interview question**

**Q**: What is the output?

```python
import re
print(re.match(r"a", "ba"), re.search(r"a", "ba").span())
print(re.findall(r"a*", "baac"))
print(re.findall(r"(a)(b)?", "ab a"))
print(bool(re.match(r"^\d+$", "123\n")), bool(re.fullmatch(r"\d+", "123\n")))
print(re.split(r"(,)", "a,b"), re.split(r",", "a,b,", maxsplit=1))
print(bool(re.match(r"\d", "٣")), bool(re.match(r"\d", "٣", re.ASCII)))
```

**A.**

```
None (1, 2)
['', 'aa', '', '']
[('a', 'b'), ('a', '')]
True False
['a', ',', 'b'] ['a', 'b,']
True False
```
`match` checks only position 0, so it fails on `"ba"`. `a*` can match empty text, so `findall` returns empty matches at `b`, between `aa` and `c`, and at the end. An unmatched optional group gives an empty string `''` in `findall`. `$` accepts a trailing newline but `fullmatch` does not. A group in `split` is kept in the result. `\d` matches any Unicode digit (such as the Arabic-Indic `٣`, or Devanagari digits) unless you use `re.ASCII`. (Verified by running.)

## [195. math Module](../../python-notes/06-modules/195-math-module.md)

**Q1. `math.sqrt(x)` vs `x ** 0.5` vs `math.isqrt(n)`?**

**A.** Both first are float results (the same value up to rounding; `sqrt` raises ValueError for negatives, `** 0.5` of a negative float gives a complex number in Python 3). `isqrt` returns the exact integer floor root even for huge ints, where float conversion loses precision.

**Q2. Why is `0.1 + 0.2 != 0.3`?**

**A.** Numbers are stored in binary (IEEE 754) and 0.1 has no exact binary form. Use `math.isclose` for comparing, `Decimal` for money, and `math.fsum` for accurate sums of floats. Note: since Python 3.12 the builtin `sum()` of floats is also compensated, so it matches `fsum` in simple cases.

**Q3. `math.floor` vs `int()` vs `round`?**

**A.** `floor` rounds toward −∞, `ceil` toward +∞, `int()` / `trunc` toward zero, `round` to nearest with ties to even. They differ for negative numbers.

**Q4. When does `math` raise errors?**

**A.** Domain errors (`sqrt(-1)`, `log(0)`) raise `ValueError`; results too large (`exp(1000)`) raise `OverflowError`. Use `cmath` for complex results.

**Q5. `math` vs `numpy`?**

**A.** `math` works on single numbers and is fast for scalars. `numpy` works on whole arrays (vectorised) and is the right tool for large data. `math` functions do not accept lists.

**Q. Tricky interview question**

**Q**: What is the output?

```python
import math
print(0.1 + 0.2 == 0.3, math.isclose(0.1 + 0.2, 0.3))
print(round(2.5), round(3.5), round(2.675, 2))
print(math.floor(-0.5), int(-0.5), -7 // 2, math.fmod(-7, 2), -7 % 2)
print(math.nan == math.nan, math.nan in [math.nan], float("inf") - float("inf"))
print(type(math.floor(2.7)).__name__, type(math.sqrt(4)).__name__, 2 ** -1, type(2 ** 0.5).__name__)
```

**A.**

```
False True
2 4 2.67
-1 0 -4 -1.0 1
False True nan
int float 0.5 float
```
Floats are binary approximations, so `==` is False and `isclose` is True. `round` sends ties to the even number (2.5 → 2, 3.5 → 4), and 2.675 is really 2.67499... so it gives 2.67. `floor` goes toward minus infinity (-1) while `int()` truncates toward zero (0); `//` floors (-4); `fmod` keeps the sign of the first argument (-1.0) but `%` takes the sign of the second (1). `nan != nan`, yet `nan in [nan]` is True because `in` checks identity first. `floor` returns `int`, `sqrt` returns `float`. (Verified by running.)

## [196. random Module](../../python-notes/06-modules/196-random-module.md)

**Q1. Is `random` truly random?**

**A.** No. It is a deterministic pseudo-random generator (Mersenne Twister, period 2^19937−1). Fine for simulations, not for security.

**Q2. `random` vs `secrets`?**

**A.** `secrets` uses the OS secure source (`os.urandom`), so values cannot be predicted. Use it for passwords, OTPs, tokens, salts. Use `random` for everything else.

**Q3. `choice` vs `choices` vs `sample`?**

**A.** `choice` returns one item. `choices` returns `k` items WITH replacement and supports `weights`. `sample` returns `k` DISTINCT items (without replacement) and raises `ValueError` if `k` is larger than the population.

**Q4. How do you make tests with random data repeatable?**

**A.** Create `rng = random.Random(seed)` and pass it into your function, or call `random.seed(...)` in the test setup. Prefer the injected `Random` object because it does not disturb global state.

**Q5. Is `random` thread-safe?**

**A.** The module level functions are safe to call from several threads (each call is atomic enough), but the sequence each thread sees depends on scheduling. For reproducibility give each thread its own `Random`. For multiprocessing, seed each worker differently.

**Q. Tricky interview question**

**Q**: What is the output?

```python
import random
random.seed(1); a = [random.randint(1, 10) for _ in range(3)]
random.seed(1); b = [random.randint(1, 10) for _ in range(3)]
print(a == b)
x = [1, 2, 3]
print(random.shuffle(x), sorted(x))
print(len(random.choices([1, 2, 3], k=5)), len(set(random.sample(range(10), 10))))
print(random.sample({1, 2, 3}, k=2))
```

**A.**

```
True
None [1, 2, 3]
5 10
TypeError: Population must be a sequence.  For dicts or sets, use sorted(d).
```
The same seed gives the same sequence. `shuffle` works in place and returns `None`. `choices` samples with replacement (so `k` can exceed the list length), while `sample` of the full range without replacement gives 10 distinct values. Sampling from a set raises `TypeError` since Python 3.11 (older versions deprecated it); convert with `sorted(...)` or `list(...)` first. (Verified by running; the last line raises, so the program stops there.)

## [197. hashlib Module](../../python-notes/06-modules/197-hashlib-module.md)

**Q1. Hashing vs encryption?**

**A.** Encryption is two-way (decrypt with a key). Hashing is one-way: you cannot recover the input, you can only hash a guess and compare.

**Q2. Why is MD5/SHA-1 unsafe, and what should I use?**

**A.** Practical collision attacks exist, so attackers can create two different inputs with the same hash. Use SHA-256 / SHA-3 / BLAKE2 for integrity. MD5 is still fine for non-security cache keys (`usedforsecurity=False`).

**Q3. How should passwords be stored?**

**A.** With a slow, salted, memory/CPU-hard function: Argon2, bcrypt, scrypt, or `pbkdf2_hmac` with a high iteration count and a random per-user salt. Store the algorithm, parameters, salt and hash together, and compare with `hmac.compare_digest`.

**Q4. What is HMAC and why not `sha256(secret + message)`?**

**A.** HMAC mixes a secret key into the hash in a safe way, to prove both integrity and authenticity. Naive `hash(secret + message)` is vulnerable to length extension attacks with SHA-2 family hashes.

**Q5. What is a salt and what is a collision?**

**A.** A salt is random data added before hashing, so two users with the same password have different hashes and rainbow tables fail. A collision means two different inputs have the same hash; for good algorithms they are practically impossible to find.

**Q. Tricky interview question**

**Q**: What is the output?

```python
import hashlib
try:
    hashlib.sha256("hello")
except TypeError as e:
    print("TypeError:", e)
print(hashlib.sha256(b"a").digest()[:2], len(hashlib.sha256(b"a").digest()))
h = hashlib.sha256(b"ab")
h2 = h.copy(); h2.update(b"c")
print(h.hexdigest() == hashlib.sha256(b"ab").hexdigest(), h2.hexdigest() == hashlib.sha256(b"abc").hexdigest())
print(hashlib.sha256("é".encode("utf-8")).hexdigest() == hashlib.sha256("é".encode("latin-1")).hexdigest())
```

**A.**

```
TypeError: Strings must be encoded before hashing
b'\xca\x97' 32
True True
False
```
A `str` must be encoded to bytes first. `digest()` returns 32 raw bytes (the hex form has 64 characters). `copy()` clones the state so you can continue one copy without changing the other. The same text encoded differently (`utf-8` vs `latin-1`) is different bytes and so has a different hash, a classic cause of "signature mismatch" bugs. (Verified by running.)

## [198. secrets Module](../../python-notes/06-modules/198-secrets-module.md)

**Q1. Why not use `random` for tokens?**

**A.** `random` is a Mersenne Twister. Its state can be recovered from about 624 outputs, so future values are predictable. `secrets` uses the OS CSPRNG.

**Q2. What is `compare_digest` for?**

**A.** It compares two strings/bytes in time that does not depend on where they differ. A normal `==` stops at the first mismatch, letting an attacker guess a token one character at a time by measuring time.

**Q3. How many bytes should a token have?**

**A.** `secrets` doc says about 32 bytes (256 bits) is a good default today. Since Python 3.9 the default for `token_*` is 32 bytes.

**Q4. `token_hex` vs `token_urlsafe` vs `token_bytes`?**

**A.** `token_bytes` returns raw bytes, `token_hex` returns hex text (2 chars per byte), `token_urlsafe` returns base64-url text (safe in URLs and headers, no `+` or `/`).

**Q5. Is `secrets` enough to store passwords?**

**A.** No. `secrets` generates values. To store user passwords you must hash them with a slow algorithm (bcrypt, argon2, `hashlib.scrypt`/`pbkdf2_hmac`).

**Q. Tricky interview question**

**Q**: What is the output?

```python
import random, secrets

random.seed(1); a = random.random()
random.seed(1); b = random.random()
print(a == b)

rng = secrets.SystemRandom()
rng.seed(1)                      # does this make it repeatable?
print(rng.random() == secrets.SystemRandom().random())
print(len(secrets.token_hex(16)), len(secrets.token_urlsafe(16)))
print(secrets.compare_digest("é", "é"))
```

**A.**

```
True
False
32 22
TypeError: comparing strings with non-ASCII characters is not supported
```
`random` is deterministic after `seed`, so `a == b`. `SystemRandom.seed()` is silently ignored because values come from the OS, so two draws are (almost surely) different. Hex doubles the byte count (32), base64 gives about 4/3 (22). The last line raises `TypeError`; use `.encode()` bytes for non-ASCII. (Third value verified: 32 and 22 on Python 3.13.)

## [199. Logging Module — Complete Guide](../../python-notes/06-modules/199-logging-module.md)

**Q1. What is the difference between a Logger, Handler, and Formatter?**

**A.** Logger** (`logging.getLogger(name)`): the entry point — receives `logger.info()` calls. Sets minimum level for the logger. **Handler** (StreamHandler, FileHandler, etc.): determines WHERE the log goes (console, file, network). Each handler has its own level. **Formatter**: determines FORMAT of the message (timestamp, level, message, traceback). One logger → multiple handlers → each handler has one formatter. Hierarchy: Logger → filter by level → propagate to handlers → each handler formats and outputs.

**Q2. When should you use `logger.exception()` vs `logger.error(exc_info=True)`?**

**A.** They're equivalent — `logger.exception(msg)` is exactly `logger.error(msg, exc_info=True)`. Both log at ERROR level with the full traceback appended. Stylistic: `exception()` is more explicit about "an exception occurred." Only call `logger.exception()` inside an `except` block (where `exc_info` is available). Outside an except block, `exc_info=True` returns `None` (no traceback). Convention: `logger.exception()` in except handlers, `logger.error("...", exc_info=True)` when you have explicit exc_info tuple.

**Q3. How do you prevent log duplication?**

**A.** Log duplication happens when multiple handlers are added to the same logger (often by calling `basicConfig()` multiple times or adding handlers in a loop). Fix: (1) Check `if not logger.handlers:` before adding. (2) Set `disable_existing_loggers: false` in `dictConfig`. (3) Use `logging.config.dictConfig()` instead of `basicConfig()` for one-time setup. (4) Call setup only once at application startup. In FastAPI: configure in the `lifespan` startup event or in `main.py` before `uvicorn.run()`.

**Q4. How do you configure different log levels for different modules?**

**A.** Get the specific module's logger and set its level: `logging.getLogger("sqlalchemy").setLevel(logging.WARNING)` — suppresses SQLAlchemy DEBUG/INFO while root logger shows them for your code. In `dictConfig`: `"loggers": {"sqlalchemy": {"level": "WARNING", "propagate": False}}`. Setting `propagate=False` prevents SQLAlchemy logs from bubbling to root logger's handlers at all — use this when you want to completely silence a noisy library.

**Q5. What is `RotatingFileHandler` and why use it in production?**

**A.** `RotatingFileHandler(filename, maxBytes=10MB, backupCount=5)`: when log file reaches `maxBytes`, it renames `app.log` → `app.log.1`, `app.log.1` → `app.log.2`, etc., up to `backupCount` files, then starts fresh. Prevents single log file from growing unbounded and filling disk. Alternative: `TimedRotatingFileHandler` — rotates at midnight or weekly intervals. In containerized apps (Docker/Kubernetes), often log to stdout (StreamHandler) and let the orchestrator handle rotation/collection.

**Q. Tricky interview question**

**Q**: `logging.getLogger("myapp.routers")` and `logging.getLogger("myapp.routers.users")` — are they related? How does propagation work?

**A.** Yes — loggers form a **hierarchy** by dot-separated names. `myapp.routers.users` is a child of `myapp.routers`, which is a child of `myapp`, which is a child of the root logger. By default, `propagate=True` — a log record travels up the hierarchy to all parent handlers. So a record logged at `myapp.routers.users` also goes to `myapp.routers` and `myapp` and root handlers. Set `propagate=False` to stop propagation. This lets you add a handler to `myapp` and all submodule loggers automatically send to it.

## [200. argparse Module](../../python-notes/06-modules/200-argparse-module.md)

**Q1. Positional vs optional arguments?**

**A.** Positional names have no dashes and are required (unless `nargs="?"`). Optional ones start with `-` or `--` and are not required unless `required=True`.

**Q2. What does `action="store_true"` do?**

**A.** The option takes no value. It is `False` by default and becomes `True` when the flag appears.

**Q3. How do you make subcommands like `git commit`?**

**A.** `parser.add_subparsers(dest="command")` then `add_parser("name")` for each, with their own arguments.

**Q4. What exit code does `argparse` use on error?**

**A.** It prints usage to stderr and calls `sys.exit(2)`. `--help` exits with 0.

**Q5. argparse vs click vs typer?**

**A.** `argparse` is built in and enough for scripts. `click` and `typer` (built on type hints, by the FastAPI author) give nicer decorators and are good for larger CLIs, but need installation.

**Q. Tricky interview question**

**Q**: What is the output?

```python
import argparse
p = argparse.ArgumentParser()
p.add_argument("--flag", type=bool, default=False)
p.add_argument("-n", type=int)
p.add_argument("--x", type=int, default="7")
print(p.parse_args(["--flag", "False"]).flag)
print(p.parse_args([]))
print(repr(p.parse_args([]).x))
print(p.parse_known_args(["-n", "5", "--extra"]))
```

**A.**

```
True
Namespace(flag=False, n=None, x=7)
7
(Namespace(flag=False, n=5, x=7), ['--extra'])
```
`bool("False")` is `True`. A missing optional with no default is `None`. A string default is passed through `type`, so `"7"` becomes the int `7`. `parse_known_args` returns unknown arguments instead of failing.
