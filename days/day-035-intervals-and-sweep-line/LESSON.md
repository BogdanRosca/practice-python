# Day 035: Intervals & sweep-line algorithms (~5 min)

Meetings, bookings, maintenance windows, log sessions, test-run timelines: lots of real data is a set of `(start, end)` ranges. Nearly every interval question gets easy once you do one of two things:

1. **Sort by start, then walk once** (merging, gaps, containment).
2. **Turn intervals into events and sweep** (how many overlap at once, and when).

Both are `O(n log n)` because of the sort, and the walk is `O(n)`. The naive "compare every pair" is `O(n²)`.

## Decide on half-open ranges first

Use **half-open** intervals `[start, end)`: start is included, end is not. This is what `range()`, slicing and most calendars use.

- Length is just `end - start`.
- `[9, 10)` and `[10, 11)` **touch but don't overlap**. A meeting ending at 10:00 doesn't clash with one starting at 10:00.
- Two half-open intervals overlap exactly when `a_start < b_end and b_start < a_end`.

Most interval bugs are `<` vs `<=` mistakes. Pick a convention and write it down.

## Pattern 1: sort, then merge

```python
def merge(intervals):
    merged = []
    for start, end in sorted(intervals):           # sort by start (then end)
        if merged and start <= merged[-1][1]:       # overlaps or touches the last one
            merged[-1][1] = max(merged[-1][1], end) # extend it; max() matters!
        else:
            merged.append([start, end])
    return [tuple(iv) for iv in merged]

merge([(1, 3), (8, 10), (2, 6), (6, 7)])   # [(1, 7), (8, 10)]
merge([(1, 10), (2, 3)])                    # [(1, 10)]  without max() you'd get (1, 3)
```

Why it works: after sorting, anything that could join the current block must start before the block ends. So you only ever compare with `merged[-1]`.

`start <= last_end` merges touching intervals. Use `start < last_end` to keep them separate. Choose on purpose.

## Pattern 2: gaps are what's left between merged blocks

Once intervals are merged (sorted, non-overlapping), the gaps sit between consecutive blocks:

```python
from itertools import pairwise   # 3.10+

blocks = merge(busy)
gaps = [(a_end, b_start) for (_, a_end), (b_start, _) in pairwise(blocks)]
```

Clip to a window `[lo, hi)` and you have "find free time in a calendar".

## Pattern 3: sweep line with events

To answer "how many are active at once?", split each interval into two events and sort them:

```python
def max_overlap(intervals):
    events = []
    for start, end in intervals:
        events.append((start, +1))
        events.append((end, -1))
    events.sort()                 # at equal times (t, -1) sorts before (t, +1)
    active = peak = 0
    for _, delta in events:
        active += delta
        peak = max(peak, active)
    return peak

max_overlap([(9, 10), (10, 11)])          # 1   half-open: the end happens first
max_overlap([(1, 5), (2, 6), (4, 8)])     # 3
```

The tie-break is the subtle part. Since `-1 < +1`, tuple sorting processes an end before a start at the same instant, which is exactly the half-open rule. For closed intervals you'd want starts first.

The same sweep gives *when* the peak happens: record `t` whenever `active` sets a new maximum. Swap `+1`/`-1` for weights (CPU, seats, bandwidth) and you get peak load.

## Pitfalls

- **Forgetting to sort**, or sorting only by end. Merge needs start order.
- **Missing `max()` in merge**: a long interval swallowing a short one must keep the long end.
- **Mutating the input**: `sorted()` gives a new list; `list.sort()` reorders the caller's data.
- **Inconsistent boundaries**: mixing closed and half-open logic gives off-by-one clashes at exact boundaries.
- **Empty or zero-length intervals** (`start == end`): decide whether they count. Usually drop them.
- **Invalid intervals** (`start > end`): validate at the edge with a `ValueError` instead of producing nonsense.
