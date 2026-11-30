# Day 023: Refactoring legacy code safely (~5 min read)

Refactoring means **changing the structure without changing the behaviour**. The hard part isn't the new code. It's proving that nothing changed. As an SDET you already have the right instinct: pin the behaviour down first, then move things around.

## 1. Pin the behaviour first: characterization checks
Before touching legacy code, record what it *actually* does, quirks included, and compare the new version against it. You're not judging the behaviour yet, only freezing it.
```python
from legacy import summarize as old
from solution import summarize as new

CASES = [[], ["a,PASS,1"], ["# c", "", "x,FAIL,2", "bad line"], ["y,pass,-1"]]
for case in CASES:
    assert new(case) == old(case), case
```
Include the weird inputs: empty, malformed, boundaries, mixed case, duplicates. Write down any bug you find and **keep it** for now. Fixing it is a separate, deliberate change.

## 2. Flatten nesting with guard clauses
Deep `if` pyramids hide the "happy path". Invert each condition and bail out early:
```python
# before                            # after
for line in lines:                  for line in lines:
    if line.strip():                    line = line.strip()
        if not line.startswith("#"):    if not line or line.startswith("#"):
            ...                             continue
                                        ...
```
`continue`, `return` and `raise` are your tools. Each guard handles one reason to reject the input.

## 3. Extract pure functions and give data a shape
Split "parse one thing" from "aggregate many things". A pure function (same input -> same output, no globals) is easy to check on its own.
```python
from typing import NamedTuple

class Result(NamedTuple):
    name: str
    status: str
    seconds: float

def parse_line(line: str) -> Result | None:
    """Return a Result, or None if the line is malformed."""
    ...
```
`r.status` beats `r[1]`. A `NamedTuple` or a frozen `dataclass` costs one line and documents the data.

## 4. Common legacy smells and their Pythonic fixes
| Smell | Fix |
|---|---|
| `def f(x, ignore=[])` mutable default | `ignore: Iterable[str] = ()`, then `set(ignore)` |
| bare `except:` | `except ValueError:` (bare also catches `KeyboardInterrupt`) |
| `x == None`, `x != None` | `x is None` |
| `if s == "A" or s == "B" or s == "C"` | `if s in {"A", "B", "C"}` or an `Enum` |
| `global` state | return values, or pass state in |
| manual counters `p = p + 1` | `collections.Counter`, `sum(...)` |
| "find the max" loop | `max(items, key=..., default=None)` |

## Pitfalls
- **Changing behaviour by accident.** `max` keeps the *first* maximum on ties. So does `>` in a loop, but `>=` keeps the *last*. Ties matter.
- **"Fixing" quirks mid-refactor.** If the old code silently treats `" PASS"` as valid, the new one must too until you decide otherwise.
- **Big-bang rewrites.** Do small steps, re-run the checks after each one, and commit when green.
- **Over-abstracting.** Five tiny classes are not a win over three clear functions.
