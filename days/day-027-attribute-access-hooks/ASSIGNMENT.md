# Assignment 027: Proxies and a dot-access config (~15 min)

Write everything in `solution.py` in this folder. Finish with asserts under `if __name__ == "__main__":` and run `python solution.py`.

**Part 1: `ReadOnlyProxy` (~7 min)**

```python
class ReadOnlyProxy:
    def __init__(self, target: object) -> None: ...
```

1. Reading any **public** attribute is delegated to `target` via `__getattr__`, and methods work: `ReadOnlyProxy([1, 2]).count(1) == 1`.
2. Names starting with `_` that aren't found on the proxy raise `AttributeError` (no peeking at the target's private state).
3. Every delegated name is recorded, in order, in a list `proxy.accessed` (a real attribute of the proxy, not delegated).
4. `proxy.x = 1` and `del proxy.x` raise `AttributeError` with the message `"ReadOnlyProxy is read-only"`, for **any** name, including `accessed`.
5. `len(proxy)` and `iter(proxy)` work by delegating explicitly (the lesson explains why `__getattr__` isn't enough), and `repr(proxy)` is `f"ReadOnlyProxy({target!r})"`.

Asserts to include (at least): `p.count(1)` delegates, `p.accessed == ["count"]` after that call, setting and deleting raise with the exact message, `hasattr(p, "_secret")` is `False` for a target that has `_secret`, `len(p)` and `list(p)` work, and `repr` matches.

**Part 2: `Config`, a dict with dot access (~8 min)**

```python
class Config:
    def __init__(self, data: dict | None = None, *, frozen: bool = False) -> None: ...
```

1. `cfg.key` returns `data["key"]`. Nested dicts come back wrapped as `Config` (same `frozen` flag), so `Config({"db": {"host": "x"}}).db.host == "x"`.
2. A missing key raises `AttributeError` naming the key, so `getattr(cfg, "nope", 42) == 42` and `hasattr` work.
3. `cfg.key = value` stores into the data, and `del cfg.key` removes it (`AttributeError` if missing). If `frozen=True`, both raise `AttributeError`.
4. `cfg.to_dict()` returns a plain dict copy (`cfg.to_dict() is not` the original).
5. A `Config` created with `Config.__new__(Config)` (no `__init__`, as `copy`/`pickle` do) must raise `AttributeError`, **not** `RecursionError`, on `cfg.anything`. Then check `copy.copy(cfg)` works on a normal one.
6. `dir(cfg)` includes the data keys.

Asserts to include (at least): nested access, `getattr` default, set and delete round-trip, frozen rejects both, the `__new__` case, `copy.copy`, and `"host" in dir(cfg.db)`.

**Bonus:**
- Store data keys and internal state so that a key named like a method (`{"to_dict": 1}`) doesn't break anything. Decide what `cfg.to_dict` should return and assert it.
- Write `TracedProxy` with `__getattribute__` (not `__getattr__`) that counts **every** read, including the proxy's own attributes, without recursing.
