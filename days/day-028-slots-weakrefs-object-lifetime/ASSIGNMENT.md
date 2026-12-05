# Assignment 028: A slotted vector and a self-cleaning event bus (~15 min)

Write everything in `solution.py` in this folder. Finish with asserts under `if __name__ == "__main__":` and run `python solution.py` (CPython).

**Part 1: `Vec2` with `__slots__` (~5 min)**

```python
class Vec2:
    __slots__ = ...
    def __init__(self, x: float, y: float) -> None: ...
```

1. Only `x` and `y` can be set: `v.z = 1` raises `AttributeError`, and `Vec2` instances have no `__dict__`.
2. Instances **are** weak-referenceable (`weakref.ref(v)` works).
3. `__repr__` is `Vec2(x=1, y=2)`, and `__eq__` compares to other `Vec2`s (return `NotImplemented` otherwise).
4. Subclass `Vec3(Vec2)` adds `z` and must **also** have no `__dict__`. Don't redeclare `x`/`y`.

Asserts to include (at least): the `AttributeError` on `v.z`, `not hasattr(v, "__dict__")` for both classes, `weakref.ref(v)() is v`, `Vec3(1, 2, 3).z == 3`, and `Vec2(1, 2) == Vec2(1, 2)`.

**Part 2: `EventBus` that doesn't leak subscribers (~10 min)**

```python
class EventBus:
    def subscribe(self, event: str, callback: Callable[..., object]) -> None: ...
    def publish(self, event: str, *args: object) -> int: ...   # returns number of callbacks called
    def subscriber_count(self, event: str) -> int: ...
```

1. The bus holds subscribers **weakly**. When a subscriber object is deleted, it's no longer called and isn't counted. Nobody needs to unsubscribe.
2. `callback` can be a **bound method** (`bus.subscribe("save", listener.on_save)`). This is the main trap: use `weakref.WeakMethod` for bound methods and `weakref.ref` for plain functions.
3. `publish` calls the live callbacks in subscription order with `*args` and returns how many it called. Dead references are pruned during publish.
4. `subscriber_count(event)` counts only live callbacks (`0` for an unknown event).
5. Subscribing the same bound method twice registers it only once. (Hint: two `WeakMethod`s for the same method compare equal while alive.)

Asserts to include (at least): a `Listener` class whose `on_save(self, name)` appends to a list; publishing reaches it; after `del listener`, `publish` returns `0` and `subscriber_count` is `0`; a plain module-level function works as a callback; and the double subscribe counts once.

**Bonus:**
- Defining `__eq__` sets `__hash__` to `None`. Add a `__hash__` back to `Vec2` and show that `Vec2` works as a key in a `weakref.WeakKeyDictionary` (to attach a label to a vector without keeping it alive).
- Use `weakref.finalize` to print `"listener collected"` when a listener dies, and assert the finalizer's `.alive` is `False` afterwards.
