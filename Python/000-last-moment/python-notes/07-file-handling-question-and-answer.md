# File Handling Q&A

## Important scenario Q&A

**Q. A CSV file occasionally ends mid-row after a crash. How do you protect readers?**

**A.** Write a complete replacement to a temporary file on the same filesystem, then atomically replace the destination where supported. Add durability steps when required.

## [201. File Handling — Complete Guide](../../python-notes/07-file-handling/201-file-handling-complete.md)

**Q1. What happens if you open a file with `"w"` mode and the file already exists?**

**A.** The existing file is **truncated (emptied) immediately**, then written. Data is lost even if you don't write anything. To avoid accidental overwrites: use `"x"` mode (raises FileExistsError if file exists), check with `os.path.exists()` before opening, or use `"a"` to append. The atomic write pattern (write to temp file, then `os.replace`) is safest for critical data.

**Q2. How do you handle large files (GB+) without loading into memory?**

**A.** Three approaches: (1) Iterate line by line: `for line in f:` — O(1) memory. (2) Read in chunks: `while chunk := f.read(8192): process(chunk)`. (3) `mmap` for random access: `with mmap.mmap(f.fileno(), 0) as m:` — memory-maps the file (OS handles paging). For CSV/JSON processing of large files: use pandas `read_csv(chunksize=10000)` or `ijson` for streaming JSON parsing.

**Q3. What is the difference between `os.path` and `pathlib`?**

**A.** `os.path` uses string functions: `os.path.join("a","b","c")`. `pathlib` uses OOP: `Path("a") / "b" / "c"`. Both work cross-platform. `pathlib` is more readable and modern (Python 3.4+). `Path.glob("**/*.py")` is cleaner than `os.walk()`. `path.read_text()` replaces `open().read()`. Most new code should use `pathlib`. `os.path` is still valid for compatibility.

**Q4. How do you read a JSON file in Python?**

**A.** `import json; data = json.load(open("file.json"))` — but always use `with`: `with open("file.json", encoding="utf-8") as f: data = json.load(f)`. For async FastAPI: `import aiofiles; async with aiofiles.open("file.json") as f: content = await f.read(); data = json.loads(content)`. For large JSON: use `ijson` library for streaming parsing.

**Q5. What is `newline=""` in CSV writing and why is it needed?**

**A.** On Windows, Python's text mode translates `\n` → `\r\n`. The CSV module also adds `\r\n`. Without `newline=""`, you get double `\r\r\n` — blank rows between CSV lines! `newline=""` disables Python's automatic translation, letting `csv` module control line endings. Always use `newline=""` when opening files for `csv.writer` or `csv.DictWriter`.

**Q. Tricky interview question**

**Q**: What is the difference between `f.read()`, `f.readlines()`, and iterating `for line in f:`?

**A.** `f.read()` reads the **entire file** into a single string — uses lots of memory for large files. `f.readlines()` reads **all lines** into a list — also loads entire file. `for line in f:` uses a **file iterator** — reads one line at a time, O(1) memory regardless of file size. For large files (logs, datasets), always use `for line in f:` or read in chunks with `f.read(8192)`.

## [202. open() Function](../../python-notes/07-file-handling/202-open-function.md)

**Q1. What does `open()` return?**

**A.** A file object: `TextIOWrapper` in text mode, `BufferedReader`/`BufferedWriter` in binary mode, `FileIO` when `buffering=0`.

**Q2. Which errors can `open()` raise?**

**A.** `FileNotFoundError`, `PermissionError`, `IsADirectoryError`, `FileExistsError` (mode `"x"`), all subclasses of `OSError`; plus `ValueError` for bad argument combinations.

**Q3. Why pass `encoding="utf-8"`?**

**A.** Without it Python uses the locale encoding, so the same code behaves differently on Windows and Linux. `python -X warn_default_encoding` (3.10+) warns you.

**Q4. What is `newline` for?**

**A.** It controls translation of `\n`. In read mode the default converts `\r\n` to `\n`. For CSV files use `newline=""`.

**Q5. Is there a limit on open files?**

**A.** Yes, the OS limits file descriptors per process (`ulimit -n`). A server that forgets to close files eventually fails with `OSError: Too many open files`.

**Q. Tricky interview question**

**Q**: What is the output?

```python
f = open("t.txt", "w", encoding="utf-8")
f.write("hello")
print(open("t.txt", encoding="utf-8").read() == "")
f.close()
print(open("t.txt", encoding="utf-8").read())
```

**A.**

```
True
hello
```
`write()` goes into a buffer first, not directly to disk. Until `flush()` or `close()`, another reader sees an empty file. After `close()` the data is on disk. This is why unclosed files can lose data. (Typical result with a small write; buffer size is about 8 KB so larger writes may appear earlier.)

## [203. File Modes (r, w, a, rb, wb)](../../python-notes/07-file-handling/203-file-modes.md)

