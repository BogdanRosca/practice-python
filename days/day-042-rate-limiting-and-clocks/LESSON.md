# Day 042: Rate limiting & clocks (~5 min)

API clients, test harnesses that hammer a service, retry loops, log throttling: all of them need "at most N things per T seconds". The algorithms are small. What usually goes wrong is **time itself**: the wrong clock, and code you can't test without `sleep`.

## 1. Pick the right clock

| Clock | Use for | Why |
|---|---|---|
| `time.time()` | timestamps you store or show ("created at") | wall clock, but it **jumps** (NTP sync, DST on badly configured hosts, someone runs `date -s`) |
| `time.monotonic()` | measuring durations, timeouts, rate limits | never goes backwards; the absolute value is meaningless, only differences count |
| `time.perf_counter()` | benchmarking short code | monotonic with the highest resolution |

```python
import time

start = time.monotonic()
do_work()
elapsed = time.monotonic() - start      # correct even if the wall clock changed meanwhile
```

Rule of thumb: if you subtract two readings, use `monotonic`.

## 2. Inject the clock

Code that calls `time.monotonic()` directly can only be tested with real `sleep`s: slow and flaky. Take the clock as a parameter that defaults to the real one:

```python
from typing import Callable
import time

Clock = Callable[[], float]

class Stopwatch:
    def __init__(self, clock: Clock = time.monotonic) -> None:
        self._clock = clock
        self._start = clock()

    def elapsed(self) -> float:
        return self._clock() - self._start


class FakeClock:
    def __init__(self, start: float = 0.0) -> None:
        self.now = start
    def __call__(self) -> float:          # instances are callable, so they fit `Clock`
        return self.now
    def advance(self, seconds: float) -> None:
        self.now += seconds

clock = FakeClock()
sw = Stopwatch(clock)
clock.advance(2.5)
assert sw.elapsed() == 2.5              # instant and deterministic
```

Pass the function `time.monotonic`, not `time.monotonic()` (that's a float, evaluated once). Same idea as injecting `random.Random(seed)` or a `now()` function for dates.

## 3. Token bucket: smooth rate with bursts

A bucket holds up to `capacity` tokens and refills continuously at `rate` tokens/second. Each request takes a token; an empty bucket means "no". You don't need a background thread: **refill lazily** whenever someone asks, based on the time since the last refill.

```python
def _refill(self) -> None:
    now = self._clock()
    self._tokens = min(self._capacity, self._tokens + (now - self._last) * self._rate)
    self._last = now
```

`capacity` is the burst size, `rate` the long-term average. `rate=5, capacity=10` means "10 at once, then 5/s".

## 4. Sliding-window log: exact "N per window"

Keep the timestamps of recent allowed events in a `collections.deque`. On each request, pop expired ones from the left (O(1) each), then allow if fewer than `limit` remain.

```python
from collections import deque

events: deque[float] = deque()

def allow(now: float, limit: int = 3, window: float = 10.0) -> bool:
    while events and events[0] <= now - window:   # expired: outside (now - window, now]
        events.popleft()
    if len(events) < limit:
        events.append(now)
        return True
    return False
```

Exact, but memory grows with `limit`. A token bucket uses O(1) memory and is approximately the same thing. Most production limiters are token buckets.

## Pitfalls
- **`time.time()` for durations.** A clock adjustment makes elapsed time negative or huge, so limits break or timeouts fire immediately.
- **Refilling past capacity.** Forgetting `min(capacity, ...)` lets an idle client save up unlimited burst.
- **Rejected requests that still cost.** Only take tokens / record timestamps when you actually allow the request.
- **Off-by-one at the window edge.** Decide whether the window is `(now - w, now]` or `[now - w, now]` and test exactly the boundary.
- **Using a `list` and `pop(0)`.** That's O(n) per pop; `deque.popleft()` is O(1).
- **Float equality.** In tests, step the fake clock by binary-exact amounts (0.5, 0.25) or compare with `math.isclose`.
