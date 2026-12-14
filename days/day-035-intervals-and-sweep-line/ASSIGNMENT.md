# Assignment 035: a meeting-room calendar (~15 min)

Write everything in `solution.py` in this folder. Use only the standard library. Finish with asserts under `if __name__ == "__main__":` and run `python solution.py`.

Times are plain `int`s (minutes since midnight, e.g. `540` = 09:00). All intervals are **half-open** `[start, end)`. An interval is a `tuple[int, int]`.

Every function must:
- raise `ValueError` for any interval with `start > end`;
- ignore zero-length intervals (`start == end`);
- leave the caller's list unmodified.

**Part 1: `merge(intervals) -> list[tuple[int, int]]` (~5 min)**

Return the union of the intervals as sorted, non-overlapping tuples. Intervals that **touch** (`(540, 600)` and `(600, 630)`) merge into one block.

```python
merge([(600, 630), (540, 600), (700, 720), (550, 560)]) == [(540, 630), (700, 720)]
merge([]) == []
merge([(5, 5)]) == []
merge([(3, 1)])          # ValueError
```

**Part 2: `free_slots(busy, day_start, day_end, min_length=1) -> list[tuple[int, int]]` (~5 min)**

`busy` is everyone's meetings combined. Return the free gaps inside `[day_start, day_end)` that are at least `min_length` minutes long. Meetings may start before `day_start` or run past `day_end`; clip them.

```python
busy = [(540, 600), (630, 660), (650, 720), (900, 1000)]
free_slots(busy, 480, 960) == [(480, 540), (600, 630), (720, 900)]
free_slots(busy, 480, 960, min_length=45) == [(480, 540), (720, 900)]
free_slots([], 480, 960) == [(480, 960)]
free_slots([(400, 1000)], 480, 960) == []
```

**Part 3: `peak_rooms(meetings) -> tuple[int, int | None]` (~5 min)**

How many rooms do you need so no two overlapping meetings share one? Return `(rooms, first_time_that_peak_is_reached)`, or `(0, None)` when there are no meetings. Use a sweep over start/end events. A meeting ending at `t` frees its room for one starting at `t`.

```python
peak_rooms([(540, 600), (600, 660)]) == (1, 540)
peak_rooms([(540, 600), (550, 620), (580, 700), (610, 640)]) == (3, 580)
peak_rooms([]) == (0, None)
```

**Bonus**
- Use `itertools.pairwise` in `free_slots`.
- Make `peak_rooms` weighted: accept `(start, end, people)` triples and return the peak headcount instead.
- In one sentence in a comment: what would break in `peak_rooms` if the intervals were **closed** `[start, end]`, and how would you change the event sort key?
