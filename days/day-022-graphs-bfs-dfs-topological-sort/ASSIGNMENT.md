# Assignment 022: Test-flow graph & dependency scheduler (~15 min)

Write everything in `solution.py` in this folder. Standard library only. Use `collections.deque` and `heapq`, and **don't** use `graphlib` except in the bonus.

`Graph = dict[str, list[str]]` means node -> nodes it leads to. A node may be missing as a key if it has no outgoing edges.

**Part 1: Navigation flow (~6 min)**

1. `reachable(graph: Graph, start: str) -> set[str]`: every node reachable from `start`, **including** `start`. Iterative DFS, with no recursion. Must terminate on cycles. An unknown `start` returns `{start}`.
2. `shortest_path(graph: Graph, start: str, goal: str) -> list[str] | None`: the shortest path as a list of nodes from `start` to `goal`, using BFS with a parent map. `start == goal` returns `[start]`. No route returns `None`.

**Part 2: Dependency scheduler (~9 min)**

`Deps = dict[str, set[str]]` means test -> the tests it depends on (they must run **before** it). A test that appears only as a dependency is still a test to schedule.

3. `class CycleError(ValueError)`: stores the stuck tests as `self.nodes`, a **sorted** list. Its message is `"dependency cycle among: a, b, c"`.
4. `run_order(deps: Deps) -> list[str]`: a valid run order using Kahn's algorithm. When several tests are ready, pick the **alphabetically smallest** first (use a heap). Raise `CycleError` with every test that could not be scheduled, meaning tests in a cycle *and* tests that depend on one.

5. Under `if __name__ == "__main__":`, `assert`:
   ```python
   flow = {
       "login": ["search", "profile"], "search": ["checkout"],
       "profile": ["settings"], "settings": ["checkout"],
       "checkout": ["receipt"], "orphan": [],
   }
   deps = {
       "test_checkout": {"test_login", "test_cart"},
       "test_cart": {"test_login"},
       "test_profile": {"test_login"},
       "test_login": set(),
       "test_report": {"test_checkout", "seed_db"},
   }
   ```
   - `reachable(flow, "login")` is every node except `"orphan"`. `reachable(flow, "receipt") == {"receipt"}`. `reachable({"a": ["b"], "b": ["a"]}, "a") == {"a", "b"}` and does not hang.
   - `shortest_path(flow, "login", "receipt") == ["login", "search", "checkout", "receipt"]`, `shortest_path(flow, "login", "login") == ["login"]`, and `shortest_path(flow, "receipt", "login") is None`.
   - `run_order(deps) == ["seed_db", "test_login", "test_cart", "test_checkout", "test_profile", "test_report"]` and `run_order({}) == []`.
   - `run_order({"a": {"b"}, "b": {"c"}, "c": {"a"}, "d": set(), "e": {"a"}})` raises `CycleError` with `.nodes == ["a", "b", "c", "e"]`. `d` is fine, and `e` is only blocked by the cycle.

**Bonus:**
- `batches(deps: Deps) -> list[list[str]]`: parallel waves, each sorted, using `graphlib.TopologicalSorter` (`prepare` / `get_ready` / `done`). For `deps` above, it should give `[["seed_db", "test_login"], ["test_cart", "test_profile"], ["test_checkout"], ["test_report"]]`.
- In a comment: what is the time complexity of your `run_order` in terms of V (tests) and E (dependency edges), and what does the heap add compared with a plain `deque`?
