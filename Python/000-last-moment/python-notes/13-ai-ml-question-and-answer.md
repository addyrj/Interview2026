# Ai Ml Q&A

## Important scenario Q&A

**Q. A classifier's offline score is excellent but new data performs poorly. What split do you check?**

**A.** Check leakage across time, users and duplicated records. Use a representative holdout that matches how new examples arrive.

## [373. NumPy — Complete Guide](../../python-notes/13-ai-ml/373-numpy-complete.md)

**Q1. Why is NumPy faster than Python lists for numerical computation?**

**A.** (1) **Contiguous memory**: ndarray stores elements in a single block (like C array). Python list stores pointers to objects — cache-unfriendly. (2) **C implementation**: NumPy operations execute in optimized C code — no Python interpreter overhead per element. (3) **Vectorization**: single function call on array vs Python loop per element. (4) **No type overhead**: Python int is an object (28 bytes each). NumPy int64 is 8 bytes. For 1M elements: Python ~28MB, NumPy ~8MB. (5) **SIMD**: NumPy leverages CPU SIMD instructions for parallel element processing.

**Q2. What is the difference between `np.dot()` and `@` operator?**

**A.** For 2D matrices: identical — both do matrix multiplication. For 1D vectors: `np.dot(a, b)` computes the dot product (scalar). `a @ b` for 1D also gives dot product. For N-D arrays: `np.dot` has specific rules about sum along last axis; `@` follows standard matrix multiplication rules. `@` was added in Python 3.5 and is the recommended modern syntax for matmul. For clarity: `@` for matrix multiplication, `*` for element-wise, `np.dot()` for explicit dot product.

**Q3. What is `dtype` and why does it matter?**

**A.** `dtype` is the data type of array elements. Default: `int64` for integers, `float64` for floats. Matters for: (1) Memory: `float32` uses half memory of `float64` — important for large ML datasets. (2) Precision: `float32` has ~7 decimal digits; `float64` ~15. (3) GPU computation: most GPUs prefer `float32`. (4) Interoperability: OpenAI embeddings are `float32`. Specify dtype: `np.array([1.0, 2.0], dtype=np.float32)`. Convert: `arr.astype(np.float32)`.

**Q4. How do you normalize vectors for cosine similarity?**

**A.** Normalization = divide each vector by its L2 norm so all vectors have magnitude 1. Then cosine similarity = just dot product. `norms = np.linalg.norm(vectors, axis=1, keepdims=True); normalized = vectors / norms`. Pre-normalize if you'll compute many similarities — `dot_product` is faster than full cosine similarity. Vector databases like Pinecone auto-normalize when using cosine similarity metric. For embeddings: always normalize before storing for efficient lookup.

**Q5. What is `axis` parameter in NumPy aggregations?**

**A.** `axis=0`: aggregate along rows (collapse rows → result has shape of one row). `axis=1`: aggregate along columns (collapse columns → result has shape of one column). For `data.sum(axis=0)` on shape `(3, 4)`: sum down each column → result shape `(4,)`. For `data.sum(axis=1)`: sum across each row → result shape `(3,)`. Mnemonic: "axis 0 = along dimension 0 (rows) = compressing rows". `None` (default): aggregate everything → scalar.

**Q. Tricky interview question**

**Q**: What is broadcasting in NumPy?

**A.** Broadcasting allows NumPy to operate on arrays of **different shapes** without copying data. Rules: (1) Dimensions are compared right-to-left. (2) Dimensions match if equal OR one of them is 1. (3) The size-1 dimension is "stretched" to match the other. Example: `(3,4) + (4,)` — the `(4,)` is broadcast to `(3,4)` by repeating 3 times. This enables `matrix + row_vector` without explicit `np.tile()`. Fails if shapes aren't broadcastable: `(3,4) + (3,)` → error (wrong dimension).

## [374. NumPy Arrays](../../python-notes/13-ai-ml/374-numpy-arrays.md)

**Q1. Why is NumPy faster than Python lists?**

**A.** Elements are stored contiguously in one typed block (no per-item Python objects), operations run in compiled C/SIMD loops, and there is no interpreter overhead per element. Memory is also smaller: an int64 array uses 8 bytes per item, while a list of ints uses pointers plus object overhead (about 28+ bytes each).

**Q2. What is the difference between a view and a copy?**

**A.** A view shares memory with the original (basic slicing, `reshape`, `.T`), so changing one changes the other. A copy has its own memory (fancy/boolean indexing, `.copy()`, `astype`). Use `np.shares_memory(a, b)` to check, and `.copy()` when you must not mutate the source.

**Q3. What do shape, dtype and strides mean?**

**A.** `shape` is the size of each dimension, `dtype` is the element type, and `strides` is the number of bytes to step to the next element along each axis. For int64 shape `(2,3)` the strides are `(24, 8)`. Transpose just swaps strides, so it is free.

**Q4. What is the difference between `np.array` and `np.asarray`?**

**A.** `np.array` copies by default. `np.asarray` returns the same object if the input is already an ndarray with the right dtype (no copy), so it is the usual choice at the start of a function.

**Q5. When do you use `reshape(-1)`, `flatten()` and `ravel()`?**

**A.** `reshape(-1)` and `ravel()` return a view when possible (flat 1-D); `flatten()` always returns a copy. `-1` in reshape means "figure this dimension out", for example `a.reshape(-1, 3)`.

**Q. Tricky interview question**

```python
# What will this output?
import numpy as np
a = np.arange(6)
b = a[1:4]
b[:] = 0
c = a[[1, 2]]
c[:] = 7
print(a)
x = np.array([1, 2, 3], dtype=np.uint8)
print(x - 5)
print([1, 2] * 2, np.array([1, 2]) * 2)
```

**A.** `[0 0 0 0 4 5]`, `[252 253 254]`, then `[1, 2, 1, 2] [2 4]`. `b = a[1:4]` is a view, so `b[:] = 0` zeroes items 1 to 3 of `a`. `c = a[[1, 2]]` is fancy indexing, which makes a copy, so `c[:] = 7` does not change `a`. With NumPy 2, `uint8` array minus Python int 5 stays `uint8`, so 1 - 5 wraps to 252 (no error). A plain list times 2 repeats the list, while an array times 2 multiplies each element. (Verified on NumPy 2.5.4.)

## [375. NumPy Operations](../../python-notes/13-ai-ml/375-numpy-operations.md)

**Q1. What is a ufunc?**

**A.** A universal function is a compiled function that operates element by element on arrays and supports broadcasting, such as `np.add`, `np.sqrt`, `np.exp`. Operators like `+` call ufuncs. They also provide `.reduce`, `.accumulate` (e.g. `np.add.reduce` is `sum`).

**Q2. What is the difference between `argsort` and `sort`?**

**A.** `np.sort` returns the sorted values. `np.argsort` returns the indices that would sort the array. Use `argsort` to reorder another array in the same way, or to find top-k: `idx = np.argsort(scores)[::-1][:k]`. For large arrays and small k, `np.argpartition` is faster (O(n)).

**Q3. How does `np.where` work with one vs three arguments?**

**A.** `np.where(cond)` returns the indices where the condition is true (a tuple of arrays). `np.where(cond, x, y)` returns elements from `x` where true, else from `y`, like a vectorized ternary.

