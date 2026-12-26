# Assignment 047: pytest's `-m` filter (~15 min)

Write everything in `solution.py` in this folder. Standard library only, and no `eval`. Paste the self-check below under `if __name__ == "__main__":` and run `python solution.py`.

You are building the engine behind `pytest -m "smoke and not (slow or flaky)"`. `not` binds tightest, then `and`, then `or`.

**Part 1: `tokenize(text: str) -> list[Token]` (~4 min)**

`Token` is a `NamedTuple` with `kind`, `text` and `pos`.

- Kinds: `AND`, `OR`, `NOT`, `LPAREN`, `RPAREN`, `NAME`, and a final `END` with empty text at `len(text)`.
- A name is a letter or underscore, then letters, digits or underscores. Keywords are lower-case only.
- Skip whitespace. For any other character, raise `ValueError` ending in `position N`.

**Part 2: `parse(text: str) -> Node` (~8 min)**

Return a tree: a name is a plain `str`, and operators are `("not", x)`, `("and", left, right)` and `("or", left, right)`.

- `a and b and c` groups from the left: `("and", ("and", "a", "b"), "c")`.
- Bad input raises `ValueError` ending in `position N`, where N is the start of the first token that doesn't fit. If the text ends too early, that is `len(text)`.

Hint: write the three or four grammar rules down first, loosest first. Unlike `and` and `or`, `not` comes *before* its operand, so its rule can call itself safely.

**Part 3: `select(tests: Mapping[str, set[str]], expression: str) -> list[str]` (~3 min)**

Return the names of the tests whose tags match, in their original order. Parse the expression once, not once per test. A small recursive `evaluate(node, tags) -> bool` does the rest.

**Bonus:** write `to_text(node) -> str`, which turns a tree back into an expression with as few parentheses as possible. For every tree that `parse` returns, `parse(to_text(node)) == node` should hold. Watch out for `a and (b and c)`.

**Self-check, paste under `__main__`:**

```python
def error_from(func, *args) -> str:
    try:
        func(*args)
    except ValueError as err:
        return str(err)
    raise AssertionError(f"expected ValueError for {args}")

# Part 1
assert tokenize("smoke and (api)") == [
    ("NAME", "smoke", 0), ("AND", "and", 6), ("LPAREN", "(", 10),
    ("NAME", "api", 11), ("RPAREN", ")", 14), ("END", "", 15),
]
assert [t.kind for t in tokenize("android or nothing")] == ["NAME", "OR", "NAME", "END"]
assert [t.kind for t in tokenize("not(a)or b")] == ["NOT", "LPAREN", "NAME", "RPAREN", "OR", "NAME", "END"]
assert tokenize("  ") == [("END", "", 2)]
assert "position 6" in error_from(tokenize, "smoke & slow")

# Part 2
assert parse("smoke") == "smoke"
assert parse("a or b and c") == ("or", "a", ("and", "b", "c"))
assert parse("(a or b) and c") == ("and", ("or", "a", "b"), "c")
assert parse("a and b and c") == ("and", ("and", "a", "b"), "c")
assert parse("not a and b") == ("and", ("not", "a"), "b")
assert parse("not not a") == ("not", ("not", "a"))
assert parse("((a))") == "a"
for text, pos in [
    ("", 0),
    ("and a", 0),
    ("smoke and", 9),       # ends too early
    ("(smoke or api", 13),  # never closed
    ("smoke slow", 6),      # leftover input
    ("a )", 2),
    ("a or ()", 6),
]:
    assert error_from(parse, text).endswith(f"position {pos}"), text

# Part 3
tests = {
    "test_login": {"smoke", "api"},
    "test_report": {"smoke", "slow"},
    "test_upload": {"api", "flaky"},
    "test_misc": set(),
}
assert select(tests, "smoke and not (slow or flaky)") == ["test_login"]
assert select(tests, "smoke or api") == ["test_login", "test_report", "test_upload"]
assert select(tests, "not smoke") == ["test_upload", "test_misc"]
assert select(tests, "unknown") == []
assert "position 5" in error_from(select, {}, "smoke)")  # a bad filter fails even with no tests
print("all checks passed")
```
