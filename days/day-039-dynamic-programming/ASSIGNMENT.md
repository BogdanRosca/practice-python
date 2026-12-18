# Assignment 039: edit distance, coin combinations & LIS (~15 min)

Write everything in `solution.py` in this folder. Use only the standard library. Finish with asserts under `if __name__ == "__main__":` and run `python solution.py`.

**Part 1: edit distance with the actual edit script (~7 min)**

```python
Op = tuple[str, ...]   # ("keep", c) | ("sub", old, new) | ("ins", c) | ("del", c)

def edit_distance(a: str, b: str) -> tuple[int, list[Op]]: ...
```

- Return the Levenshtein distance (insert, delete and substitute each cost 1) **and** one shortest list of operations that turns `a` into `b`, in left-to-right order.
- Build the bottom-up `(len(a)+1) x (len(b)+1)` table, then walk back from the bottom-right corner to rebuild the operations (see Lesson, Example 2).
- The number of non-`"keep"` operations must equal the distance.

Copy this helper in to check your script. Several scripts can be equally short, so check the script by replaying it rather than comparing it to one expected list:

```python
def apply_ops(a: str, ops: list[Op]) -> str:
    out, i = [], 0
    for op in ops:
        kind = op[0]
        if kind == "keep":
            assert a[i] == op[1]; out.append(op[1]); i += 1
        elif kind == "sub":
            assert a[i] == op[1]; out.append(op[2]); i += 1
        elif kind == "del":
            assert a[i] == op[1]; i += 1
        elif kind == "ins":
            out.append(op[1])
    assert i == len(a), "script must consume all of a"
    return "".join(out)
```

**Part 2: count coin combinations (~3 min)**

```python
def count_ways(coins: list[int], amount: int) -> int: ...
```

- Count the **combinations** (order doesn't matter: `1+2` and `2+1` are the same way) of making `amount` from unlimited coins.
- Use a 1-D table of size `amount + 1`. Hint: one loop order counts combinations and the other counts permutations. Work out which is which.
- `count_ways(anything, 0) == 1` (the empty combination).

**Part 3: longest strictly increasing subsequence in O(n log n) (~5 min)**

```python
def lis_length(nums: list[int]) -> int: ...
```

- Keep `tails`, where `tails[k]` = the smallest possible tail of an increasing subsequence of length `k+1`. For each `x`, use `bisect.bisect_left(tails, x)` to replace the first tail that is `>= x`, or append `x` if every tail is smaller.
- `tails` is **not** itself a valid subsequence. Only its length is meaningful.
- Write a 3-line O(n²) DP version too and assert both agree on random lists (`random.seed(0)` for repeatability).

Checks to put in your asserts:

```python
for a, b, d in [("kitten", "sitting", 3), ("", "abc", 3), ("abc", "", 3),
                ("same", "same", 0), ("intention", "execution", 5), ("ab", "ba", 2)]:
    dist, ops = edit_distance(a, b)
    assert dist == d, (a, b, dist)
    assert apply_ops(a, ops) == b
    assert sum(op[0] != "keep" for op in ops) == d

assert edit_distance("", "") == (0, [])
assert edit_distance("abc", "abc")[1] == [("keep", "a"), ("keep", "b"), ("keep", "c")]

assert count_ways([1, 2, 5], 5) == 4
assert count_ways([2], 3) == 0
assert count_ways([3, 5], 0) == 1
assert count_ways([10], 10) == 1
assert count_ways([1, 2, 5, 10, 20, 50, 100, 200], 200) == 73_682

assert lis_length([]) == 0
assert lis_length([10, 9, 2, 5, 3, 7, 101, 18]) == 4
assert lis_length([7, 7, 7, 7]) == 1          # strictly increasing
assert lis_length([0, 1, 0, 3, 2, 3]) == 4
assert lis_length(list(range(10_000))) == 10_000   # no recursion, fast
```

**Bonus (if time)**
1. Make `lis(nums) -> list[int]` return an actual longest subsequence. Store the *index* of each tail plus a `parent[i]` array, then walk back from the last tail.
2. Rewrite `edit_distance`'s *distance-only* version with two rows (O(min(n, m)) memory).
3. Write `count_ways` top-down with `@cache` over `(index, remaining)` and see where it hits `RecursionError`.