**Q1. Difference between `w`, `a` and `x`?**

**A.** `w` creates or erases, `a` creates or appends, `x` creates but raises `FileExistsError` if the file is there.

**Q2. What does `+` do?**

**A.** It adds the missing ability. `r+` reads and writes without erasing, `w+` erases then reads/writes, `a+` appends and reads.

**Q3. When is data erased: at `open()` or at `write()`?**

**A.** At `open()`. `open(p, "w")` truncates immediately.

**Q4. Text mode vs binary mode?**

**A.** Text mode decodes bytes to `str` with an encoding and translates newlines. Binary mode gives raw `bytes` with no changes, required for images, PDFs, zip, pickle.

**Q5. How do you update a file safely?**

**A.** Write to a temp file, `flush()` and `os.fsync()`, then `os.replace(tmp, target)`. The rename is atomic, so readers see either old or new content.

**Q. Tricky interview question**

**Q**: What is the output?

```python
from pathlib import Path
p = Path("t.txt"); p.write_text("abcdef")
with open(p, "r+") as f:
    print(f.read(2))
    f.write("ZZ")
    f.seek(0)
    print(f.read())
with open(p, "a") as f:
    f.seek(0)
    f.write("X")
print(p.read_text())
```

**A.**

```
ab
abcdefZZ
abcdefZZX
```
In text mode `read(2)` actually pulls the whole small file into an internal buffer, so the OS position is already at the end and `ZZ` is appended, not written after `ab`. If you need to write at a position, call `f.seek(f.tell())` or `f.seek(2)` between read and write. In `"a"` mode every write goes to the end regardless of `seek`, so `X` is appended.

## [204. read() vs readline() vs readlines()](../../python-notes/07-file-handling/204-read-vs-readline-vs-readlines.md)

**Q1. Which is best for a 10 GB log?**

**A.** `for line in f` (or `read(n)` in chunks for binary). It uses constant memory.

**Q2. What do these return at end of file?**

**A.** `read()` -> `''`, `readline()` -> `''`, `readlines()` -> `[]`. Never an exception.

**Q3. Does `readline()` keep the newline?**

**A.** Yes. A blank line in the file returns `'\n'`, while `''` means end of file.

**Q4. What does `readlines(hint)` do?**

**A.** It stops after reading lines totalling about `hint` bytes/characters: `readlines(8)` on our sample returns `['alpha\n', 'beta\n']`.

**Q5. What is the difference between `f.read().splitlines()` and `f.readlines()`?**

**A.** `splitlines()` removes the line endings, `readlines()` keeps them. Both load the whole file into memory.

**Q. Tricky interview question**

**Q**: What is the output?

```python
# file content: "alpha\nbeta\ngamma"
with open("r.txt") as f:
    print(repr(f.readline()))
    print(f.readlines())
    print(f.readlines())
with open("r.txt") as f:
    next(f)
    try:
        f.tell()
    except OSError as e:
        print("OSError:", e)
```

**A.**

```
'alpha\n'
['beta\n', 'gamma']
[]
OSError: telling position disabled by next() call
```
The cursor is shared, so `readlines()` continues after the first line and the second call finds nothing (`[]`, not an error). In text mode, using the iterator protocol (`next(f)` or `for line in f`) disables `tell()` until you call `seek()`. (Message verified on Python 3.13.)

## [205. write() vs writelines()](../../python-notes/07-file-handling/205-write-vs-writelines.md)

**Q1. Does `writelines()` add newlines?**

**A.** No. Add `"\n"` yourself. The name is misleading; it writes an iterable of strings.

**Q2. What does `write()` return?**

**A.** The number of characters written (text mode) or bytes (binary mode).

**Q3. Is `writelines` faster than a loop of `write`?**

**A.** Slightly, because the loop runs in C, but the difference is small. Readability matters more.

**Q4. How do you write a dict or number to a file?**

**A.** Convert it: `str(x)`, an f-string, or `json.dumps(obj)` for structured data.

**Q5. Why is my file empty even though I called `write()`?**

**A.** The data is still in the buffer. Call `flush()`/`close()` or use `with`. Also check you did not open with `"w"` again, which erases the file.

**Q. Tricky interview question**

**Q**: What is the output?

```python
with open("t.txt", "w", encoding="utf-8") as f:
    print(f.write("नमस्ते"))
    f.writelines(["a", "b"])
    f.writelines("cd")
    f.write("e", "f")
```

**A.**

```
6
TypeError: TextIOWrapper.write() takes exactly one argument (2 given)
```
`write()` returns the number of characters (6), not bytes (18). `writelines` adds no newline, so the file has `नमस्तेabcd` before the error. `write("e", "f")` raises `TypeError` because `write` takes exactly one argument; the exact message differs by version (shown for Python 3.13). The `with` block still closes the file, so earlier text is saved.

