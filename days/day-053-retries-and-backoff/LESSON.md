# Day 053: Retries & backoff (~5 min)

Networks drop packets, services restart, test environments wake up slowly. Trying again often works. But a careless retry hides real bugs, or hammers a service that is already struggling. A good retry answers four questions: what to retry, how many times, how long to wait, and what to do when it gives up.

## 1. Retry only what might fix itself

A timeout may succeed next time. A wrong password or a `TypeError` won't, so retrying only delays the bad news.

```python
TRANSIENT = (ConnectionError, TimeoutError)

def load(fetch, attempts=3):
    for attempt in range(1, attempts + 1):
        try:
            return fetch()
        except TRANSIENT:
            if attempt == attempts:
                raise              # out of tries: the caller sees the real error

replies = iter([TimeoutError("slow"), "ok"])

def fetch():
    reply = next(replies)
    if isinstance(reply, Exception):
        raise reply
    return reply

assert load(fetch) == "ok"
```

`except` accepts a tuple of classes and also catches their subclasses, so `ConnectionResetError` is covered here. A bare `raise` re-raises the current exception with its traceback intact.

## 2. Wait longer each time, up to a cap

Retrying immediately usually hits the same problem. **Exponential backoff** multiplies the wait after each failure, and a cap stops it from growing to hours:

```python
def delay_for(retry, base=0.5, factor=2, cap=5):
    return min(cap, base * factor ** retry)

assert [delay_for(n) for n in range(5)] == [0.5, 1.0, 2.0, 4.0, 5]
```

If 1,000 clients fail at the same moment, they will also all retry at the same moment. **Jitter** spreads them out by picking a random wait up to the limit:

```python
import random

wait = random.uniform(0, delay_for(3))
assert 0 <= wait <= 4
```

## 3. Pass in `sleep`, so you can check it without waiting

If the function calls `time.sleep` directly, every check takes real seconds. Make it a parameter instead:

```python
import time

def pause_twice(sleep=time.sleep):
    sleep(10)
    sleep(20)

waits = []
pause_twice(sleep=waits.append)    # instant, and it records each wait
assert waits == [10, 20]
```

## 4. Polling: retry until a condition is true

Waiting for a job or a page to be ready is the same idea, but limited by time instead of attempts. Work out a deadline once, and use `time.monotonic()`, because `time.time()` can jump when the system clock is corrected.

```python
deadline = time.monotonic() + 0.05
while time.monotonic() < deadline:
    time.sleep(0.01)
```

This beats a fixed `sleep(5)` in a test, which is too long on a good day and too short on a bad one.

## Pitfalls

- **Retrying something that isn't safe to repeat.** A timeout doesn't mean nothing happened: the payment may have gone through and only the reply got lost. Retry operations that are **idempotent** (doing them twice has the same effect as once), or send a unique request ID so the server can spot repeats.
- **`except Exception`.** It retries your own typos too. Name the errors you expect.
- **Sleeping after the last attempt.** The caller waits, then gets the error anyway.
- **Returning `None` when out of tries.** The failure then shows up somewhere else, far from its cause.
- **Retries inside retries.** Three layers with 3 attempts each can make 27 calls. Retry at one layer.
- **Retrying a flaky test until it passes.** The flakiness may be a real bug in the product. At least record that a retry happened.