**Q4. Why is `np.dot` / `@` important for ML?**

**A.** Neural network layers, embeddings similarity and linear regression are matrix multiplications. NumPy calls optimized BLAS libraries (OpenBLAS, MKL, Accelerate) using SIMD and multiple cores, far faster than Python loops.

**Q5. When is a Python loop faster than NumPy?**

**A.** For very small arrays, the overhead of creating arrays and calling ufuncs can dominate, and for operations that cannot be vectorized (complex branching per item). In those cases use `numba`, Cython or restructure the algorithm.

**Q. Tricky interview question**

```python
# What will this output?
import numpy as np
a = np.array([1, 2, 3])
print(a * a, a @ a)
print(np.array([0.1, 0.2]).sum() == 0.3, np.isclose(np.array([0.1, 0.2]).sum(), 0.3))
print(np.nan == np.nan, np.array([np.nan]).max())
```

**A.** `[1 4 9] 14`, then `False True`, then `False nan`. `a * a` is element-wise squares, while `a @ a` for two 1-D vectors is the dot product 1+4+9 = 14. The float sum is 0.30000000000000004, so `== 0.3` is False and `isclose` is True. `NaN` is never equal to itself, and any max/sum that includes NaN becomes NaN (use `np.nanmax`). (Verified on NumPy 2.5.4.)

## [376. NumPy Broadcasting](../../python-notes/13-ai-ml/376-numpy-broadcasting.md)

**Q1. What are the broadcasting rules?**

**A.** Align shapes from the right, pad the shorter with 1s on the left. For each dimension the sizes must be equal or one of them must be 1. A size of 1 is stretched. Otherwise NumPy raises `ValueError`.

**Q2. Does broadcasting copy data?**

**A.** No. NumPy uses stride 0 on the stretched axis, so the memory is not duplicated. Only the result array is allocated (unless you use `out=` or in-place ops).

**Q3. How do you compute all pairwise distances without loops?**

**A.** `diff = p[:, None, :] - p[None, :, :]` gives shape (n,n,d); then `np.sqrt((diff**2).sum(-1))`. Memory is O(n²·d), so for huge n use `scipy.spatial.distance.cdist` or chunking.

**Q4. Why subtract the max in softmax?**

**A.** `exp(1000)` overflows to `inf`. Subtracting the row max (`logits - logits.max(axis=1, keepdims=True)`, a broadcast) keeps numbers small and the result is mathematically the same. Needs `keepdims=True` so the shape is (n,1) and broadcasts per row.

**Q5. What does `keepdims=True` do and why is it important?**

**A.** It keeps the reduced axis as size 1 (shape (n,1) instead of (n,)), so the result broadcasts back correctly against the original array. Without it, `x - x.mean(axis=1)` on a (n,f) array fails or gives wrong pairing.

**Q. Tricky interview question**

```python
# What will this output?
import numpy as np
a = np.zeros(3)                  # shape (3,)
b = np.ones((3, 1))              # shape (3, 1)
print((a + b).shape)
print(np.array([1, 2, 3]) + np.array([[1], [2]]))
```

**A.** `(3, 3)` and `[[2 3 4] [3 4 5]]` (printed as two rows). `(3,)` is padded to `(1,3)`, and `(3,1)` is stretched across columns, so the result is a full 3x3 grid, not 3 elements. People expect `(3,)` because they think both are 'length 3'. The second line: shape `(3,)` with `(2,1)` gives `(2,3)`; row 1 adds 1, row 2 adds 2. Verified by running on NumPy 2.5.

## [377. Pandas — Complete Guide](../../python-notes/13-ai-ml/377-pandas-complete-guide.md)

**Q1. What is the difference between `loc` and `iloc`?**

**A.** `loc` is label-based (index labels, inclusive end in slices); `iloc` is position-based (0..n-1, exclusive end). After filtering, labels and positions differ, which is the usual source of bugs.

**Q2. How do you handle missing data?**

**A.** Detect with `isna()`, remove with `dropna(subset=[...])`, or fill with `fillna(value)`/forward-fill. Decide per column: drop a row if the key is missing, fill a numeric measure with median, keep NaN if the model handles it.

**Q3. How do merges work and what are the join types?**

**A.** `df.merge(other, on="key", how=...)`: `inner` (only matching), `left` (all left rows), `right`, `outer` (everything). Use `validate="many_to_one"` to catch accidental duplicate keys that would multiply rows.

**Q4. How do you work with a file bigger than RAM?**

**A.** Read in chunks (`read_csv(chunksize=...)`), choose smaller dtypes (`category`, `int32`), read only needed columns (`usecols`), or switch to Parquet, Polars or DuckDB.

**Q5. Why is `apply(axis=1)` slow?**

**A.** It calls a Python function per row, so there is no vectorisation. Prefer column maths, `np.where`/`np.select`, string accessors `.str`, or `map` with a dict.

**Q. Tricky interview question**

```python
# What will this output? (pandas 3.x)
import pandas as pd
df = pd.DataFrame({"a": [1, 2, 3], "b": [4, 5, 6]})
sub = df[df["a"] > 1]
sub["b"] = 0
print(df["b"].tolist(), sub["b"].tolist())
df2 = pd.DataFrame({"a": [1, 2, None]})
print((df2["a"] == df2["a"]).tolist(), df2.dropna().shape)
```

**A.** `[4, 5, 6] [0, 0]` then `[True, True, False] (2, 1)`. In pandas 3 (Copy-on-Write is always on) changing `sub` NEVER changes `df`, and there is no `SettingWithCopyWarning` any more. In pandas 1.x/2.x this was a confusing warning and sometimes modified the original. Second part: the NaN row compares unequal even to itself (`False`), and `dropna()` leaves 2 rows. Verified on pandas 3.1.1. Version note: pandas 3 also makes text columns the new `str` dtype instead of `object`.

## [378. DataFrame + Series](../../python-notes/13-ai-ml/378-dataframe-series.md)

**Q1. Series vs DataFrame vs ndarray?**

**A.** ndarray is raw typed numbers with positions only. Series adds an index and a name to a 1-D array. DataFrame is a table of Series with a shared index and a dtype per column (mixed types allowed).

**Q2. `loc` vs `iloc` vs `at`/`iat`?**

**A.** `loc` = labels, `iloc` = positions, `at`/`iat` = fast scalar access by label/position. Use `at` in tight loops and `loc`/`iloc` for slices.

**Q3. What is the index for and when should you set it?**

**A.** It labels rows for fast lookup and alignment. Set it to a unique key (`set_index("user_id")`) when you look up or join by that key; keep the default RangeIndex when rows have no natural key.

**Q4. What is `category` dtype?**

**A.** A column with few repeated string values stored as integer codes + a lookup table. It uses far less memory and is faster for groupby (e.g. plan names, cities, status).

**Q5. How do you convert a DataFrame for an API?**

**A.** `df.to_dict(orient="records")` gives a list of row dicts. Replace NaN with None and numpy scalars with Python types first. For a single row use `df.loc[key].to_dict()`.

**Q. Tricky interview question**

