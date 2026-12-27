# Day 048: Recursion over nested data (~5 min)

An API test fails with `assert {...} == {...}` and 200 lines of JSON. The useful answer is one line: `$.users[1].role: expected 'admin', got 'viewer'`. To produce it, you have to walk data whose depth you don't know in advance. A loop handles one level; recursion handles all of them.

## 1. The shape of the code follows the shape of the data

JSON-like data is a dict, a list, or a leaf (anything else). So the function has three branches:

```python
def count_leaves(data) -> int:
    if isinstance(data, dict):
        return sum(count_leaves(v) for v in data.values())
    if isinstance(data, list):
        return sum(count_leaves(v) for v in data)
    return 1                                  # base case: a leaf

assert count_leaves({"a": 1, "b": [2, {"c": 3}]}) == 3
```

Trust the recursive call to handle the level below, and only think about the current one.

## 2. Carry the path down, yield results up

To report *where* something is, pass the path as an argument. With a generator, `yield from` forwards everything the deeper calls produce:

```python
def find_none(data, path=()):
    """Yield the path of every None."""
    if isinstance(data, dict):
        for key, value in data.items():
            yield from find_none(value, path + (key,))
    elif isinstance(data, list):
        for i, value in enumerate(data):
            yield from find_none(value, path + (i,))
    elif data is None:
        yield path

data = {"id": 7, "tags": ["x", None], "owner": {"email": None}}
assert list(find_none(data)) == [("tags", 1), ("owner", "email")]
```

`path + (key,)` builds a **new** tuple, so sibling branches can't affect each other. The default `()` is safe because tuples are immutable.

## 3. A sentinel for "not there"

`{"a": None}` and `{}` are different, but `.get("a")` returns `None` for both. Use an object that can't appear in real data:

```python
class _Missing:
    def __repr__(self) -> str:
        return "MISSING"

MISSING = _Missing()

assert {"a": None}.get("a", MISSING) is None
assert {}.get("a", MISSING) is MISSING        # compare with `is`
```

The class exists only for the readable `repr`. A bare `object()` works too, but prints as `<object object at 0x...>`.

## Pitfalls
- **Forgetting `yield from`.** Calling `find_none(value, ...)` on its own creates a generator and throws it away. There is no error, just missing results.
- **`True == 1 == 1.0`.** All three compare equal in Python, but `true` and `1` are different in JSON. Compare types as well when it matters.
- **Treating strings as lists.** `"a"[0]` is `"a"`, so recursing into "anything iterable" never ends. Check for `list` explicitly.
- **`zip` on lists of different lengths.** It stops at the shorter one and hides the extra items. Use `itertools.zip_longest(a, b, fillvalue=MISSING)`.
- **A shared mutable path.** With `path.append(key)` and `yield path`, every result is the same list. Use tuples, or yield a copy.
- **Depth.** Python stops at about 1000 nested calls with `RecursionError`. Real JSON rarely gets close; for unbounded input, keep your own stack in a list.
