# Day 024: Caching & memoization (~5 min read)

**Memoization** = remember a function's result for a given input so the next call with the same input is a dictionary lookup instead of a recomputation. It's the cheapest performance win in Python, and also an easy way to get stale data or a memory leak.

## 1. `functools.cache` and `lru_cache`
```python
from functools import cache, lru_cache

@cache                      # unbounded, same as lru_cache(maxsize=None)
def fib(n: int) -> int:
    return n if n < 2 else fib(n - 1) + fib(n - 2)

fib(200)                    # instant; without @cache this never finishes

@lru_cache(maxsize=128)     # bounded: evicts the Least Recently Used entry
def lookup(user_id: int) -> dict:
    print("hitting the DB")
    return {"id": user_id}

lookup(1); lookup(1)
print(lookup.cache_info())  # CacheInfo(hits=1, misses=1, maxsize=128, currsize=1)
lookup.cache_clear()
```
- The cache key is built from the **arguments**, so they must be **hashable** (`lookup([1])` -> `TypeError: unhashable type: 'list'`).
- `f(1, 2)` and `f(1, b=2)` are **different keys**: positional vs keyword spelling matters.
- `@wraps` is applied for you: `lookup.__name__`, `lookup.__wrapped__` still work.

## 2. `cached_property`: compute once per instance
```python
from functools import cached_property

class Report:
    def __init__(self, rows: list[int]):
        self.rows = rows

    @cached_property
    def total(self) -> int:
        print("summing")
        return sum(self.rows)

r = Report([1, 2, 3])
r.total; r.total          # "summing" printed once
del r.total               # invalidate; next access recomputes
```
It's a non-data descriptor (Day 002!): the first access stores the value in `r.__dict__["total"]`, which then shadows the descriptor. So it needs a `__dict__` (no `__slots__`), and it's **not** read-only.

## 3. How an LRU cache works: `OrderedDict`
A dict that remembers order, plus two O(1) operations:
```python
from collections import OrderedDict

d = OrderedDict(a=1, b=2, c=3)
d.move_to_end("a")        # mark "a" as most recently used -> b, c, a
d.popitem(last=False)     # evict the oldest -> removes ("b", 2)
```
On every **hit** move the key to the end; on **insert** past capacity pop from the front. That's the whole algorithm.

## Pitfalls
- **`@lru_cache` on a method** caches `self` in the key: instances are kept alive forever (memory leak) and must be hashable. Prefer `cached_property`, or a cache stored on the instance.
- **Mutable return values** are shared: if a caller mutates the cached list, every later caller sees it. Return tuples/frozen data or copy.
- **Impure functions** (time, random, I/O whose data changes) must not be cached without an expiry (TTL) or explicit `cache_clear()`.
- `maxsize=None` is unbounded: fine for `fib`, dangerous for anything keyed by user input.
- Caching a falsy result: never test `if cache.get(key):`, test `key in cache` (a cached `0` or `None` is still a hit).
