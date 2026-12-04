# Day 027: Attribute Access Hooks (~5 min)

Day 002 showed descriptors and properties: per-attribute control. Day 026 showed hooks that run when a class is **built**. Today covers hooks that run on **every** `obj.name`, `obj.name = v` and `del obj.name`. This is how proxies, mocks (`unittest.mock.Mock`), ORMs and "dict with dot access" config objects work.

## The four hooks

| Hook | Runs when | Typical use |
|------|-----------|-------------|
| `__getattr__(self, name)` | normal lookup **failed** (fallback only) | delegation, dynamic attributes |
| `__getattribute__(self, name)` | **every** read, before anything else | tracing, access control (rarely needed) |
| `__setattr__(self, name, value)` | every `obj.name = value` | validation, read-only objects |
| `__delattr__(self, name)` | every `del obj.name` | same as above |

Normal lookup order (inside `object.__getattribute__`): data descriptors on the class, then the instance `__dict__`, then non-data descriptors and class attributes. Only if all of that raises `AttributeError` does Python call `__getattr__`.

## 1. `__getattr__`: delegation with a fallback
```python
class Logged:
    def __init__(self, target):
        self._target = target          # found normally, __getattr__ not called

    def __getattr__(self, name):       # only for names NOT found on Logged
        print(f"-> {name}")
        return getattr(self._target, name)

items = Logged([3, 1, 2])
items.append(5)        # prints "-> append", calls list.append bound to the list
print(items._target)   # [3, 1, 2, 5], no print: found the normal way
```
Bound methods come back from `getattr(target, name)`, so method calls just work.

**Dunder methods bypass all of this.** `len(items)` raises `TypeError` even though `items.__len__()` works: implicit special-method lookup goes to the **type**, never through `__getattr__`. Proxies must define `__len__`, `__iter__`, `__repr__` and the rest explicitly.

## 2. `__setattr__`: intercept writes (and the recursion trap)
```python
class Frozen:
    def __init__(self, x):
        object.__setattr__(self, "x", x)          # bypass our own hook

    def __setattr__(self, name, value):
        raise AttributeError(f"{type(self).__name__} is read-only")

    def __delattr__(self, name):
        raise AttributeError(f"{type(self).__name__} is read-only")

f = Frozen(1)
print(f.x)      # 1
f.x = 2         # AttributeError: Frozen is read-only
```
Inside `__setattr__`, `self.name = value` calls `__setattr__` again, forever. Use `object.__setattr__(self, name, value)` or `super().__setattr__(...)`.

## 3. `__getattribute__`: the sledgehammer
```python
class Counted:
    def __init__(self):
        object.__setattr__(self, "reads", 0)
        self.a = 1

    def __getattribute__(self, name):
        if name != "reads":
            object.__setattr__(self, "reads", object.__getattribute__(self, "reads") + 1)
        return object.__getattribute__(self, name)

c = Counted(); c.a; c.a
print(c.reads)   # 2
```
Every `self.x` inside it re-enters it, so you must use `object.__getattribute__`. Prefer `__getattr__` unless you truly need to see **every** read.

## 4. Raise `AttributeError`, never `KeyError`
`hasattr(obj, "x")`, `getattr(obj, "x", default)` and `copy`/`pickle` all rely on missing attributes raising **`AttributeError`**. A dict-backed object must translate:
```python
def __getattr__(self, name):
    try:
        return self._data[name]
    except KeyError:
        raise AttributeError(name) from None
```

## Pitfalls
- **Recursion when state isn't set yet.** `copy.copy(obj)` and `pickle` create the object with `__new__` (no `__init__`), then probe it. If `__getattr__` touches `self._data` and `_data` doesn't exist, `self._data` calls `__getattr__("_data")`, which touches `self._data`... `RecursionError`. Guard it: raise `AttributeError` for names starting with `_`, or read state via `self.__dict__`/`object.__getattribute__`.
- **Typos become silent.** A `__getattr__` that returns `None` for anything hides `obj.colour` vs `obj.color` bugs. Raise for unknown names.
- **`__dir__`.** Dynamic attributes don't show in `dir()` or tab-completion unless you override `__dir__`.
- **`__slots__` + `__setattr__`** still works: `object.__setattr__` writes into the slot.