## [206. with Statement for Files](../../python-notes/07-file-handling/206-with-statement-for-files.md)

**Q1. What does `with` do under the hood?**

**A.** It calls `__enter__()` at the start and `__exit__()` at the end, always, even when an exception or `return` happens.

**Q2. Is `with open(...)` the same as `try/finally`?**

**A.** Practically yes: it is shorthand for try/finally with `close()`, but cleaner and harder to get wrong.

**Q3. Does `with` create a new scope?**

**A.** No. Variables created inside, including the `as` name, still exist after the block. The file object just becomes closed.

**Q4. How do you write your own context manager?**

**A.** A class with `__enter__`/`__exit__`, or a generator function decorated with `@contextlib.contextmanager` that has `try: yield ... finally: cleanup`.

**Q5. What happens to an unclosed file when the program ends?**

**A.** CPython usually closes it when the object is garbage collected, but this is not guaranteed on other implementations and buffered data can be lost on crash. With `python -X dev` you get a `ResourceWarning: unclosed file`.

**Q. Tricky interview question**

**Q**: What is the output?

```python
class Res:
    def __enter__(self):
        return 5
    def __exit__(self, *args):
        return True

with Res() as r:
    raise ValueError("lost")
print("continues", r)

def f():
    with open("t.txt", "w") as fh:
        return fh
print(f().closed)
```

**A.**

```
continues 5
True
```
`__exit__` returned `True`, which tells Python to suppress the exception, so the program continues. In the second part, `return fh` leaves the function, but `__exit__` still runs on the way out, so the returned file object is already closed. (Both lines verified on Python 3.13.)

## [207. CSV File Handling](../../python-notes/07-file-handling/207-csv-file-handling.md)

**Q1. Why `newline=""`?**

**A.** The `csv` module handles line endings itself. Without it, Python's newline translation can add extra `\r` (blank lines on Windows) or break newlines inside quoted fields.

**Q2. `reader` vs `DictReader`?**

**A.** `reader` gives lists (positional), `DictReader` gives dicts keyed by header (clearer, order-independent). `DictReader` rows are plain dicts since Python 3.8.

**Q3. How to handle a big CSV?**

**A.** Iterate the reader lazily and process row by row, or in batches. Do not `list()` it. For heavy analytics use pandas `read_csv(chunksize=...)`.

**Q4. How do you read Excel-exported UTF-8 CSV?**

**A.** Use `encoding="utf-8-sig"` to drop the BOM, otherwise the first header becomes `'﻿id'`.

**Q5. CSV vs JSON?**

**A.** CSV is flat, compact, Excel friendly, all strings. JSON is nested and typed (numbers, booleans, null). Use CSV for tables, JSON for APIs.

**Q. Tricky interview question**

**Q**: What is the output?

```python
import csv, io
data = 'name,city\n"Ravi, K",Delhi\n'
print(data.splitlines()[1].split(","))
print(list(csv.reader(io.StringIO(data)))[1])
print(list(csv.DictReader(io.StringIO(data)))[0]["city"])
print(list(csv.reader(io.StringIO("1,2.5,True")))[0])
```

**A.**

```
['"Ravi', ' K"', 'Delhi']
['Ravi, K', 'Delhi']
Delhi
['1', '2.5', 'True']
```
Plain `split` cuts inside the quotes and leaves stray quote characters. `csv.reader` understands quoting. Every value read from a CSV is a `str`, even numbers and `True`.

## [208. JSON File Handling](../../python-notes/07-file-handling/208-json-file-handling.md)

**Q1. `json.dump` vs `json.dumps`?**

**A.** `dump(obj, file)` writes to a file object; `dumps(obj)` returns a string. The `s` means string. Same for `load`/`loads`.

**Q2. How to store a `datetime` or `Decimal`?**

**A.** Pass `default=` that converts them (isoformat string, str). Or use Pydantic, which does it for you. On load, convert back with `object_hook` or a model.

**Q3. Why `ensure_ascii=False`?**

**A.** By default non-ASCII characters are written as `\uXXXX` escapes. With `False` you get readable Hindi/emoji, so the file must be opened as UTF-8.

**Q4. How do you handle a 2 GB JSON?**

**A.** `json.load` loads everything. Prefer JSON Lines (parse line by line) or a streaming parser such as `ijson`.

**Q5. Is `pickle` the same as `json`?**

**A.** No. `json` is text, language-neutral and safe. `pickle` is Python-only binary and can execute code when loading, so never unpickle untrusted data.

**Q. Tricky interview question**

**Q**: What is the output?

```python
import json
print(json.dumps({1: "x", 2.5: "y", None: "z", True: "w"}))
print(json.loads('{"a":1,"a":2}'))
print(json.dumps((1, 2)), type(json.loads("[1,2]")).__name__)
print(json.dumps(float("nan")))
```

