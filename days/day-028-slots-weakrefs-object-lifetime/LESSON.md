# Day 028: `__slots__`, weak references & object lifetime (~5 min)

Day 001 covered the instance `__dict__`. Day 027 hooked into attribute access. Today is about **memory and lifetime**: how to drop the per-instance `__dict__`, and how to refer to an object *without keeping it alive*. Caches, observers/event buses and parent pointers in trees all rely on this.

## 1. `__slots__`: fixed attributes, no `__dict__`
```python
import sys

class PointD:
    def __init__(self, x, y):
        self.x, self.y = x, y

class PointS:
    __slots__ = ("x", "y")
    def __init__(self, x, y):
        self.x, self.y = x, y

d, s = PointD(1, 2), PointS(1, 2)
print(sys.getsizeof(d) + sys.getsizeof(d.__dict__), sys.getsizeof(s))  # e.g. 344 vs 48 (CPython 3.13)
s.z = 3   # AttributeError: 'PointS' object has no attribute 'z' and no __dict__ ...
```
Each slot is a **descriptor on the class** (Day 002!): `PointS.x` is a `member_descriptor`. Use slots when you create *lots* of small objects. You get less memory, slightly faster access, and typos fail immediately.

**Pitfalls**
- A subclass **without** `__slots__` gets a `__dict__` again. Each class in the chain must declare its *own* new slots (don't repeat the parent's).
- No `__dict__` means no `vars(obj)`, and also **no weak references** unless you add `"__weakref__"` to the slots.
- Class attributes can't be used as defaults for slot names (`x = 0` together with `__slots__ = ("x",)` raises `ValueError`).
- `@dataclass(slots=True)` (3.10+) generates slots for you.

## 2. Reference counting and `weakref.ref`
CPython frees an object as soon as its reference count reaches 0 (the cycle collector `gc` handles reference cycles later). A **weak reference** points to an object without counting toward that total.
```python
import weakref

class Node:
    def __init__(self, name): self.name = name

n = Node("a")
r = weakref.ref(n)
print(r() is n)   # True: call the ref to get the object
del n
print(r())        # None: object is gone, ref is "dead"
```
Always **call once and keep the result** (`obj = r(); if obj is not None: ...`). Calling `r()` twice can race with collection.

Not everything is weak-referenceable. `int`, `str`, `tuple`, `list` and `dict` are not (subclasses of `list`/`dict` are), and neither are slotted classes without `__weakref__`.

Bound methods are a classic trap: `weakref.ref(obj.method)` dies **immediately** because the bound method object is created fresh on each access. Use `weakref.WeakMethod(obj.method)` instead.

## 3. Weak containers & `finalize`
```python
import weakref

class Image:
    def __init__(self, key): self.key = key

cache = weakref.WeakValueDictionary()
img = Image("logo")
cache["logo"] = img
print("logo" in cache)   # True
del img
print("logo" in cache)   # False: entry vanished with the object

class Conn:
    pass

c = Conn()
weakref.finalize(c, print, "closing connection")  # callback must NOT reference c
del c                                             # prints "closing connection"
```
- `WeakValueDictionary`: cache that doesn't keep values alive (interning, identity maps).
- `WeakKeyDictionary`: attach extra data to objects you don't own, without leaking them.
- `WeakSet`: observers/listeners that unsubscribe automatically when garbage-collected.
- `weakref.finalize(obj, func, *args)`: a reliable cleanup hook, better than `__del__` (it runs at most once, also at interpreter exit, and doesn't resurrect objects). **Never** pass a bound method of `obj` or a closure over `obj` as `func`, or it keeps `obj` alive forever.

## Common pitfalls (summary)
- Lifetimes in these examples are deterministic on **CPython** only. Other runtimes (PyPy) collect later, so call `gc.collect()` in checks if needed.
- Iterating a `WeakValueDictionary` while objects die can raise `RuntimeError`. Iterate over `list(d.items())` instead.
- Objects in a reference cycle stay alive until the `gc` runs, and weakrefs to them only die then.
