# Day 025: Structural Pattern Matching (`match` / `case`) (~5 min)

`match` (Python 3.10+) is not a `switch`. It checks the **shape** of a value and pulls the parts out of it in one step. Use it when you would otherwise write a chain of `isinstance` / `len` / `in` checks followed by indexing.

## 1. Literal, capture, wildcard and OR patterns
```python
def http_status(code: int) -> str:
    match code:
        case 200 | 201 | 204:       # OR pattern
            return "ok"
        case 404:
            return "not found"
        case int(c) if 500 <= c < 600:   # class pattern + guard
            return f"server error {c}"
        case _:                     # wildcard: always matches, binds nothing
            return "other"
```

## 2. Sequence patterns: destructure lists and tuples
```python
def run(command: str) -> str:
    match command.split():
        case ["go", direction]:            # exactly 2 items, binds `direction`
            return f"going {direction}"
        case ["drop", *items] if items:    # star capture of the rest (a list)
            return f"dropping {', '.join(items)}"
        case ["quit" | "exit"]:            # OR inside a sequence
            return "bye"
        case []:
            return "empty"
        case _:
            return f"unknown: {command!r}"
```
Sequence patterns match `list`, `tuple`, `range` and similar types, but **not** `str`, `bytes` or iterators. So `case [a, b]` never matches the string `"ab"`.

## 3. Mapping and class patterns: JSON-like data and objects
```python
from dataclasses import dataclass

@dataclass
class Point:
    x: int
    y: int

def describe(event: dict) -> str:
    match event:
        case {"type": "click", "pos": [x, y]}:   # extra keys are ignored
            return f"click at {x},{y}"
        case {"type": "key", "key": str(k)}:     # type check + capture
            return f"key {k}"
    return "?"

def where(p: Point) -> str:
    match p:
        case Point(x=0, y=0):
            return "origin"
        case Point(x=0) | Point(y=0):
            return "on an axis"
        case Point(x=x, y=y) if x == y:
            return "diagonal"
    return "somewhere"
```
Dataclasses get `__match_args__` for free, so `case Point(0, y)` (positional) also works. A plain class needs `__match_args__ = ("x", "y")` for positional patterns.

## Common pitfalls
- **A bare name always captures.** `case RED:` doesn't compare with a constant `RED`. It binds anything to `RED` and swallows every later case (Python reports "makes remaining patterns unreachable"). Use dotted names to compare: `case Color.RED:` or `case config.LIMIT:`.
- **Mapping patterns are partial.** `{"type": "click"}` matches a dict that has extra keys. To reject extras, capture `**rest` and add the guard `if not rest`.
- **Guards run after binding.** If the guard fails, the next case is tried. Names bound by a failed case may still be set, so don't rely on them afterwards.
- **No fall-through, and no error when nothing matches.** If no case matches, `match` silently does nothing, so add `case _:` (and raise if that should never happen).
- **Order matters.** Put specific patterns before general ones (`["go", "north"]` before `["go", d]`).
- Don't force it: `if x == 1 ... elif` is still fine for plain value checks. `match` pays off when you need to destructure.