**A.**

```
{"1": "w", "2.5": "y", "null": "z"}
{'a': 2}
[1, 2] list
NaN
```
Keys are converted to strings. `True == 1`, so they are the same dict key and the later value `"w"` wins before JSON even sees it. Duplicate keys in JSON text: the last one wins. Tuples become arrays and come back as lists. Python outputs `NaN`, which is not valid standard JSON (use `allow_nan=False` to get a `ValueError`).

## [209. Binary File Handling](../../python-notes/07-file-handling/209-binary-file-handling.md)

**Q1. Difference between `bytes` and `bytearray`?**

**A.** `bytes` is immutable, hashable; `bytearray` is mutable. Both hold numbers 0 to 255.

**Q2. Why no `encoding` argument in binary mode?**

**A.** Binary mode never converts to text, so encoding makes no sense. Passing it raises `ValueError: binary mode doesn't take an encoding argument`.

**Q3. What is `struct` used for?**

**A.** Converting between Python numbers and fixed-layout bytes (network protocols, file headers). Use `<` for little-endian, `>` for big-endian and `calcsize` for the record size.

**Q4. How do you read a file in chunks?**

**A.** `while chunk := f.read(size):` (walrus operator, Python 3.8+) or `iter(lambda: f.read(size), b"")`.

**Q5. How do you detect the real type of an upload?**

**A.** Check magic bytes (PNG `\x89PNG`, PDF `%PDF`, ZIP `PK`) or use a library such as `python-magic`/`filetype`. File extensions and the client `Content-Type` can be faked.

**Q. Tricky interview question**

**Q**: What is the output?

```python
data = b"abc"
print(data[0])
print(data[0:1])
print(list(data))
print(bytes([97]) == b"a", "a" == b"a")
print(len("हि"), len("हि".encode("utf-8")))
```

**A.**

```
97
b'a'
[97, 98, 99]
True False
2 6
```
Indexing `bytes` gives an integer, slicing gives `bytes`. A `str` is never equal to `bytes` (and `python -b` even warns). The two-letter Hindi string has 2 characters but 6 UTF-8 bytes, so text length and byte length differ.

## [210. File Path Handling (pathlib)](../../python-notes/07-file-handling/210-file-path-handling-pathlib.md)

**Q1. `pathlib` vs `os.path`?**

**A.** `pathlib` is object-oriented, readable and cross-platform; `os.path` is string functions. Both work, and since Python 3.6 `open()` and `os` functions accept `Path` objects (`os.fspath`).

**Q2. `Path.resolve()` vs `Path.absolute()`?**

**A.** `resolve()` also removes `..` and follows symlinks; `absolute()` only prepends the current directory.

**Q3. How do you list files recursively?**

**A.** `Path.rglob("*.py")` or `Path.walk()` (new in 3.12, like `os.walk`).

**Q4. How do you prevent path traversal?**

**A.** `resolve()` the joined path and check `is_relative_to(root)` (3.9+). Also reject absolute inputs and handle symlinks.

**Q5. What are PurePath classes?**

**A.** `PurePosixPath` and `PureWindowsPath` do path maths without touching the disk or caring about the current OS; useful for parsing paths from another system.

**Q. Tricky interview question**

**Q**: What is the output?

```python
from pathlib import Path
print(Path("/a/b") / "/etc/passwd")
print(Path("a.tar.gz").with_suffix(""))
print(Path(".bashrc").suffix == "", Path(".bashrc").stem)
print(Path("a/b/../c"), Path("a/b/../c").resolve() == Path("a/c").resolve())
```

**A.**

```
/etc/passwd
a.tar
True .bashrc
a/b/../c True
```
Joining with an absolute path discards everything on the left. `with_suffix("")` removes only the last suffix. A dotfile like `.bashrc` has an empty suffix and its stem is the full name. `Path` does not collapse `..` by itself (because of symlinks); `resolve()` does. (Output verified on Python 3.13.)

## [211. Directory Operations](../../python-notes/07-file-handling/211-directory-operations.md)

**Q1. `os.listdir` vs `Path.iterdir` vs `os.scandir`?**

**A.** `listdir` returns name strings. `iterdir` returns `Path` objects lazily. `scandir` returns `DirEntry` objects that already know `is_dir()` without another system call, so it is the fastest for big folders (and `os.walk` uses it).

**Q2. `glob` vs `rglob`?**

**A.** `glob("*.py")` searches one level; `rglob("*.py")` is the same as `glob("**/*.py")` and searches all sub-folders.

**Q3. How do you delete a non-empty folder?**

**A.** `shutil.rmtree(path)`. `Path.rmdir()` and `os.rmdir()` work only on empty folders. `rmtree` cannot be undone.

**Q4. How do you copy a folder?**

