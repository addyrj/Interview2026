# Basics Q&A

## Important scenario Q&A

**Q. Two calls unexpectedly share a list argument. How do you fix it?**

**A.** Use a sentinel default and create a fresh list inside the function when needed. Test two calls and an explicitly supplied list.

## [001. What is Python + How it Works](../../python-notes/01-basics/001-python-basics.md)

**Q1. What is the difference between CPython and PyPy?**

**A.** CPython: the standard, reference implementation written in C. Interprets bytecode. Most libraries (NumPy, Django) are built for CPython. PyPy: alternative implementation with JIT (Just-In-Time) compilation — compiles hot code paths to machine code at runtime. 5-10x faster for CPU-bound tasks. Not all libraries work with PyPy (those with C extensions may not). For FastAPI/web: CPython is standard; for number-crunching scripts: PyPy is worth trying.

**Q2. What is PEP 8?**

**A.** Python Enhancement Proposal 8 — the style guide for Python code. Key rules: 4 spaces for indentation (not tabs), max line length 79 characters (99 in modern projects), snake_case for functions/variables, PascalCase for classes, UPPER_CASE for constants, two blank lines between top-level functions/classes. Use `black` (formatter) or `ruff` to auto-apply PEP 8. Interviewers notice sloppy formatting.

**Q3. What is a virtual environment and why is it needed?**

**A.** A venv is an isolated Python environment with its own installed packages. Without it: all packages install globally — Project A needs Django 3.2, Project B needs Django 4.2 → conflict. With venv: each project has its own isolated packages. `python -m venv venv`, `source venv/bin/activate`, `pip install`. Modern alternative: `poetry` or `uv` (much faster than pip).

**Q4. What is the difference between `==` and `is` in Python?**

**A.** `==` checks value equality: `[1,2] == [1,2]` is `True`. `is` checks object identity (same memory address): `[1,2] is [1,2]` is `False` (two different list objects). Exception: small integers (-5 to 256) and interned strings are cached — `a = 256; b = 256; a is b` is `True` because Python reuses the same int object. Rule: only use `is` for `None`, `True`, `False`: `if x is None:`.

**Q5. What is duck typing?**

**A.** "If it walks like a duck and quacks like a duck, it is a duck." Python doesn't check types — it checks if an object supports the required operation. `len(obj)` works on lists, strings, dicts, custom classes with `__len__` — Python doesn't check "is this a list?", just calls `obj.__len__()`. This enables more flexible, reusable code. Downside: type errors appear at runtime, not compile time (solved with type hints + mypy).

**Q. Tricky interview question**

**Q**: "Python is called interpreted but it compiles to bytecode. Is Python compiled or interpreted?"

**A.** Both. Python source code IS compiled — to bytecode (.pyc files). But that bytecode isn't machine code — it runs on the CPython virtual machine, which interprets it. So Python is "compiled to bytecode, then interpreted." This is why Python is slower than C (C compiles all the way to machine code) but faster than truly interpreted languages. PyPy goes further — it JIT-compiles the bytecode to native machine code at runtime.

## [002. Python vs JavaScript](../../python-notes/01-basics/002-python-vs-javascript.md)

**Q1. What are the main syntax differences between Python and JavaScript?**

**A.** Python uses indentation instead of braces, no semicolons, `def` instead of `function`, `None` instead of `null/undefined`, `True/False` capitalised, `and/or/not` instead of `&&/||/!`, `elif`, and f-strings instead of template literals. Python has no `let/const`; assignment creates the variable.

**Q2. How do their concurrency models differ?**

**A.** JavaScript is single-threaded with a built-in event loop. Python has real OS threads but the GIL lets only one run Python bytecode at a time, so threads help for I/O but not CPU work. For CPU work use `multiprocessing`; for I/O concurrency use `asyncio`. A Python coroutine must be awaited or scheduled, a JS promise starts at once.

**Q3. Both are dynamically typed. Is there a difference in strictness?**

**A.** Yes. JavaScript is weakly typed (`"5" * 2 === 10`, `[] + {}`). Python is strongly typed: `"5" * 2` is `"55"` (repetition) and `"5" + 5` raises TypeError. Python does not coerce unrelated types implicitly.

**Q4. What is the equivalent of `===` and `==` in Python?**

**A.** Python `==` compares values and does not coerce types, so it is closest to `===` for primitives (`1 == 1.0` is True because numbers compare by value). `is` compares identity and is used for `None`: `if x is None`. JS `==` with coercion has no Python equivalent.

**Q5. Which should you choose for a new backend?**

**A.** Choose Python (FastAPI) when the product touches data, ML, or AI libraries, or needs fast prototyping. Choose Node/TypeScript when you share code with a JS frontend or need many concurrent sockets. For raw CPU speed neither is ideal; consider Go or Rust.

**Q. Tricky interview question**

```python
# What will this output?
def add_item(item: int, bucket: list[int] = []) -> list[int]:
    bucket.append(item)  # mutates the default list
    return bucket  # returns it


print(add_item(1))
print(add_item(2))
```

**A.** `[1]` then `[1, 2]`. Default values are evaluated once, when the function is defined, so the same list is shared by all calls. In JavaScript, `function f(item, bucket = [])` creates a fresh array on every call, so JS developers get this wrong. Fix: use `bucket: Optional[list[int]] = None` and create the list inside.

## [003. Python vs Java vs C++](../../python-notes/01-basics/003-python-vs-java-vs-cpp.md)

**Q1. Why is Python slower than Java and C++?**

**A.** Python is interpreted: each bytecode instruction goes through the CPython VM, types are checked at runtime, and every value is an object with a reference count. C++ compiles to native code, Java JIT-compiles hot code. Python can be 10-100x slower for pure loops. Libraries like NumPy move the loops to C.

**Q2. Which languages use garbage collection?**

**A.** Java (generational GC) and Python (reference counting plus a cyclic GC) are garbage collected. C++ has no GC; programmers use RAII, smart pointers (`unique_ptr`, `shared_ptr`) and `delete`. Manual control means no GC pauses but risk of leaks and dangling pointers.

**Q3. Static vs dynamic typing - what are the trade-offs?**

**A.** Static (Java, C++): errors found at compile time, better tooling and optimisation, more boilerplate. Dynamic (Python): shorter code and fast prototyping, but type errors appear at runtime. Python's optional type hints plus mypy/pyright give a middle path.

**Q4. Is Python "pass by value" or "pass by reference"?**

**A.** Neither exactly. It is pass by object reference (assignment): the function receives a reference to the same object. Mutating a list inside a function changes the caller's list; rebinding the name does not. Java passes references by value for objects; C++ lets you choose with `&`.

**Q5. When would you pick Python over Java for a backend?**

**A.** Pick Python for fast iteration, data/AI integration and small to medium services (FastAPI). Pick Java for large teams needing strict types, mature enterprise ecosystem, and consistent high throughput under heavy CPU load. Many companies use both: Java core, Python ML services.

**Q. Tricky interview question**

```python
# What will this output?
def append_to(x: list[int]) -> None:
    x.append(4)  # mutates the caller's list

def rebind(x: list[int]) -> None:
    x = [9, 9]  # only rebinds the local name

nums: list[int] = [1, 2, 3]
append_to(nums)
rebind(nums)
print(nums)
print(2**63 + 1)
```

**A.** `[1, 2, 3, 4]` and `9223372036854775809`. Python passes object references: `append` changes the shared list, while `x = [9, 9]` only points the local name somewhere else. A Java/C++ developer expecting "pass by value" or "pass by reference" gets confused here. The second line shows Python ints never overflow, unlike Java `long` or C++ `long long`.

## [004. How Python Works](../../python-notes/01-basics/004-how-python-works.md)

**Q1. Is Python compiled or interpreted?**

