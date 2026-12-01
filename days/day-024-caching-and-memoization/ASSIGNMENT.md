# Assignment 024: Build your own LRU cache and `memoize` (~15 min)

Write everything in `solution.py` in this folder. Standard library only, but **don't use `functools.lru_cache`/`cache`** (you're rebuilding them). Finish with asserts under `if __name__ == "__main__":` and run `python solution.py`.

**Part 1: `LRUCache` (~7 min)**

`class LRUCache` built on `collections.OrderedDict`:
- `LRUCache(capacity: int)`; raise `ValueError` if `capacity < 1`.
- `get(key, default=None)`: returns the value and marks the key as most recently used; returns `default` on a miss.
- `put(key, value)`: inserts or updates (an update also counts as "recently used"); when over capacity, evicts the least recently used entry.
- `__len__` and `__contains__` (`key in cache` must **not** change the usage order).
- `__repr__` like `LRUCache(capacity=2, keys=['a', 'b'])` (oldest first).

Asserts to include (at least):
- capacity 2: `put a, put b, get a, put c` -> `b` was evicted, `a` and `c` remain.
- updating an existing key doesn't grow the cache, but does refresh it.
- a cached falsy value (`0`, `None`) is returned as a hit, not as the default.
- `LRUCache(0)` raises `ValueError`.

**Part 2: `memoize` decorator (~8 min)**

`memoize(maxsize: int = 128)`, a parametrised decorator that uses your `LRUCache`:
- The key is built from `args` **and** `kwargs` (hint: `(args, tuple(sorted(kwargs.items())))`).
- Use `functools.wraps`.
- Expose on the wrapper: `wrapper.hits`, `wrapper.misses` (ints) and `wrapper.cache_clear()` (empties the cache and resets both counters).

Asserts to include (at least):
- a recursive `fib` decorated with `@memoize(maxsize=1000)` computes `fib(80) == 23416728348467685` instantly.
- a counting function: call `f(1)`, `f(1)`, `f(2)` -> `hits == 1`, `misses == 2`.
- with `maxsize=1`: `f(1)`, `f(2)`, `f(1)` -> 3 misses (1 was evicted).
- `f.__name__` is still the original name; `cache_clear()` resets the counters.

**Bonus:**
- `memoize(maxsize=..., ttl=seconds)`: entries older than `ttl` count as misses. Take the clock as an injectable `clock=time.monotonic` parameter so you can assert it with a fake clock instead of `sleep`.
- What happens if you call a memoized function with a list argument? Make the error message friendlier (catch the `TypeError` and re-raise with the argument name), or decide not to, and write why in a comment.