**A.** `shutil.copytree(src, dst)`; use `dirs_exist_ok=True` (3.8+) to merge into an existing target, and `ignore=shutil.ignore_patterns("*.pyc")` to skip files.

**Q5. How do you avoid a race condition between `exists()` and `mkdir()`?**

**A.** Do not check first. Call `mkdir(exist_ok=True)` or catch the exception (EAFP style), because another process may change things between your check and your action.

**Q. Tricky interview question**

**Q**: What is the output?

```python
from pathlib import Path
import tempfile, shutil
d = Path(tempfile.mkdtemp())
(d / "a").mkdir()
(d / "a" / "f.txt").write_text("x")
try:
    (d / "a").rmdir()
except OSError as e:
    print("1", type(e).__name__)
try:
    (d / "a").mkdir()
except OSError as e:
    print("2", type(e).__name__)
shutil.rmtree(d / "a")
print("3", (d / "a").exists())
(d / "a").mkdir(exist_ok=True)
print("4", list((d / "a").iterdir()))
```

**A.**

```
1 OSError
2 FileExistsError
3 False
4 []
```
`rmdir` on a non-empty folder raises plain `OSError` (no special subclass). `mkdir` on an existing folder raises `FileExistsError`, which is a subclass of `OSError`, so the same `except OSError` catches both. After `rmtree` everything is gone, and the recreated folder is empty. (Verified on Python 3.13.)

## [212. File Metadata](../../python-notes/07-file-handling/212-file-metadata.md)

**Q1. What is the difference between `stat()` and `lstat()`?**

**A.** `stat()` follows symlinks and describes the target; `lstat()` describes the link itself. Use `lstat()` when scanning directories so you do not accidentally follow links outside the folder.

**Q2. How do you get permissions as `rwx` style numbers?**

**A.** `oct(st.st_mode & 0o777)` gives `0o644`; `stat.filemode(st.st_mode)` gives `-rw-r--r--`. Change them with `os.chmod` / `Path.chmod`.

**Q3. `os.path.getsize` vs `Path.stat().st_size`?**

**A.** Same result; `getsize` is a shortcut that calls `stat` for you. If you also need mtime or mode, call `stat()` once and reuse the object (one syscall instead of three).

**Q4. How do you list a big directory with metadata fast?**

**A.** `os.scandir()` (used inside `Path.iterdir`/`os.walk`) returns `DirEntry` objects whose `is_dir()` and often `stat()` are cached from the directory read, which avoids an extra syscall per file.

**Q5. How do you detect that a file changed?**

**A.** Compare `st_mtime_ns` and `st_size` (cheap) or a content hash like SHA-256 (exact but reads the file). Build tools use mtime+size first and hash only when those differ.

**Q. Tricky interview question**

**Q**: What is the output?

```python
from pathlib import Path
import tempfile, os
d = Path(tempfile.mkdtemp()); f = d / "a.txt"; f.write_text("hi")
os.utime(f, (0, 0))
print(f.stat().st_mtime)
f.write_text("hello")
print(f.stat().st_size, f.stat().st_mtime > 0)
l = d / "l"; l.symlink_to(f); f.unlink()
print(l.exists(), l.is_symlink(), l.lstat().st_size > 0)
```

**A.**

```
0.0
5 True
False True True
```
`os.utime` sets mtime to epoch 0 so `0.0` is printed; writing again updates mtime and size (5). After the target is deleted, a symlink is *dangling*: `exists()` follows the link and returns False, while `is_symlink()` and `lstat()` still work. (`st_ctime` meaning and `st_birthtime` depend on the OS.)

## [213. Temporary Files](../../python-notes/07-file-handling/213-temporary-files.md)

**Q1. Difference between `TemporaryFile` and `NamedTemporaryFile`?**

**A.** `TemporaryFile` may have no directory entry at all (Unix), so no other process can open it by name. `NamedTemporaryFile` has a real `.name` you can pass to other programs, which is why most real code uses it.

**Q2. Why is `mkstemp` safer than `mktemp`?**

**A.** `mktemp` only returns a name (deprecated), so another process can create it before you do. `mkstemp` creates the file atomically with 0600 and returns an open descriptor, removing the race.

**Q3. How do you write a file so readers never see a half-written one?**

**A.** Write to a temp file in the same directory, `flush()` + `os.fsync()`, then `os.replace(tmp, target)` which is atomic on one filesystem.

**Q4. What is `SpooledTemporaryFile`?**

**A.** It lives in memory until `max_size` is exceeded, then rolls over to a real disk file. Good for many small uploads with a few huge ones.

**Q5. Where do temp files go and can I change it?**

**A.** `tempfile.gettempdir()` checks `TMPDIR`, `TEMP`, `TMP`, then `/tmp`. Pass `dir=` per call or set `tempfile.tempdir`; in containers mount a volume if the files are large.

**Q. Tricky interview question**