**A.** Both. CPython compiles source to bytecode, then the VM interprets that bytecode. So it is "compiled to bytecode, interpreted by a VM". It is not compiled to native machine code (unless you use PyPy's JIT, Cython, or Nuitka).

**Q2. What is a `.pyc` file and where is it stored?**

**A.** It is cached bytecode of an imported module, stored in `__pycache__/name.cpython-313.pyc`. It is only created for imported modules, not for the script you run directly. It is skipped if the source file's modification time or hash changed, so stale caches are safe.

**Q3. What does the `dis` module do?**

**A.** It disassembles a function or code object to readable bytecode instructions like `LOAD_FAST`, `BINARY_OP`, `RETURN_VALUE`. Used to understand performance and behaviour, e.g. why `x += 1` in a loop is slow or how a closure captures variables.

**Q4. What happens when you `import` a module twice?**

**A.** The first import finds the file, compiles (or loads `.pyc`), executes the module body, and stores the module object in `sys.modules`. The second import returns the cached object without re-running code. Use `importlib.reload` to force it.

**Q5. How does Python manage memory?**

**A.** Every object has a reference count; when it hits zero the memory is freed immediately. A cyclic garbage collector (`gc` module) additionally finds reference cycles (A refers to B, B refers to A). Memory comes from Python's private heap managed by pymalloc.

**Q. Tricky interview question**

```python
# What will this output?
import sys

print("start")
x = 1
def f() -> None:
    print("in f")
print(__name__)
print("f" in dir())
print("sys" in dir())
```

**A.** `start`, `__main__`, `True`, `True`. Statements run top to bottom; `def` itself executes (creating the function object) but the body of `f` does not run until called, so "in f" never prints. When the file is run directly `__name__` is `"__main__"`; when imported it is the module name.

## [005. CPython vs PyPy vs Jython](../../python-notes/01-basics/005-cpython-vs-pypy-vs-jython.md)

**Q1. What is CPython?**

**A.** The reference implementation of Python, written in C, maintained by the Python core team. It compiles to bytecode and interprets it. When people say "Python" they almost always mean CPython. It has the GIL and supports the C-API used by NumPy, Pydantic and most libraries.

**Q2. Why is PyPy faster?**

**A.** PyPy has a tracing JIT: it watches hot loops, specialises them for the observed types, and compiles them to machine code. Pure-Python numeric loops can be 5-20x faster. It uses more memory and starts slower, and C-extension support is weaker.

**Q3. What is Jython and is it used today?**

**A.** Jython compiles Python to JVM bytecode so Python code can import Java classes. It lags behind (supports Python 2.7, a Python 3 version is still in progress), so modern projects rarely use it. For Java interop today people use REST APIs, gRPC, or GraalPy.

**Q4. Does PyPy have a GIL?**

**A.** Yes, PyPy has a GIL too. Jython and IronPython do not have a GIL because the JVM and CLR handle threads. CPython 3.13 added an experimental free-threaded build (no GIL), still opt-in.

**Q5. Which implementation do you use for FastAPI in production?**

**A.** CPython (usually the latest stable like 3.12 or 3.13) because every dependency supports it. Performance is improved by async I/O, uvicorn workers, and compiled libraries, not by switching implementation.

**Q. Tricky interview question**

```python
# What will this output on CPython?
import sys

a = []
b = a
print(sys.getrefcount(a) - 1)
del b
print(sys.getrefcount(a) - 1)
```

**A.** `2` then `1`. `getrefcount` itself adds one temporary reference (the argument), so we subtract 1. Before `del`, references are `a` and `b`; after `del b`, only `a`. On PyPy this exact counting does not exist, which is why it is a CPython implementation detail.

## [006. Python Versions (2 vs 3)](../../python-notes/01-basics/006-python-versions-2-vs-3.md)

**Q1. What is the main difference between Python 2 and Python 3?**

**A.** Python 3 is not backward compatible. Key changes: `print` is a function, `/` is true division, strings are Unicode by default (bytes is a separate type), `range` is lazy, `input()` replaced `raw_input()`, and new features like f-strings, type hints, `async/await` exist only in 3. Python 2 reached end of life on 1 January 2020.

**Q2. Why did Python 3 break backward compatibility?**

**A.** The old design had flaws that could not be fixed without changing behavior, mainly text vs bytes confusion and integer division. The core team accepted a one-time break so the language could be cleaner for the next decades. The migration took over 10 years, and tools like `2to3`, `six` and `futurize` helped.

**Q3. Which Python version should I use for a new project today?**

**A.** Use a currently supported Python 3 version, usually the latest stable or one version behind (for example 3.12 or 3.13), because all libraries support it. Avoid versions near end of life. Check the support table on python.org and pin the version in the Dockerfile.

**Q4. What does `3.13.3` mean?**

**A.** Major 3, minor 13, micro 3. A minor version adds features and can deprecate or remove old ones. A micro version only has bug and security fixes. Code that works on 3.13.1 will work on 3.13.3, but code written for 3.13 may not run on 3.9 (for example `match` needs 3.10+).

**Q5. How do you write code that works on multiple Python 3 versions?**

**A.** Set `requires-python` in `pyproject.toml`, test on several versions with `tox` or a CI matrix, use `from __future__ import annotations` for newer type hint syntax, and check `sys.version_info` only when a feature truly differs. Avoid features newer than your minimum version.

**Q. Tricky interview question**

```python
# What will this output?
print(type(3 / 1))
print(3 // 2.0)
print("5" + str(5))
print(0.1 + 0.2 == 0.3)
```

**A.**

```
<class 'float'>
1.0
55
False
```
`3 / 1` is true division so the result is `float` (3.0) even though both sides are int. `3 // 2.0` is floor division with a float, so the result is `1.0` (still a float). `"5" + str(5)` joins two strings into `"55"`. `0.1 + 0.2` is `0.30000000000000004` due to binary floating point, so the comparison is `False`.

## [007. Installing Python + pip](../../python-notes/01-basics/007-installing-python-pip.md)

**Q1. What is pip and where does it download from?**

**A.** pip is the standard package installer for Python. By default it downloads from PyPI (pypi.org). You can point it at a private index with `--index-url` (companies use this for internal packages, e.g. Artifactory or AWS CodeArtifact).

**Q2. What is a wheel (.whl) file?**

**A.** A wheel is a pre-built package format. Installing a wheel is fast because it only unpacks files and needs no compiler. Source distributions (.tar.gz) must be built first, which can need a C compiler. Packages like NumPy ship wheels for each OS and Python version.

**Q3. Why `python -m pip` instead of `pip`?**

**A.** `python -m pip` guarantees pip runs with the same interpreter you will use to run your code. Plain `pip` is whichever pip comes first on PATH and may belong to a different Python. Pip's own docs recommend the `-m` form.

**Q4. How do you upgrade pip itself and check outdated packages?**

**A.** `python -m pip install --upgrade pip` upgrades pip. `python -m pip list --outdated` shows packages with newer versions. In production, upgrade deliberately and test, instead of blindly upgrading everything.

**Q5. What does `pip install "fastapi>=0.100,<1.0"` mean?**

**A.** It uses a version specifier. pip installs the newest FastAPI that is at least 0.100 and below 1.0. Common operators are `==` (exact), `>=`, `<=`, `~=` (compatible release), and `!=`. Quotes stop the shell from treating `>` as redirection.

**Q. Tricky interview question**

```python
# Why does this fail even though "pip install numpy" printed success?
import numpy  # ModuleNotFoundError: No module named 'numpy'
```

**A.** pip and python are two different programs on your PATH. `pip` installed numpy into the site-packages of one Python (say 3.9), but `python` runs another (say 3.13), whose site-packages does not have numpy. Fix: run `python -m pip install numpy` so pip uses the same interpreter, or check with `python -m pip --version` which prints the path pip belongs to. Inside an activated venv both point to the same place, which is why venvs avoid this problem.

## [008. Virtual Environment](../../python-notes/01-basics/008-virtual-environment.md)

**Q1. What is a virtual environment and why use it?**

**A.** An isolated Python environment with its own site-packages. It prevents version conflicts between projects, keeps the system Python clean, and makes projects reproducible because you can freeze exact versions. Without it, installing a package for one project may break another.

**Q2. What does `activate` actually do?**

**A.** It prepends the venv's `bin` (or `Scripts`) folder to PATH, sets `VIRTUAL_ENV`, and changes the shell prompt. That's all. You can skip activation by calling `.venv/bin/python` directly, which is what production scripts and systemd services often do.

**Q3. venv vs virtualenv vs conda vs poetry vs uv?**

**A.** `venv` is built into Python (standard). `virtualenv` is an older third-party tool with more features and speed. `conda` manages environments AND non-Python packages (CUDA, C libraries). `poetry` and `uv` manage dependencies plus the venv together using `pyproject.toml` and lock files; `uv` is extremely fast.

**Q4. Should you use a venv inside Docker?**

**A.** Not required, since the container already isolates the app. Many teams still use a venv in multi-stage builds: build the venv in a builder stage, then copy it to a slim final image. This keeps the final image small and reproducible.

**Q5. How do you recreate a teammate's environment?**

**A.** Clone the repo, create a new venv, then run `python -m pip install -r requirements.txt` (or `uv sync` / `poetry install`). Never share the `.venv` folder itself; share the dependency file.

**Q. Tricky interview question**

```python
# Inside an activated venv, what does this print?
import sys
print(sys.prefix == sys.base_prefix)
print(sys.prefix.endswith(".venv"))
```

**A.** `False` and `True` (assuming the venv folder is named `.venv`). Inside a venv, `sys.prefix` points to the venv folder while `sys.base_prefix` still points to the Python installation the venv was made from. Outside a venv they are equal. This is exactly how libraries and scripts detect "am I inside a virtual environment?". Also note: a venv does not copy the interpreter fully; on Mac/Linux it usually creates a symlink to the base Python.

## [009. pip vs pip3 vs conda](../../python-notes/01-basics/009-pip-vs-pip3-vs-conda.md)

**Q1. What is the difference between pip and pip3?**

**A.** Functionally the same installer. `pip3` is guaranteed to belong to Python 3, which mattered when systems had both Python 2 and 3. Today on most systems both exist and point to Python 3, but the safest form is `python3 -m pip`.

**Q2. pip vs conda: when do you choose conda?**

**A.** Choose conda when you need non-Python binaries (CUDA, MKL, GDAL), a specific Python version without installing it separately, or reproducible scientific environments. Choose pip with venv for web backends, APIs and small Docker images. conda uses its own channels (defaults, conda-forge), while pip uses PyPI.

**Q3. What is the difference between conda, miniconda and anaconda?**

**A.** conda is the tool. Anaconda is a large distribution that bundles conda plus 250+ pre-installed data science packages (GBs in size). Miniconda is a minimal installer with just conda and Python; you add what you need. Miniforge is similar but defaults to the conda-forge channel.

**Q4. Can pip and conda be used together?**

**A.** Yes, carefully. Install conda packages first, then pip packages that conda does not have. Do not run conda installs after pip in the same environment, because conda cannot track pip's changes and may break dependencies. Export with `conda env export` and keep a `pip:` section in `environment.yml`.

**Q5. What are `uv` and `poetry` and how do they compare?**

**A.** Both are modern project managers that use `pyproject.toml` and lock files, and they create virtual environments for you. `uv` (written in Rust) is much faster than pip. `poetry` adds packaging and publishing. They are pip-style (PyPI) tools, not conda replacements for native libraries.

**Q. Tricky interview question**

```python
# Two environments exist: system Python 3.9 and conda env "ml" (Python 3.11).
# You activate "ml" then run:  pip install requests
# Where does requests go, and why might `python3 -c "import requests"` still fail?
```

**A.** Inside an activated conda env, `pip` normally points to the env's own pip, so requests goes into `ml`. `import requests` fails only if `python3` on PATH resolves to a different interpreter (for example a hard-coded `/usr/bin/python3` in a script's shebang or an IDE configured with the system interpreter). Diagnose with `which python3`, `python3 -m pip --version` and `python3 -c "import sys; print(sys.executable)"`. The rule: whenever packages "disappear", compare `sys.executable` with the pip that installed them.

## [010. requirements.txt](../../python-notes/01-basics/010-requirements-txt.md)

**Q1. What is requirements.txt and how do you create it?**

**A.** A text file listing project dependencies, one per line, usually with pinned versions. Create it with `python -m pip freeze > requirements.txt` inside the project's virtual environment. Restore it with `python -m pip install -r requirements.txt`.

**Q2. What do `==`, `>=`, `~=` and `!=` mean in version specifiers?**

**A.** `==1.4.2` is an exact version. `>=1.4` means 1.4 or higher. `~=1.4.2` is a compatible release: `>=1.4.2, ==1.4.*`. `!=1.4.3` excludes a bad version. You can combine them with commas: `pydantic>=2.5,<3.0`.

**Q3. What is the difference between `requirements.txt` and `pyproject.toml`?**

