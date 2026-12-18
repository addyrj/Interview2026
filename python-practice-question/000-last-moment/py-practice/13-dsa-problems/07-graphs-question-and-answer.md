# Graphs Q&A

## Important scenario Q&A

**Q. BFS returns a shortest path in an unweighted graph but fails with different edge costs. Why?**

**A.** It minimizes edge count. For nonnegative varying weights, use a shortest-path algorithm such as Dijkstra and verify priority handling.

## [D064. Number of Islands](../../../py-practice/13-dsa-problems/07-graphs/D064-number-of-islands.md)

**Q.**

Given a 2D grid of `"1"` (land) and `"0"` (water), count the islands. An island is land connected horizontally or vertically.

```
Input:  grid = [["1","1","0"],
                ["1","0","0"],
                ["0","0","1"]]
Output: 2
```

**A.**

```python
from collections import deque                # queue for BFS


# ============================================
# APPROACH 1: Brute force — copy the grid and use a separate visited set of tuples
# O(R*C) time, extra O(R*C) space (grid copy + visited set)
# ============================================
def num_islands_brute(grid: list[list[str]]) -> int:
    rows, cols = len(grid), len(grid[0]) if grid else 0   # grid size
    seen: set[tuple[int, int]] = set()       # visited cells
    count = 0                                # islands found

    def dfs(r: int, c: int) -> None:         # recursive flood fill
        if not (0 <= r < rows and 0 <= c < cols):   # out of bounds
            return                           # stop
        if grid[r][c] != "1" or (r, c) in seen:     # water or already seen
            return                           # stop
        seen.add((r, c))                     # mark visited
        for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):  # four directions
            dfs(r + dr, c + dc)              # visit neighbour

    for r in range(rows):                    # every row
        for c in range(cols):                # every column
            if grid[r][c] == "1" and (r, c) not in seen:   # new island start
                count += 1                   # count it
                dfs(r, c)                    # mark whole island
    return count                             # total islands


# ============================================
# APPROACH 2: Iterative BFS, sink land in place ✅ PREFERRED
# O(R*C) time, O(min(R,C)) queue space, no recursion limit issue
# ============================================
def num_islands(grid: list[list[str]]) -> int:
    if not grid:                             # empty grid
        return 0                             # no islands
    g = [row[:] for row in grid]             # copy so we do not mutate the caller's data
    rows, cols = len(g), len(g[0])           # dimensions
    count = 0                                # islands found
    for r in range(rows):                    # scan rows
        for c in range(cols):                # scan columns
            if g[r][c] != "1":               # water or already sunk
                continue                     # skip
            count += 1                       # new island
            g[r][c] = "0"                    # sink starting cell
            q = deque([(r, c)])              # BFS queue
            while q:                         # until island exhausted
                x, y = q.popleft()           # current land cell
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):  # neighbours
                    nx, ny = x + dx, y + dy  # neighbour coords
                    if 0 <= nx < rows and 0 <= ny < cols and g[nx][ny] == "1":  # unvisited land
                        g[nx][ny] = "0"      # sink when enqueued (prevents duplicates)
                        q.append((nx, ny))   # explore later
    return count                             # total islands


# ============================================
# TEST CASES
# ============================================
a = [list("110"), list("100"), list("001")]                      # 2 islands
b = [list("11000"), list("11000"), list("00100"), list("00011")]  # 3 islands
print(num_islands_brute(a))                  # Expected: 2
print(num_islands(a))                        # Expected: 2
print(num_islands(b))                        # Expected: 3
print(num_islands([list("000")]))            # Expected: 0
print(num_islands([]))                       # Expected: 0
print(a[0])                                  # Expected: ['1', '1', '0']  (input untouched)
```

```
Brute (visited set): Time O(R*C) | Space O(R*C)
BFS sink in place:   Time O(R*C) | Space O(min(R,C)) queue ← preferred
```

## [D065. Clone Graph](../../../py-practice/13-dsa-problems/07-graphs/D065-clone-graph.md)

**Q.**

Given a node in a connected undirected graph, return a deep copy of the graph. Each node has a value and a list of neighbors.

```
Input:  adjacency list [[2,4],[1,3],[2,4],[1,3]]  (node i has value i)
Output: a new graph with the same structure, no shared node objects
```

**A.**

