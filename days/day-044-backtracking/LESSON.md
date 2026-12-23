# Day 044: Backtracking (~5 min)

Backtracking builds a solution one choice at a time and abandons a partial solution as soon as it can't work. Use it for "find every combination / arrangement / assignment that satisfies these rules": test-configuration matrices, scheduling, seating, puzzles. Everything you need about recursion and generators is below.

## 1. The template: choose, explore, undo

```python
def subsets(items):
    path = []                          # the partial solution, shared by all calls

    def explore(start):
        yield path.copy()              # a snapshot of the current partial solution
        for i in range(start, len(items)):
            path.append(items[i])      # choose
            yield from explore(i + 1)  # explore everything that follows this choice
            path.pop()                 # undo

    yield from explore(0)

print(list(subsets("abc")))
# [[], ['a'], ['a', 'b'], ['a', 'b', 'c'], ['a', 'c'], ['b'], ['b', 'c'], ['c']]
```

- `start` stops the search going backwards, so you get `['a', 'b']` but never also `['b', 'a']`.
- `yield from explore(...)` passes on every result of the inner call. A bare `explore(...)` would create a generator and run nothing.
- After `pop()`, `path` is exactly as it was before the choice. That is the whole trick.

## 2. Pruning: where the speed comes from

There are 2ⁿ subsets, so generating all of them and filtering afterwards stops being practical at around 25 items. Check the rule **while building**, and skip whole branches:

```python
def under_budget(prices, budget):
    prices = sorted(prices)
    path = []

    def explore(start, left):
        yield path.copy()
        for i in range(start, len(prices)):
            if prices[i] > left:
                break                  # sorted: every later price is too big as well
            path.append(prices[i])
            yield from explore(i + 1, left - prices[i])
            path.pop()

    yield from explore(0, budget)

print(list(under_budget([5, 3, 9, 2], 5)))   # [[], [2], [2, 3], [3], [5]]
```

Sorting first turns "skip this one" (`continue`) into "skip all the rest" (`break`). `left` is passed as an argument, so it needs no undo; only shared mutable state does.

## 3. Arrangements: remember what is taken

When order matters, there is no `start`. Loop over every option and keep the used ones in a set for O(1) checks:

```python
def seatings(people, rivals):
    path, used = [], set()

    def explore():
        if len(path) == len(people):
            yield tuple(path)
            return
        for p in people:
            if p in used or (path and {path[-1], p} in rivals):
                continue
            path.append(p); used.add(p)
            yield from explore()
            path.pop(); used.remove(p)      # undo everything you did

    yield from explore()

print(list(seatings(["ana", "bob", "cat"], [{"ana", "bob"}])))
# [('ana', 'cat', 'bob'), ('bob', 'cat', 'ana')]
```

Because these are generators, `next(seatings(...), None)` stops at the first solution without computing the rest.

## Pitfalls
- **Yielding `path` itself.** Every result is then the same list, which is empty by the end. Yield `path.copy()` or `tuple(path)`.
- **Undoing only half.** If you changed two structures, restore both.
- **Duplicate results from equal items.** With sorted input, skip a value already tried *at this level*: `if i > start and items[i] == items[i - 1]: continue`.
- **Pruning too late.** Test a choice before recursing into it, not when the solution is complete.
- **Reinventing `itertools`.** With no rule to prune on, `combinations`, `permutations` and `product` are simpler and faster.
