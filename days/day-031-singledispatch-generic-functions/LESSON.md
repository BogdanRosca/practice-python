# Day 031: `functools.singledispatch` – Generic Functions & Type Dispatch (~5 min)

Yesterday's JSON `default=` hook was one big `if isinstance(...) elif isinstance(...)` chain. Chains like that grow with every new type, and only the person who owns the function can add a branch. `singledispatch` replaces the chain with a **registry of implementations keyed by the type of the first argument**, which anyone can extend from outside.

## 1. The basics
```python
from functools import singledispatch
from decimal import Decimal

@singledispatch
def describe(value) -> str:
    # Fallback, used when no registered type matches.
    raise TypeError(f"can't describe {type(value).__name__}")

@describe.register
def _(value: int) -> str:            # type taken from the annotation
    return f"int {value}"

@describe.register(Decimal)          # or pass the type explicitly
def _(value) -> str:
    return f"decimal {value}"

describe(3)                  # 'int 3'
describe(Decimal("1.5"))     # 'decimal 1.5'
describe(2.0)                # TypeError: can't describe float
```
- Only the **first positional argument** is used for dispatch.
- The implementations are usually named `_`: you call them through `describe`, never directly.
- `describe.registry` is a read-only mapping from type to function, and `describe.dispatch(float)` tells you which function *would* run. Both help when debugging.

## 2. Dispatch follows the MRO, so the most specific type wins
```python
@describe.register
def _(value: bool) -> str:
    return "yes" if value else "no"

describe(True)   # 'yes': bool is registered, so it beats int
```
Without that `bool` registration, `describe(True)` would return `'int True'`, because `bool` is a subclass of `int`. That's the same trap as on Day 002, where `isinstance(True, int)` is `True`.

ABCs work as well, which lets one implementation cover a whole family of types:
```python
from collections.abc import Mapping, Sequence

@describe.register
def _(value: Sequence) -> str:
    return "[" + ", ".join(describe(v) for v in value) + "]"   # recursion

describe((1, True))   # '[int 1, yes]'   (tuple, list, range... all match)
describe("hi")        # RecursionError! str is a Sequence, and each char is a str...
```
The fix is to **register `str` explicitly**. It's more specific than `Sequence`, so it wins.

Since Python 3.11 you can register a union type, `def _(value: int | float)`, which saves writing the same function twice.

## 3. Open extension: register from anywhere
The registry lives on the function object, so another module can teach it a new type without touching the original file:
```python
# money.py, which only imports describe
@describe.register
def _(value: Money) -> str:
    return str(value)
```
That's the "open for extension, closed for modification" idea without a class hierarchy. `json`, `pprint` and many test helpers (custom diff or assertion formatters) work like this.

## 4. On methods: `singledispatchmethod`
`singledispatch` dispatches on the *first* argument, which in a method is `self`. Use `functools.singledispatchmethod` to dispatch on the first argument **after** `self`:
```python
from functools import singledispatchmethod

class Formatter:
    def __init__(self, currency_symbol: str = "€"):
        self.symbol = currency_symbol

    @singledispatchmethod
    def fmt(self, value) -> str:
        raise TypeError(type(value).__name__)

    @fmt.register
    def _(self, value: int) -> str:
        return f"{value}{self.symbol}"
```

## Pitfalls
- **Annotations must be real classes.** `list[int]` and `Optional[int]` can't be registered (`TypeError: Invalid annotation`). Use `list`, or a union of plain classes.
- **Forgetting `bool` / `str`.** Their parents (`int`, `Sequence`) catch them silently.
- **Fallback that returns a default.** The base function is your "unknown type" branch. Raise there, as you did in the JSON `default=` hook, or bugs will be hidden.
- **Ambiguous ABCs.** If a class matches two registered ABCs that aren't related to each other, dispatch raises `RuntimeError: Ambiguous dispatch`. Register the concrete class to settle it.
- **It isn't overloading.** It looks at one argument's type, not the full signature. For type-checker-only overloads, see `@typing.overload` (Day 020).
