# Assignment 044: baskets and queens (~15 min)

Write everything in `solution.py` in this folder. Standard library only. Paste the self-check below under `if __name__ == "__main__":` and run `python solution.py`.

**Part 1: `baskets(prices: list[int], total: int) -> Iterator[list[int]]` (~7 min)**

Yield every combination of prices that adds up to exactly `total`. Prices are positive `int` cents, as in Day 002's `Money`.

1. Each item in `prices` can be used at most once, but the same price may appear several times in the list.
2. Each basket is in ascending order, and the same basket is never yielded twice.
3. `total == 0` gives one empty basket. An impossible total gives nothing.
4. Don't modify the caller's list.
5. Prune: the self-check includes a 60-item list, which is hopeless if you try every subset.

**Part 2: `queens(n: int) -> Iterator[tuple[int, ...]]` (~6 min)**

Place `n` queens (`n >= 1`) on an `n`×`n` board so that no two share a row, column or diagonal. Yield each solution as a tuple where `solution[row]` is that queen's column.

- Go row by row, trying columns from left to right.
- Keep three sets: used columns and the two kinds of diagonal. Hint: `row - col` is constant along one kind of diagonal, `row + col` along the other.

**Part 3: `first_queens(n: int) -> tuple[int, ...] | None` (~2 min)**

- The first solution, or `None` if there isn't one. Reuse `queens` and don't compute any further solutions.

**Bonus:** `fair_split(prices: list[int], people: int) -> list[list[int]] | None` puts every item into one of `people` groups with equal sums, or returns `None` if that's impossible. For example, `fair_split([4, 3, 2, 2, 1], 2)` could return `[[4, 2], [3, 2, 1]]`. What can you rule out before searching at all? Why does placing the largest items first help?

**Self-check, paste under `__main__`:**

```python
# Part 1
prices = [500, 200, 300, 100, 200]
assert list(baskets(prices, 500)) == [[100, 200, 200], [200, 300], [500]]
assert prices == [500, 200, 300, 100, 200]       # input untouched
assert list(baskets([100, 100, 100], 200)) == [[100, 100]]      # no duplicates
assert list(baskets([300, 500], 400)) == []
assert list(baskets([300, 500], 0)) == [[]]
assert list(baskets([], 100)) == []
assert len(list(baskets(list(range(1, 61)), 20))) == 64         # instant with pruning

# Part 2
assert list(queens(1)) == [(0,)]
assert list(queens(3)) == []
assert list(queens(4)) == [(1, 3, 0, 2), (2, 0, 3, 1)]
assert len(list(queens(6))) == 4
assert len(set(queens(8))) == 92

# Part 3
assert first_queens(2) is None
assert first_queens(6) == (1, 3, 5, 0, 2, 4)
assert first_queens(12) is not None              # quick: only one solution is computed
print("all checks passed")
```
