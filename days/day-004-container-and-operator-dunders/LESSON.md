# Day 004: Container & Operator Dunders (~5 min)

Day 002 made `Money` immutable and hashable. Today it learns to behave like a built-in: `a + b`, `sum(...)`, `a < b`, `len(wallet)`, `"EUR" in wallet`, `wallet["EUR"]`.
(Day 003, inheritance, is still open as PR #32. Today's lesson doesn't need it, so do the two in either order.)

## 1. Binary operators and `NotImplemented`
`a + b` runs `type(a).__add__(a, b)`. If that **returns** `NotImplemented` (a constant, not an exception), Python tries `type(b).__radd__(b, a)`. If both give up, you get `TypeError: unsupported operand type(s)`.

```python
class Meters:
    __slots__ = ("value",)

    def __init__(self, value):
        self.value = value

    def __add__(self, other):
        if not isinstance(other, Meters):
            return NotImplemented          # let Python try other.__radd__, then raise TypeError
        return Meters(self.value + other.value)

    def __radd__(self, other):             # called for  other + self
        if other == 0:                     # sum() starts from 0, so  0 + Meters(...)  lands here
            return self
        return NotImplemented

    def __mul__(self, k):
        if not isinstance(k, (int, float)) or isinstance(k, bool):
            return NotImplemented
        return Meters(self.value * k)

    __rmul__ = __mul__                     # 3 * m  and  m * 3  mean the same thing

    def __repr__(self):
        return f"Meters({self.value})"

print(Meters(2) + Meters(3))               # Meters(5)
print(sum([Meters(1), Meters(2)]))         # Meters(3), only works because of __radd__
print(3 * Meters(2))                       # Meters(6)
# Meters(1) + "x"  -> TypeError: unsupported operand type(s) for +: 'Meters' and 'str'
```

**Return `NotImplemented` or raise?** Return it when the *type* is wrong, because another class might know how to handle that operand. Raise `ValueError` when the type is right but the *values* clash, e.g. adding USD to EUR.

In-place `a += b` uses `__iadd__` if it exists. Otherwise it falls back to `a = a + b`. For immutable types, don't define `__iadd__`: the fallback already does the right thing and rebinds `a` to a new object.

## 2. Comparisons: `functools.total_ordering`
Define `__eq__` plus **one** of `__lt__`/`__le__`/`__gt__`/`__ge__`, and `@total_ordering` fills in the others. `sorted()`, `min()` and `max()` only need `__lt__`.

```python
from functools import total_ordering

@total_ordering
class Version:
    def __init__(self, major, minor):
        self.key = (major, minor)
    def __eq__(self, other):
        return self.key == other.key if isinstance(other, Version) else NotImplemented
    def __lt__(self, other):
        return self.key < other.key if isinstance(other, Version) else NotImplemented

print(Version(1, 2) >= Version(1, 10))     # False (tuples compare element by element)
```

## 3. Truthiness and container protocols
| You write | Python calls | Falls back to |
|---|---|---|
| `bool(x)`, `if x:` | `__bool__` | `__len__() != 0`, else always `True` |
| `len(x)` | `__len__` (must return an int >= 0) | none |
| `x[k]` | `__getitem__` | none |
| `k in x` | `__contains__` | a linear scan with `__iter__` (or `__getitem__`) |
| `for v in x` | `__iter__` | `__getitem__(0), (1), ...` until `IndexError` |

```python
class Playlist:
    def __init__(self, *songs):
        self._songs = list(songs)
    def __len__(self):
        return len(self._songs)
    def __getitem__(self, i):             # ints AND slices arrive here
        if isinstance(i, slice):
            return Playlist(*self._songs[i])
        return self._songs[i]
    def __iter__(self):
        return iter(self._songs)          # delegate to the inner list
    def __contains__(self, song):
        return song in self._songs

p = Playlist("a", "b", "c")
print(len(p), p[0], list(p[1:]), "b" in p, bool(Playlist()))   # 3 a ['b', 'c'] True False
```

## Pitfalls
- **Raising `TypeError` yourself instead of returning `NotImplemented`.** That blocks the other operand's reflected method, and it breaks `==`: `x == "str"` should return `False`, not crash.
- **Forgetting `__radd__`**, so `sum(items)` fails with `int + Money`. You can also write `sum(items, start=Money(0, "USD"))`.
- **Defining `__eq__` drops `__hash__`** (it becomes `None`). Day 002 covered this: keep `__hash__` consistent with `__eq__`.
- **Accepting `bool` as a number:** `True` is an `int`, so `m * True` silently works unless you reject it.
- **Mapping lookups should raise `KeyError`**, sequences `IndexError`. `in` and `dict.get`-style code depend on getting the right one.
- `__len__` must return an `int`. A `float` there raises `TypeError` when `len()` is called.