**A.** requirements.txt is a plain list of packages for installation (an app's lock-style list). pyproject.toml is the modern project config file: it holds metadata, dependencies, tool settings (black, ruff, pytest) and build info. Libraries should declare dependencies in pyproject.toml; many apps keep both.

**Q4. How do you manage dev vs production dependencies?**

**A.** Use separate files: `requirements.txt` (runtime only) and `requirements-dev.txt` with `-r requirements.txt` on its first line plus pytest, mypy, ruff. Production images install only the first file, keeping them smaller and more secure.

**Q5. How do you make installs reproducible and secure?**

**A.** Pin exact versions, ideally with hashes (`pip-compile --generate-hashes`, then `pip install --require-hashes -r requirements.txt`). Regularly scan with `pip-audit` for known vulnerabilities and update deliberately using a bot like Dependabot or Renovate.

**Q. Tricky interview question**

```python
# You ran: pip install requests
# then:    pip freeze
# Output shows 5 lines, but you installed only ONE package. Why?
```

**A.** `pip freeze` lists every installed package, including transitive dependencies. `requests` depends on `urllib3`, `idna`, `certifi` and `charset-normalizer`, so you get five lines. This is both a strength (fully reproducible) and a weakness (you cannot tell which ones you chose yourself). That is why many teams keep a short hand-written `requirements.in` (top-level packages) and generate the full pinned `requirements.txt` with `pip-compile` or `uv pip compile`.

## [011. pyproject.toml (modern)](../../python-notes/01-basics/011-pyproject-toml-modern.md)

**Q1. What is pyproject.toml and why was it introduced?**

**A.** A standard, static configuration file for Python projects. PEP 518 introduced `[build-system]` so tools know what is needed to build a package without running arbitrary `setup.py` code. PEP 621 added the `[project]` table for metadata and dependencies. It also holds `[tool.*]` settings for linters, formatters and test runners.

**Q2. requirements.txt vs pyproject.toml?**

**A.** requirements.txt is just an installation list (often fully pinned, good for deploying an app). pyproject.toml describes the project: metadata, abstract dependency ranges, extras, build system and tool config. Libraries must use pyproject.toml; apps often use both, or use a lock file from uv/poetry.

**Q3. What goes into `[build-system]`?**

**A.** `requires` (packages needed to build, such as `setuptools` or `hatchling`) and `build-backend` (the Python object that performs the build). pip reads this to create an isolated build environment automatically.

**Q4. What are optional dependencies (extras)?**

**A.** Groups of extra packages under `[project.optional-dependencies]`, installed with `pip install "mypkg[dev]"`. Typical groups: `dev`, `test`, `docs`. This keeps production installs small while developers get tooling.

**Q5. What replaced `setup.py`?**

**A.** Declarative config in pyproject.toml plus a build backend (setuptools, hatchling, flit, poetry-core, maturin). You build with `python -m build` and install with `pip install .`. `setup.py` is still supported for legacy cases but is no longer recommended for new projects.

**Q. Tricky interview question**

```python
import tomllib

print(tomllib.loads('a = 1\nb = "2"\nc = [1, 2]\nd = true'))
```

**A.** `{'a': 1, 'b': '2', 'c': [1, 2], 'd': True}`. TOML has real types: integers, strings, arrays and booleans, and `tomllib` converts them to Python `int`, `str`, `list` and `bool`. Follow-up trap: `tomllib` can only READ TOML (no `dump`); to write TOML you need a third-party library such as `tomli-w`. Also `tomllib.load()` needs a file opened in binary mode (`"rb"`), otherwise it raises a TypeError.

## [012. Python Interactive Shell (REPL)](../../python-notes/01-basics/012-python-interactive-shell-repl.md)

**Q1. What does REPL stand for and how do you use it?**

**A.** Read-Eval-Print Loop. Run `python3` and type statements at the `>>>` prompt. Each statement is read, evaluated, the result printed, and then it waits for more. It keeps state between lines, so variables and imports stay available.

**Q2. How is `python3 -i script.py` useful?**

**A.** It runs the script, then leaves you in the REPL with all variables and functions of the script still defined. It is great for debugging: when a script crashes, `-i` drops you into the REPL after the error so you can inspect the variables. `python3 -m pdb` and `breakpoint()` are the deeper debugging tools.

**Q3. What is the difference between the standard REPL, IPython and Jupyter?**

**A.** The standard REPL is built in and minimal (the 3.13 version added colors and multi-line editing). IPython adds tab completion, syntax highlighting, magic commands (`%timeit`) and better history. Jupyter notebooks use IPython kernels in the browser and mix code, output and notes; good for data science, not for production code.

**Q4. Why do strings appear with quotes in the REPL but not with print?**

**A.** The REPL uses `repr()` (developer-oriented, unambiguous), while `print` uses `str()` (user-friendly). `repr('hi')` is `"'hi'"`, `str('hi')` is `hi`. Custom classes control this with `__repr__` and `__str__`.

**Q5. How do you explore an unknown object in the REPL?**

**A.** `type(obj)` tells its class, `dir(obj)` lists attributes and methods, `help(obj)` shows documentation, `vars(obj)` shows instance data, and `inspect.getsource(fn)` prints a function's code. For a package, `help('module')` or `import module; dir(module)`.

**Q. Tricky interview question**

```python
# In the REPL:
# >>> a = 10
# >>> a
# >>> print(a)
# >>> None
# Which of these lines print something, and what appears?
```

**A.** `a = 10` prints nothing (an assignment is a statement, not an expression). `a` prints `10` because the REPL shows the repr of any expression result. `print(a)` prints `10`, but the call returns `None`, and the REPL does not display `None`. The last line `None` prints nothing for the same reason. Key rule: the REPL displays the `repr()` of the value of an expression unless it is `None`. That is why strings show quotes in the REPL (`'hi'`) but not with `print` (`hi`).

## [013. Variables + Dynamic Typing](../../python-notes/01-basics/013-variables-dynamic-typing.md)

**Q1. Is Python statically or dynamically typed? Strongly or weakly?**

**A.** Dynamically typed (types checked at runtime, names have no fixed type) and strongly typed (it will not silently convert incompatible types: `"5" + 5` raises TypeError). JavaScript is dynamic and weak (`"5" + 5` gives `"55"`).

**Q2. What happens in memory with `a = 5; b = a; a = 6`?**

**A.** `a` and `b` first point to the same int object 5. Then `a = 6` rebinds the name `a` to a different int object 6. `b` still points to 5. Rebinding never changes other names. Mutating a mutable object (list.append) is different: all names pointing to that object see the change.

**Q3. What are the naming rules and conventions?**

**A.** Names may contain letters, digits and underscores, cannot start with a digit, are case sensitive, and cannot be keywords (`if`, `class`, `None`). PEP 8: `snake_case` for variables and functions, `PascalCase` for classes, `UPPER_CASE` for constants, `_name` for "internal", `__name` for name mangling.

**Q4. Does Python have constants?**

**A.** Not enforced. By convention you write `MAX_SIZE = 100` in upper case. `typing.Final` lets mypy warn if you reassign it. For truly immutable data use tuples, frozensets, `frozen=True` dataclasses or `enum.Enum`.

**Q5. Are type hints enforced at runtime?**

**A.** No. Python ignores them when running. They help editors, mypy/pyright and libraries such as Pydantic and FastAPI, which read them (via `__annotations__`) and enforce them deliberately. `x: int = "hi"` runs fine.

**Q. Tricky interview question**

```python
# What will this output?
a = 256
b = 256
print(a is b)

x = 1000
y = 1000
print(x is y)

def f():
    n = 5
    def g():
        print(n)
    n = 10
    return g

f()()
```

**A.** The first prints `True`: CPython caches small ints (-5 to 256), so both names point to the same object. The second is implementation-dependent: 1000 is outside the small-int cache, so in the interactive REPL it prints `False` (two separate objects), but when run as a script file CPython's compiler reuses one constant object and it prints `True`. Never rely on `is` for numbers. `f()()` prints `10`, not `5`: the closure remembers the variable `n`, not its value at the time `g` was defined, and `n` was changed to `10` before `g` ran. Lesson: use `==` for values, `is` only for `None`.

## [014. Python Data Types Overview](../../python-notes/01-basics/014-python-data-types-overview.md)

**Q1. Which built-in types are mutable and which are immutable?**

**A.** Mutable: `list`, `dict`, `set`, `bytearray`. Immutable: `int`, `float`, `complex`, `bool`, `str`, `bytes`, `tuple`, `frozenset`, `range`, `None`. Immutable objects are safe to share and can be hashed (if their contents are hashable too), which is why they work as dict keys.

**Q2. What is the difference between a list and a tuple?**

**A.** A list is mutable, usually for a collection of similar items that changes; a tuple is immutable, usually a fixed record of mixed items (like a coordinate `(lat, lng)`). Tuples are slightly smaller and faster, and hashable when their elements are hashable, so they can be dict keys.

**Q3. What is the difference between `set` and `dict`?**

**A.** A `set` stores unique hashable values with no order guarantee for lookups; `{1, 2}`. A `dict` maps unique hashable keys to values and keeps insertion order (guaranteed since 3.7). Both use hash tables, so lookup is O(1) on average.

**Q4. Why is `bool` considered a subclass of `int`?**

**A.** Historical design: `True == 1` and `False == 0`, so `True + True` is `2` and `sum([True, False, True])` is `2` (handy for counting). The trap: `isinstance(True, int)` is `True`, so check for `bool` before `int` when branching on types.

**Q5. How do you check or convert types?**

**A.** `type(x)` returns the exact class; `isinstance(x, (int, float))` accepts subclasses and is preferred. Convert with constructors: `int("42")`, `str(42)`, `list("abc")`, `set([1, 1, 2])`, `float("3.5")`. Invalid conversions raise `ValueError` (`int("abc")`).

**Q. Tricky interview question**

```python
# What will this output?
t = (1, 2, [3, 4])
t[2].append(5)
print(t)
t[2] += [6]
```

**A.** The first print shows `(1, 2, [3, 4, 5])`: a tuple is immutable, but it only holds references, and the list inside is still mutable. Then `t[2] += [6]` does two steps: the list is extended in place (so it becomes `[3, 4, 5, 6]`), and then Python tries to assign it back into the tuple slot, which raises `TypeError: 'tuple' object does not support item assignment`. After the error, `t` is already `(1, 2, [3, 4, 5, 6])`. So: the exception happens AND the change still occurs.

## [015. int + float + complex](../../python-notes/01-basics/015-int-float-complex.md)

**Q1. Why does `0.1 + 0.2 != 0.3` in Python?**

**A.** Floats are stored in binary (base 2). Decimal fractions like 0.1 cannot be represented exactly in binary, just as 1/3 cannot be written exactly in decimal. Each value is stored as the nearest binary fraction, and the tiny errors add up to `0.30000000000000004`. This happens in every language that uses IEEE 754 (JS, Java, C). Use `math.isclose` or `Decimal`.

**Q2. Is there an integer overflow in Python?**

**A.** No. Python ints have arbitrary precision; they grow until memory runs out (`2 ** 10000` works). This differs from C/Java. Very big ints are slower because operations take time proportional to their digit count. Floats DO overflow: `1e308 * 10` gives `inf`, while `10.0 ** 400` raises `OverflowError`.

**Q3. What is the difference between `/`, `//` and `%`?**

**A.** `/` is true division and always returns a float (`7 / 2 = 3.5`). `//` is floor division (rounds toward negative infinity: `-7 // 2 = -4`). `%` is the remainder with the sign of the divisor, satisfying `a == (a // b) * b + (a % b)`. `divmod(a, b)` returns both at once.

**Q4. When would you use `Decimal` instead of `float`?**

**A.** For money, taxes and anything that needs exact decimal results or controlled rounding. `Decimal` is slower than float, so avoid it for scientific or ML numeric work (use float/NumPy). Always create it from strings or ints. Another good option is storing integer paise/cents.

**Q5. How are complex numbers used in Python?**

**A.** Write them as `a + bj`. Attributes `.real` and `.imag`, function `abs(z)` for magnitude, `z.conjugate()`, and the `cmath` module for complex math (`cmath.sqrt(-1)` gives `1j`, while `math.sqrt(-1)` raises ValueError). They appear in signal processing (FFT), electrical engineering, and quantum simulations, mostly through NumPy.

**Q. Tricky interview question**

```python
# What will this output?
print(round(0.5), round(1.5), round(2.5))
print(-7 // 2, -7 % 2)
print(True + True, 5 // 2 * 2.0)
print(0.1 * 3 == 0.3)
```

**A.**

```
0 2 2
-4 1
2 4.0
False
```
`round()` uses banker's rounding (round half to even): 0.5 goes to 0, 1.5 to 2, 2.5 to 2. Floor division rounds toward negative infinity, so `-7 // 2` is `-4`, and the remainder keeps the same sign as the divisor so `-7 % 2` is `1` (check: `-4 * 2 + 1 = -7`). `True + True` is `2` because bool is an int. `5 // 2` is `2`, times `2.0` is `4.0`. `0.1 * 3` is `0.30000000000000004`, so `False`.

## [016. str — String Complete Guide](../../python-notes/01-basics/016-str-string-complete-guide.md)

**Q1. Why are strings immutable in Python, and what are the consequences?**

**A.** Immutability makes strings hashable (usable as dict keys), thread-safe and safe to share or cache (CPython interns many short strings). The consequence is that every modification creates a new object, so repeated `+=` in a loop is O(n²). Collect pieces in a list and use `"".join(pieces)`.

**Q2. What is the difference between `str` and `bytes`?**

**A.** `str` is text (Unicode code points); `bytes` is raw binary data (0-255 values). Convert with `s.encode("utf-8")` and `b.decode("utf-8")`. Files opened in `"rb"` mode, network sockets and hashes (`hashlib`) work with bytes, so you must encode text first. Always specify the encoding explicitly.

**Q3. Compare `%` formatting, `str.format()` and f-strings.**

**A.** `"%s is %d" % (name, age)` is old C-style. `"{} is {}".format(name, age)` is more flexible. f-strings (`f"{name} is {age}"`, Python 3.6+) are the fastest and most readable, and allow expressions and format specs: `f"{price:.2f}"`, `f"{n:,}"`. Avoid f-strings in logging calls (`logger.info("x %s", x)` defers formatting) and for untrusted templates.

**Q4. How do `split`, `join`, `strip` and `replace` work?**

**A.** `s.split(sep)` returns a list of pieces (no argument splits on any whitespace and drops empties). `sep.join(iterable)` glues strings together. `s.strip()` removes whitespace (or given characters) from both ends; `lstrip`/`rstrip` do one side. `s.replace(old, new, count)` returns a copy with replacements. All return new values.

**Q5. What is string interning and when does `is` work on strings?**

**A.** CPython reuses (interns) some strings, such as identifiers and short compile-time constants, to save memory and speed up comparisons. So `is` may be `True` for equal strings, but this is an implementation detail and not guaranteed. Always use `==` for string comparison; use `sys.intern()` only for deliberate optimization.

**Q. Tricky interview question**

```python
# What will this output?
a = "hello"
b = "hel" + "lo"
c = "".join(["hel", "lo"])
print(a == b, a == c)
print(a is b, a is c)
print("abc" * 0 == "", "abc"[5:10], "abc"[::-1])
try:
    print("abc"[5])
except IndexError as e:
    print(e)
```

**A.**

```
True True
True False
True  cba
string index out of range
```
`==` compares values, so all are equal. `a is b` is `True` because the compiler folds `"hel" + "lo"` into the constant `"hello"` and CPython shares identical constants; `c` is built at runtime so it is a different object (`is` is `False`). Never use `is` to compare strings. Slicing is forgiving: `"abc"[5:10]` returns an empty string `''` (printed as nothing, hence the double space), but indexing `"abc"[5]` raises `IndexError`. Exact `is` results are a CPython implementation detail.

## [017. bool — Boolean](../../python-notes/01-basics/017-bool-boolean.md)

**Q1. Is `bool` a subclass of `int` in Python?**

**A.** Yes. `issubclass(bool, int)` is True. `True` is 1 and `False` is 0, so you can add them and use `sum()` to count True values. That is why `True + True == 2`. It also means `bool` cannot be subclassed (`class X(bool)` raises TypeError).

**Q2. What values are falsy in Python?**

**A.** `None`, `False`, zero of any numeric type (`0`, `0.0`, `0j`, `Decimal(0)`), empty sequences and collections (`""`, `[]`, `()`, `{}`, `set()`, `range(0)`). Custom objects are truthy unless they define `__bool__` returning False or `__len__` returning 0.

**Q3. What is the difference between `and` and `&`?**

**A.** `and` is the logical operator: short-circuits and returns one of its operands (`0 and 5` gives `0`). `&` is bitwise: works on bits of ints (`6 & 3` gives `2`) and on bools gives a bool (`True & False` is `False`) but does NOT short-circuit. Use `and`/`or` for conditions.

**Q4. What does `all([])` return and why?**

**A.** `True`. "All elements satisfy the condition" is vacuously true for an empty collection. `any([])` returns `False`. This catches people in validation code: `all(checks)` passes when `checks` is empty, so also check that the list is non-empty if needed.

**Q5. How do you convert the string "false" to a boolean?**

**A.** Not with `bool()` — it returns True for any non-empty string. Write a parser: compare lowercase text with a set of accepted values (`{"1","true","yes","on"}`), or use `distutils.util.strtobool` (removed in 3.12), or let Pydantic do it in a model field typed `bool`.

**Q. Tricky interview question**

```python
# What will this output?
print(True == 1)
print(True is 1)       # SyntaxWarning, but runs
print(isinstance(True, int))
print({True: "a", 1: "b", 1.0: "c"})
print(sum([True, True, False]))
```

**A.** `True`, `False`, `True`, `{True: 'c'}`, `2`. `True == 1` is True because bool subclasses int. `True is 1` is False — different objects. In the dict, `True`, `1`, `1.0` hash equal and compare equal, so they are the same key: the first key (`True`) is kept and the last value (`"c"`) wins.

## [018. None — NoneType](../../python-notes/01-basics/018-none-nonetype.md)

**Q1. What is the type of `None`?**

**A.** `NoneType`. There is exactly one instance, `None` (a singleton). You cannot create more: `type(None)()` returns the same `None`. Because it is a singleton, `is` is the correct and fastest comparison.

**Q2. Why use `is None` instead of `== None`?**

**A.** `==` calls `__eq__`, which a class can override (even to return True for None). `is` checks identity and cannot be fooled. Also faster, and PEP 8 requires it. Linters (ruff, flake8) flag `== None` as E711.

**Q3. What does a function return if there is no `return` statement?**

**A.** `None`. Same for a bare `return`. That is why `print(print("x"))` prints `x` then `None`. Methods that mutate in place (`list.append`, `sort`, `reverse`) return `None` too, so `x = x.append(1)` destroys your list.

**Q4. How do you type an optional value?**

**A.** `str | None` (Python 3.10+) or `Optional[str]` from `typing`. Both mean "str or None". Note: `Optional` does not mean "has a default" — it only means None is allowed. In FastAPI, `q: str | None = None` makes the query param optional.

**Q5. What is the difference between `None` and a sentinel `object()`?**

**A.** `None` is a valid value users may pass on purpose (e.g. "clear this field"). A private sentinel (`_MISSING = object()`) lets you detect "argument not given at all". Use sentinel when `None` is itself meaningful, as in PATCH-style update functions.

**Q. Tricky interview question**

```python
# What will this output?
def f(items=None):
    items = items or [1]
    return items

print(f([]))
print(f(None))
print(None is None, None == None)
print(bool(None), type(None).__name__)
```

**A.** `[1]`, `[1]`, `True True`, `False NoneType`. The first call surprises people: `[]` is falsy, so `[] or [1]` picks `[1]` even though the caller passed an empty list on purpose. Use `if items is None:` to tell "not passed" from "empty".

## [019. type() + isinstance()](../../python-notes/01-basics/019-type-and-isinstance.md)

**Q1. What is the difference between `type()` and `isinstance()`?**

**A.** `type(x)` returns the exact class and `type(x) == C` is only True for that exact class. `isinstance(x, C)` is True for C and all subclasses, and accepts a tuple. Prefer `isinstance` for checks (PEP 8 recommends it) because it supports inheritance and ABCs.

**Q2. What is the difference between `isinstance` and `issubclass`?**

**A.** `isinstance(obj, C)` takes an object. `issubclass(K, C)` takes a class and checks if K inherits from C. Example: `issubclass(bool, int)` is True; `isinstance(True, int)` is True.

**Q3. Should you check types a lot in Python?**

**A.** Usually no — Python prefers duck typing ("EAFP": easier to ask forgiveness than permission). Use try/except or just call the method. Use `isinstance` at boundaries: validating external input, polymorphic dispatch, or error handlers. Inside code, rely on type hints + mypy.

**Q4. What does `type(name, bases, dict)` do?**

**A.** With 3 arguments, `type` creates a new class dynamically. `type("Point", (), {"x": 0})` is the same as `class Point: x = 0`. This is how metaclasses and ORMs build classes at runtime. `class` statements actually call `type` behind the scenes.

**Q5. Why does `isinstance("abc", Iterable)` return True?**

**A.** `collections.abc.Iterable` uses `__subclasshook__` to check if the class defines `__iter__`. Strings have it, so True. That is "virtual subclassing" — no real inheritance needed. It is why you check `str` before `Iterable` when you want to treat strings as scalars.

**Q. Tricky interview question**

```python
# What will this output?
class A: pass
class B(A): pass

b = B()
print(type(b) is A)
print(isinstance(b, A))
print(type(type(b)))
print(isinstance(A, object), isinstance(object, type))
```

**A.** `False`, `True`, `<class 'type'>`, `True True`. `type(b)` is exactly `B`, so `is A` fails. `isinstance` follows inheritance. The type of a class is `type`. Every class is an `object`, and `object` itself is an instance of `type` — a circular design in Python's core.

## [020. Type Hints (Python 3.5+)](../../python-notes/01-basics/020-type-hints.md)

**Q1. Does Python enforce type hints?**

**A.** No. They are ignored by the interpreter at runtime. Static checkers (mypy, pyright) verify them before running; libraries like Pydantic and FastAPI read them at runtime to validate data. So hints give safety only when something actively uses them.

**Q2. What is the difference between `Optional[int]` and `int = None`?**

**A.** `Optional[int]` (same as `int | None`) means the value may be an int or None — it says nothing about a default. `x: int = None` is wrong typing (None is not int; mypy flags it). Correct optional-with-default: `x: int | None = None`.

**Q3. What is `Any` and when is it used?**

**A.** `typing.Any` disables type checking for that value: anything is allowed and any attribute is accepted. Use for truly dynamic data (parsed JSON). Overusing `Any` removes the benefit of hints; prefer `object`, `TypedDict`, or Pydantic models.

**Q4. What is a `TypeVar` / generics?**

**A.** `T = TypeVar("T")` lets a function say "the output type depends on the input type": `def first(items: Sequence[T]) -> T`. Passing `list[int]` gives `int`, passing `list[str]` gives `str`. Python 3.12+ has shorter syntax: `def first[T](items: Sequence[T]) -> T`.

**Q5. What is `Protocol`?**

**A.** Structural (duck) typing: a class matches a Protocol if it has the required methods — no inheritance needed. `SupportsClose` accepts any object with `close()`. It brings duck typing into the static type system and is used for dependency injection and testing with fakes.

**Q. Tricky interview question**

```python
# What will this output?
def f(x: int) -> str:
    return x

result = f(5)
print(result, type(result))
print(f.__annotations__)
```

**A.** `5 <class 'int'>` then `{'x': <class 'int'>, 'return': <class 'str'>}`. The hint says it returns `str`, but it returns an int and Python does not complain. mypy would report "Incompatible return value type". Hints are stored in `__annotations__` and are metadata only.

## [021. Type Annotations](../../python-notes/01-basics/021-type-annotations.md)

**Q1. What is the difference between a type hint and an annotation?**

**A.** Annotation is the syntax (`x: int`, `-> str`) and the storage (`__annotations__`). A type hint is the use of an annotation to describe a type. Annotations could hold any expression (even a string like `x: "meaning"`), but PEP 484 made types the standard use.

**Q2. What does `from __future__ import annotations` do?**

**A.** It makes all annotations lazily stored as strings instead of evaluated immediately. This allows forward references (`next: Node`) and speeds up import. Use `typing.get_type_hints()` to resolve them. Note: Python 3.14 makes lazy evaluation the default (PEP 649), but the import is still seen in many codebases.

**Q3. What is `ClassVar` and why use it?**

**A.** `ClassVar[int]` marks an attribute as shared by the class, not a per-instance field. Dataclasses and Pydantic skip ClassVar when building fields. Without it, `counter: int = 0` in a dataclass becomes an `__init__` parameter.

**Q4. What is `Annotated`?**

**A.** `Annotated[int, meta1, meta2]` is the type `int` plus extra metadata that type checkers ignore but frameworks read. FastAPI uses it for `Query(...)`, `Depends(...)`; Pydantic for `Field(gt=0)`. It keeps the real type clean and reusable: `PositiveInt = Annotated[int, Field(gt=0)]`.

**Q5. How do you read annotations safely at runtime?**

**A.** Use `typing.get_type_hints(obj)` — it resolves string annotations and forward references and merges inherited class annotations. Reading `obj.__annotations__` directly can give raw strings. On 3.14+, `annotationlib.get_annotations()` is the recommended tool.

**Q. Tricky interview question**

```python
# What will this output?
def f():
    y: int = 5
    z: str
    return f.__annotations__

print(f())
print(f.__annotations__)
```

**A.** `{}` and `{}`. Annotations of local variables inside a function are evaluated only if they have a value (and not stored anywhere); they never appear in `f.__annotations__`, which holds only parameter and return annotations. Since `f` has none, it is empty. Module and class level annotations are stored; function-local ones are not.

## [022. print() — Complete Guide](../../python-notes/01-basics/022-print-complete-guide.md)

**Q1. What does print() return?**

**A.** It always returns `None`. Its job is a side effect (writing to a stream), not producing a value. That is why `x = print("hi")` makes `x` equal to `None`.

**Q2. What is the difference between `str()` and `repr()` in the context of print?**

**A.** `print(obj)` calls `str(obj)` which is for end users (readable). `repr(obj)` is for developers (unambiguous, ideally valid code). Containers like lists show items using `repr`, so `print(["a"])` shows `['a']` with quotes. Define `__str__` for friendly text and `__repr__` for debugging.

**Q3. How do you print to stderr, and why?**

**A.** `print("msg", file=sys.stderr)`. stdout is for normal program output (which may be piped into another program), stderr is for errors and diagnostics. Keeping them separate lets `python app.py > out.txt` save only real output while errors still show on the terminal.

**Q4. Why use `flush=True`?**

**A.** stdout is usually line-buffered on a terminal but fully buffered when redirected to a file or pipe (Docker logs, CI). Without flush, your text may appear late or be lost if the process crashes. `flush=True` forces the buffer out immediately. Useful for progress bars and containers. `python -u` or `PYTHONUNBUFFERED=1` does it globally.

**Q5. print() vs logging, which one in production?**

**A.** `logging`. It has levels (DEBUG/INFO/ERROR), timestamps, handlers (file, JSON, cloud), and can be turned on or off by config without changing code. `print()` has no levels and is harder to filter. Use `print()` for scripts and quick debugging only.

**Q. Tricky interview question**

```python
print("a", "b", sep="")
print("c", end="")
print("d")
print(print("x"))
print(1, 2, 3, sep="\n", end="!\n")
```

**A.**

```
ab
cd
x
None
1
2
3!
```
Line 1: empty separator joins "a" and "b" as `ab`. Line 2 prints `c` with no newline, so Line 3 continues on the same line: `cd`. Line 4: the inner `print("x")` runs first, prints `x`, and returns `None`; the outer print then prints `None`. Line 5: `sep="\n"` puts each number on its own line and `end="!\n"` adds `!` after the last one.

## [023. input() Function](../../python-notes/01-basics/023-input-function.md)

**Q1. What type does input() return?**

**A.** Always `str`, even for digits. Python never guesses the type. Use `int()`, `float()` or a parser to convert. In Python 2, `raw_input()` did this and `input()` evaluated the text; Python 3 removed that dangerous behaviour.

**Q2. How do you read multiple integers from one line?**

**A.** `nums = list(map(int, input().split()))` or `[int(x) for x in input().split()]`. `split()` with no argument splits on any whitespace and ignores extra spaces. For very large inputs in competitive programming, `sys.stdin.readline` is faster than `input()`.

**Q3. What exceptions can input() raise?**

**A.** `EOFError` when no more data is available (Ctrl+D, closed pipe) and `KeyboardInterrupt` on Ctrl+C. The conversion afterwards (`int(...)`) can raise `ValueError`. A robust script handles all three.

**Q4. Why is eval(input()) dangerous?**

**A.** `eval` executes arbitrary Python code, so a user can run anything: delete files, read secrets. Never use `eval` or `exec` on untrusted data. Use `int()`, `float()`, `json.loads()` or `ast.literal_eval()` for safe parsing.

**Q5. How do you make code that uses input() testable?**

**A.** Do not call `input()` deep inside logic. Pass the reader function as a parameter (dependency injection), as in the `ask(..., reader=input)` example, or use `unittest.mock.patch("builtins.input", side_effect=[...])` in tests. Separating "get text" from "process text" makes the logic easy to test.

**Q. Tricky interview question**

```python
# Assume the user types: 5 and then 3
a = input()
b = input()
print(a + b)
print(a * 2)
print(max(a, b))
print(a < "10")
```

**A.**

```
53
55
5
False
```
Both values are strings. `a + b` is concatenation `"53"`. `a * 2` repeats the text `"55"`. `max("5", "3")` compares characters alphabetically, so `"5"`. `"5" < "10"` is `False` because string comparison is character by character: `"5"` vs `"1"`, and `"5"` is bigger. With real ints, `5 < 10` would be `True`. This is the classic bug when input is not converted.

## [024. Comments + Docstrings](../../python-notes/01-basics/024-comments-docstrings.md)

**Q1. How do you write a multi-line comment in Python?**

**A.** Python has no block comment syntax. Use a `#` on every line (editors toggle this with Ctrl+/). A bare triple-quoted string is sometimes used, but it is really an unused string expression, not a comment, and it wastes a little memory in some cases. Use it only as a real docstring.

**Q2. What is the difference between a comment and a docstring?**

**A.** A comment is removed by the tokenizer and never exists at runtime. A docstring is a real string object stored in `__doc__`, accessible with `help()`, `inspect.getdoc()`, and used by tools (Sphinx, pytest `--doctest-modules`, FastAPI). Comments explain *why* for maintainers; docstrings explain *what/how to use* for callers.

**Q3. What are common docstring styles?**

**A.** Google style (`Args:`, `Returns:`, `Raises:`), NumPy style (underlined sections), and reStructuredText/Sphinx style (`:param x:`). Pick one per project. PEP 257 defines the basic conventions: triple double quotes, one-line summary, blank line, then details.

**Q4. What is a doctest?**

**A.** Examples written as `>>> code` followed by expected output inside a docstring. `python -m doctest file.py` or `doctest.testmod()` runs them and compares output. It keeps documentation honest because broken examples fail. It is good for simple pure functions, but not a replacement for pytest.

**Q5. Why are type hints considered better than comments for types?**

**A.** A comment like `# x is int` can silently go stale. A type hint `x: int` is part of the code, checked by mypy/pyright, read by IDEs and used by FastAPI/Pydantic for validation. Use docstrings for meaning, hints for types. Do not repeat types in both unless your style guide asks for it.

**Q. Tricky interview question**

```python
def a():
    "first"
    "second"

def b():
    x = 1
    "not doc"

class C:
    '''class doc'''

print(a.__doc__)
print(b.__doc__)
print(C.__doc__)
print(len((lambda: 1).__doc__ or ""))
```

**A.**

```
first
None
class doc
0
```
Only the **first** string statement is the docstring, so `a.__doc__` is `"first"` (`"second"` is ignored). In `b`, the string comes after `x = 1`, so it is not a docstring: `None`. Class docstring works the same. Lambdas cannot contain statements, so they have no docstring (`None`), and `None or ""` gives an empty string of length 0. Also remember: `python -OO` strips docstrings completely, so never put required logic in `__doc__`.

## [025. Python Indentation Rules](../../python-notes/01-basics/025-python-indentation-rules.md)

**Q1. How many spaces should you use, and why not tabs?**

**A.** PEP 8 says 4 spaces per level. Python 3 does not allow mixing tabs and spaces inconsistently (raises `TabError`) because the visual width of a tab differs between editors. Spaces look identical everywhere. Configure your editor to insert spaces when pressing Tab.

**Q2. What are IndentationError and TabError?**

**A.** `IndentationError` (subclass of `SyntaxError`) means the indentation is wrong: unexpected indent, expected an indented block, or unindent does not match any outer level. `TabError` (subclass of `IndentationError`) means tabs and spaces are mixed in an inconsistent way. Both are detected at compile time, before any code runs.

**Q3. Can a block be written on one line?**

**A.** Yes: `if x: print(1)` or `for i in range(3): print(i)`. But compound statements cannot be chained like that (`if x: for ...` is invalid), and PEP 8 discourages it. Use proper blocks for anything beyond trivial code.

**Q4. How does Python handle indentation inside parentheses, brackets, and braces?**

**A.** Inside `()`, `[]`, `{}` newlines do not end the statement and indentation does not matter to the interpreter (implicit line joining). So you can align arguments in any style. A backslash `\` also continues a line, but brackets are preferred.

**Q5. Why is `pass` needed?**

**A.** Because a block cannot be empty. `pass` is a no-op statement that satisfies the grammar. Use it for stubs, abstract-ish methods or empty `except` (but empty `except` hides errors, avoid). `...` (Ellipsis) and a docstring also work as placeholders.

**Q. Tricky interview question**

```python
for i in range(3):
    if i == 1:
        continue
    print(i)
else:
    print("loop finished")

x = 5
if x > 3:
    print("A")
    if x > 10:
        print("B")
else:
    print("C")
```

**A.**

```
0
2
loop finished
A
```
The `for ... else` `else` is aligned with `for`, so it belongs to the loop (runs when the loop ends without `break`): `continue` is not `break`, so it runs. In the second part, `else:` is aligned with the *outer* `if x > 3`, so it belongs to it (not to `if x > 10`). `x` is 5: prints `A`; inner `if` is false; outer `else` is skipped. If you indented `else` four more spaces, it would attach to `if x > 10` and print `C`. Alignment alone decides which `if` an `else` belongs to.

## [026. Operators — Complete Guide](../../python-notes/01-basics/026-operators-complete-guide.md)

**Q1. What is the difference between `==` and `is`?**

**A.** `==` compares values (calls `__eq__`). `is` compares identity: do both names point to the exact same object (`id(a) == id(b)`). Use `is` only for singletons: `None`, `True`, `False`. Small ints and some strings are cached, so `is` may appear to work, but this is an implementation detail.

**Q2. What does `and` / `or` return in Python?**

**A.** They return one of the operands, not necessarily a bool. `a and b` returns `a` if `a` is falsy, else `b`. `a or b` returns `a` if `a` is truthy, else `b`. This enables patterns like `name = user_input or "guest"`. They also short-circuit: the right side is not evaluated if the left decides the result.

**Q3. What is operator overloading?**

**A.** Defining magic methods (`__add__`, `__eq__`, `__lt__`, `__getitem__`, `__contains__`) in a class so operators work on its objects. NumPy arrays, `pathlib.Path` (`/` joins paths), `datetime` subtraction and SQLAlchemy columns all use it. Return `NotImplemented` (not raise) when the other type is unsupported, so Python can try the reflected method.

**Q4. What is the walrus operator `:=`?**

**A.** Assignment expression (Python 3.8+): assigns and returns a value inside an expression, e.g. `if (n := len(items)) > 10:` or `while chunk := f.read(1024):`. It avoids computing twice. Do not overuse it; clarity first.

**Q5. What is the order of precedence (high to low)?**

**A.** `()` > `**` > unary `+ - ~` > `* / // % @` > `+ -` > `<< >>` > `&` > `^` > `|` > comparisons, `in`, `is` > `not` > `and` > `or` > ternary `if-else` > `:=` / lambda. When unsure, use parentheses; readers will thank you.

**Q. Tricky interview question**

```python
print(2 ** 3 ** 2)
print(-3 ** 2)
print(10 - 2 - 3)
print(1 < 2 == 2)
print(0 or [] or "hi")
print(3 and 0 and 5)
print(not None + 1 if False else 7)
```

**A.**

```
512
-9
5
True
hi
0
7
```
`**` is **right-associative**: `3 ** 2 = 9`, then `2 ** 9 = 512`. `-3 ** 2` is `-(3 ** 2) = -9` because `**` binds tighter than unary minus. `-` is left-associative: `(10 - 2) - 3 = 5`. `1 < 2 == 2` is chained: `(1 < 2) and (2 == 2)` = `True`. `or` returns the first truthy operand (`"hi"`); `and` returns the first falsy operand (`0`). Last line: the conditional expression is false, so `7` is returned, and `not None + 1` is never evaluated (it would have raised `TypeError`).

## [027. Arithmetic Operators](../../python-notes/01-basics/027-arithmetic-operators.md)

**Q1. What is the difference between `/` and `//`?**

**A.** `/` is true division and always returns a float (`7 / 2 = 3.5`, `4 / 2 = 2.0`). `//` is floor division: it divides and rounds down to the nearest integer toward negative infinity (`7 // 2 = 3`, `-7 // 2 = -4`). With floats, `//` returns a float (`7.0 // 2 = 3.0`).

**Q2. How does `%` work with negative numbers?**

**A.** Python guarantees `a == (a // b) * b + a % b`, and the result of `%` has the same sign as the divisor `b`. So `-7 % 3 = 2` (because `-7 = -3*3 + 2`). In C/JS the sign follows the dividend (`-7 % 3 = -1`). Python's rule is useful for circular indexes: `(i - 1) % n` is always in `0..n-1`.

**Q3. Why does `0.1 + 0.2 != 0.3`, and how do you fix it?**

**A.** Floats are binary (IEEE-754) and cannot store 0.1 exactly, so tiny errors accumulate. Compare with `math.isclose(a, b)`, or use `decimal.Decimal` (built from strings) for money, or store integer paise. Never use `==` on floats from calculations.

**Q4. Does Python integer overflow?**

**A.** No. `int` has arbitrary precision limited only by memory, so `2 ** 1000` works. This is why Python is good for cryptography and big-number maths. The cost: big ints are slower than fixed-size C ints. NumPy ints, in contrast, are fixed-size and can overflow.

**Q5. What does `**` do with `pow(a, b, mod)`?**

**A.** `pow(a, b, mod)` computes `(a ** b) % mod` efficiently using modular exponentiation without building the huge number. It is used in cryptography and competitive programming, e.g. `pow(2, 10**9, 10**9 + 7)`. Also `pow(a, -1, mod)` gives the modular inverse (Python 3.8+).

**Q. Tricky interview question**

```python
print(7 // 2, -7 // 2, 7 // -2, -7 // -2)
print(7 % 3, -7 % 3, 7 % -3, -7 % -3)
print(round(2.5), round(3.5), round(-2.5))
print(5 / 2 * 2, 5 // 2 * 2)
print(2 ** -1, (-8) ** (1 / 3))
```

**A.**

```
3 -4 -4 3
1 2 -2 -1
2 4 -2
5.0 4
0.5 (1.0000000000000002+1.7320508075688772j)
```
`//` floors toward negative infinity, so `-7 // 2 = -4` and `7 // -2 = -4`. `%` takes the sign of the divisor: `-7 % 3 = 2`, `7 % -3 = -2`. `round()` uses banker's rounding (half to even): `2.5 -> 2`, `3.5 -> 4`, `-2.5 -> -2`. `5 / 2 * 2` is `2.5 * 2 = 5.0` (float), while `5 // 2 * 2` is `2 * 2 = 4`. A negative exponent gives a float (`0.5`), and a negative number to a fractional power returns a **complex** number in Python 3, not an error.

## [028. Comparison Operators](../../python-notes/01-basics/028-comparison-operators.md)

**Q1. What is the difference between `==` and `is`?**

**A.** `==` asks "do these have equal value?" (calls `__eq__`). `is` asks "are these the same object?" (same `id`). `[1] == [1]` is `True`, `[1] is [1]` is `False`. Use `is` for `None`, `True`, `False` only.

**Q2. How does chained comparison work, and what is its benefit?**

**A.** `a < b < c` is translated to `a < b and b < c`, with `b` evaluated only once and short-circuiting if the first part is false. It reads like maths, avoids repeating variables, and avoids bugs from nested expressions. It also works with mixed operators: `a == b != c`.

**Q3. How are strings and sequences compared?**

**A.** Lexicographically, element by element: the first differing element decides. Strings use Unicode code points (so `"Z" < "a"`). For case-insensitive comparison use `.casefold()`. For human-friendly sorting (accents, locale) use `locale` or `icu`. A shorter sequence that is a prefix of a longer one is smaller.

**Q4. What happens when you compare incompatible types?**

**A.** `==` and `!=` never raise: they return `False`/`True` for different types (`"5" == 5` is `False`). Ordering (`<`, `>`, `<=`, `>=`) raises `TypeError` in Python 3 (Python 2 allowed it, which hid bugs). Numbers (`int`, `float`, `Decimal`, `Fraction`, `bool`) are mutually comparable.

**Q5. How do you make your own class comparable?**

**A.** Implement `__eq__` and `__lt__` (return `NotImplemented` for unknown types), then use `@functools.total_ordering` to generate `<=`, `>`, `>=`. With `@dataclass(order=True)` all of this is generated from the fields in order. If you define `__eq__`, also define `__hash__` (or set it to `None`) because defining `__eq__` alone makes the class unhashable.

**Q. Tricky interview question**

```python
print(1 < 2 < 3, 3 > 2 > 2, 1 == 1 < 2)
print((1 < 2) < 3)
print(True == 1, True + True, True > False)
print("a" < "B", "a" < "b")
print([1, 2, 3] == (1, 2, 3))
print((1, 2) < (1, 2, 0))
print(float("nan") in [float("nan")])
n = float("nan")
print(n in [n])
```

**A.**

```
True False True
True
True 2 True
False True
False
True
False
True
```
`1 == 1 < 2` chains as `(1 == 1) and (1 < 2)`. `True` is the integer 1, so `True == 1` and `True + True = 2`. `"a" < "B"` is `False` because lowercase `a` (97) is greater than uppercase `B` (66). A list never equals a tuple. For tuples, a shorter sequence that is a prefix is smaller, so `(1, 2) < (1, 2, 0)`. The last two lines show NaN: `x in list` first checks identity (`is`) and then `==`; two separate NaN objects fail both checks, but the *same* object `n` passes the identity check.

## [029. Logical Operators (and, or, not)](../../python-notes/01-basics/029-logical-operators.md)

**Q1. What does `and` / `or` return in Python?**

**A.** One of the operands, not necessarily a bool. `a and b` returns `a` if `a` is falsy, otherwise `b`. `a or b` returns `a` if truthy, otherwise `b`. `not` is the only logical operator that always returns a real `bool`. Wrap with `bool(...)` when you need a strict bool (for example in an API response).

**Q2. What is short-circuit evaluation and why does it matter?**

**A.** Python stops evaluating as soon as the result is known: `False and X` never evaluates `X`, and `True or X` never evaluates `X`. It prevents errors (`user and user.name`), saves time (put cheap checks first), and can hide side effects (functions on the right may never run). `any()` and `all()` also short-circuit.

**Q3. What values are falsy in Python?**

**A.** `False`, `None`, numeric zero (`0`, `0.0`, `0j`, `Decimal(0)`), empty containers (`""`, `[]`, `()`, `{}`, `set()`, `range(0)`), and objects whose `__bool__` returns `False` or `__len__` returns `0`. Everything else is truthy. Remember `"0"` and `"False"` (non-empty strings) are truthy.

**Q4. Why can't you overload `and` / `or` like `+`?**

**A.** Because they must short-circuit, which requires special evaluation order. Python cannot call a method with an unevaluated right side. That's why NumPy, pandas and SQLAlchemy use `&`, `|`, `~` instead, and why you need brackets: `(df.age > 18) & (df.city == "Delhi")`.

**Q5. How would you write `a if cond else b` using `and`/`or`, and why shouldn't you?**

**A.** Old style: `cond and a or b`. It fails when `a` is falsy (returns `b` even if `cond` is true). Use the conditional expression `a if cond else b` instead; it is correct for all values.

**Q. Tricky interview question**

```python
print(1 and 2 or 3)
print(0 and 2 or 3)
print(1 and 0 or 3)
print(not 0 == 0)
print(None or [] or {} or "end")
print([] and 5)
print("a" and "b" and "c")
x = []
y = x or [1]
print(y is x)
```

**A.**

```
2
3
3
False
end
[]
c
False
```
`1 and 2` gives `2` (both truthy, last one), then `2 or 3` gives `2`. `0 and 2` gives `0` (first falsy), then `0 or 3` gives `3`. `1 and 0` gives `0`, `0 or 3` gives `3` (this is the old "and-or ternary" trap: if the middle value is falsy, you get the else value). `not 0 == 0` is `not (0 == 0)`, which is `False`. `None or [] or {} or "end"` skips all falsy values and returns `"end"`. `[] and 5` stops at the empty list and returns `[]`. `"a" and "b" and "c"` returns the last: `"c"`. `x or [1]` returns a **new** list because `x` is empty (falsy), so `y is x` is `False`.

## [030. Bitwise Operators](../../python-notes/01-basics/030-bitwise-operators.md)

**Q1. What is the difference between `&` and `and`?**

**A.** `&` is bitwise: operates on every bit of integers (or elementwise on arrays/sets). `and` is logical: uses truthiness, short-circuits, and returns an operand. `5 & 3 = 1` but `5 and 3 = 3`. For booleans both give the right answer, but `&` does not short-circuit and has higher precedence than comparisons, so brackets are required.

**Q2. How do you check, set, clear and toggle the nth bit?**

**A.** Check: `(x >> n) & 1` or `x & (1 << n)`. Set: `x | (1 << n)`. Clear: `x & ~(1 << n)`. Toggle: `x ^ (1 << n)`. These four are the core bit-manipulation toolkit and the basis for flags, bitmasks and many interview problems.

**Q3. How do you find the single non-repeating number in a list where all others appear twice?**

**A.** XOR everything. `x ^ x = 0` and `x ^ 0 = x`, and XOR is commutative, so pairs cancel and the unique number remains. O(n) time, O(1) space. Example: `reduce(xor, [4, 1, 2, 1, 2]) == 4`.

**Q4. How does `~x` work for Python ints and why is `~5 == -6`?**

**A.** Python ints behave as infinite two's complement numbers, so inverting all bits of `x` gives `-x - 1`. To see a fixed-width result, mask it: `~5 & 0xFF == 250`. This differs from C where `~5` on an unsigned byte gives 250 directly.

**Q5. When should you use `IntFlag` instead of raw integers?**

**A.** When you represent permissions or options as combinable bits. `IntFlag` gives names, readable `repr`, safe combination with `|`, and behaves like an int for storage in a DB column or JWT. Use plain `Enum` if values are exclusive (only one at a time). Use `Flag` if you do not need int compatibility.

**Q. Tricky interview question**

```python
print(5 & 3 | 4)
print(1 << 2 + 1)
print(~0, ~-1)
print(-7 >> 1, 7 >> 1)
print(6 ^ 6, 6 ^ 0)
print(True & False | True)
print({1, 2} | {2, 3}, {1, 2} & {2, 3}, {1, 2} ^ {2, 3})
```

**A.**

```
5
8
-1 0
-4 3
0 6
True
{1, 2, 3} {2} {1, 3}
```
Precedence: `&` is higher than `|`, so `5 & 3 | 4` is `(5 & 3) | 4 = 1 | 4 = 5`. Shift is *lower* than `+`, so `1 << 2 + 1` is `1 << 3 = 8`. `~0 = -1` and `~-1 = 0`. `>>` is an arithmetic (floor) shift: `-7 >> 1` is `floor(-3.5) = -4`. `x ^ x` is always 0 and `x ^ 0` is `x`. On `bool`, `&` and `|` return `bool`. For sets the same symbols mean intersection, union and symmetric difference.

## [031. Assignment Operators](../../python-notes/01-basics/031-assignment-operators.md)

**Q1. What is the difference between `a = a + b` and `a += b`?**

**A.** For immutable types (int, str, tuple) they are equivalent: a new object is created. For mutable types, `+=` calls `__iadd__` and modifies the object **in place**, so other references to it see the change, while `a = a + b` creates a new object and rebinds only `a`. With lists this is why `a += [x]` can differ from `a = a + [x]`.

**Q2. What is the walrus operator and when should you use it?**

**A.** `:=` assigns a value to a name and returns that value in the same expression (PEP 572, Python 3.8). Good uses: `while chunk := f.read(n)`, `if (m := regex.match(s))`, and comprehension filters that need a computed value twice. Avoid it when it makes code harder to read, and it cannot be used for simple top-level statements without brackets (`x := 5` alone is a SyntaxError).

**Q3. How does tuple unpacking `a, b = b, a` work without a temp variable?**

**A.** The right side `(b, a)` is evaluated first into a tuple holding the old values (CPython optimizes this to a stack rotation), then the names are assigned from it left to right. So no value is lost. It also works for lists, strings, and any iterable, with `*` capturing the rest.

**Q4. What happens with `a = b = []`?**

**A.** Python evaluates `[]` once and binds both names to that **single** object. Mutating through one name is visible through the other. It is fine for immutable values (`a = b = 0`), but dangerous for lists, dicts and sets. Same trap: `[[0]*3]*3` repeats one inner list three times.

**Q5. Why does `count += 1` inside a function raise `UnboundLocalError` for a global variable?**

**A.** Any assignment (including augmented) inside a function makes that name **local** for the whole function, so reading it before assigning fails. Fix: declare `global count` (or `nonlocal` in nested functions), or better, avoid global state: pass values in, return values out, or use a class.

**Q. Tricky interview question**

```python
a = [1, 2]
b = a
b += [3]
print(a)

x = (1, 2)
y = x
y += (3,)
print(x)

i = 0
lst = [10, 20, 30]
i, lst[i] = 2, 99
print(i, lst)
```

**A.**

```
[1, 2, 3]
(1, 2)
2 [10, 20, 99]
```
`b += [3]` calls `list.__iadd__`, which extends the **same** list, so `a` sees the change. Tuples are immutable: `y += (3,)` builds a new tuple and rebinds `y`; `x` keeps `(1, 2)`. In the last case, targets are assigned **left to right** *after* the right side is evaluated: first `i = 2`, then `lst[i]` uses the **new** `i` (2), so `lst[2] = 99`, not `lst[0]`. Remember the rule: "evaluate the right side, then assign targets left to right".

## [032. Identity Operators (is, is not)](../../python-notes/01-basics/032-identity-operators.md)

**Q1. Difference between `==` and `is`?**

**A.** `==` compares values by calling `__eq__`. `is` compares object identity (`id(a) == id(b)`). Use `==` for values, `is` for singletons.

**Q2. Why `is None` instead of `== None`?**

**A.** `None` is a singleton, so identity is exact and fast. `__eq__` can be overridden to return True for None, giving wrong results. PEP 8 mandates `is None`.

**Q3. Can `is` be overloaded?**

**A.** No. There is no `__is__` method. That is why it is trusted for sentinel checks.

**Q4. Why does `256 is 256` give True but `1000 is 1000` may not?**

**A.** CPython pre-creates small ints from -5 to 256 and reuses them. Larger ints are created fresh (unless the compiler merges constants). It is an implementation detail.

**Q5. What is a sentinel object?**

**A.** A unique object like `MISSING = object()` used to mean "no value given", distinct from `None`. Checked with `is`. Used in `dataclasses.MISSING`, `functools`, caches.

**Q. Tricky interview question**

```python
a = "hello"
b = "hello"
print(a is b)

c = "hello world!"
d = "hello world!"
print(c is d)

e = 257
f = 257
print(e is f)
```

**A.** Results depend on context. String literals that look like identifiers ("hello") are interned, so `True`. In a single script/module, the compiler also often merges identical constants, so even `c is d` and `e is f` can print `True` when run as a file but `False` in the interactive REPL. Lesson: never rely on `is` for strings/ints; it is an implementation detail. Use `==`.

## [033. Membership Operators (in, not in)](../../python-notes/01-basics/033-membership-operators.md)

**Q1. What does `in` check on a dictionary?**

**A.** Keys only. Use `.values()` or `.items()` for values or pairs.

**Q2. Time complexity of `in` for list, set, dict?**

**A.** list/tuple/str: O(n). set/dict: O(1) average (hash), O(n) worst case with many collisions. range: O(1) for ints.

**Q3. How does `in` work on a custom class?**

**A.** Python calls `__contains__`. If missing, it falls back to `__iter__`, then to `__getitem__` with indexes 0, 1, 2... until IndexError.

**Q4. Is `"" in "abc"` True?**

**A.** Yes. The empty string is a substring of every string.

**Q5. Why does `x in [1, 2, float("nan")]` fail for NaN?**

**A.** `in` checks identity first, then equality. NaN != NaN, but `nan in [nan]` is True if it is the same object. A fresh `float("nan")` is a different object, so it returns False. Edge case worth knowing.

**Q. Tricky interview question**

```python
print("a" in "abc" in "xabcx")
```

**A.** Comparison operators chain! `in` is a comparison operator, so this is `("a" in "abc") and ("abc" in "xabcx")`, which is `True and True`, so `True`. It is NOT `("a" in "abc") in "xabcx"` (that would raise TypeError: `True` is not a string). Same chaining applies to `is`, `<`, `==`.

## [034. Operator Precedence](../../python-notes/01-basics/034-operator-precedence.md)

**Q1. What is the result of `-3 ** 2`?**

**A.** `-9`. `**` binds tighter than unary minus, so it is `-(3 ** 2)`.

**Q2. Is `**` left or right associative?**

**A.** Right. `2 ** 3 ** 2` = `2 ** 9` = 512. Most other binary operators are left-associative.

**Q3. Order of `not`, `and`, `or`?**

**A.** `not` first, then `and`, then `or`. Like NOT, AND, OR in logic.

**Q4. What does `a < b < c` mean?**

**A.** `a < b and b < c`, with `b` evaluated only once. Works with any comparison operators, including `in` and `is`.

**Q5. Best practice for complex expressions?**

**A.** Use parentheses or split into named variables. Readability beats memorising the table. Linters (ruff, flake8) warn about ambiguous mixes.

**Q. Tricky interview question**

```python
print(not 1 + 1 == 2 and 3 > 2 or 0)
```

**A.** Step by step: `1 + 1` = 2; `2 == 2` is True; `not True` is False; `False and ...` short-circuits to False; then `False or 0` returns the last operand, `0`. Printed: `0` (an int, not False!). `or` returns the last evaluated operand.

## [035. Control Flow — if/elif/else, Loops, break/continue/pass](../../python-notes/01-basics/035-control-flow.md)

**Q1. What is the difference between `break`, `continue`, and `pass`?**

**A.** `break` exits the loop entirely. `continue` skips the rest of the current iteration and goes to the next. `pass` does absolutely nothing — it's a syntactic placeholder for empty blocks that must be syntactically valid (empty function, empty class, empty if branch). Example: `if debug: pass` — valid syntax with no effect.

**Q2. What does `enumerate()` do and why prefer it over `range(len())`?**

**A.** `enumerate(iterable)` yields `(index, value)` pairs. `enumerate(fruits, start=1)` starts counting from 1. Prefer it because: (1) reads like English — "for index, item in items", (2) works with any iterable (not just things with `.len()`), (3) no chance of off-by-one errors, (4) more Pythonic (PEP 20: "Beautiful is better than ugly").

**Q3. What is a list comprehension and when should you use it?**

**A.** `[expression for item in iterable if condition]` — creates a new list in one line. Use it for simple transformations and filtering that would otherwise be a for loop with `.append()`. Don't use it for: (1) complex logic that needs multiple lines, (2) side effects (printing, modifying external state), (3) deeply nested (more than 2 levels = use a regular loop for readability).

**Q4. What does `zip()` return and how do you handle lists of different lengths?**

**A.** `zip()` returns an iterator of tuples, stopping at the shortest iterable. `zip([1,2,3], [4,5])` yields `(1,4), (2,5)` — 3 is dropped. For full iteration: `itertools.zip_longest([1,2,3], [4,5], fillvalue=0)` yields `(1,4), (2,5), (3,0)`.

**Q5. What is the walrus operator `:=` and when is it useful?**

**A.** Assignment expression (Python 3.8+) — assigns and returns a value in one step. Useful in `while` loops: `while chunk := f.read(8192): process(chunk)` instead of `chunk = f.read(8192); while chunk: process(chunk); chunk = f.read(8192)`. In comprehensions: `[y for x in data if (y := process(x)) > 0]` — avoids calling `process(x)` twice.

**Q. Tricky interview question**

```python
for i in range(3):
    print(i)
else:
    print("done")
```
What prints if we add `break` when `i == 1`?
```python
for i in range(3):
    if i == 1:
        break
    print(i)
else:
    print("done")
```

**A.** prints `0` only. The `else` block does NOT run when loop exits via `break`. `else` only runs when the loop completes normally (exhausts the iterable or condition becomes False for while).

## [036. Ternary Expression](../../python-notes/01-basics/036-ternary-expression.md)

**Q1. Syntax of Python's ternary?**

**A.** `a if condition else b`. Condition is evaluated first, then only the chosen branch.

**Q2. Is it lazy?**

**A.** Yes. Only the selected branch is evaluated, so `x if safe else 1/0` never divides when `safe` is True.

**Q3. Why not use `condition and a or b`?**

**A.** It fails when `a` is falsy (0, "", [], None) — it returns `b`. The real ternary has no such bug.

**Q4. Can ternaries be nested?**

**A.** Yes, right-associative: `a if c1 else b if c2 else c`. Keep to one level; beyond that use if/elif.

**Q5. Can you use ternary on the left side of assignment?**

**A.** No directly (`x if c else y = 5` is invalid). Use `(a if c else b).attr = 5` for attribute targets or plain if/else.

**Q. Tricky interview question**

```python
x = 5
print("big" if x > 3 else "small" + "!")
print(("big" if x > 3 else "small") + "!")
```

**A.** First prints `big` (the `+ "!"` belongs only to the else branch). Second prints `big!`. Ternary has very low precedence, so use brackets when combining with other operators.

## [037. match/case (Python 3.10+)](../../python-notes/01-basics/037-match-case.md)

**Q1. How is `match/case` different from `switch` in other languages?**

**A.** It matches **structure**, not just values: sequences, mappings, classes, nested shapes, with variable capture, OR-patterns (`|`), `as` binding, and `if` guards. There is no fall-through and no `break`. Only the first matching case runs. It is also a statement, not an expression, and it has no exhaustiveness check at runtime (type checkers like mypy/pyright can check it for enums and unions).

**Q2. What is the difference between a capture pattern and a value pattern?**

**A.** A bare name (`case x:`) always matches and binds the subject to `x` (a capture). To compare with a constant you must use a literal (`case 404`) or a **dotted name** (`case Status.OK`, `case http.HTTPStatus.OK`). So `case RED:` for a module-level constant does not compare, it captures. Wildcard `_` matches anything without binding.

**Q3. What does `case Point(x=0, y=y)` do?**

**A.** It is a class pattern: it checks `isinstance(subject, Point)` and then checks/captures the attributes. Keyword form reads attributes by name. Positional form `Point(0, y)` needs `__match_args__`, which `@dataclass` and `NamedTuple` generate automatically; for normal classes you define `__match_args__ = ("x", "y")`.

**Q4. Are strings and bytes matched by sequence patterns?**

**A.** No. `str`, `bytes` and `bytearray` are explicitly excluded from sequence patterns, so `case [a, b]` does not match `"ab"`. Match them with literal patterns or `str()`. Other sequences like list, tuple, `range` and `deque` match. Mappings match any `collections.abc.Mapping` and ignore extra keys unless you use `**rest` (to capture them) or check them in a guard.

**Q5. When should you prefer `if/elif` or a dict dispatch over `match`?**

**A.** For simple value-to-value mappings use a dict (`HANDLERS[event_type](payload)`), which is data-driven and easy to extend. For two or three boolean conditions, `if/elif` is clearer. Use `match` when branching on the *shape* of data (parsed JSON, ASTs, commands, tagged unions) and when you want to unpack pieces. Also remember `match` needs Python 3.10+; if you must support 3.8/3.9 you cannot use it.

**Q. Tricky interview question**

```python
def f(x):
    match x:
        case [a, b]:
            return f"seq {a} {b}"
        case {"k": v}:
            return f"map {v}"
        case str() as s:
            return f"str {s}"
        case 1 | 2 | 3:
            return "small"
        case True:
            return "true"
        case other:
            return f"other {other}"

print(f([1, 2]))
print(f("ab"))
print(f({"k": 9, "z": 0}))
print(f(True))
print(f(1.0))
print(f(0))
```

**A.**

```
seq 1 2
str ab
map 9
small
small
other 0
```
`[1, 2]` matches the sequence pattern. `"ab"` is a string and strings are **not** treated as sequences by `match`, so it reaches `str()`. The dict has an extra key `z`, but mapping patterns allow extras. `True == 1` and literal number patterns use `==`, so `True` hits `1 | 2 | 3` first (the later `case True` is never reached); likewise `1.0 == 1` gives `small`. `0` matches nothing earlier, and `case other` is a capture that accepts anything. A bare name capture is *irrefutable*, so it must be last.

## [038. for Loop](../../python-notes/01-basics/038-for-loop.md)

**Q1. What does `for x in obj` do internally?**

**A.** It calls `iter(obj)` to get an iterator, then repeatedly calls `next()` on it. When `StopIteration` is raised, the loop ends silently. Any object with `__iter__` (or `__getitem__` with integer indexes) can be looped over.

**Q2. What is the `for...else` clause?**

**A.** The `else` block runs when the loop finishes normally, meaning no `break` happened. It is useful for search loops: "if I did not find it, do X". If the iterable is empty, `else` still runs.

**Q3. Difference between iterable and iterator?**

**A.** An iterable can produce an iterator (has `__iter__`), e.g. list, str, dict. An iterator has `__next__` and remembers its position, and is used up once consumed. A list can be looped many times; a generator only once.

**Q4. How do you loop over a dict safely while changing it?**

**A.** Changing dict size during iteration raises `RuntimeError`. Loop over `list(d.items())` (a copy) or build a new dict with a comprehension.

**Q5. When should you prefer a comprehension to a for loop?**

**A.** When you build a new list/dict/set from a simple transform or filter. Use a normal `for` when the body has side effects, multiple statements, or needs `break`/`continue`.

**Q. Tricky interview question**

**Q**: What will this print?

```python
for i in range(3):
    pass
else:
    print("done", i)

for j in range(3):
    if j == 1:
        break
else:
    print("never printed")
print(j)
```

**A.** It prints `done 2`, then `1`. The first loop never breaks, so its `else` runs and `i` is still 2. The second loop breaks at `j == 1`, so its `else` is skipped, and `j` stays 1. The `else` of a loop means "no break happened", not "otherwise".

## [039. while Loop](../../python-notes/01-basics/039-while-loop.md)

**Q1. When do you choose `while` over `for`?**

**A.** When the number of repeats is unknown and depends on a condition: retries, polling, reading until EOF, game loops. If you are walking a known collection, use `for`.

**Q2. How do you write a do-while loop in Python?**

**A.** Python has none. Use `while True:` with the body first and a `break` at the end when the exit condition is met.

**Q3. What is the walrus operator and how does it help `while`?**

**A.** `:=` assigns a value inside an expression. `while (chunk := f.read(1024)):` reads and tests in one line, avoiding a duplicated read before and inside the loop.

**Q4. How do you prevent infinite loops in production?**

**A.** Use a max-attempt counter or deadline (`time.monotonic()`), add sleeps with backoff, handle cancellation (`KeyboardInterrupt`, `asyncio.CancelledError`), and log each iteration.

**Q5. What does `while` `else` do?**

**A.** `else` runs when the condition turns False naturally. It is skipped if the loop exits through `break` (or `return`/exception).

**Q. Tricky interview question**

**Q**: What does this print?

```python
n = 0
while n < 3:
    n += 1
    if n == 2:
        continue
    print(n)
else:
    print("else", n)
```

**A.** `1`, `3`, then `else 3`. When `n == 2`, `continue` jumps to the condition check, skipping the print. The loop ends because the condition became False (not because of `break`), so `else` runs.

## [040. break + continue + pass](../../python-notes/01-basics/040-break-continue-pass.md)

**Q1. Difference between `break`, `continue` and `pass`?**

**A.** `break` ends the loop. `continue` skips to the next iteration. `pass` is a no-op placeholder that does not change flow at all.

**Q2. How do you break out of nested loops in Python?**

**A.** There is no labeled break. Options: put the loops in a function and `return`; use a flag variable; use `for...else` with `continue`/`break`; or raise and catch a custom exception (last resort).

**Q3. Does `continue` skip the `else` of a loop?**

**A.** No. `else` only depends on whether `break` happened. `continue` just moves on to the next iteration, and `else` runs at the end if no `break` occurred.

**Q4. Why does Python need `pass`?**

**A.** Blocks are defined by indentation, and an empty block is a `SyntaxError`. `pass` (or `...`) fills it. Typical uses: empty classes, custom exceptions, stubs, abstract methods.

**Q5. What is the difference between `pass` and `continue`?**

**A.** `pass` does nothing and the code below it still runs. `continue` jumps to the next iteration, so the code below it in the body is skipped.

**Q. Tricky interview question**

**Q**: What is the output?

```python
for i in range(5):
    if i == 3:
        break
    pass
else:
    print("A")
print("B", i)

def f():
    try:
        return "try"
    finally:
        for _ in range(1):
            break
        print("finally")
print(f())
```

**A.** `B 3`, then `finally`, then `try`. The `break` skips `else`, so "A" never prints. In `f`, the `break` only affects the tiny inner loop; `finally` still runs its print, and the function returns "try".

## [041. range() Function](../../python-notes/01-basics/041-range-function.md)

**Q1. Is `range` a list or a generator in Python 3?**

**A.** Neither. It is its own immutable sequence type. It is lazy like a generator but it supports `len()`, indexing, slicing, `in`, and can be iterated many times. A generator supports none of those and is single-use.

**Q2. What is the time complexity of `x in range(n)`?**

**A.** O(1) for integers. Python checks the bounds and `(x - start) % step == 0` instead of scanning. For a list the same check is O(n).

**Q3. How do you loop backwards?**

**A.** `range(n - 1, -1, -1)` or `reversed(range(n))`. The second is easier to read.

**Q4. How do you produce float steps?**

**A.** `range` rejects floats. Use `[i * 0.1 for i in range(10)]` or `numpy.arange` / `numpy.linspace`. Beware float rounding errors.

**Q5. What happens with `range(0, 10, 0)`?**

**A.** `ValueError: range() arg 3 must not be zero`. A zero step would never move forward.

**Q. Tricky interview question**

**Q**: What is the output?

```python
r = range(3)
it = iter(r)
print(list(it), list(it))
print(list(r), list(r))
print(range(10)[3], range(10)[-1], 3 in range(10), 3.0 in range(10))
print(type(range(3)), range(3) is range(3))
```

**A.**

```
[0, 1, 2] []
[0, 1, 2] [0, 1, 2]
3 9 True True
<class 'range'> False
```
An iterator is used up after one pass, so the second `list(it)` is empty. The `range` object itself is re-iterable, creating a fresh iterator each time. `3.0 in range(10)` is `True` because the membership test falls back to comparing values (`3.0 == 3`).

## [042. enumerate()](../../python-notes/01-basics/042-enumerate.md)

**Q1. What does `enumerate` return?**

**A.** A lazy `enumerate` iterator yielding `(index, item)` tuples. It does not copy the data. You can wrap it in `list()` or `dict()`, but it can be consumed only once.

**Q2. How do you start counting at 1?**

**A.** `enumerate(items, start=1)`. The `start` only changes the counter, not which items are read, so no items are skipped.

**Q3. Why is `enumerate` better than `range(len(x))`?**

**A.** It is more readable, avoids index mistakes, and works on iterables with no `len()` or indexing (files, generators). `range(len(x))` plus `x[i]` also does an extra lookup each time.

**Q4. Can you use `enumerate` with a dict?**

**A.** Yes: `for i, (k, v) in enumerate(d.items())`. Note the parentheses for nested unpacking. Plain `enumerate(d)` gives `(index, key)`.

**Q5. How do you get both index and values from two lists?**

**A.** `for i, (a, b) in enumerate(zip(list_a, list_b))`. `zip` pairs the values; `enumerate` adds the index.

**Q. Tricky interview question**

**Q**: What is the output?

```python
items = ["a", "b", "c"]
for i, x in enumerate(items):
    if x == "a":
        items.append("d")
    if i > 5:
        break
print(items)

print(list(enumerate("ab", start=-1)))
```

**A.**

```
['a', 'b', 'c', 'd']
[(-1, 'a'), (0, 'b')]
```
`enumerate` is lazy and reads the live list, so the appended "d" is visited too (but only one "d" is added, since only "a" triggers the append). `start` can be any integer, including negative.

## [043. zip()](../../python-notes/01-basics/043-zip.md)

**Q1. What happens when the iterables have different lengths?**

**A.** `zip` stops at the shortest and ignores the rest. Use `strict=True` (3.10+) to raise `ValueError`, or `itertools.zip_longest` to pad with a `fillvalue`.

**Q2. How do you "unzip"?**

**A.** `a, b = zip(*pairs)`. The `*` unpacks the list of pairs into separate arguments; `zip` then regroups them by position. The results are tuples.

**Q3. Is `zip` returning a list?**

**A.** No. Since Python 3 it returns a lazy, single-use iterator. Wrap with `list()` to materialise. Python 2 returned a list.

**Q4. How can you build a dict from two lists?**

**A.** `dict(zip(keys, values))`. If keys repeat, later values overwrite earlier ones.

**Q5. How do you compare each item with the next one?**

**A.** `zip(items, items[1:])` yields `(items[0], items[1])`, `(items[1], items[2])`, ... Or `itertools.pairwise(items)` in Python 3.10+.

**Q. Tricky interview question**

**Q**: What does this print?

```python
a = iter([1, 2, 3])
b = iter("ab")
print(list(zip(a, b)))
print(next(a))
```

**A.** It prints `[(1, 'a'), (2, 'b')]` and then `next(a)` raises `StopIteration`. In round 3, zip pulled `3` from `a` first, then found `b` exhausted and stopped. The `3` was already consumed and is lost, so `a` is empty. Lesson: with iterators the argument order matters; put the shortest first, or use `strict=True`.

## [044. Functions — Complete Guide](../../python-notes/01-basics/044-functions.md)

**Q1. What is the difference between arguments and parameters?**

**A.** Parameters are the names in the function definition: `def greet(name, age)` — `name` and `age` are parameters. Arguments are the actual values passed when calling: `greet("Priya", 25)` — `"Priya"` and `25` are arguments. Informal usage often conflates them, but technically: parameters define, arguments supply.

**Q2. What are keyword-only parameters and how do you define them?**

**A.** Parameters after `*` in the signature must be passed as keyword arguments — can't use positional. `def func(a, b, *, name, age):` — `name` and `age` are keyword-only. Use when: function has many optional params and you want to force explicit naming for clarity. Also prevents accidentally passing wrong values due to positional confusion.

**Q3. What is the difference between `*args` and `**kwargs`?**

**A.** `*args` collects extra positional arguments into a tuple. `**kwargs` collects extra keyword arguments into a dict. Both are conventions — you could name them anything (`*numbers`, `**options`). Order: `def func(a, b, *args, kw_only, **kwargs)`. Use `*args` when function should accept variable number of values; `**kwargs` when accepting variable keyword config options.

**Q4. Can a Python function return multiple values?**

**A.** Python functions can return a tuple of values — looks like multiple returns. `return a, b, c` is really `return (a, b, c)`. Unpack with `x, y, z = func()`. This is different from JavaScript which needs `return [a, b]` or `return {a, b}`. Python's tuple packing/unpacking makes multiple returns feel natural.

**Q5. What is a first-class function?**

**A.** Functions are first-class when they can be: (1) stored in variables, (2) passed as arguments to other functions, (3) returned from other functions, (4) stored in data structures. Python supports all four — this is what enables decorators (functions that take and return functions), `map/filter` (take functions as args), and callback patterns. JavaScript also has first-class functions; Java and C do not by default.

**Q. Tricky interview question**

```python
funcs = []
for i in range(3):
    funcs.append(lambda: i)

print([f() for f in funcs])
```

**A.** `[2, 2, 2]` — all three lambdas capture the variable `i` by reference, not value. When the lambdas are called, `i` is 2 (loop's final value). Fix: `lambda i=i: i` — captures current value as default argument.

## [045. *args + **kwargs](../../python-notes/01-basics/045-args-kwargs.md)

**Q1. What are `*args` and `**kwargs`?**

**A.** `*args` gathers extra positional arguments into a tuple; `**kwargs` gathers extra keyword arguments into a dict. The star syntax matters, the names are convention.

**Q2. What is the order of parameters in a function definition?**

**A.** Positional/normal parameters, then defaults, then `*args`, then keyword-only parameters, then `**kwargs`. (Positional-only `/` comes before the normal ones.)

**Q3. What does `*` mean in a function call versus a definition?**

**A.** In a definition it packs (collects) values. In a call it unpacks (spreads) an iterable into separate positional arguments. `**` does the same for dicts and keyword arguments.

**Q4. Why use `functools.wraps` in decorators?**

**A.** Without it the wrapper replaces the function's `__name__`, docstring and signature. Frameworks like FastAPI read the signature to build dependencies and docs, so it would break.

**Q5. When should you avoid `**kwargs`?**

**A.** In public APIs. It hides valid parameter names, kills IDE autocomplete and type checking, and silently swallows typos. Prefer explicit parameters; use `**kwargs` for forwarding and extension points.

**Q. Tricky interview question**

**Q**: What is the output?

```python
def f(*args, **kwargs):
    return args, kwargs

print(f(1, 2, a=3))
print(f(*"ab", **{"x": 1}))
print(f([1, 2]), f(*[1, 2]))

d1 = {"a": 1, "b": 2}
d2 = {"b": 3}
try:
    f(**d1, **d2)
except TypeError as e:
    print("TypeError:", e)
```

**A.**

```
((1, 2), {'a': 3})
(('a', 'b'), {'x': 1})
(([1, 2],), {}) ((1, 2), {})
TypeError: __main__.f() got multiple values for keyword argument 'b'
```
`f([1, 2])` passes ONE list argument (so `args` has one element); `f(*[1, 2])` spreads it into two. Duplicate keys when unpacking two dicts in a call raise `TypeError`, whereas merging with `{**d1, **d2}` just lets the later one win.

## [046. Default Parameters](../../python-notes/01-basics/046-default-parameters.md)

**Q1. Why is a mutable default argument dangerous?**

**A.** Defaults are created once when `def` runs and stored in `func.__defaults__`. A list or dict default is the same object on every call, so changes in one call leak into the next. Use `None` and create the object inside.

**Q2. When are default values evaluated?**

**A.** At function definition time, once. That is why `time.time()` or `datetime.now()` as a default stays frozen. Use `None` and compute inside the function.

**Q3. How do you give a dataclass a mutable default?**

**A.** `field(default_factory=list)`. A plain `= []` raises `ValueError` in dataclasses; Pydantic copies mutable defaults for you but `default_factory` is still the clear way.

**Q4. Is it fine to use immutable defaults like numbers, strings, tuples, `None`?**

**A.** Yes. They cannot be modified in place, so sharing them is harmless.

**Q5. How can you tell if the caller passed `None` explicitly or nothing at all?**

**A.** Use a private sentinel: `_MISSING = object()` as the default and compare with `is`. That distinguishes "not passed" from "passed None".

**Q. Tricky interview question**

**Q**: What is the output?

```python
def f(n, acc=[]):
    acc.append(n)
    return len(acc)

print(f(1), f(2), f(3, []), f(4))
```

**A.** `1 2 1 3`. The first, second and fourth calls share the default list, which grows: sizes 1, 2, then 3. The third call passes its own fresh list, so its length is 1 and the shared list is untouched. Arguments are evaluated left to right, so the order of the prints matches.

## [047. Keyword Arguments](../../python-notes/01-basics/047-keyword-arguments.md)

**Q1. What is the difference between an argument and a parameter?**

**A.** A parameter is the name in the function definition (`def f(x)`). An argument is the value you pass in the call (`f(5)`). Keyword arguments are arguments passed as `name=value`.

**Q2. Why prefer keyword arguments for booleans and optional values?**

**A.** `send(msg, True, False)` is unreadable; `send(msg, urgent=True, retry=False)` documents itself and survives reordering of parameters. Many style guides make such parameters keyword-only.

**Q3. What happens if you pass a keyword the function does not define?**

**A.** `TypeError: got an unexpected keyword argument`, unless the function accepts `**kwargs`, in which case it is collected in the dict.

**Q4. How do you force callers to use keywords?**

**A.** Put a bare `*` in the parameter list: `def f(a, *, b, c=1)`. Everything after the star is keyword-only (next topics 048/049 cover this).

**Q5. How does FastAPI use keyword arguments?**

**A.** It inspects your function signature and matches request path, query, header and body data to parameters by NAME and type annotation, using defaults to decide what is optional.

**Q. Tricky interview question**

**Q**: What is the output?

```python
def f(a, b=2, *args, c=3, **kw):
    return a, b, args, c, kw

print(f(1))
print(f(1, 2, 3, 4, c=5, d=6))
print(f(b=9, a=8))
print(f(1, 2, 3, b=4))
```

**A.** The last line fails. The outputs are:
```
(1, 2, (), 3, {})
(1, 2, (3, 4), 5, {'d': 6})
(8, 9, (), 3, {})
TypeError: f() got multiple values for argument 'b'
```
In the last call, `1, 2, 3` fill `a`, `b` and then `args=(3,)`; `b=4` assigns `b` again, so Python raises TypeError. Anything after `*args` (like `c`) can only be given by keyword.

## [048. Positional Only Parameters](../../python-notes/01-basics/048-positional-only-parameters.md)

**Q1. What does `/` mean in a function signature?**

**A.** Parameters before `/` are positional-only. They cannot be passed by keyword. Added in Python 3.8 (PEP 570). It is the mirror of `*`, which marks keyword-only parameters.

**Q2. Why would a library author use positional-only parameters?**

**A.** To keep parameter names out of the public API. They can rename or reorder internals later without breaking users, and avoid name collisions with `**kwargs` keys.

**Q3. Name built-ins that are positional-only.**

**A.** `len(obj, /)`, `abs(x, /)`, `divmod(x, y, /)`, `isinstance(obj, cls, /)`. Their docs show a `/` in the signature (`help(len)`).

**Q4. Can positional-only parameters have defaults?**

**A.** Yes: `def f(a, b=2, /)`. Parameters after a defaulted one also need defaults, as usual.

**Q5. What is the full order of parameter kinds?**

**A.** Positional-only, `/`, positional-or-keyword, `*args` (or bare `*`), keyword-only, `**kwargs`.

**Q. Tricky interview question**

**Q**: What is the output?

```python
def f(a, /, **kw):
    return a, kw

print(f(1, a=2))

def g(a, b=2, /, c=3):
    return a, b, c

print(g(1, c=9))
print(g(1, 5))
```

**A.**

```
(1, {'a': 2})
(1, 2, 9)
(1, 5, 3)
```
`a` is positional-only, so the keyword `a=2` is not a clash: it goes into `kw`. In `g`, positional-only parameters can have defaults, so `g(1, c=9)` gives `(1, 2, 9)` and `g(1, 5)` gives `(1, 5, 3)`.

## [049. Keyword Only Parameters](../../python-notes/01-basics/049-keyword-only-parameters.md)

**Q1. What is a keyword-only parameter and how do you declare it?**

**A.** A parameter that must be passed by name. Put a bare `*` in the signature (`def f(a, *, b)`) or place the parameter after `*args` (`def f(*args, b)`). Everything after the `*` is keyword-only.

**Q2. What is the difference between `*` and `/` in a signature?**

**A.** `/` ends the positional-only zone (parameters before it cannot be passed by keyword). `*` starts the keyword-only zone (parameters after it cannot be passed by position). Parameters between `/` and `*` can be passed either way. Example: `def f(a, /, b, *, c)`.

**Q3. Why would you use keyword-only parameters in an API design?**

**A.** Readability (call sites explain themselves), safety (reordering parameters in the future does not break callers), and extensibility (you can add new options without worrying about positional order). They are ideal for boolean flags and optional configuration.

**Q4. Can a keyword-only parameter be required?**

**A.** Yes. If you give no default value, it is a required keyword-only parameter, and omitting it raises `TypeError: missing 1 required keyword-only argument`.

**Q5. How do you list which parameters of a function are keyword-only at runtime?**

**A.** Use `inspect.signature(func).parameters` and check `param.kind == inspect.Parameter.KEYWORD_ONLY`. Frameworks like FastAPI and Pydantic use this kind of introspection to read your function signatures.

**Q. Tricky interview question**

```python
def f(a, b=2, *args, c, d=4):
    return a, b, args, c, d

print(f(1, 2, 3, 4, c=5))
print(f(1, c=5))
# print(f(1, 2, 3))   # what happens here?
```

**A.** First prints `(1, 2, (3, 4), 5, 4)`: extra positional values go into `args`, and `c` must be named. Second prints `(1, 2, (), 5, 4)`: b and d use defaults, args is an empty tuple. The commented call raises `TypeError: f() missing 1 required keyword-only argument: 'c'`, because `3` is swallowed by `*args`, so `c` was never supplied. Key point: parameters after `*args` can never be filled by position.

## [050. Lambda Functions](../../python-notes/01-basics/050-lambda-functions.md)

**Q1. What is a lambda function and how is it different from `def`?**

**A.** A lambda is an anonymous function limited to a single expression, whose value is implicitly returned. `def` can contain many statements, has a name, a docstring, annotations and better tracebacks. Both create ordinary function objects.

**Q2. Can a lambda have multiple statements or a return statement?**

**A.** No. The body must be a single expression. You cannot use `return`, assignment, loops or `try`. You can use a conditional expression (`a if c else b`), comprehensions, and the walrus operator. For anything longer, use `def`.

**Q3. Explain late binding in lambdas.**

**A.** Free variables in a lambda are resolved when the lambda is called, not when it is created. In a loop, all lambdas share the same variable and see its final value. Capture the current value with a default argument (`lambda i=i: i`) or use `functools.partial`.

**Q4. When should you prefer a list comprehension over `map`/`filter` with lambda?**

**A.** Almost always. `[x * 2 for x in nums if x > 0]` is more readable and usually faster than `map(lambda x: x * 2, filter(lambda x: x > 0, nums))`. Use `map`/`filter` with a lambda only when you already have a named function or the lambda is trivial. `operator.itemgetter` and `operator.attrgetter` are faster alternatives for sort keys.

**Q5. Can lambda have type hints?**

**A.** Not directly: the lambda syntax has no annotation slots. Annotate the variable that holds it (`f: Callable[[int], int] = lambda x: x`) or just write a `def` with full type hints.

**Q. Tricky interview question**

```python
funcs = []
for i in range(3):
    funcs.append(lambda x: x + i)

print([f(10) for f in funcs])
```

**A.** `[12, 12, 12]`. The lambda does not copy `i`; it looks up the variable `i` in the enclosing scope when it is CALLED. By then the loop has finished and `i == 2`. Fix with a default argument (`lambda x, i=i: x + i` gives `[10, 11, 12]`) or `functools.partial`.
