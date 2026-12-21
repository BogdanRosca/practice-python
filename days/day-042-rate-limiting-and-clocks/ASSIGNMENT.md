# Assignment 042: deterministic rate limiters (~15 min)

Write everything in `solution.py` in this folder. Standard library only. Paste the self-check below under `if __name__ == "__main__":` and run `python solution.py`. No `time.sleep` anywhere: all time comes from an injected clock.

```python
Clock = Callable[[], float]
```

**Part 1: `FakeClock` (~2 min)**

- `FakeClock(start: float = 0.0)`; calling the instance returns the current time, which is also a plain `now` attribute (tests may set it directly).
- `advance(seconds: float) -> None` moves time forward; a negative value raises `ValueError` (time never goes backwards, just like `monotonic`).

**Part 2: `TokenBucket` (~8 min)**

```python
class TokenBucket:
    def __init__(self, rate: float, capacity: int, clock: Clock = time.monotonic) -> None: ...
    @property
    def available(self) -> float: ...                 # tokens right now (after refilling)
    def try_acquire(self, tokens: int = 1) -> bool: ...
    def wait_time(self, tokens: int = 1) -> float: ...
```

1. `rate <= 0` or `capacity < 1` → `ValueError`. The bucket **starts full**.
2. Refill lazily: tokens grow by `elapsed * rate`, capped at `capacity`. No threads.
3. `try_acquire` takes `tokens` and returns `True` if enough are available; otherwise it takes **nothing** and returns `False`.
4. `wait_time` returns how many seconds until `tokens` would be available (`0.0` if they already are). It doesn't take anything.
5. Asking for `tokens < 1` or `tokens > capacity` (in either method) → `ValueError`: it could never succeed.

**Part 3: `SlidingWindowLimiter` (~5 min)**

```python
class SlidingWindowLimiter:
    def __init__(self, limit: int, window: float, clock: Clock = time.monotonic) -> None: ...
    def allow(self) -> bool: ...
    @property
    def remaining(self) -> int: ...
```

- At most `limit` allowed events in any window `(now - window, now]`: an event exactly `window` seconds old has **expired**.
- Store timestamps in a `collections.deque`; only allowed events are recorded.
- `remaining` is how many more events would be allowed right now.
- `limit < 1` or `window <= 0` → `ValueError`.

**Bonus:** a decorator `rate_limited(bucket)` that calls the function if `bucket.try_acquire()` succeeds and otherwise raises `RateLimitExceeded(Exception)` with a `.retry_after` attribute (from `wait_time`). Keep the wrapped function's name with `functools.wraps`.

**Self-check, paste under `__main__`:**

```python
import math

# Part 1
clock = FakeClock(100.0)
assert clock() == 100.0
clock.advance(0.5)
assert clock() == 100.5
try:
    clock.advance(-1)
    raise AssertionError("negative advance should fail")
except ValueError:
    pass

# Part 2: rate=2 tokens/s, burst of 4
clock = FakeClock()
bucket = TokenBucket(rate=2, capacity=4, clock=clock)
assert bucket.available == 4                       # starts full
assert [bucket.try_acquire() for _ in range(5)] == [True, True, True, True, False]
assert bucket.wait_time() == 0.5                   # 1 token at 2/s
clock.advance(0.5)
assert bucket.try_acquire() and not bucket.try_acquire()
assert not bucket.try_acquire(3)                   # a failed acquire takes nothing...
clock.advance(1.5)
assert bucket.available == 3                       # ...so 0 + 1.5*2 = 3
assert bucket.try_acquire(3) and bucket.available == 0
clock.advance(60)
assert bucket.available == 4                       # capped at capacity
assert bucket.wait_time(4) == 0.0
bucket.try_acquire(4)
assert math.isclose(bucket.wait_time(3), 1.5)
for bad in (0, 5):
    try:
        bucket.try_acquire(bad)
        raise AssertionError(f"tokens={bad} should fail")
    except ValueError:
        pass
for kwargs in ({"rate": 0, "capacity": 1}, {"rate": 1, "capacity": 0}):
    try:
        TokenBucket(clock=clock, **kwargs)
        raise AssertionError(f"{kwargs} should fail")
    except ValueError:
        pass

# Part 3: 3 events per 10s
clock = FakeClock()
limiter = SlidingWindowLimiter(limit=3, window=10, clock=clock)
results = []
for t in (0, 1, 2, 3):
    clock.now = t
    results.append(limiter.allow())
assert results == [True, True, True, False]
assert limiter.remaining == 0
clock.now = 9.75
assert not limiter.allow()                         # event at 0 is still inside
clock.now = 10                                     # event at 0 is exactly 10s old -> expired
assert limiter.remaining == 1
assert limiter.allow() and not limiter.allow()
clock.now = 12
assert limiter.remaining == 2                      # events at 1 and 2 expired; the rejected ones never counted
print("all checks passed")
```
