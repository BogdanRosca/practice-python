# Day 049: Warnings & deprecations (~5 min)

You own a helper that 40 files call. You want to rename its `timeout_ms` argument to `timeout`. Rename it now and you break all 40 callers. Leave it and the bad name stays forever. The way out is a transition period: the old name keeps working, but every use reports itself. That is what the `warnings` module is for.

## 1. Warn, then carry on

An exception stops the caller. A warning reports a problem and lets the code continue:

```python
import warnings

def fetch(url, retries=3):
    if retries > 10:
        warnings.warn("more than 10 retries is rarely useful", UserWarning, stacklevel=2)
    return f"{url} x{retries}"

assert fetch("/health", retries=50) == "/health x50"   # warns, still returns
```

Pick the category by who should read it:

| Category | For | Shown by default? |
|---|---|---|
| `UserWarning` | whoever runs the code (the default category) | yes |
| `DeprecationWarning` | developers calling your API | only if the calling line is in `__main__` |
| `FutureWarning` | end users, about a coming change | yes |

## 2. `stacklevel` decides who gets blamed

A warning carries a file and line number. With the default `stacklevel=1`, that is the `warnings.warn` line itself, which tells the reader nothing. `stacklevel=2` points at the caller, the line that has to change.

Count the frames: 1 is the function containing `warn`, 2 is whoever called it. In a decorator, `warn` runs inside the wrapper, so 2 is still the code that called the decorated function.

## 3. Filters decide what happens

Each warning is matched against a list of filters, which choose an action: `"ignore"`, `"always"`, `"error"` (raise it as an exception), or `"default"` (print once per location). `catch_warnings` makes filter changes temporary, and `record=True` collects warnings in a list instead of printing them:

```python
import warnings

def old_api():
    warnings.warn("old_api() is deprecated, use new_api()", DeprecationWarning, stacklevel=2)
    return 42

with warnings.catch_warnings(record=True) as caught:
    warnings.simplefilter("always")
    assert old_api() == 42

assert caught[0].category is DeprecationWarning
assert str(caught[0].message) == "old_api() is deprecated, use new_api()"
print(caught[0].filename, caught[0].lineno)      # where old_api() was called

with warnings.catch_warnings():
    warnings.simplefilter("error")
    try:
        old_api()
    except DeprecationWarning as exc:            # warnings are exception classes
        print("raised:", exc)
```

From the command line, `python -W error::DeprecationWarning app.py` does the same for a whole program. It's a cheap way to find out what a dependency upgrade will break.

For a function that is going away entirely, Python 3.13 has a ready-made decorator, `@warnings.deprecated("use new_api()")`, which type checkers understand too. It doesn't cover renamed *arguments*, so you'll write that one today.

## Pitfalls
- **Forgetting `simplefilter("always")` when recording.** `DeprecationWarning` is often ignored by default, so your list stays empty and it looks as if nothing warned.
- **Messages that only say "deprecated".** Name the replacement, and ideally the version where the old name goes away.
- **Warning at import time or in `__init__` of a base class.** The blame lands far from the code that needs changing. Warn where the old thing is *used*.
- **`"error"` changes control flow.** `warn` then raises, so nothing after it runs. Warn before doing work with side effects.
- **`catch_warnings` and threads.** By default it changes global state, so don't rely on it while other threads are running.
