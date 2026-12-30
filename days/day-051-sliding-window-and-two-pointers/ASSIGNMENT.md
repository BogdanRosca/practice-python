# Assignment 051: windows over a list (~15 min)

Write everything in `solution.py` in this folder. Standard library only. Paste the self-check below under `if __name__ == "__main__":` and run `python solution.py`.

Both parts return a half-open `(start, stop)`, so `items[start:stop]` is the stretch you found. Do both in O(n): no slicing, `sum()` or `set()` of the window inside the loop.

**Part 1: `longest_within(costs: list[int], budget: int) -> tuple[int, int]` (~6 min)**

Finds the longest consecutive stretch whose total is at most `budget`.

- Costs are zero or more. Raise `ValueError` if `budget` is negative.
- On a tie, return the earliest stretch.
- If nothing fits, return `(0, 0)`.

**Part 2: `shortest_covering(items: list[str], required: set[str]) -> tuple[int, int] | None` (~9 min)**

Finds the shortest consecutive stretch that contains every string in `required` at least once. Think of a long log where you want the smallest excerpt that shows all the events you care about.

- The required strings can appear in any order, with other items in between.
- On a tie, return the earliest stretch.
- Return `None` if some required string never appears, and `(0, 0)` if `required` is empty.
- Don't change `required`.

**Bonus: `closest_pair(values: list[int], target: int) -> tuple[int, int]`**

`values` is sorted and has at least two items. Return the two values (from different positions, smaller first) whose sum is closest to `target`, in one pass from both ends. Any closest pair is fine on a tie.

**Self-check, paste under `__main__`:**

```python
# Part 1
assert longest_within([4, 2, 1, 7, 1, 1, 1], 8) == (0, 3)      # 4+2+1; (3, 5) is shorter
assert longest_within([5, 1, 1, 1, 5], 3) == (1, 4)
assert longest_within([2, 2, 2, 2], 4) == (0, 2)               # tie: earliest
assert longest_within([9, 0, 0, 9], 0) == (1, 3)
assert longest_within([9, 9], 5) == (0, 0)
assert longest_within([], 5) == (0, 0)
assert longest_within([1, 2, 3], 100) == (0, 3)
try:
    longest_within([1], -1)
except ValueError:
    pass
else:
    raise AssertionError("a negative budget should fail")

# Part 2
log = ["boot", "login", "ping", "ping", "error", "login", "logout", "error"]
assert shortest_covering(log, {"login", "error"}) == (4, 6)    # "error", "login"
assert shortest_covering(log, {"boot", "error"}) == (0, 5)
assert shortest_covering(log, {"login", "logout", "error"}) == (4, 7)   # tie: earliest
assert shortest_covering(log, {"ping"}) == (2, 3)
assert shortest_covering(log, {"login", "crash"}) is None
assert shortest_covering(log, set()) == (0, 0)
assert shortest_covering([], {"boot"}) is None
assert shortest_covering(["a", "a", "b", "a"], {"a", "b"}) == (1, 3)    # repeats inside the window

wanted = {"login", "error"}
shortest_covering(log, wanted)
assert wanted == {"login", "error"}

# Speed: instant in O(n), painfully slow if you try every start and end
big = ["x"] * 200_000
assert longest_within([1] * 200_000, 100_000) == (0, 100_000)
assert shortest_covering(["a"] + big + ["b"], {"a", "b"}) == (0, 200_002)
print("all checks passed")

# Bonus: uncomment when you get there
# assert closest_pair([1, 3, 4, 8, 11], 12) in {(1, 11), (4, 8)}
# assert closest_pair([1, 3, 4, 8, 11], 100) == (8, 11)
# assert closest_pair([-5, -2, 0, 6], 1) == (-5, 6)
# assert closest_pair([2, 2], 0) == (2, 2)
```