```python
# What will this output?
import pandas as pd
s = pd.Series([1, 2, 3], index=[2, 1, 0])
print(s[0], s.iloc[0])
a = pd.Series([1, 2], index=["x", "y"])
b = pd.Series([10, 20], index=["y", "x"])
print((a + b).to_dict())
```

**A.** `3 1` then `{'x': 21, 'y': 12}`. With an integer index `s[0]` means label 0 (value 3), while `iloc[0]` means the first position (value 1). Addition aligns on labels, not positions: x pairs with x (1+20) and y with y (2+10), even though `b` is stored in the other order. If a label exists in only one Series the result is `NaN`.

## [379. Pandas Operations](../../python-notes/13-ai-ml/379-pandas-operations.md)

**Q1. `merge` vs `join` vs `concat`?**

**A.** `merge` joins on column values (SQL-style). `join` is a shortcut that joins on the index. `concat` stacks frames vertically (`axis=0`) or side by side (`axis=1`) with no key matching.

**Q2. `apply` vs `map` vs vectorised?**

**A.** Vectorised column maths is fastest, `map` (dict or function) works per value of one column, `apply(axis=1)` runs a Python function per row and is the slowest. Reach for `np.where`, `np.select` and `.str` first.

**Q3. `transform` vs `agg` in groupby?**

**A.** `agg` reduces each group to one row. `transform` returns a result with the same length as the input (like a window function): for example `amount / groupby('city').amount.transform('sum')` gives each row's share of its city.

**Q4. What does `pivot_table` do and how is it different from `groupby`?**

**A.** It groups by two axes and spreads one of them into columns (cross-tab), with `aggfunc` and `fill_value`. `groupby` gives a long format; pivot gives wide format. `melt` goes back from wide to long.

**Q5. Why does a chained assignment on a filtered frame behave oddly?**

**A.** In pandas < 3 filtering may return a view or a copy, so `df[mask]["x"] = 1` could silently do nothing and raised `SettingWithCopyWarning`. In pandas 3 Copy-on-Write makes it always a copy. Use `df.loc[mask, "x"] = 1` to change the original on purpose.

**Q. Tricky interview question**

```python
# What will this output?
import pandas as pd
df = pd.DataFrame({"g": ["a", "a", "b"], "v": [1, 2, 3]})
print(df.groupby("g").sum().columns.tolist())
print(df.groupby("g", as_index=False)["v"].sum().to_dict("list"))
a = pd.DataFrame({"k": [1, 2]}); b = pd.DataFrame({"k": [2, 3]})
print(len(a.merge(b)), len(a.merge(b, how="outer")))
```

**A.** `['v']`, then `{'g': ['a', 'b'], 'v': [3, 3]}`, then `1 3`. `groupby('g')` moves `g` into the index, so it is not a column any more (use `as_index=False` or `reset_index()` to keep it). `merge` defaults to `how='inner'`, so only key 2 survives (1 row); `outer` keeps keys 1, 2, 3 (3 rows). Verified on pandas 3.1.1.

## [380. Pandas GroupBy](../../python-notes/13-ai-ml/380-pandas-groupby.md)

**Q1. What is the split-apply-combine pattern?**

**A.** `groupby` splits data by key, applies a function to each group, and combines the outputs. `agg` shrinks each group to one row, `transform` returns the same shape as the input, `filter` keeps or removes whole groups, and `apply` is the flexible (but slower) catch-all.

**Q2. What is the difference between `agg` and `transform`?**

**A.** `agg` returns one value per group (result has one row per group). `transform` returns one value per original row (result has the same index as the input), so you can add it as a new column, for example the group mean next to each row.

**Q3. How do you get several named statistics in one call?**

**A.** Named aggregation: `df.groupby("city").agg(orders=("order_id", "count"), revenue=("amount", "sum"))`. It gives clean column names with no MultiIndex columns.

**Q4. How do you get the top N rows per group?**

**A.** Sort first, then `groupby(...).head(n)`; or use `groupby(...).nlargest`; or `rank()` inside each group and filter on the rank.

**Q5. `size()` vs `count()`?**

**A.** `size()` counts rows including NaN and returns a Series; `count()` counts non-null values per column and returns a DataFrame (or Series for one column).

**Q. Tricky interview question**

```python
# What will this output?
import pandas as pd
df = pd.DataFrame({"k": ["a", "a", "b"], "v": [1.0, None, 4.0]})
print(df.groupby("k").size().tolist())
print(df.groupby("k")["v"].count().tolist())
print(df.groupby("k")["v"].mean().tolist())
```

**A.** `[2, 1]`, `[1, 1]`, `[1.0, 4.0]`. `size()` counts ALL rows in the group, including NaN, so group "a" has 2. `count()` counts only non-null values, so "a" has 1. `mean()` skips NaN, so the mean of `[1.0, NaN]` is 1.0, not 0.5. This difference is a classic bug source in reports.

## [381. Pandas Merge + Join](../../python-notes/13-ai-ml/381-pandas-merge-join.md)

**Q1. What is the difference between `merge`, `join` and `concat`?**

**A.** `merge` joins on column values (like SQL), `join` is a shortcut for joining on the index (left join by default), and `concat` stacks frames along an axis without matching keys.

**Q2. How do you find rows that failed to match?**

**A.** Use `indicator=True` and filter `_merge == "left_only"`, or do a left join and check for NaN in the right-side columns.

**Q3. What does `validate` do?**

**A.** It checks the key relationship (`one_to_one`, `one_to_many`, `many_to_one`, `many_to_many`) and raises `MergeError` if violated. It protects against silent row explosion.

**Q4. Why does my row count grow after a left join?**

**A.** The right table has duplicate keys. Each left row is repeated for every matching right row. De-duplicate the right side or validate.

**Q5. How to merge when the key columns have different names?**

**A.** `left_on="home_city", right_on="city_id"`, then drop the extra key column.

**Q. Tricky interview question**

```python
# What will this output?
import pandas as pd
l = pd.DataFrame({"k": [1, 1, 2], "a": ["x", "y", "z"]})
r = pd.DataFrame({"k": [1, 1, 3], "b": ["p", "q", "r"]})
print(len(l.merge(r, on="k")))
print(len(l.merge(r, on="k", how="left")))
print(len(l.merge(r, on="k", how="outer")))
```

**A.** `4`, `5`, `6`. Inner: key 1 appears twice on each side, so 2 x 2 = 4 rows; keys 2 and 3 have no match. Left: those 4 plus the unmatched left row with k=2, so 5. Outer: 4 plus unmatched k=2 (left) and k=3 (right), so 6. Joins on non-unique keys produce a cartesian product per key.

## [382. Data Cleaning with Pandas](../../python-notes/13-ai-ml/382-data-cleaning-with-pandas.md)

**Q1. `dropna` vs `fillna` — how do you choose?**

**A.** Drop when the row is useless without that field (no date, no id) or missing data is tiny and random. Fill when the row is still valuable: median for skewed numbers, mean for symmetric ones, a constant like "Unknown" for categories, forward-fill for time series. Always record how many values you changed.

**Q2. What does `errors="coerce"` do in `to_numeric`/`to_datetime`?**

**A.** Invalid values become NaN/NaT instead of raising. It lets the pipeline survive bad rows, but you must then count and handle the new NaNs, otherwise you hide data problems.

