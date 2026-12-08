# Assignment 029: A leaderboard and a version sorter (~15 min)

Write everything in `solution.py` in this folder. Finish with asserts under `if __name__ == "__main__":` and run `python solution.py`.

**Part 1: `leaderboard` (~5 min)**

```python
from typing import NamedTuple

class Entry(NamedTuple):
    name: str
    points: int
    seconds: float   # time taken, lower is better

def leaderboard(entries: Iterable[Entry], top: int | None = None) -> list[Entry]: ...
```

1. Order: `points` **descending**, then `seconds` **ascending**, then `name` **case-insensitively** ascending.
2. Don't mutate the input (it may be a list, a tuple or a generator).
3. `top=n` returns only the first `n` entries. `top=None` returns all of them. `top=0` returns `[]`.
4. Use a tuple key (or `operator` helpers). Don't write a comparison function.

Asserts to include (at least): a tie on points broken by seconds; a tie on points **and** seconds broken by name, with `"bob"` placed before `"Carl"` (a plain string compare gets this wrong); `top=2`; an empty input returning `[]`; and the original list unchanged after the call.

**Part 2: `sort_versions` (~10 min)**

```python
def sort_versions(versions: Iterable[str], newest_first: bool = False) -> list[str]: ...
```

Versions look like `"1.10.2"`, `"2.0"` or `"1.0.0-rc1"` (`MAJOR[.MINOR[.PATCH...]]` with an optional `-<pre-release>` tag).

1. Numeric parts compare as **integers**: `"1.9" < "1.10"`.
2. Missing trailing parts are zero: `"1.2"` and `"1.2.0"` are **equal**, so they keep their input order (stability).
3. A pre-release sorts **before** its release: `"1.0.0-alpha" < "1.0.0-beta" < "1.0.0-rc1" < "1.0.0"`. Pre-release tags compare as plain strings.
4. `newest_first=True` reverses the order. Equal versions should still keep their input order.
5. Return the original strings, unchanged.

Write a `version_key(v: str)` helper that returns a tuple, and pass it to `sorted`.

Asserts to include (at least):
```python
assert sort_versions(["1.10", "1.9", "1.2.0", "1.2"]) == ["1.2.0", "1.2", "1.9", "1.10"]
assert sort_versions(["1.0.0", "1.0.0-rc1", "1.0.0-alpha", "0.9"]) == ["0.9", "1.0.0-alpha", "1.0.0-rc1", "1.0.0"]
assert sort_versions(["2.0", "10.0", "2.0.0"], newest_first=True) == ["10.0", "2.0", "2.0.0"]
```

**Bonus:**
- Write a `Version` class with `@functools.total_ordering` (`__eq__` + `__lt__`, reusing `version_key`) so that `max(map(Version, versions))` works, and `Version("1.2") == Version("1.2.0")`. Think about what `__hash__` must do so that equal versions hash equally.
- Sort the same versions with `functools.cmp_to_key` and a hand-written `compare(a, b) -> int`, and assert that you get the same result as Part 2. Which approach was easier to get right?
