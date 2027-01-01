# Assignment 053: a retry helper you can trust (~15 min)

Write everything in `solution.py` in this folder. Standard library only. Paste the self-check below under `if __name__ == "__main__":` and run `python solution.py`. It should finish instantly: nothing in it really sleeps.

**Part 1: `backoff_delays(base=0.5, factor=2.0, cap=30.0) -> Iterator[float]` (~5 min)**

A generator that yields waiting times forever: `base`, then `factor` times longer each time, never more than `cap`.

- `backoff_delays(1, 2, 5)` gives `1, 2, 4, 5, 5, 5, ...`
- If `base` is already above `cap`, every value is `cap`.
- It must keep working after thousands of values. (Try `2.0 ** 5000` in a Python shell to see what could go wrong.)

**Part 2: `retry_call` (~10 min)**

```python
def retry_call(
    fn: Callable[[], T],
    *,
    attempts: int = 3,
    retry_on: tuple[type[Exception], ...] = (ConnectionError, TimeoutError),
    delays: Iterable[float] | None = None,
    sleep: Callable[[float], None] = time.sleep,
) -> T:
```

Calls `fn()` and returns its result, trying again if it fails with a `retry_on` error.

- `attempts` is the total number of calls, including the first. Raise `ValueError` if it is below 1, without calling `fn`.
- Any other exception goes straight to the caller, with no retry.
- Before each retry, call `sleep` with the next value from `delays`. Never sleep after the last attempt.
- When attempts run out, raise the last error itself, not a wrapper around it.
- Any result counts as success, including `None` and `False`.
- `delays=None` means `backoff_delays()`. You can assume `delays` has enough values, and it may be a list or an endless generator.

**Bonus: `wait_until(condition, timeout, interval, *, clock=time.monotonic, sleep=time.sleep)`**

Calls `condition()` every `interval` seconds until it returns something truthy, then returns that value. Raises `TimeoutError` if `timeout` seconds pass first.

- Always check at least once, even if `timeout` is 0.
- Never sleep past the deadline. Shorten the last sleep if needed, then check one final time.

**Self-check, paste under `__main__`:**

```python
from itertools import islice

# Part 1
assert list(islice(backoff_delays(1, 2, 5), 6)) == [1, 2, 4, 5, 5, 5]
assert list(islice(backoff_delays(), 3)) == [0.5, 1.0, 2.0]
assert list(islice(backoff_delays(10, 2, 3), 2)) == [3, 3]
assert next(islice(backoff_delays(), 5000, None)) == 30.0


# Part 2
class Flaky:
    """Raises or returns each outcome in turn, and counts the calls."""

    def __init__(self, *outcomes):
        self.outcomes = outcomes
        self.calls = 0

    def __call__(self):
        outcome = self.outcomes[self.calls]
        self.calls += 1
        if isinstance(outcome, Exception):
            raise outcome
        return outcome


def outcome_of(fn, **kwargs):
    """Returns (result or exception, list of waits)."""
    waits = []
    try:
        return retry_call(fn, sleep=waits.append, **kwargs), waits
    except Exception as error:
        return error, waits


# works first time: no waiting
assert outcome_of(Flaky("ok")) == ("ok", [])

# fails twice, then works (ConnectionResetError is a ConnectionError)
fn = Flaky(TimeoutError(), ConnectionResetError(), "ok")
assert outcome_of(fn) == ("ok", [0.5, 1.0])

# gives up: the last error itself, and no sleep after the last attempt
last = TimeoutError("third")
fn = Flaky(TimeoutError("first"), TimeoutError("second"), last, "too late")
error, waits = outcome_of(fn, delays=[1, 2, 3])
assert error is last
assert fn.calls == 3 and waits == [1, 2]

# errors that aren't in retry_on are not retried
bug = KeyError("typo")
fn = Flaky(bug, "never reached")
assert outcome_of(fn) == (bug, []) and fn.calls == 1
fn = Flaky(KeyError("expected here"), "ok")
assert outcome_of(fn, retry_on=(KeyError,), delays=[7]) == ("ok", [7])

# falsy results are still results
for value in (None, False, 0):
    fn = Flaky(value, "called again")
    assert outcome_of(fn) == (value, []) and fn.calls == 1

# attempts edge cases
fn = Flaky(TimeoutError(), "ok")
error, waits = outcome_of(fn, attempts=1)
assert isinstance(error, TimeoutError) and waits == [] and fn.calls == 1
fn = Flaky("ok")
error, _ = outcome_of(fn, attempts=0)
assert isinstance(error, ValueError) and fn.calls == 0
print("all checks passed")

# Bonus: uncomment when you get there
# class FakeTime:
#     now = 100.0
#     def clock(self):
#         return self.now
#     def sleep(self, seconds):
#         assert seconds > 0
#         self.now += seconds
#
# t = FakeTime()
# ready = lambda: "ready" if t.now >= 104 else None
# assert wait_until(ready, 10, 2, clock=t.clock, sleep=t.sleep) == "ready"
# assert t.now == 104
#
# t = FakeTime()
# checks = []
# try:
#     wait_until(lambda: checks.append(t.now), 5, 2, clock=t.clock, sleep=t.sleep)
# except TimeoutError:
#     pass
# else:
#     raise AssertionError("should time out")
# assert checks == [100, 102, 104, 105]   # the last sleep was shortened to 1
#
# t = FakeTime()
# assert wait_until(lambda: True, 0, 2, clock=t.clock, sleep=t.sleep) is True
# print("bonus checks passed")
```