**Q3. `drop_duplicates()` vs `drop_duplicates(subset=["order_id"], keep="last")`?**

**A.** The first removes only rows identical in all columns. The second treats rows with the same `order_id` as duplicates and keeps the newest (last) one. Use `subset` for business keys.

**Q4. Why convert a text column to `category`?**

**A.** A column like `status` with 3 distinct values repeated 10 million times stores each string separately as text. `category` stores small integer codes plus one lookup table: large memory savings and faster `groupby`.

**Q5. How do you spot outliers?**

**A.** `describe()`, boxplots, the IQR rule (below Q1 - 1.5*IQR or above Q3 + 1.5*IQR) or z-scores. Then decide: cap with `clip`, remove, or keep if valid (a real Rs 5 lakh order).

**Q. Tricky interview question**

```python
import pandas as pd
import numpy as np

s = pd.Series([1, np.nan, 3])
print(s.sum(), s.mean(), (s == s).all(), np.nan == np.nan)
```

**A.** `4.0 2.0 False False`. Pandas skips NaN in `sum`/`mean` by default (`skipna=True`), so sum=4.0 and mean=2.0. But `NaN == NaN` is always False, so `s == s` is False at the NaN position and `.all()` is False. Use `isna()` to test for missing values, never `== np.nan`.

## [383. Matplotlib Basics](../../python-notes/13-ai-ml/383-matplotlib-basics.md)

**Q1. What are Figure and Axes?**

**A.** `Figure` is the whole canvas/window. `Axes` is one plot inside it (with x-axis, y-axis, title, data). A figure can have many axes; `plt.subplots(2, 2)` makes four.

**Q2. `pyplot` API vs object-oriented API?**

**A.** `pyplot` (`plt.plot`) tracks a "current" figure and axes in global state, handy for notebooks. The object-oriented API (`ax.plot`) is explicit and recommended for scripts, functions, and servers.

**Q3. How do you generate charts on a server without a display?**

**A.** Use the `Agg` backend (`matplotlib.use("Agg")`) and `savefig` to a file or `BytesIO`. Use the `Figure` class to avoid global state and close figures.

**Q4. How do you plot a pandas DataFrame?**

**A.** `df.plot(kind="bar", ax=ax)` uses Matplotlib under the hood. Pass `ax` to control where it draws.

**Q5. Why is Matplotlib not thread-safe?**

**A.** `pyplot` keeps global state (current figure). Concurrent requests can draw on each other's figures. Use independent `Figure` objects per request or a lock.

**Q. Tricky interview question**

```python
# What will this output?
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
plt.plot([1, 2])
plt.plot([3, 4])
print(len(plt.gca().lines), len(plt.get_fignums()))
fig, ax = plt.subplots()
print(len(plt.get_fignums()))
```

**A.** `2 1`, then `2`. Without creating a figure, `plt.plot` makes one implicit figure and axes; the second call draws on the same current axes, so there are 2 lines and 1 figure. `plt.subplots()` creates a second figure, so there are now 2 open figures. This hidden "current figure" state is why the object-oriented API is safer.

## [384. Seaborn Basics](../../python-notes/13-ai-ml/384-seaborn-basics.md)

**Q1. What is the relationship between Seaborn and Matplotlib?**

**A.** Seaborn is a high-level layer over Matplotlib. It returns Matplotlib objects (`Axes` or `FacetGrid` wrapping a `Figure`), so you can customize with normal Matplotlib calls.

**Q2. Axes-level vs figure-level functions?**

**A.** Axes-level (`scatterplot`, `barplot`, `histplot`, `boxplot`, `heatmap`) draw on one `Axes` and accept `ax=`. Figure-level (`relplot`, `displot`, `catplot`, `pairplot`) create their own figure, can facet into rows/columns with `col=`/`row=`, and return a `FacetGrid`.

**Q3. What is "tidy data" and why does Seaborn want it?**

**A.** One row per observation, one column per variable. Seaborn maps columns to x, y, hue, size, so long format works directly; wide format needs `melt`.

**Q4. How do you check correlations visually?**

**A.** `sns.heatmap(df.corr(numeric_only=True), annot=True)`; or `sns.pairplot(df)` for all pairwise scatter plots.

**Q5. What does `hue` do?**

**A.** It splits data by a column and colors each group differently, adding a legend automatically.

**Q. Tricky interview question**

```python
# What will this output?
import matplotlib
matplotlib.use("Agg")
import pandas as pd, seaborn as sns
d = pd.DataFrame({"x": [1, 1, 2, 2], "y": [10, 20, 30, 50]})
ax = sns.lineplot(data=d, x="x", y="y", errorbar=None)
print(ax.lines[0].get_ydata().tolist())
```

**A.** `[15.0, 40.0]`. The data has 4 rows, but the line has only 2 points. `lineplot` groups rows with the same x and plots their mean: (10+20)/2 = 15 and (30+50)/2 = 40. Seaborn aggregates by default, so what you see is not the raw data.

## [385. Scikit-learn Overview](../../python-notes/13-ai-ml/385-scikit-learn-overview.md)

**Q1. What is the sklearn estimator API?**

**A.** Estimators have `fit(X, y)`. Predictors add `predict(X)` (and `predict_proba`, `score`). Transformers add `transform(X)` (and `fit_transform`). Hyperparameters go in `__init__`; learned values end with `_`.

**Q2. What is data leakage and how does a Pipeline help?**

**A.** Leakage is when information from the test set influences training (for example scaling with the full-data mean). A Pipeline refits every step only on the training part inside each CV fold.

**Q3. Why `random_state` and `stratify`?**

**A.** `random_state` makes splits reproducible. `stratify=y` keeps the class proportions the same in train and test, important for imbalanced labels.

**Q4. Which metric for imbalanced classification?**

**A.** Precision, recall, F1, PR-AUC or ROC-AUC, chosen by business cost (missed fraud vs false alarms). Not plain accuracy.

**Q5. How do you deploy a sklearn model?**

**A.** `joblib.dump(pipeline, "model.joblib")`, load once at app startup, validate input with Pydantic, and call `predict` in a sync endpoint. Pin the sklearn version: a model pickled with one version may not load in another. Never load pickles from untrusted sources.

**Q. Tricky interview question**

```python
# What will this output?
import numpy as np
from sklearn.dummy import DummyClassifier
from sklearn.metrics import accuracy_score
y = np.array([0] * 95 + [1] * 5)
d = DummyClassifier(strategy="most_frequent").fit(np.zeros((100, 1)), y)
print(accuracy_score(y, d.predict(np.zeros((100, 1)))))
from sklearn.preprocessing import StandardScaler
print(hasattr(StandardScaler(), "scale_"))
```

**A.** `0.95`, then `False`. The dummy model always predicts the majority class, so it is right 95% of the time while never finding a single positive: this is why accuracy misleads on imbalanced data. Second line: learned attributes (ending with `_`, like `scale_`, `coef_`) exist only after `fit()`, so an unfitted `StandardScaler` does not have `scale_`.

## [386. OpenAI SDK — Complete Guide](../../python-notes/13-ai-ml/386-openai-sdk.md)

**Q1. What is `temperature` and how does it affect output?**

