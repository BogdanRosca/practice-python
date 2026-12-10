# Assignment 031: A pluggable `render()` for test reports (~15 min)

Write everything in `solution.py` in this folder. Finish with asserts under `if __name__ == "__main__":` and run `python solution.py`.

You're building the helper that turns values into short, readable strings for failure messages in a test report. Copy your Day 002 `Money` into the file.

**Part 1: scalars (~5 min)**

Write `render(value) -> str` with `@functools.singledispatch`:
1. The fallback raises `TypeError` with the type name in the message.
2. `int` → digits with thousands separators: `render(1234567) == "1,234,567"`.
3. `bool` → `"yes"` / `"no"`. (Check that `render(True)` isn't `"1"`.)
4. `float` → 2 decimals; `Decimal` → `str(value)` unchanged (`render(Decimal("0.10")) == "0.10"`). Register **one** function for `float` and one for `Decimal`. Don't put an `isinstance` inside.
5. `str` → in double quotes: `render("ok") == '"ok"'`.
6. `None` → `"—"` (hint: what is `type(None)`?).

**Part 2: containers via ABCs (~5 min)**

1. Any `collections.abc.Mapping` → `{k: v}`, with keys and values rendered recursively and keys in sorted order:
   `render({"b": 2, "a": True}) == '{"a": yes, "b": 2}'`
2. Any `collections.abc.Sequence` → `[a, b]`, rendered recursively. Make sure `str` still goes to the Part 1 rule, not this one.
3. `set` / `frozenset` → `{a, b}` with the **rendered** elements sorted, so the output is deterministic. Use a single union registration (`set | frozenset`).
4. It must work for types you never named: `MappingProxyType`, `OrderedDict`, `range`, `tuple`.

**Part 3: extend from outside + asserts (~5 min)**

1. **Below** the `Money` class (as if it lived in another module), register `Money` → `str(money)`, e.g. `"19.99 EUR"`.
2. Asserts, at least:
```python
assert render(1234567) == "1,234,567"
assert render(True) == "yes" and render(0) == "0"
assert render(None) == "—"
assert render([1, "a", None]) == '[1, "a", —]'
assert render({"total": Money(1999, "eur"), "ok": False}) == '{"ok": no, "total": 19.99 EUR}'
assert render(frozenset({3, 1, 2})) == "{1, 2, 3}"
assert render(range(3)) == "[0, 1, 2]"
assert render.dispatch(bool) is not render.dispatch(int)
```
plus: `render(object())` raises `TypeError` that mentions `object`, and a nested `{"x": [object()]}` raises it too (the error must not be swallowed or turned into text).

**Bonus:**
- Add a `Reporter` class with a `currency_style` setting (`"code"` → `19.99 EUR`, `"symbol"` → `€19.99`), whose `render` method uses `@singledispatchmethod` and falls back to the module-level `render` for everything except `Money`. How do you keep the recursive container rules from losing the setting?
- Print `render.registry.keys()`. Why is `object` there even though you never registered it?
