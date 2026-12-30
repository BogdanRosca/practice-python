# Day 051: Sliding windows & two pointers (~5 min)

"Find the best consecutive stretch" comes up often: the busiest hour in a log, the longest streak, the shortest slice that contains everything you need. The obvious solution tries every start and every end. A sliding window gets there in one pass.

## 1. Fixed size: update, don't recompute

The highest total of `k` consecutive values. `sum(values[i:i+k])` at every position redoes almost all the work each time. When the window moves one step, only two values change:

```python
def best_total(values, k):
    total = best = sum(values[:k])
    for i in range(k, len(values)):
        total += values[i] - values[i - k]   # one enters, one leaves
        best = max(best, total)
    return best

assert best_total([3, 1, 4, 1, 5, 9, 2], 3) == 16   # 5 + 9 + 2
```

That is O(n) instead of O(n * k).

## 2. Variable size: grow on the right, shrink on the left

When the size isn't fixed, keep a rule that the window must satisfy. Add one item on the right. If that breaks the rule, drop items from the left until it holds again.

The longest stretch with no repeated character:

```python
def longest_unique(text):
    inside = set()
    left = best = 0
    for right, char in enumerate(text):
        while char in inside:            # rule broken: shrink
            inside.remove(text[left])
            left += 1
        inside.add(char)                 # rule holds again
        best = max(best, right - left + 1)
    return best

assert longest_unique("abcabcbb") == 3   # abc
assert longest_unique("") == 0
```

It has a loop inside a loop, but it is still O(n): `left` only moves forward, so across the whole run it moves at most `n` times.

For a **shortest** window, turn it around: grow until the rule holds, then shrink *while it still holds*, recording the size at each step.

## 3. Two pointers from both ends

On **sorted** data you can start at both ends and move inwards. Each comparison rules out one value for good:

```python
def has_pair(sorted_values, target):
    low, high = 0, len(sorted_values) - 1
    while low < high:
        total = sorted_values[low] + sorted_values[high]
        if total == target:
            return True
        if total < target:
            low += 1       # too small, even with the largest partner left
        else:
            high -= 1      # too big, even with the smallest partner left
    return False

assert has_pair([1, 3, 4, 8, 11], 12)
assert not has_pair([1, 3, 4, 8, 11], 10)
```

## Pitfalls

- **Negative numbers.** "Shrink while the total is too big" only works if removing an item can't increase the total. With negatives in the list, the window can skip the right answer.
- **Recording at the wrong moment.** For the longest window, record after shrinking. For the shortest, record while shrinking.
- **Slicing inside the loop.** `sum(values[left:right])` or `set(values[left:right])` quietly brings back the O(n²) you were avoiding. Keep a running total, set or `Counter`.
- **A `set` when items can repeat inside the window.** Removing one copy would forget the others. Count them with a `Counter` instead.
- **Off by one.** Decide whether `right` is included. Returning half-open `(start, stop)` means `values[start:stop]` just works and the length is `stop - start`.