**Q**: What is the output?

```python
import tempfile
from pathlib import Path
with tempfile.NamedTemporaryFile("w") as f:
    f.write("abc")
    print(repr(Path(f.name).read_text()))
    f.flush()
    print(repr(Path(f.name).read_text()))
print(Path(f.name).exists())
```

**A.**

```
''
'abc'
False
```
Writes are buffered, so another reader sees an empty string until `flush()`. After the `with` block the file is deleted, so `exists()` is `False`. (On Windows the first `read_text()` would even fail with PermissionError because the file is still open.)

## [214. File Compression (zipfile, gzip)](../../python-notes/07-file-handling/214-file-compression-zipfile-gzip.md)

**Q1. ZIP vs GZIP vs TAR?**

**A.** ZIP = archive + compression per file with random access. GZIP = compression of a single stream only. TAR = archive only (no compression), so `.tar.gz` = tar then gzip. ZIP can extract one file quickly; tar.gz must be read sequentially.

**Q2. What is a zip bomb and how do you defend?**

**A.** A tiny file that expands to terabytes (e.g. 42.zip). Check the sum of `file_size` before extracting, limit the number of members, and cap bytes read while streaming.

**Q3. What is zip-slip?**

**A.** Member names containing `../` that escape the extraction folder. Resolve each target path and make sure it is inside the destination before writing.

**Q4. How do you compress a file without loading it in memory?**

**A.** Use `shutil.copyfileobj(src, gzip_file)` which copies in chunks (about 64 KB at a time). Same for reading with `gzip.open(..., 'rt')` in a loop.

**Q5. Which compression level should I pick?**

**A.** `compresslevel` goes 0-9 (zip/gzip). 6 is the default balance; 9 is slower with small gains; 1 is fast. For JSON logs use 6. For speed at scale consider zstd (third party, or `compression.zstd` in Python 3.14).

**Q. Tricky interview question**

**Q**: What is the output?

```python
import zipfile, io, gzip, warnings
warnings.simplefilter("ignore")
b = io.BytesIO()
with zipfile.ZipFile(b, "w") as z:
    z.writestr("a.txt", "1"); z.writestr("a.txt", "2")
with zipfile.ZipFile(b) as z:
    print(z.namelist(), z.read("a.txt"))
print(gzip.decompress(gzip.compress(b"a") * 2))
```

**A.**

```
['a.txt', 'a.txt'] b'2'
b'aa'
```
ZIP allows duplicate names (Python only warns with a `UserWarning`), so `namelist()` has two entries and `read` returns the LAST one written. Concatenated gzip members are valid, so `decompress` joins them into `b'aa'`.

## [215. Pickle Module](../../python-notes/07-file-handling/215-pickle-module.md)

**Q1. Why is pickle insecure?**

**A.** Pickle is a tiny virtual machine. An object's `__reduce__` can return any callable and arguments, e.g. `(os.system, ('rm -rf ~',))`, and `loads` calls it. Treat a pickle like an executable.

**Q2. Pickle vs JSON?**

**A.** JSON: text, safe, language independent, basic types only. Pickle: binary, Python only, almost any object, unsafe on untrusted data, version fragile. Use JSON for APIs and storage you share; pickle only for private caches and internal transfers.

**Q3. What cannot be pickled?**

**A.** Lambdas, nested functions, open files, sockets, locks, DB connections, generators. Define a `__getstate__`/`__setstate__` pair to drop and rebuild such fields.

**Q4. How do you make unpickling safer?**

**A.** Override `Unpickler.find_class` with a whitelist, sign the bytes with HMAC, or avoid pickle (use JSON, MessagePack, Protobuf, or `safetensors` for ML weights).

**Q5. What is `pickle.HIGHEST_PROTOCOL`?**

**A.** The newest binary protocol (5 in Python 3.8+), supports out-of-band buffers and is faster for big arrays. The default in 3.13 is protocol 4. Older Pythons cannot read newer protocols.

**Q. Tricky interview question**

**Q**: What is the output?

```python
import pickle
a = [1, 2]; d = {"x": a, "y": a}
e = pickle.loads(pickle.dumps(d))
print(e["x"] is e["y"], e["x"] is a)
class C:
    def __init__(self): print("init")
c = C(); c2 = pickle.loads(pickle.dumps(c))
print(type(c2).__name__)
```

**A.**

```
True False
init
C
```
Shared references are preserved inside one pickle (`x` and `y` point to the same new list) but the result is a copy, not the original (`is a` is False). `__init__` is not run when unpickling, so 'init' prints only once, for the first `C()`.

## [216. shelve Module](../../python-notes/07-file-handling/216-shelve-module.md)

**Q1. What is shelve built on?**

**A.** `pickle` for serialising values and the `dbm` module for the on-disk key to bytes store. So it inherits pickle's security warning: never open a shelf from an untrusted source.