**A.** Temperature controls randomness of token selection. 0 = deterministic (always picks highest probability token — same output every time). 0.7 = moderate creativity (good for conversational AI). 1.0 = more varied. 2.0 = very random/creative, may be incoherent. For classification/extraction: use 0. For creative writing: 0.7-1.0. For code generation: 0.2-0.4. Note: even at temperature=0, model can be non-deterministic due to parallel processing — not truly 100% reproducible.

**Q2. What is the difference between `max_tokens` and context window?**

**A.** Context window** = total tokens the model can "see" at once: input + output. GPT-4o-mini: 128K tokens ≈ 100K words. **max_tokens** = maximum tokens in the **response** (output only). If you don't set it, model uses its default (usually 4096). If your prompt is 10K tokens and max_tokens=5000, you need a 15K+ context window. Always estimate your prompt tokens with `tiktoken` before sending to avoid truncation.

**Q3. What is structured output and when should you use it over prompt-based JSON?**

**A.** Structured output (`response_format=PydanticModel` with `.beta.chat.completions.parse()`) guarantees the model returns valid JSON matching your schema — no parsing errors, no hallucinated fields. Prompt-based JSON (`"Return as JSON: {field: value}"`) can fail (invalid JSON, missing fields, extra text). Use structured output when: you need reliable machine-readable output, schema is known in advance, or JSON parsing failures would break your app. For exploration/chat: plain text is fine.

**Q4. How does tool calling (function calling) work?**

**A.** (1) Send messages + tool definitions (JSON schemas). (2) Model returns `finish_reason="tool_calls"` with tool name + arguments. (3) You execute the tool with those arguments. (4) Send result back as `{"role": "tool", "tool_call_id": "...", "content": "result"}`. (5) Model returns final text response. MUST include `tool_call_id` in step 4. Loop continues until `finish_reason="stop"`. Model never actually executes tools — it just tells you what to call.

**Q5. How do you handle streaming in FastAPI?**

**A.** Use `StreamingResponse` with an async generator. Set `stream=True` in `client.chat.completions.create()`. Iterate chunks with `async for chunk in stream:`. Yield Server-Sent Events (SSE) format: `yield f"data: {json.dumps({'token': token})}\n\n"`. Send `data: [DONE]\n\n` at end. On client: use `EventSource` (JS) or `httpx` async streaming (Python). For mobile/app clients: Vercel AI SDK handles SSE parsing automatically.

**Q. Tricky interview question**

**Q**: GPT-4o vs GPT-4o-mini — when do you use which? What's the cost difference?

**A.**

- **GPT-4o**: $2.50/1M input, $10/1M output. Use for: complex reasoning, code generation, nuanced analysis.
- **GPT-4o-mini**: $0.15/1M input, $0.60/1M output — **~17x cheaper on input, ~17x cheaper on output**. Use for: simple extraction, classification, summarization, high-volume operations.
- Rule: start with gpt-4o-mini, move to gpt-4o only when quality is insufficient. For RAG (retrieval + generation): gpt-4o-mini is usually fine. For agentic reasoning: gpt-4o may be needed.

## [387. Anthropic Python SDK](../../python-notes/13-ai-ml/387-anthropic-python-sdk.md)

**Q1. How is conversation memory handled?**

**A.** The API is stateless. You resend the full `messages` list (user and assistant turns) on every call. You can reduce cost with prompt caching and long-context tools such as compaction.

**Q2. How do you stream a response?**

**A.** `with client.messages.stream(...) as s: for text in s.text_stream`. Use `s.get_final_message()` to get the complete message. For long outputs, streaming is recommended to avoid HTTP timeouts.

**Q3. How does tool use work?**

**A.** You send tool schemas. If Claude decides to call one, the response has `stop_reason == "tool_use"` and `tool_use` blocks with `id`, `name`, `input`. You run the function, then send a user message with `tool_result` blocks (matching `tool_use_id`), and loop until the stop reason is not `tool_use`.

**Q4. Which errors should you handle?**

**A.** `RateLimitError` (429, honor `retry-after`), `APIConnectionError`, `APITimeoutError`, `AuthenticationError` (401), `BadRequestError` (400), and the general `APIStatusError`. Catch the specific ones first. Also check `stop_reason` for `refusal` and `max_tokens`.

**Q5. Sync vs async client?**

**A.** `Anthropic` blocks the thread; `AsyncAnthropic` is for `async def` code (FastAPI, many concurrent calls). Never call the blocking client inside `async def` endpoints.

**Q. Tricky interview question**

```python
# What will this output? (no network needed)
import anthropic
c = anthropic.Anthropic(api_key="k")
print(c.max_retries, c.timeout.read)
```

**A.** `2 600`. By default the SDK retries failed requests twice (connection errors, 408, 409, 429 and 5xx) with exponential backoff, and the default timeout is 10 minutes (600 seconds). So with timeouts and retries a single slow call can take up to about 3 x 600 seconds. In production set a shorter `timeout=` and decide `max_retries=` on purpose.

## [388. LangChain in Python](../../python-notes/13-ai-ml/388-langchain-in-python.md)

**Q1. What is a Runnable and what is LCEL?**

**A.** A Runnable is any component with `invoke`, `batch`, `stream` (and async versions). LCEL composes Runnables with `|` into a `RunnableSequence` (or `RunnableParallel` with a dict), so streaming, batching and async work for the whole chain automatically.

**Q2. How do you get structured output?**

**A.** Two ways: a `PydanticOutputParser` that adds format instructions to the prompt and parses the text, or the chat model's `with_structured_output(Schema)`, which uses the provider's native tool/JSON features and is usually more reliable.

**Q3. How does LangChain call tools?**

**A.** Define tools with `@tool` (name, docstring and type hints become the schema). Bind them with `llm.bind_tools([...])`. The model returns `tool_calls` in the AIMessage; you execute them and send `ToolMessage` results back, or let an agent framework (LangGraph / `create_agent`) run the loop.

**Q4. LangChain vs calling the provider SDK directly?**

**A.** SDK direct is simpler, fewer dependencies, and exposes new features first. LangChain helps when you need provider swapping, shared abstractions (retrievers, parsers, tracing with LangSmith), or complex chains. For a single prompt and model, the plain SDK is often enough.

**Q5. How do you make a chain production-ready?**

**A.** Build once, use async (`ainvoke`/`astream`), add timeouts and `with_retry` / `with_fallbacks`, validate outputs with Pydantic, log with tracing, and keep API keys in environment variables.

**Q. Tricky interview question**

```python
# What will this output?
from langchain_core.prompts import ChatPromptTemplate
p = ChatPromptTemplate.from_messages([("system", "Rules: {rules}"), ("human", "{text}")])
print(sorted(p.input_variables))
p2 = p.partial(rules="be brief")
print(p2.input_variables)
print(p2.invoke({"text": "hello"}).to_messages()[0].content)
```

**A.** `['rules', 'text']`, then `['text']`, then `Rules: be brief`. `partial()` returns a NEW prompt with one variable pre-filled, so only `text` is still required. The original `p` is not changed (templates are immutable-style). This is how `format_instructions` is attached in the advanced example.

## [389. LlamaIndex Basics](../../python-notes/13-ai-ml/389-llamaindex-basics.md)

**Q1. What is the difference between a Document and a Node?**