```python
from __future__ import annotations           # allow forward type hints
from collections import deque                # queue for BFS
from typing import Optional                  # Optional type hint


class Node:                                  # graph node (given in interview)
    def __init__(self, val: int = 0, neighbors: Optional[list[Node]] = None):
        self.val = val                       # node value
        self.neighbors = neighbors if neighbors is not None else []  # adjacent nodes


def build_graph(adj: list[list[int]]) -> Optional[Node]:   # helper: adjacency list (1-indexed) -> node 1
    if not adj:                              # empty graph
        return None                          # no node
    nodes = [Node(i + 1) for i in range(len(adj))]   # create all nodes
    for i, nbrs in enumerate(adj):           # wire up edges
        nodes[i].neighbors = [nodes[j - 1] for j in nbrs]   # neighbours by value
    return nodes[0]                          # entry node


def to_adj(start: Optional[Node]) -> list[list[int]]:      # helper: graph -> adjacency list
    if start is None:                        # empty graph
        return []                            # nothing
    seen = {start.val: start}                # discovered nodes by value
    q = deque([start])                       # BFS queue
    while q:                                 # explore
        n = q.popleft()                      # current node
        for m in n.neighbors:                # each neighbour
            if m.val not in seen:            # new node
                seen[m.val] = m              # remember it
                q.append(m)                  # visit later
    return [[m.val for m in seen[v].neighbors] for v in sorted(seen)]  # ordered adjacency


# ============================================
# APPROACH 1: Brute force — use copy.deepcopy (works, but hides the algorithm)
# O(V+E) time, but recursion depth can hit the limit on long chains
# ============================================
import copy                                  # stdlib deep copy


def clone_brute(node: Optional[Node]) -> Optional[Node]:
    return copy.deepcopy(node)               # deepcopy handles cycles via its memo dict


# ============================================
# APPROACH 2: BFS with old->new map ✅ PREFERRED
# O(V+E) time, O(V) space
# ============================================
def clone_graph(node: Optional[Node]) -> Optional[Node]:
    if node is None:                         # empty graph
        return None                          # nothing to clone
    copies = {node: Node(node.val)}          # old node -> its copy
    q = deque([node])                        # BFS queue of OLD nodes
    while q:                                 # until all reachable nodes done
        cur = q.popleft()                    # current old node
        for nb in cur.neighbors:             # each old neighbour
            if nb not in copies:             # first time we see it
                copies[nb] = Node(nb.val)    # create its copy
                q.append(nb)                 # expand it later
            copies[cur].neighbors.append(copies[nb])   # link copy to neighbour's copy
    return copies[node]                      # copy of the entry node


# ============================================
# TEST CASES
# ============================================
adj = [[2, 4], [1, 3], [2, 4], [1, 3]]       # 4-cycle
g = build_graph(adj)                         # original
c = clone_graph(g)                           # clone
print(to_adj(c))                             # Expected: [[2, 4], [1, 3], [2, 4], [1, 3]]
print(c is not g and c.neighbors[0] is not g.neighbors[0])   # Expected: True  (new objects)
print(to_adj(clone_brute(g)))                # Expected: [[2, 4], [1, 3], [2, 4], [1, 3]]
print(to_adj(clone_graph(build_graph([[]]))))   # Expected: [[]]  (single node)
print(clone_graph(None))                     # Expected: None
```

```
deepcopy:  Time O(V+E) | Space O(V) (recursive, can hit recursion limit)
BFS + map: Time O(V+E) | Space O(V) ← preferred
```

## [D066. Course Schedule (topological sort)](../../../py-practice/13-dsa-problems/07-graphs/D066-course-schedule-topological-sort.md)

**Q.**

There are `numCourses` courses labelled `0..n-1`. `prerequisites[i] = [a, b]` means you must take `b` before `a`. Return `True` if you can finish all courses (i.e. the directed graph has no cycle).

```
Input:  numCourses = 2, prerequisites = [[1,0]]        Output: True
Input:  numCourses = 2, prerequisites = [[1,0],[0,1]]  Output: False
```

**A.**

