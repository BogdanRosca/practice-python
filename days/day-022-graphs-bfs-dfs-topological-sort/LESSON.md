# Day 022: Graphs, BFS, DFS & topological sort (~5 min read)

As an SDET you already work with graphs: test dependencies, page-navigation flows, service call chains, build steps. In Python the whole toolkit fits in a `dict`, a `set`, a `collections.deque` and the stdlib `graphlib` module.

## 1. Representation: an adjacency dict
```python
Graph = dict[str, list[str]]

flow: Graph = {
    "login":    ["search", "profile"],
    "search":   ["checkout"],
    "profile":  ["settings"],
    "checkout": ["receipt"],
}
```
- A node with no outgoing edges may be **missing as a key** (`"receipt"` above). Use `graph.get(node, [])`, not `graph[node]`.
- Use `list` for neighbours when order matters, `set` when you just need membership.

## 2. DFS: "what can I reach?"
Iterative DFS uses a **stack** (a plain list). Mark a node as seen **when you push it**, so it is never pushed twice:
```python
def reachable(graph: Graph, start: str) -> set[str]:
    seen = {start}
    stack = [start]
    while stack:
        node = stack.pop()                 # LIFO -> depth first
        for nxt in graph.get(node, []):
            if nxt not in seen:
                seen.add(nxt)
                stack.append(nxt)
    return seen
```
Recursive DFS reads well, but CPython's default recursion limit is about 1000, so a 5,000-node chain raises `RecursionError`. Prefer the iterative version for data you don't control.

## 3. BFS: "what's the shortest route?"
BFS visits nodes in rings of increasing distance, so the **first** time it reaches a node is the shortest path in an unweighted graph. It uses a **queue**: `deque.popleft()` is O(1), while `list.pop(0)` is O(n).
```python
from collections import deque

def distances(graph: Graph, start: str) -> dict[str, int]:
    dist = {start: 0}
    queue = deque([start])
    while queue:
        node = queue.popleft()             # FIFO -> breadth first
        for nxt in graph.get(node, []):
            if nxt not in dist:
                dist[nxt] = dist[node] + 1
                queue.append(nxt)
    return dist

print(distances(flow, "login"))
# {'login': 0, 'search': 1, 'profile': 1, 'checkout': 2, 'settings': 2, 'receipt': 3}
```
To get the path itself, store `parent[nxt] = node` instead of a distance, then walk the parents back from the goal and reverse the list.

## 4. Topological sort: "in what order can these run?"
This works on a dependency graph with no cycles (a DAG). **Kahn's algorithm:**
1. Count each node's unmet dependencies (its *in-degree*).
2. Put every node with in-degree 0 in a "ready" collection.
3. Repeatedly take a ready node, output it, and decrement the in-degree of everything that depends on it. A node that reaches 0 becomes ready.
4. If some nodes are never output, there is a **cycle**. Those nodes are either in a cycle or depend on one.

If you take ready nodes from a min-heap (`heapq`), ties are broken alphabetically, which gives a deterministic order. Deterministic order matters when the output feeds a CI job.

The stdlib already has this algorithm, and it is great for parallel "waves":
```python
from graphlib import TopologicalSorter, CycleError

deps = {"checkout": {"login", "cart"}, "cart": {"login"}}   # node -> its predecessors
print(list(TopologicalSorter(deps).static_order()))          # ['login', 'cart', 'checkout']

ts = TopologicalSorter(deps)
ts.prepare()                       # raises CycleError if there is a cycle
while ts.is_active():
    wave = ts.get_ready()          # everything runnable in parallel right now
    print(sorted(wave))
    ts.done(*wave)
```
Note the direction: `graphlib` takes **node -> what it depends on**, not node -> what comes after.

## Common pitfalls
- **Marking visited when you pop instead of when you push.** The result is still correct, but a node can sit in the queue many times. In dense graphs that costs a lot of time.
- **`graph[node]` on a leaf** raises `KeyError`. Collect the nodes from the keys *and* the values.
- **Edge direction confusion.** "A depends on B" and "A -> B" mean opposite things. Write the convention in the docstring.
- **Non-determinism.** Iterating over a `set` of strings can give a different order in each run (hash randomisation). Sort or use a heap when order is visible.
- **Cycles in "reachable"**: the `seen` set is what stops `a -> b -> a` from looping forever.