**A.** A Document is a whole source (a PDF, a page). A Node is a chunk of a Document with metadata and relationships (previous/next). Indexes store Nodes.

**Q2. Retriever vs query engine?**

**A.** A retriever only returns the relevant nodes. A query engine = retriever + response synthesizer (LLM) that returns a final answer.

**Q3. LlamaIndex vs LangChain?**

**A.** LlamaIndex focuses on data ingestion, indexing and retrieval (RAG). LangChain is broader (chains, agents, tools). They can be combined.

**Q4. What is `similarity_top_k`?**

**A.** How many most-similar chunks are retrieved and given to the LLM. More gives more context but more cost/noise.

**Q5. How do you keep costs low?**

**A.** Persist the index, use a cheaper embedding model, tune chunk size, use `top_k` of 3 to 5, and cache frequent answers.

**Q. Tricky interview question**

**Q**: A RAG bot answers "I don't know" although the answer exists in your PDF. Name likely causes.

**A.** (1) Chunks too small or too large, so the answer sentence is split from its context; tune `chunk_size` and `chunk_overlap`. (2) `similarity_top_k` is too low, so the right chunk is not retrieved. (3) Different embedding models used at index time and query time. (4) PDF text extraction failed (scanned images, tables). (5) The prompt told the LLM to answer only from context and the retrieved context was wrong. Debug by printing `response.source_nodes` and their scores first; retrieval problems are far more common than LLM problems.

## [390. Hugging Face Transformers](../../python-notes/13-ai-ml/390-hugging-face-transformers.md)

**Q1. What is a tokenizer and why is it needed?**

**A.** Models only understand numbers. A tokenizer splits text into subword tokens and maps them to integer ids (plus special tokens like `[CLS]`). Each model needs its own matching tokenizer.

**Q2. `pipeline` vs `AutoModel`?**

**A.** `pipeline` is a quick wrapper (tokenize, run, post-process). `AutoModel...` gives control for batching, custom post-processing, fine-tuning and performance tuning.

**Q3. What are logits?**

**A.** Raw, unnormalized scores from the last layer. `softmax(logits)` gives probabilities that sum to 1.

**Q4. What does `.eval()` do?**

**A.** Switches layers like dropout and batch-norm to inference behaviour. It is different from `torch.no_grad()`, which only stops gradient tracking. Use both.

**Q5. How do you run big models on small hardware?**

**A.** Use smaller/distilled models, half precision (`torch_dtype`/`dtype` float16/bfloat16), quantization (bitsandbytes), batching, or hosted inference. Note: the argument name for dtype changed across versions, check the docs for your installed version.

**Q. Tricky interview question**

**Q**: Why does `clf("I love this")` give a different score when called alone versus in a batch with a longer sentence?

**A.** Batches are padded to the longest text, and padding is masked with `attention_mask`, so mathematically the result should be the same. In practice tiny differences (for example 0.99988 versus 0.99984 in our run) appear from floating-point operations on different tensor shapes. The label should not change. If a label does flip, check that `attention_mask` is passed (use `model(**enc)`, not only `input_ids`), that the model is in `eval()` mode, and that truncation is consistent.

## [391. tokenizers Library](../../python-notes/13-ai-ml/391-tokenizers-library.md)

**Q1. BPE vs WordPiece vs Unigram?**

**A.** BPE merges the most frequent pair of symbols repeatedly. WordPiece merges the pair that maximizes training-data likelihood (BERT). Unigram starts large and prunes tokens by loss (SentencePiece, T5).

**Q2. Why subwords and not words or characters?**

**A.** Words give a huge vocabulary and unknown tokens. Characters give very long sequences. Subwords balance both.

**Q3. What are offsets used for?**

**A.** They map each token back to character positions in the original text: highlighting, NER, question answering spans.

**Q4. What is the attention mask?**

**A.** A list of 1/0 telling the model which positions are real tokens and which are padding.

**Q5. Why is `tokenizers` fast?**

**A.** It is written in Rust, uses parallelism in `encode_batch`, and avoids Python overhead. Set `TOKENIZERS_PARALLELISM=false` if you fork processes (avoids a warning/deadlock).

**Q. Tricky interview question**

**Q**: What does this print for the vocabulary `{"[UNK]": 0, "play": 1, "##ing": 2}` with a WordPiece model?

```python
from tokenizers import Tokenizer, models, pre_tokenizers
tok = Tokenizer(models.WordPiece({"[UNK]": 0, "play": 1, "##ing": 2}, unk_token="[UNK]"))
tok.pre_tokenizer = pre_tokenizers.Whitespace()
print(tok.encode("playing").tokens, tok.encode("played").tokens)
```

**A.**

```
['play', '##ing'] ['[UNK]']
```
WordPiece matches the longest known prefix, then continues with `##` pieces. "played" would need `##ed` which is missing, so the WHOLE word becomes `[UNK]` (not `play` + `[UNK]`). This is a known WordPiece behaviour, and is one reason byte-level BPE (GPT style) never produces unknowns.

## [392. sentence-transformers](../../python-notes/13-ai-ml/392-sentence-transformers.md)

**Q1. Bi-encoder vs cross-encoder?**

**A.** A bi-encoder (SentenceTransformer) embeds each text separately, so you can precompute corpus vectors and search fast. A cross-encoder reads the pair together (more accurate but slow). Common pattern: bi-encoder for top 50, cross-encoder to re-rank.

**Q2. What is cosine similarity?**

**A.** The cosine of the angle between two vectors: dot(a, b) / (|a| |b|). With normalized vectors it equals the dot product.

**Q3. What dimension are the vectors and why does it matter?**

**A.** all-MiniLM-L6-v2 gives 384 numbers. Dimension decides vector DB storage/RAM (4 bytes x dim per vector) and must match the index definition.

**Q4. How do you search millions of vectors?**

**A.** Use an approximate nearest neighbor index (FAISS, pgvector, Qdrant, Pinecone, Chroma) instead of brute force.

**Q5. How do you support Hindi/multilingual text?**

**A.** Use a multilingual model such as `paraphrase-multilingual-MiniLM-L12-v2` or a newer multilingual embedding model. English-only models handle Hindi poorly.

**Q. Tricky interview question**

**Q**: Why does `util.cos_sim(a, b)` of two unrelated sentences sometimes give a small negative number, and why can two opposite sentences ("I love it" / "I hate it") score high?

**A.** Cosine similarity ranges from -1 to 1, so unrelated texts land near 0 and can dip slightly below. Embedding models learn topical/semantic closeness, not logical truth, so sentences about the same subject with opposite sentiment still sit near each other. If sentiment or negation matters, add a cross-encoder or a classifier on top; do not trust bi-encoder similarity alone for contradictions.

## [393. chromadb](../../python-notes/13-ai-ml/393-chromadb.md)

**Q1. What is the default distance in Chroma?**

**A.** Squared L2 (`l2`). Set `cosine` or `ip` through the collection configuration for text embeddings that were trained for cosine similarity.

**Q2. What does Chroma use for fast search?**

**A.** An HNSW (Hierarchical Navigable Small World) graph index for approximate nearest neighbours. It trades a small accuracy loss for large speed gains.

**Q3. Chroma vs Pinecone vs FAISS?**

