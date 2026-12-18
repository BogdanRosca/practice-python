# Lesson 039: Dynamic programming, from memo to table (~5 min)

## The idea
DP applies when a problem has two properties:
1. **Optimal substructure**: the best answer is built from best answers to smaller versions of the same problem.
2. **Overlapping subproblems**: the naive recursion solves the same subproblem many times.

You fix the second one by computing each subproblem **once**. There are two ways to do that:

| | Top-down (memoization) | Bottom-up (tabulation) |
|---|---|---|
| Shape | recursive function + cache | loops that fill a table |
| Order | discovered lazily | you choose it (smaller first) |
| Pros | closest to the recurrence; only visits needed states | no recursion limit, easy to shrink memory |
| Cons | `RecursionError` near ~1000 deep, call overhead | you must find a valid fill order |

**Recipe:** (1) define the state in words ("`dp[i]` = min coins to make amount `i`"), (2) write the recurrence and base cases, (3) pick top-down or bottom-up, (4) if you need the *answer itself* (not just its cost), keep enough to walk back.

## Example 1: same recurrence, both styles
Number of ways to climb `n` stairs taking 1 or 2 steps:

```python
from functools import cache

@cache
def ways_td(n: int) -> int:
    if n <= 1:
        return 1
    return ways_td(n - 1) + ways_td(n - 2)

def ways_bu(n: int) -> int:
    prev, cur = 1, 1              # ways(0), ways(1)
    for _ in range(n - 1):
        prev, cur = cur, prev + cur
    return cur

assert ways_td(30) == ways_bu(30) == 1_346_269
```
`ways_bu` keeps only the last two values instead of the whole table. When a row depends only on the previous row, you can store **O(1) or O(width)** instead of the whole table.

## Example 2: a 2-D table, longest common subsequence
`dp[i][j]` = LCS length of `a[:i]` and `b[:j]`. Use one extra row and column for the empty prefix, so base cases are just zeros:

```python
def lcs(a: str, b: str) -> str:
    n, m = len(a), len(b)
    dp = [[0] * (m + 1) for _ in range(n + 1)]   # NOT [[0]*(m+1)]*(n+1)
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            if a[i - 1] == b[j - 1]:
                dp[i][j] = dp[i - 1][j - 1] + 1
            else:
                dp[i][j] = max(dp[i - 1][j], dp[i][j - 1])
    # reconstruct by walking back from the corner
    out, i, j = [], n, m
    while i and j:
        if a[i - 1] == b[j - 1]:
            out.append(a[i - 1]); i -= 1; j -= 1
        elif dp[i - 1][j] >= dp[i][j - 1]:
            i -= 1
        else:
            j -= 1
    return "".join(reversed(out))

assert lcs("ABCBDAB", "BDCABA") in {"BCBA", "BDAB", "BCAB"}
```
**Reconstruction** is the step people skip. To return the actual subsequence, path or coin list, keep the full table (or a `parent` / "choice" array) and walk backwards from the final state.

## Example 3: 1-D "unbounded" table with a choice array
```python
def min_coins(coins: list[int], amount: int) -> list[int] | None:
    INF = float("inf")
    best = [0] + [INF] * amount
    last = [0] * (amount + 1)          # which coin got us here
    for x in range(1, amount + 1):
        for c in coins:
            if c <= x and best[x - c] + 1 < best[x]:
                best[x], last[x] = best[x - c] + 1, c
    if best[amount] == INF:
        return None
    out = []
    while amount:
        out.append(last[amount]); amount -= last[amount]
    return out
```
Greedy fails here: with `coins=[1, 3, 4]` and `amount=6`, greedy gives `4+1+1` but DP finds `3+3`.

## Pitfalls
- **`[[0] * m] * n`** makes n aliases of one row (Day 038). Build rows in a comprehension.
- **Off-by-one in the padded table:** `dp` has size `n+1`, while the string index is `i-1`.
- **`@cache` on methods** caches on `self` and keeps instances alive. Prefer an inner function, or `cache_clear()`.
- **Unhashable args:** `@cache` needs hashable arguments. Pass indices into the list, not slices of it.
- **Deep recursion:** top-down on `n = 10_000` hits the recursion limit. Go bottom-up rather than raising `sys.setrecursionlimit`.
- **Wrong state:** if two different histories reach the "same" state but need different futures, your state is missing a dimension.
- **Fill order:** each cell may only read cells that are already filled (e.g. row `i-1`, or `x - c < x`).