```python
from collections import deque, defaultdict   # queue + adjacency dict


# ============================================
# APPROACH 1: Brute force — DFS from every node, tracking the current path
# O(V*(V+E)) worst case (no global "done" memo)
# ============================================
def can_finish_brute(n: int, prereqs: list[list[int]]) -> bool:
    graph = defaultdict(list)                # b -> [a, ...]
    for a, b in prereqs:                     # build edges
        graph[b].append(a)                   # b must come before a

    def has_cycle(node: int, path: set[int]) -> bool:   # does a cycle pass through node?
        if node in path:                     # revisited a node on current path
            return True                      # cycle found
        path.add(node)                       # enter node
        for nxt in graph[node]:              # follow edges
            if has_cycle(nxt, path):         # cycle deeper down
                return True                  # propagate
        path.remove(node)                    # leave node (backtrack)
        return False                         # no cycle from here

    return not any(has_cycle(i, set()) for i in range(n))   # no start node leads to a cycle


# ============================================
# APPROACH 2: Kahn's algorithm (BFS topological sort) ✅ PREFERRED
# O(V+E) time, O(V+E) space
# ============================================
def can_finish(n: int, prereqs: list[list[int]]) -> bool:
    graph: list[list[int]] = [[] for _ in range(n)]   # adjacency list
    indeg = [0] * n                          # prerequisites remaining per course
    for a, b in prereqs:                     # each rule
        graph[b].append(a)                   # edge b -> a
        indeg[a] += 1                        # a has one more prerequisite
    q = deque(i for i in range(n) if indeg[i] == 0)   # courses with no prerequisites
    taken = 0                                # courses finished
    while q:                                 # while something can be taken
        cur = q.popleft()                    # take it
        taken += 1                           # count it
        for nxt in graph[cur]:               # courses unlocked by cur
            indeg[nxt] -= 1                  # one prerequisite satisfied
            if indeg[nxt] == 0:              # all satisfied now
                q.append(nxt)                # can take it
    return taken == n                        # all taken <=> no cycle


def find_order(n: int, prereqs: list[list[int]]) -> list[int]:   # same idea, returns an order
    graph: list[list[int]] = [[] for _ in range(n)]   # adjacency list
    indeg = [0] * n                          # in-degrees
    for a, b in prereqs:                     # build graph
        graph[b].append(a)                   # edge b -> a
        indeg[a] += 1                        # count prerequisite
    q = deque(i for i in range(n) if indeg[i] == 0)   # start nodes
    order: list[int] = []                    # result order
    while q:                                 # process queue
        cur = q.popleft()                    # next course
        order.append(cur)                    # record it
        for nxt in graph[cur]:               # unlock neighbours
            indeg[nxt] -= 1                  # reduce in-degree
            if indeg[nxt] == 0:              # ready
                q.append(nxt)                # enqueue
    return order if len(order) == n else []  # empty list if impossible


# ============================================
# TEST CASES
# ============================================
print(can_finish_brute(2, [[1, 0]]))         # Expected: True
print(can_finish(2, [[1, 0]]))               # Expected: True
print(can_finish(2, [[1, 0], [0, 1]]))       # Expected: False
print(can_finish(4, [[1, 0], [2, 1], [3, 2], [1, 3]]))   # Expected: False  (cycle 1->2->3->1)
print(can_finish(3, []))                     # Expected: True
print(find_order(4, [[1, 0], [2, 0], [3, 1], [3, 2]]))   # Expected: [0, 1, 2, 3]
print(find_order(2, [[1, 0], [0, 1]]))       # Expected: []
```

```
Brute force DFS: Time O(V*(V+E)) | Space O(V+E)
Kahn's BFS:      Time O(V+E)     | Space O(V+E) ← preferred
```

## [D067. Rotting Oranges](../../../py-practice/13-dsa-problems/07-graphs/D067-rotting-oranges.md)

**Q.**

Grid cells: `0` empty, `1` fresh orange, `2` rotten orange. Every minute, fresh oranges 4-directionally adjacent to a rotten one become rotten. Return the minutes until no fresh orange remains, or `-1` if impossible.

```
Input:  [[2,1,1],[1,1,0],[0,1,1]]   Output: 4
Input:  [[2,1,1],[0,1,1],[1,0,1]]   Output: -1  (bottom-left orange is isolated)
```

**A.**

