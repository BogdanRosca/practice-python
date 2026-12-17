# Day 038: Mutability, aliasing & copying (~5 min)

Python variables are **names bound to objects**. Assignment never copies anything: `b = a` gives the same object a second name. That's harmless for immutable objects (`int`, `str`, `tuple`, `frozenset`), but with mutable ones (`list`, `dict`, `set`, most of your classes) a change through one name shows up through the other. Many "spooky" bugs are just aliasing.

```python
a = [1, 2]
b = a
b.append(3)
print(a, a is b)        # [1, 2, 3] True: one list, two names
```

## The two classic traps

```python
def add_tag(tag, tags=[]):          # the default is evaluated ONCE, at def time
    tags.append(tag)
    return tags

add_tag("a"); print(add_tag("b"))   # ['a', 'b']: every call shares that one list
# Fix: tags=None, then `if tags is None: tags = []`

grid = [[0] * 3] * 2                 # the outer * repeats the *reference*
grid[0][0] = 9
print(grid)                          # [[9, 0, 0], [9, 0, 0]]
# Fix: [[0] * 3 for _ in range(2)]  (a new inner list per row)
```

`[0] * 3` is fine because ints are immutable. `[[]] * 3` is not.

## Shallow vs deep copy

| How | What gets copied |
|---|---|
| `b = a` | nothing (alias) |
| `a[:]`, `list(a)`, `a.copy()`, `dict(d)`, `copy.copy(a)` | the **outer** container. Elements are shared |
| `copy.deepcopy(a)` | everything, recursively |

```python
import copy
team = [{"name": "ana", "skills": ["py"]}]
shallow = copy.copy(team)
deep = copy.deepcopy(team)
team[0]["skills"].append("go")
print(shallow[0]["skills"], deep[0]["skills"])   # ['py', 'go'] ['py']
```

`deepcopy` keeps a **memo** dict (`id(original) -> copy`), so shared references and cycles stay shared and cyclic in the copy instead of being duplicated or recursing forever.

## Controlling copies of your own classes

By default `copy.copy(obj)` makes a new instance whose `__dict__` is a shallow copy (attributes point to the **same** objects), and `deepcopy` recurses into everything. Override when that's wrong. Typical cases are owned lists that should be split, or resources (locks, sockets, DB connections) that must be shared or can't be copied at all:

```python
class Session:
    def __init__(self, conn):
        self.conn = conn          # shared resource: never copy it
        self.history = []         # owned state

    def __copy__(self):
        new = self.__class__.__new__(self.__class__)   # skip __init__
        new.__dict__.update(self.__dict__)
        new.history = list(self.history)               # split owned state
        return new

    def __deepcopy__(self, memo):
        new = self.__class__.__new__(self.__class__)
        memo[id(self)] = new                           # register FIRST (cycles!)
        new.conn = self.conn
        new.history = copy.deepcopy(self.history, memo)  # pass memo down
        return new
```

Since Python 3.13, `copy.replace(obj, field=value)` works on dataclasses, named tuples and anything with `__replace__`, and gives you an "evolved" **shallow** copy.

## Defensive copying & read-only views

- **Copy on the way in.** `self._items = list(items)` means the caller can't mutate your state later through their own reference. It also accepts any iterable.
- **Expose immutable views on the way out.** Return `tuple(self._items)` or `types.MappingProxyType(self._d)`. Note that a `MappingProxyType` is a **live read-only view**: changes to the underlying dict still show through. Wrap a copy if you want a snapshot.
- `frozenset` and `tuple` are only *shallowly* immutable: `([1],)` contains a mutable list.

## Pitfalls
- `is` checks identity and `==` checks value. Use `is` only for singletons (`None`, sentinels).
- `t = ([1],); t[0] += [2]` raises `TypeError` **and** mutates the list. `+=` first calls `list.__iadd__` (which mutates in place), then tries to assign back into the tuple.
- `x += y` mutates lists in place, but `x = x + y` builds a new list. Other aliases see the first and not the second.
- `dict.fromkeys(keys, [])` shares **one** list among all keys. Use `{k: [] for k in keys}`.
- `deepcopy` is slow and copies things you didn't mean to (caches, big shared tables). Prefer immutable data or targeted copies.
