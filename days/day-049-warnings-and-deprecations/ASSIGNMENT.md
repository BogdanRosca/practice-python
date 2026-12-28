# Assignment 049: rename an argument without breaking anyone (~15 min)

Write everything in `solution.py` in this folder. Standard library only. Paste the self-check below under `if __name__ == "__main__":` and run `python solution.py`.

**Part 1: `renamed_kwarg(old: str, new: str)` (~9 min)**

A decorator factory. After `@renamed_kwarg("timeout_ms", "timeout")`, callers can still pass `timeout_ms=...`, and the function receives it as `timeout`.

- When the old name is used, emit one `DeprecationWarning` with this exact text: `connect(): 'timeout_ms' is deprecated, use 'timeout'` (with the real function and argument names).
- The warning must point at the **caller's** line.
- If the caller passes both names as keywords, raise `TypeError` and don't warn.
- Calls that don't use the old name behave exactly as before, with no warning.
- Keep the function's name and docstring (`functools.wraps`).

**Part 2: `audit(func, *args, **kwargs) -> Audit` (~6 min)**

Runs `func(*args, **kwargs)` and reports which deprecated things it touched. `Audit` is a `NamedTuple` with:

- `result`: whatever `func` returned
- `messages`: a `list[str]` with the text of each `DeprecationWarning`, without duplicates, in the order first seen

Leave other warning categories out of `messages`. It must work whatever filters are active, and leave those filters unchanged afterwards, even if `func` raises. Let the exception through.

**Bonus: `renamed_kwargs(**renames)`**, which handles several names in one decorator: `@renamed_kwargs(timeout_ms="timeout", host_name="host")`. Before you write it, stack two `@renamed_kwarg` decorators and check which line each warning points at. One of them is wrong. Why?

**Self-check, paste under `__main__`:**

```python
import inspect
import warnings

@renamed_kwarg("timeout_ms", "timeout")
def connect(host, *, timeout=30):
    """Open a connection."""
    return (host, timeout)

NOTE = "connect(): 'timeout_ms' is deprecated, use 'timeout'"

# Part 1
assert connect.__name__ == "connect" and connect.__doc__ == "Open a connection."

with warnings.catch_warnings(record=True) as log:
    warnings.simplefilter("always")
    assert connect("db") == ("db", 30)
    assert connect("db", timeout=5) == ("db", 5)
    assert log == []                                    # new style: silent

    result, line = connect("db", timeout_ms=0), inspect.currentframe().f_lineno
    assert result == ("db", 0)                          # 0 is a real value
    assert len(log) == 1
    assert log[0].category is DeprecationWarning
    assert str(log[0].message) == NOTE
    assert log[0].lineno == line, "the warning should point at the caller"

    log.clear()
    try:
        connect("db", timeout=1, timeout_ms=2)
    except TypeError:
        pass
    else:
        raise AssertionError("passing both names should raise TypeError")
    assert log == []

# Part 2
def job():
    connect("a", timeout_ms=1)
    connect("b", timeout_ms=2)
    warnings.warn("disk almost full", UserWarning)
    warnings.warn("job() is deprecated", DeprecationWarning)
    return "done"

def broken():
    raise KeyError("boom")

with warnings.catch_warnings():
    warnings.simplefilter("ignore")                     # audit must see them anyway
    before = list(warnings.filters)
    report = audit(job)
    assert report.result == "done"
    assert report.messages == [NOTE, "job() is deprecated"]
    assert audit(connect, "db", timeout=9) == (("db", 9), [])
    try:
        audit(broken)
    except KeyError:
        pass
    else:
        raise AssertionError("audit should let exceptions through")
    assert warnings.filters == before
print("all checks passed")

# Bonus: uncomment when you get there
# @renamed_kwargs(timeout_ms="timeout", host_name="host")
# def ping(host="localhost", timeout=30):
#     return (host, timeout)
#
# with warnings.catch_warnings(record=True) as log:
#     warnings.simplefilter("always")
#     result, line = ping(host_name="db", timeout_ms=5), inspect.currentframe().f_lineno
# assert result == ("db", 5)
# assert len(log) == 2 and all(w.lineno == line for w in log)
```