```python
from collections import deque                # queue for BFS


# ============================================
# APPROACH 1: Brute force — simulate minute by minute, scanning the whole grid each time
# O(R*C*T) time where T = minutes (up to R*C)
# ============================================
def oranges_rotting_brute(grid: list[list[int]]) -> int:
    g = [row[:] for row in grid]             # copy grid
    rows, cols = len(g), len(g[0])           # dimensions
    minutes = 0                              # elapsed time
    while True:                              # simulate rounds
        to_rot = []                          # fresh cells that rot this minute
        for r in range(rows):                # scan rows
            for c in range(cols):            # scan columns
                if g[r][c] == 1:             # fresh orange
                    for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):   # neighbours
                        nr, nc = r + dr, c + dc   # neighbour cell
                        if 0 <= nr < rows and 0 <= nc < cols and g[nr][nc] == 2:  # touches rotten
                            to_rot.append((r, c))   # will rot
                            break            # one rotten neighbour is enough
        if not to_rot:                       # nothing changed
            break                            # simulation over
        for r, c in to_rot:                  # apply all changes together
            g[r][c] = 2                      # becomes rotten
        minutes += 1                         # one minute passed
    fresh_left = any(1 in row for row in g)  # any fresh remaining?
    return -1 if fresh_left else minutes     # impossible or time


# ============================================
# APPROACH 2: Multi-source BFS ✅ PREFERRED
# O(R*C) time, O(R*C) space
# ============================================
def oranges_rotting(grid: list[list[int]]) -> int:
    g = [row[:] for row in grid]             # copy so the input is untouched
    rows, cols = len(g), len(g[0])           # dimensions
    q: deque[tuple[int, int]] = deque()      # all rotten oranges, time 0
    fresh = 0                                # count of fresh oranges
    for r in range(rows):                    # scan rows
        for c in range(cols):                # scan columns
            if g[r][c] == 2:                 # rotten
                q.append((r, c))             # BFS source
            elif g[r][c] == 1:               # fresh
                fresh += 1                   # count it
    minutes = 0                              # elapsed minutes
    while q and fresh:                       # stop early when nothing fresh is left
        for _ in range(len(q)):              # process exactly one level = one minute
            r, c = q.popleft()               # rotten cell
            for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):   # neighbours
                nr, nc = r + dr, c + dc      # neighbour coords
                if 0 <= nr < rows and 0 <= nc < cols and g[nr][nc] == 1:   # fresh neighbour
                    g[nr][nc] = 2            # rots now
                    fresh -= 1               # one less fresh
                    q.append((nr, nc))       # spreads next minute
        minutes += 1                         # level finished
    return -1 if fresh else minutes          # leftovers => unreachable


# ============================================
# TEST CASES
# ============================================
a = [[2, 1, 1], [1, 1, 0], [0, 1, 1]]        # reachable
b = [[2, 1, 1], [0, 1, 1], [1, 0, 1]]        # isolated orange
print(oranges_rotting_brute(a))              # Expected: 4
print(oranges_rotting(a))                    # Expected: 4
print(oranges_rotting(b))                    # Expected: -1
print(oranges_rotting([[0, 2]]))             # Expected: 0
print(oranges_rotting([[0]]))                # Expected: 0
print(oranges_rotting([[1]]))                # Expected: -1
```

```
Brute simulation: Time O(R*C*T) | Space O(R*C)
Multi-source BFS: Time O(R*C)   | Space O(R*C) ← preferred
```

## [D068. Word Ladder](../../../py-practice/13-dsa-problems/07-graphs/D068-word-ladder.md)

**Q.**

Given `beginWord`, `endWord` and a `wordList`, return the number of words in the shortest transformation sequence from `beginWord` to `endWord` where each step changes exactly one letter and every intermediate word must be in `wordList`. Return `0` if no such sequence exists.

```
Input:  begin = "hit", end = "cog", words = ["hot","dot","dog","lot","log","cog"]
Output: 5   (hit -> hot -> dot -> dog -> cog)
```

**A.**