**Q2. What does `writeback=True` do and what is the cost?**

**A.** It caches every accessed entry in memory and writes them all back on `sync()`/`close()`, so in-place mutation works. Cost: more memory, and a slow close because everything read is re-saved.

**Q3. Is shelve thread-safe or process-safe?**

**A.** No. It has no locking. Protect it with your own `threading.Lock` for threads and use a real database for multiple processes.

**Q4. shelve vs sqlite3?**

**A.** shelve: zero setup, dict API, Python-only, single process. sqlite3: SQL queries, transactions, safe concurrent readers, usable from any language. Prefer SQLite when data matters.

**Q5. Why must keys be strings?**

**A.** The underlying dbm stores bytes keys, so shelve encodes `str` keys itself. Other types fail with an AttributeError.

**Q. Tricky interview question**

**Q**: What is the output?

```python
import shelve, tempfile, os
p = os.path.join(tempfile.mkdtemp(), "db")
with shelve.open(p) as db: db["k"] = [1]
with shelve.open(p) as db:
    db["k"].append(2); print(db["k"])
with shelve.open(p) as db: print(db["k"])
with shelve.open(p, writeback=True) as db: db["k"].append(3)
with shelve.open(p) as db: print(db["k"])
```

**A.**

```
[1]
[1]
[1, 3]
```
Each `db['k']` read unpickles a NEW list, so `append(2)` changes a throw-away copy; even the print shows `[1]`. Only `writeback=True` (which keeps the object in a cache and writes it back on close) makes `append(3)` stick, giving `[1, 3]`.

## [217. Configuration Files](../../python-notes/07-file-handling/217-configuration-files.md)

**Q1. Which config format should I choose?**

**A.** TOML for tool/app config in Python (typed, comments, standard library). JSON for machine-to-machine. YAML for Kubernetes/CI style nesting. INI for very simple settings. Env vars for secrets and per-environment values.

**Q2. What is the 12-factor rule about config?**

**A.** Store config in the environment, strictly separated from code, so the same build can run in dev, staging and production.

**Q3. Why `os.environ['X']` vs `os.environ.get('X')`?**

**A.** `[]` raises `KeyError` when missing, good for required settings (fail fast). `.get` returns None/default, good for optional ones.

**Q4. How do you keep secrets safe?**

**A.** Never commit them. Use env vars, `.env` files in `.gitignore`, or a secrets manager (AWS Secrets Manager, Vault). Do not log them.

**Q5. How do you avoid re-parsing the config on every request?**

**A.** Load once at startup (module level or `lru_cache` function) and reuse the immutable object; in FastAPI inject it with `Depends(get_settings)`.

**Q. Tricky interview question**

**Q**: What is the output?

```python
import configparser
cp = configparser.ConfigParser(); cp.read_string("[S]\nDebug = false\nurl = http://x/%20")
print(bool(cp["S"]["Debug"]), cp.getboolean("S", "debug"), list(cp["S"]))
try: cp["S"]["url"]
except configparser.InterpolationSyntaxError: print("InterpolationSyntaxError")
print(cp.get("S", "url", raw=True))
```

**A.**

```
True False ['debug', 'url']
InterpolationSyntaxError
http://x/%20
```
`bool('false')` is `True` because any non-empty string is truthy, while `getboolean` understands `false`. `ConfigParser` lower-cases keys (`debug`, not `Debug`). A literal `%` in a value triggers `BasicInterpolation` and raises `InterpolationSyntaxError`; use `raw=True` or `%%`.

## [218. YAML File Handling](../../python-notes/07-file-handling/218-yaml-file-handling.md)

**Q1. `yaml.load` vs `yaml.safe_load`?**

**A.** `safe_load` builds only plain Python types (dict, list, str, int, float, bool, None, date). `load` with a full loader can construct arbitrary Python objects through tags and run code. Since PyYAML 6, `load` requires an explicit `Loader=` argument.

**Q2. What is the Norway problem?**

**A.** In YAML 1.1 `NO` is parsed as boolean False, so a list of country codes breaks. Quote strings (`'NO'`) or use a YAML 1.2 parser (ruamel.yaml).

**Q3. How do you keep comments when editing a YAML file?**

**A.** PyYAML drops comments on dump. Use `ruamel.yaml` in round-trip mode to preserve comments and ordering.

**Q4. YAML vs JSON?**

**A.** YAML is a superset-style format with comments, anchors and less punctuation, but whitespace-sensitive and error-prone. JSON is stricter, faster to parse and best for APIs.

**Q5. How do you read several documents from one file?**

**A.** `yaml.safe_load_all(stream)` returns a generator of documents separated by `---` (common in Kubernetes manifests).

**Q. Tricky interview question**

**Q**: What is the output?

