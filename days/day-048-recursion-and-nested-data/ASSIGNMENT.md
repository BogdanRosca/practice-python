# Assignment 048: a diff for API responses (~15 min)

Write everything in `solution.py` in this folder. Standard library only. Paste the self-check below under `if __name__ == "__main__":` and run `python solution.py`.

You are building a helper that says exactly where two JSON-like values differ. The data contains only dicts with string keys, lists, and leaves (`str`, `int`, `float`, `bool`, `None`).

**Part 1: `format_path(path: tuple[str | int, ...]) -> str` (~4 min)**

- Start with `$`. An `int` becomes `[0]`.
- A `str` becomes `.name` if it is a valid identifier (`str.isidentifier`), otherwise `['content-type']` (use its `repr`).

**Part 2: `diff(expected, actual) -> Iterator[Difference]` (~11 min)**

`Difference` is a `NamedTuple` with `path` (a tuple), `expected` and `actual`. Also define the `MISSING` sentinel from the lesson.

- **Two dicts:** go through the keys of `expected` in order, then the keys that only `actual` has, in order. If a key is absent on one side, that side is `MISSING`.
- **Two lists:** compare index by index. If one is longer, the other side is `MISSING` for the extra items.
- **Anything else:** yield one difference if the types or the values differ. So `1` vs `True` and `1` vs `1.0` are differences, and a dict vs a list is a single difference at that path.
- When one side is `MISSING`, yield one difference for the whole value. Don't go into it.

Hint: `diff` needs a path while it recurses. Add a third parameter, `path=()`.

**Bonus:** add a keyword-only `ignore: Collection[str] = ()` to `diff`. It holds paths such as `"$.users[*].id"`, where `[*]` matches any list index. Skip those paths and everything below them.

**Self-check, paste under `__main__`:**

```python
# Part 1
assert format_path(()) == "$"
assert format_path(("users", 0, "name")) == "$.users[0].name"
assert format_path(("headers", "content-type")) == "$.headers['content-type']"

# Part 2: leaves
assert list(diff(1, 1)) == []
assert list(diff("a", "b")) == [((), "a", "b")]
assert len(list(diff(1, True))) == 1
assert len(list(diff({"n": 1}, {"n": 1.0}))) == 1

# dicts: expected's keys first, then the extra ones
assert list(diff({"a": 1, "b": 2}, {"c": 3, "a": 1})) == [
    (("b",), 2, MISSING),
    (("c",), MISSING, 3),
]
assert list(diff({"a": None}, {})) == [(("a",), None, MISSING)]  # None is not "missing"

# lists
assert list(diff([1, 2], [1, 5, 9])) == [((1,), 2, 5), ((2,), MISSING, 9)]
assert list(diff([[1], [2]], [[1]])) == [((1,), [2], MISSING)]   # one difference, not one per item

# mismatched containers
assert list(diff({"a": {}}, {"a": []})) == [(("a",), {}, [])]

# everything together
expected = {"total": 2, "users": [{"id": 1, "role": "admin"}, {"id": 2, "role": "admin"}]}
actual = {"total": 2, "users": [{"id": 8, "role": "admin"}, {"id": 9, "role": "viewer"}]}
report = [f"{format_path(d.path)}: {d.expected!r} -> {d.actual!r}" for d in diff(expected, actual)]
assert report == [
    "$.users[0].id: 1 -> 8",
    "$.users[1].id: 2 -> 9",
    "$.users[1].role: 'admin' -> 'viewer'",
]
print("all checks passed")

# Bonus: uncomment when you get there
# assert [d.path for d in diff(expected, actual, ignore=["$.users[*].id"])] == [("users", 1, "role")]
# assert list(diff(expected, actual, ignore=["$.users"])) == []
```