```python
from collections import deque, defaultdict   # queue + pattern buckets
import string                                # string.ascii_lowercase


# ============================================
# APPROACH 1: Brute force — compare every pair of words to find neighbours during BFS
# O(N^2 * L) time (N words of length L)
# ============================================
def ladder_brute(begin: str, end: str, words: list[str]) -> int:
    pool = set(words)                        # allowed words
    if end not in pool:                      # target unreachable
        return 0                             # no ladder
    q = deque([(begin, 1)])                  # (word, length of path so far)
    seen = {begin}                           # visited words
    while q:                                 # BFS
        word, dist = q.popleft()             # current word
        if word == end:                      # reached target
            return dist                      # shortest length
        for other in pool:                   # try EVERY word as a neighbour
            if other in seen:                # already visited
                continue                     # skip
            if sum(a != b for a, b in zip(word, other)) == 1:   # differ by one letter
                seen.add(other)              # mark visited
                q.append((other, dist + 1))  # explore next
    return 0                                 # not reachable


# ============================================
# APPROACH 2: BFS with 26-letter neighbour generation ✅ PREFERRED
# O(N * L * 26) time, O(N * L) space
# ============================================
def ladder_length(begin: str, end: str, words: list[str]) -> int:
    pool = set(words)                        # O(1) membership
    if end not in pool:                      # target missing
        return 0                             # impossible
    q = deque([(begin, 1)])                  # (word, path length)
    pool.discard(begin)                      # begin must not be revisited
    while q:                                 # BFS
        word, dist = q.popleft()             # current word
        if word == end:                      # done
            return dist                      # shortest path length
        for i in range(len(word)):           # each position
            for ch in string.ascii_lowercase:   # each replacement letter
                nxt = word[:i] + ch + word[i + 1:]   # candidate word
                if nxt in pool:              # valid unvisited word
                    pool.remove(nxt)         # remove = mark visited
                    q.append((nxt, dist + 1))   # explore next
    return 0                                 # no ladder


# ============================================
# TEST CASES
# ============================================
w = ["hot", "dot", "dog", "lot", "log", "cog"]   # sample word list
print(ladder_brute("hit", "cog", w))         # Expected: 5
print(ladder_length("hit", "cog", w))        # Expected: 5
print(ladder_length("hit", "cog", ["hot", "dot", "dog", "lot", "log"]))   # Expected: 0
print(ladder_length("a", "c", ["a", "b", "c"]))   # Expected: 2
print(ladder_length("hot", "hot", ["hot"]))  # Expected: 1
```

```
Brute pairs:     Time O(N^2 * L)  | Space O(N)
26-letter BFS:   Time O(N * L * 26) | Space O(N * L) ← preferred
```

## [D069. Graph Valid Tree](../../../py-practice/13-dsa-problems/07-graphs/D069-graph-valid-tree.md)

**Q.**

You have `n` nodes labeled `0..n-1` and a list of undirected `edges`. Return `True` if the edges form a valid tree (connected and no cycles), else `False`.

```
Input:  n = 5, edges = [[0,1],[0,2],[0,3],[1,4]]  -> True
Input:  n = 5, edges = [[0,1],[1,2],[2,3],[1,3],[1,4]] -> False (cycle 1-2-3)
```

**A.**

```python
from collections import defaultdict  # adjacency list with default empty lists

# ============================================
# APPROACH 1: Brute force — DFS cycle detection with parent tracking + connectivity
# O(n + e) time, O(n + e) space
# ============================================
def valid_tree_dfs(n: int, edges: list[list[int]]) -> bool:
    graph: dict[int, list[int]] = defaultdict(list)  # adjacency list
    for a, b in edges:                               # build undirected graph
        graph[a].append(b)                           # a -> b
        graph[b].append(a)                           # b -> a
    seen: set[int] = set()                           # visited nodes

    def has_cycle(node: int, parent: int) -> bool:
        seen.add(node)                               # mark visited
        for nxt in graph[node]:                      # look at neighbours
            if nxt == parent:                        # ignore the edge we came from
                continue                             # skip parent
            if nxt in seen:                          # reached a visited node => cycle
                return True                          # cycle found
            if has_cycle(nxt, node):                 # recurse deeper
                return True                          # propagate cycle
        return False                                 # no cycle from here

    if has_cycle(0, -1):                             # start DFS from node 0
        return False                                 # cycle => not a tree
    return len(seen) == n                            # all nodes reached => connected

# ============================================
# APPROACH 2: Edge count + Union-Find — O(n + e * α(n)) time, O(n) space ✅ PREFERRED
# ============================================
def valid_tree(n: int, edges: list[list[int]]) -> bool:
    if len(edges) != n - 1:                          # tree must have exactly n-1 edges
        return False                                 # quick reject
    parent = list(range(n))                          # each node is its own root

    def find(x: int) -> int:
        while parent[x] != x:                        # climb until root
            parent[x] = parent[parent[x]]            # path halving for speed
            x = parent[x]                            # move up
        return x                                     # root of x

    for a, b in edges:                               # process each edge
        ra, rb = find(a), find(b)                    # roots of both endpoints
        if ra == rb:                                 # already connected => cycle
            return False                             # not a tree
        parent[ra] = rb                              # union the two components
    return True                                      # n-1 edges and no cycle => tree

# ============================================
# TEST CASES
# ============================================
print(valid_tree_dfs(5, [[0,1],[0,2],[0,3],[1,4]]))        # True
print(valid_tree(5, [[0,1],[0,2],[0,3],[1,4]]))            # True
print(valid_tree(5, [[0,1],[1,2],[2,3],[1,3],[1,4]]))      # False
print(valid_tree(4, [[0,1],[2,3]]))                        # False
print(valid_tree(1, []))                                   # True
print(valid_tree_dfs(4, [[0,1],[2,3]]))                    # False
```