```python
import yaml
print(yaml.safe_load("a: yes\nb: NO\nc: 010\nd: 0o10\ne: ~\nf: 1_000\ng: '1_000'\nh: 1.0\ni: 2024-01-05"))
print(yaml.safe_load("country: NO"), yaml.safe_load("v: 3.10"))
```

**A.**

```
{'a': True, 'b': False, 'c': 8, 'd': '0o10', 'e': None, 'f': 1000, 'g': '1_000', 'h': 1.0, 'i': datetime.date(2024, 1, 5)}
{'country': False} {'v': 3.1}
```
PyYAML follows YAML 1.1: `yes` is `True`, `NO` is `False` (the famous 'Norway problem'), `010` is octal 8, `~` is `None`, `1_000` is 1000 but the quoted one stays a string, and `0o10` stays a string. An unquoted date becomes `datetime.date`, and `3.10` becomes the float `3.1`, so always quote codes and versions.

## [219. Excel with openpyxl](../../python-notes/07-file-handling/219-excel-with-openpyxl.md)

**Q1. openpyxl vs pandas vs xlsxwriter?**

**A.** pandas: quick tables (`df.to_excel`), uses openpyxl/xlsxwriter underneath. openpyxl: read AND write, edit existing files, styles. xlsxwriter: write-only, fast, rich formatting and charts.

**Q2. How do you read a large Excel file?**

**A.** `load_workbook(path, read_only=True, data_only=True)` and iterate `iter_rows(values_only=True)`; close the workbook after.

**Q3. How do you read computed formula values?**

**A.** Use `data_only=True`, but values exist only if the file was saved by Excel/LibreOffice. openpyxl never evaluates formulas.

**Q4. How do you write dates correctly?**

**A.** Assign a `datetime`/`date` object and set `cell.number_format = 'DD-MM-YYYY'`. Excel stores dates as serial numbers.

**Q5. Is openpyxl safe for uploads?**

**A.** It parses XML inside a zip, so limit upload size, avoid untrusted macros (`.xlsm`/`keep_vba` off), and be aware of XML bomb style files; the `defusedxml` package is used automatically if installed.

**Q. Tricky interview question**

**Q**: What is the output?

```python
from openpyxl import Workbook
ws = Workbook().active
ws["A1"] = 1
print(ws.max_row); _ = ws["A100"]; print(ws.max_row)
ws["B1"] = "=1+1"; print(ws["B1"].value, ws["B1"].data_type)
ws["C1"] = "007"; print(ws["C1"].value, ws["C1"].data_type)
ws["D1"] = 5; ws["E1"] = 5.0; print(type(ws["D1"].value).__name__, ws["E1"].data_type)
```

**A.**

```
1
100
=1+1 f
007 s
int n
```
Just READING `ws['A100']` creates the cell, so `max_row` jumps to 100 (use `iter_rows` or `ws.cell` carefully on big sheets). Formulas are stored with `data_type 'f'`; the text `'007'` stays a string `'s'` (leading zeros kept), while numbers become `int`/`float`.

## [220. PDF Handling Basics](../../python-notes/07-file-handling/220-pdf-handling-basics.md)

**Q1. Why is extracting text from PDFs unreliable?**

**A.** PDF stores glyph positions, not paragraphs, so reading order, columns, tables and hyphenation can break. Scanned PDFs have no text layer at all. Use `pdfplumber` for tables and OCR for scans.

**Q2. pypdf vs PyPDF2 vs pdfplumber vs PyMuPDF?**

**A.** pypdf is the maintained successor of PyPDF2 (merge/split/read). pdfplumber is built on pdfminer and is best for tables. PyMuPDF is fastest and can render pages to images (AGPL license).

**Q3. How do you merge PDFs?**

**A.** `writer = PdfWriter(); writer.append('a.pdf'); writer.append('b.pdf'); writer.write('out.pdf')`.

**Q4. How do you create a PDF?**

**A.** `reportlab` (canvas/platypus), `fpdf2`, or render HTML with WeasyPrint/Playwright. pypdf only manipulates existing PDFs.

**Q5. How do you handle large PDFs in a web service?**

**A.** Stream the upload to a temp file, limit pages and size, process in a worker/background task, and avoid reading all pages into memory at once.

**Q. Tricky interview question**

**Q**: What is the output?

```python
import io, sys
sys.path.insert(0, ".")
from mkpdf import make_pdf
from pypdf import PdfReader
r = PdfReader(io.BytesIO(make_pdf(["One", "Two"])))
print(len(r.pages), r.pages[-1].extract_text(), len(r.pages[0:5]))
try: r.pages[2]
except IndexError as e: print("IndexError")
```

**A.**

```
2 Two 2
IndexError
```
`pages` is zero-based and supports negative indexes and slices (`pages[-1]` is the last page, a slice just returns the available pages). Reading past the end raises `IndexError`. PDF page numbers shown to users start at 1.