**A.** FAISS is a library (index only, no metadata or persistence layer). Pinecone is a managed cloud service. Chroma is an open-source database with metadata filters and simple persistence, good for prototypes and small to medium data.

**Q4. How do you filter results?**

**A.** `where` filters on metadata (`{"dept": "hr"}`, operators like `$gt`, `$in`), and `where_document` filters on text (`{"$contains": "refund"}`).

**Q5. How should I chunk documents?**

**A.** Split into 200 to 500 token pieces with a small overlap, keep the source id in metadata, and re-ingest by deleting old chunks first.

**Q. Tricky interview question**

**Q**: Cosine distance in Chroma is `1 - cosine_similarity`. A query vector is `[1, 0]`. Which document is returned first?

```python
# doc1 = [2, 0]     doc2 = [0.9, 0.5]     doc3 = [-1, 0]
# collection space = "cosine", n_results = 1
```

**A.** `doc1`. Cosine only measures the angle. `[2, 0]` points the same way as `[1, 0]` so its similarity is 1.0 and its distance is 0.0, even though its length is different. `doc2` has distance about 0.13 and `doc3` has distance 2.0. With `l2` (Euclidean) space the answer would change because length matters there (distance from `[1, 0]` to `[2, 0]` is 1 and to `[0.9, 0.5]` about 0.51, so `doc2` wins).

## [394. pinecone-client](../../python-notes/13-ai-ml/394-pinecone-client.md)

**Q1. What is a vector database and why not use SQL?**

**A.** It stores embeddings and answers nearest-neighbour queries with approximate indexes (like HNSW) in milliseconds. SQL `WHERE` and `ORDER BY` cannot rank by meaning. (pgvector adds it to Postgres.)

**Q2. What does `upsert` do?**

**A.** Inserts a vector if the id is new, overwrites it if the id exists. It is idempotent: sending the same batch twice gives the same state, which makes retries safe.

**Q3. What are namespaces?**

**A.** Partitions inside one index. Queries only search one namespace. Typical use is multi-tenant SaaS (one namespace per customer) or separating dev/prod data without paying for two indexes.

**Q4. Which metric should I choose?**

**A.** Use the metric the embedding model was trained for. For OpenAI and most text models, `cosine`. Normalised vectors give the same ranking with `dotproduct`. `euclidean` is for models trained with L2 distance.

**Q5. How do you combine semantic search with filters?**

**A.** Pass `filter={"topic": {"$eq": "refund"}}`. Pinecone applies the metadata filter during the search, so you still get `top_k` results from the allowed subset.

**Q. Tricky interview question**

```python
# What happens?
index.upsert(vectors=[{"id": "a", "values": [1, 0, 0]}])
index.upsert(vectors=[{"id": "a", "values": [0, 1, 0]}])
stats = index.describe_index_stats()
print(stats.total_vector_count)
```