```
DFS:        Time O(n + e)      | Space O(n + e) — graph + recursion
Union-Find: Time O(n + e·α(n)) | Space O(n)     ← preferred
```

## [D070. Shortest Path in Binary Matrix](../../../py-practice/13-dsa-problems/07-graphs/D070-shortest-path-in-binary-matrix.md)

**Q.**

Given an `n x n` binary grid, return the length of the shortest clear path from the top-left `(0,0)` to the bottom-right `(n-1,n-1)`. A clear path only visits cells with value `0` and moves in 8 directions. Length counts cells visited. Return `-1` if no path exists.

```
Input:  grid = [[0,1],[1,0]]            -> 2
Input:  grid = [[0,0,0],[1,1,0],[1,1,0]] -> 4
Input:  grid = [[1,0,0],[1,1,0],[1,1,0]] -> -1  (start blocked)
```

**A.**

```python
from collections import deque  # O(1) pops from the left for BFS

DIRS = [(-1,-1),(-1,0),(-1,1),(0,-1),(0,1),(1,-1),(1,0),(1,1)]  # 8 neighbours

# ============================================
# APPROACH 1: Brute force — DFS over all paths, keep the minimum
# Exponential time in the worst case (only fine for tiny grids)
# ============================================
def shortest_path_dfs(grid: list[list[int]]) -> int:
    n = len(grid)                                    # grid size
    if grid[0][0] or grid[n-1][n-1]:                 # blocked start or end
        return -1                                    # impossible
    best = float("inf")                              # best length found so far
    on_path: set[tuple[int, int]] = set()            # cells in the current path

    def dfs(r: int, c: int, length: int) -> None:
        nonlocal best                                # update outer variable
        if length >= best:                           # prune worse paths
            return                                   # stop exploring
        if (r, c) == (n-1, n-1):                     # reached target
            best = length                            # record better length
            return                                   # done with this branch
        on_path.add((r, c))                          # mark current cell
        for dr, dc in DIRS:                          # try 8 directions
            nr, nc = r + dr, c + dc                  # neighbour cell
            if 0 <= nr < n and 0 <= nc < n and grid[nr][nc] == 0 and (nr, nc) not in on_path:
                dfs(nr, nc, length + 1)              # go deeper
        on_path.discard((r, c))                      # backtrack

    dfs(0, 0, 1)                                     # start path length is 1
    return -1 if best == float("inf") else int(best) # convert result

# ============================================
# APPROACH 2: BFS — O(n²) time, O(n²) space ✅ PREFERRED
# ============================================
def shortest_path_binary_matrix(grid: list[list[int]]) -> int:
    n = len(grid)                                    # grid size
    if grid[0][0] or grid[n-1][n-1]:                 # start or end blocked
        return -1                                    # no path
    queue = deque([(0, 0, 1)])                       # (row, col, path length)
    grid[0][0] = 1                                   # mark visited in place
    while queue:                                     # until no cells left
        r, c, dist = queue.popleft()                 # next cell in BFS order
        if r == n - 1 and c == n - 1:                # first arrival is shortest
            return dist                              # answer
        for dr, dc in DIRS:                          # explore 8 directions
            nr, nc = r + dr, c + dc                  # neighbour
            if 0 <= nr < n and 0 <= nc < n and grid[nr][nc] == 0:
                grid[nr][nc] = 1                     # mark when enqueued
                queue.append((nr, nc, dist + 1))     # one more cell on path
    return -1                                        # queue empty, never reached

# ============================================
# TEST CASES
# ============================================
print(shortest_path_binary_matrix([[0,1],[1,0]]))                 # 2
print(shortest_path_binary_matrix([[0,0,0],[1,1,0],[1,1,0]]))     # 4
print(shortest_path_binary_matrix([[1,0,0],[1,1,0],[1,1,0]]))     # -1
print(shortest_path_binary_matrix([[0]]))                         # 1
print(shortest_path_dfs([[0,0,0],[1,1,0],[1,1,0]]))               # 4
print(shortest_path_dfs([[0,1],[1,1]]))                           # -1
```