**A.** `1`. `upsert` means "update or insert". The second call overwrites the vector stored under id `"a"`, it does not add a second one. Note that Pinecone is eventually consistent: right after an upsert, `describe_index_stats()` or a query may take a moment to show the change. Also, after overwriting, a query for `[1, 0, 0]` will no longer find `"a"` as a perfect match. (Semantics from Pinecone's documented behaviour; not run here.)

## [395. FAISS](../../python-notes/13-ai-ml/395-faiss.md)

**Q1. What is the difference between a Flat index and IVF?**

**A.** Flat compares the query with every vector: exact, O(n). IVF clusters the data (`nlist` cells) and searches only the `nprobe` nearest cells: approximate but much faster. IVF needs `train()`.

**Q2. How do you do cosine similarity in FAISS?**

**A.** Normalise vectors to length 1 with `faiss.normalize_L2` and use `IndexFlatIP`. Inner product of unit vectors equals cosine similarity.

**Q3. Does FAISS store my text or metadata?**

**A.** No. It stores only vectors. You keep a separate mapping (dict, SQL table) from FAISS ids to documents. `IndexIDMap` lets you use your own int64 ids.

**Q4. FAISS vs Pinecone?**

**A.** FAISS is a library inside your process: free, fast, you handle persistence, scaling and filters. Pinecone is a managed service with metadata filtering, namespaces and auto-scaling but costs money and adds network latency.

**Q5. How do you trade speed vs accuracy?**

**A.** Choose an approximate index (IVF, HNSW, PQ) and tune parameters: `nprobe` for IVF, `efSearch` for HNSW. Measure recall against a Flat index on a sample of queries.

**Q. Tricky interview question**

```python
import numpy as np, faiss
ix = faiss.IndexFlatL2(2)
ix.add(np.array([[0, 0]], dtype="float32"))
d, i = ix.search(np.array([[3, 4]], dtype="float32"), 1)
print(d, i)
print(ix.search(np.array([[3, 4]], dtype="float32"), 3))
```

**A.**

```
[[25.]] [[0]]
(array([[2.5000000e+01, 3.4028235e+38, 3.4028235e+38]], dtype=float32), array([[ 0, -1, -1]]))
```
The point (3, 4) is 5 units from the origin, but FAISS returns `25.0` because `IndexFlatL2` gives the squared distance (no square root, which is faster and keeps the same ranking). When you ask for more neighbours than exist, the extra ids are `-1` and their distances are the float32 maximum (about 3.4e38). Take `np.sqrt` yourself if you need real distance.

## [396. tiktoken](../../python-notes/13-ai-ml/396-tiktoken.md)

**Q1. What is a token?**

**A.** A sub-word unit from the model's vocabulary. Common words are 1 token, rare words split into several pieces. In English, about 4 characters or 0.75 words per token on average.

**Q2. What is BPE (Byte-Pair Encoding)?**

**A.** A method that starts from bytes and repeatedly merges the most frequent pairs into new vocabulary entries. This keeps the vocabulary small yet lets the model represent any text, including emoji and rare words.

**Q3. Why do Hindi or other non-English texts cost more?**

**A.** The vocabulary was built mostly from English-heavy data, so Devanagari text splits into many small pieces (about 1 token per character in our test). Newer encodings like `o200k_base` improve this, but the gap remains.

**Q4. How do you stay within a context window?**

**A.** Count tokens of system prompt + history + retrieved context + expected output (`max_tokens`). Trim the oldest history or the lowest-ranked chunks until the total fits.

**Q5. Does `tiktoken` work offline?**

**A.** Only after the vocabulary file is cached. The first `get_encoding` downloads it. For air-gapped servers, set the `TIKTOKEN_CACHE_DIR` environment variable to a pre-populated folder.

**Q. Tricky interview question**

```python
import tiktoken
e = tiktoken.get_encoding("cl100k_base")
print(e.encode("hello"), e.encode(" hello"), e.encode("Hello"))
print(e.encode("hello") == e.encode(" hello"))
print(len("tokenization"), len(e.encode("tokenization")))
```

**A.**

```
[15339] [24748] [9906]
False
12 2
```
Tokens are case sensitive and whitespace sensitive: `"hello"`, `" hello"` (with a leading space) and `"Hello"` are three different tokens with three different ids. That is why prompts with odd spacing can cost more, and why you must never compare token ids across different encodings. A 12-character word can be just 2 tokens.

## [397. PyTorch Basics](../../python-notes/13-ai-ml/397-pytorch-basics.md)

**Q1. What is autograd?**

**A.** PyTorch records each tensor operation in a graph. `backward()` walks the graph in reverse applying the chain rule to fill `.grad` for every tensor with `requires_grad=True`.

**Q2. `view` vs `reshape`?**

**A.** `view` needs contiguous memory and never copies. `reshape` returns a view when possible and copies otherwise.

**Q3. `model.train()` vs `model.eval()`?**

**A.** They switch layers like Dropout and BatchNorm between training and inference behaviour. `eval()` does not turn off gradients; `torch.no_grad()` does.

**Q4. Why save `state_dict` instead of the whole model?**

**A.** A state_dict holds only weights, so loading does not depend on pickled class paths. Use `weights_only=True` when loading to avoid executing untrusted pickles.

**Q5. PyTorch vs TensorFlow?**

**A.** PyTorch is dynamic and Pythonic, dominant in research and LLM work. TensorFlow/Keras has strong deployment tooling (TF Serving, TFLite). Both are widely used.

**Q. Tricky interview question**

**Q**: What is the output?

```python
import torch
a = torch.ones(3)
b = a.numpy()
b[0] = 5
c = a.clone()
c[1] = 9
x = torch.tensor(2.0, requires_grad=True)
y = x * x
y.backward()
y2 = x * x
y2.backward()
print(a, c, x.grad)
```

**A.**

```
tensor([5., 1., 1.]) tensor([5., 9., 1.]) tensor(8.)
```
`a.numpy()` shares memory, so changing `b` changed `a`. `clone()` copies, so changing `c[1]` does not touch `a` (but `c` was cloned after `b[0] = 5`, so it has 5 too). Gradients accumulate: the first backward adds 4, the second adds 4 more, so `x.grad` is 8, not 4. This is exactly why `zero_grad()` exists.

## [398. TensorFlow Basics](../../python-notes/13-ai-ml/398-tensorflow-basics.md)

**Q1. What is a tensor?**

**A.** An n-dimensional array with a dtype and shape (scalar, vector, matrix, ...). `tf.constant` is immutable, `tf.Variable` is mutable and trainable.

**Q2. Eager execution vs `tf.function`?**

**A.** TF 2.x runs eagerly (line by line, easy to debug). `@tf.function` traces the function into a graph for speed and deployment. Python side effects like `print` run only during tracing; use `tf.print` for runtime logging.

**Q3. TensorFlow vs PyTorch?**

**A.** PyTorch is more popular for research and has a Pythonic feel; TensorFlow has stronger deployment tooling (TF Serving, TF Lite, TF.js). Keras 3 can now run on multiple backends (TensorFlow, JAX, PyTorch).

**Q4. What do `compile` and `fit` do?**

**A.** `compile` sets optimizer, loss and metrics. `fit` runs the training loop: batches, forward pass, loss, gradients and weight updates for each epoch.

**Q5. How to prevent overfitting?**

**A.** More data, regularization/dropout, early stopping (`EarlyStopping` callback), validation split, simpler model, data augmentation.

**Q. Tricky interview question**

**Q**: What does this print, and why is `grad` possibly `None` in the second case?

```python
x = tf.Variable(3.0)
with tf.GradientTape() as t:
    y = x ** 2
print(t.gradient(y, x))          # (1)

c = tf.constant(3.0)
with tf.GradientTape() as t:
    y = c ** 2
print(t.gradient(y, c))          # (2)
```

**A.** (1) prints `tf.Tensor(6.0, shape=(), dtype=float32)` because `Variable`s are watched automatically. (2) prints `None` because a plain `tf.constant` is not tracked; you must call `t.watch(c)` inside the tape first. Also note that a `GradientTape` is released after one `.gradient()` call unless you create it with `persistent=True`.

## [399. Pydantic for AI Apps](../../python-notes/13-ai-ml/399-pydantic-for-ai-apps.md)

**Q1. Why validate LLM output at all?**

**A.** LLMs are probabilistic. Output can have wrong types, missing keys or invented labels. Validation turns "maybe valid text" into a typed object or a clear error.

**Q2. What is the difference between `model_validate` and `model_validate_json`?**

**A.** `model_validate` takes Python objects (dict). `model_validate_json` takes a JSON string and parses plus validates in one Rust step, which is faster and gives better errors for invalid JSON.

**Q3. How do you give the schema to the LLM?**

**A.** `Model.model_json_schema()`. Providers also accept it directly: OpenAI structured outputs (`response_format`) and tool/function definitions.

**Q4. Lax vs strict mode?**

**A.** Lax coerces compatible types (`"5"` to 5). Strict refuses (`ConfigDict(strict=True)` or `Field(strict=True)`). Use strict for money or IDs.

**Q5. How do you handle a bad reply?**

**A.** Catch `ValidationError`, put the error text in the next prompt, retry a few times, then fail with a clear exception.

**Q. Tricky interview question**

**Q**: What is the output?

```python
from pydantic import BaseModel
class M(BaseModel):
    n: int
    ok: bool = False
print(M(n="5"))
print(M(n=5.0))
print(M(n="1", ok="yes"))
try:
    M(n=5.7)
except Exception as e:
    print(type(e).__name__)
```

**A.**

```
n=5 ok=False
n=5 ok=False
n=1 ok=True
ValidationError
```
Pydantic v2 in default (lax) mode coerces `"5"` and `5.0` to `5`, and `"yes"` to `True`. But `5.7` has a fractional part, so converting to int would lose data and it raises `ValidationError`.

## [400. FastAPI for AI APIs](../../python-notes/13-ai-ml/400-fastapi-for-ai-apis.md)

**Q1. SSE or WebSocket for LLM streaming?**

**A.** SSE is simpler: one-way server to client over plain HTTP, auto-reconnect in browsers, works with proxies. WebSocket is two-way and fits voice or live collaboration.

**Q2. Why a Semaphore?**

**A.** It limits concurrent model calls so you do not hit provider rate limits or run out of GPU memory. Excess requests wait instead of failing.

**Q3. Where do I load a big ML model?**

**A.** In `lifespan` (once per worker), store it on `app.state`. Never load inside the endpoint. With N workers you hold N copies in memory.

**Q4. How do you handle slow jobs (over 30 seconds)?**

**A.** Return 202 with a job id, process in a queue worker (Celery, ARQ), and let the client poll or use webhooks/SSE.

**Q5. What status codes matter?**

**A.** 422 bad input (automatic), 429 rate limit, 504 upstream timeout, 502 bad upstream reply, 503 overloaded.

**Q. Tricky interview question**

**Q**: Two requests hit this endpoint at the same time. How long do both take in total?

```python
import time
from fastapi import FastAPI
app = FastAPI()

@app.get("/a")
async def a():
    time.sleep(2)
    return "a"

@app.get("/b")
def b():
    time.sleep(2)
    return "b"
```

**A.** Two simultaneous calls to `/a` take about 4 seconds (serial) because `time.sleep` blocks the event loop inside `async def`. Two simultaneous calls to `/b` take about 2 seconds, because FastAPI runs plain `def` endpoints in a thread pool. Fix `/a` with `await asyncio.sleep(2)`. The same trap appears when someone calls `requests` or a sync SDK inside an async endpoint.