```
Brute force (DFS): Time exponential | Space O(n²) — path + recursion
BFS:               Time O(n²)       | Space O(n²) — queue ← preferred
```

## [D071. Dijkstra's Algorithm](../../../py-practice/13-dsa-problems/07-graphs/D071-dijkstras-algorithm.md)

**Q.**

Given a weighted directed graph with non-negative edge weights and a source node, return the shortest distance from the source to every node (`inf` if unreachable).

```
Input:  n = 5, edges = [(0,1,4),(0,2,1),(2,1,2),(1,3,1),(2,3,5)], src = 0
Output: [0, 3, 1, 4, inf]
```

**A.**

```python
import heapq                                  # priority queue
from collections import defaultdict           # adjacency list

INF = float("inf")                            # "unreachable" marker

def build_graph(edges: list[tuple[int, int, int]]) -> dict[int, list[tuple[int, int]]]:
    graph: dict[int, list[tuple[int, int]]] = defaultdict(list)  # node -> [(next, weight)]
    for u, v, w in edges:                     # each directed edge
        graph[u].append((v, w))               # store neighbour with weight
    return graph                              # adjacency list

# ============================================
# APPROACH 1: Brute force — Bellman-Ford style: relax all edges n-1 times
# O(n * e) time, O(n) space (also handles negative weights)
# ============================================
def dijkstra_brute(n: int, edges: list[tuple[int, int, int]], src: int) -> list[float]:
    dist: list[float] = [INF] * n             # distances start at infinity
    dist[src] = 0                             # source is distance 0
    for _ in range(n - 1):                    # at most n-1 rounds needed
        for u, v, w in edges:                 # relax every edge
            if dist[u] + w < dist[v]:         # shorter path via u?
                dist[v] = dist[u] + w         # update distance
    return dist                               # final distances

# ============================================
# APPROACH 2: Min-heap Dijkstra — O((n + e) log n) time, O(n + e) space ✅ PREFERRED
# ============================================
def dijkstra(n: int, edges: list[tuple[int, int, int]], src: int) -> list[float]:
    graph = build_graph(edges)                # adjacency list
    dist: list[float] = [INF] * n             # best known distance per node
    dist[src] = 0                             # source distance is 0
    heap: list[tuple[float, int]] = [(0, src)]  # (distance, node)
    while heap:                               # while candidates remain
        d, u = heapq.heappop(heap)            # closest unprocessed node
        if d > dist[u]:                       # stale entry, a better one was already used
            continue                          # skip it
        for v, w in graph[u]:                 # relax outgoing edges
            nd = d + w                        # distance through u
            if nd < dist[v]:                  # improves v?
                dist[v] = nd                  # record better distance
                heapq.heappush(heap, (nd, v)) # push new candidate
    return dist                               # shortest distances

# ============================================
# TEST CASES
# ============================================
E = [(0,1,4),(0,2,1),(2,1,2),(1,3,1),(2,3,5)]  # sample edges
print(dijkstra_brute(5, E, 0))                              # [0, 3, 1, 4, inf]
print(dijkstra(5, E, 0))                                    # [0, 3, 1, 4, inf]
print(dijkstra(1, [], 0))                                   # [0]
print(dijkstra(3, [(0,1,5)], 0))                            # [0, 5, inf]
print(dijkstra(4, [(0,1,1),(1,2,1),(0,2,5),(2,3,1)], 0))    # [0, 1, 2, 3]
print(dijkstra(4, [(0,1,1),(1,2,1),(0,2,5),(2,3,1)], 2))    # [inf, inf, 0, 1]
```

```
Bellman-Ford: Time O(n·e)          | Space O(n)
Heap Dijkstra: Time O((n+e) log n) | Space O(n + e) ← preferred
```
