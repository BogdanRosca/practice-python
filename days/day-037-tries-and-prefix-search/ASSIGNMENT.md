# Assignment 037: an autocomplete trie (~15 min)

Write everything in `solution.py` in this folder. Use only the standard library. Finish with asserts under `if __name__ == "__main__":` and run `python solution.py`.

```python
class Trie:
    def insert(self, word: str, weight: int = 1) -> None: ...
    def __contains__(self, word: object) -> bool: ...
    def __len__(self) -> int: ...
    def has_prefix(self, prefix: str) -> bool: ...
    def starts_with(self, prefix: str) -> Iterator[str]: ...
    def remove(self, word: str) -> None: ...
    def suggest(self, prefix: str, k: int = 3) -> list[str]: ...
```

**Part 1: build & query (~5 min)**
- `insert(word, weight=1)` stores a word with a weight (think "how often it was typed"). Inserting an existing word **adds** to its weight and doesn't change `len`.
- Words are case-insensitive: store and look them up lower-cased. Reject empty or whitespace-only words with `ValueError`.
- `"cat" in trie` is `True` only for whole words. Non-`str` values return `False` instead of raising.
- `has_prefix("ca")` is `True` if any stored word starts with it. `has_prefix("")` is `True` iff the trie isn't empty.

**Part 2: enumerate & remove (~5 min)**
- `starts_with(prefix)` is a **generator** that yields matching words in alphabetical order (the prefix itself included if it's a word). An unknown prefix yields nothing.
- `remove(word)` deletes a word and prunes nodes that no longer lead anywhere. Removing a missing word raises `KeyError`. Removing `"car"` must leave `"cart"` intact, and the other way round.

**Part 3: ranked suggestions (~5 min)**
- `suggest(prefix, k=3)` returns up to `k` words for the prefix, highest weight first, with alphabetical order breaking ties.
- Use `heapq.nsmallest` (or `nlargest`) with a key instead of sorting everything. `k <= 0` returns `[]`.

Checks to put in your asserts:

```python
t = Trie()
for w in ["car", "cart", "cat", "dog", "Do"]:
    t.insert(w)
t.insert("cat", weight=5)
t.insert("cart", weight=2)

assert len(t) == 5 and "do" in t and "DOG" in t
assert "ca" not in t and t.has_prefix("ca") and not t.has_prefix("cow")
assert 42 not in t
assert list(t.starts_with("ca")) == ["car", "cart", "cat"]
assert list(t.starts_with("x")) == []
assert t.suggest("c") == ["cat", "cart", "car"]   # weights 6, 3, 1
assert t.suggest("c", k=1) == ["cat"]
assert t.suggest("d") == ["do", "dog"]            # tie -> alphabetical

t.remove("car")
assert "car" not in t and "cart" in t and len(t) == 4
t.remove("cart")
assert not t.has_prefix("car") and t.has_prefix("ca")   # "cat" still there
# each of these should raise: t.remove("car") -> KeyError, t.insert("  ") -> ValueError
```

**Bonus**
- Add `__iter__` so `list(t)` gives every word in alphabetical order. Reuse `starts_with`, which takes one line.
- Make `starts_with` iterative (an explicit stack) and keep the alphabetical order. Hint: push children in **reverse** sorted order.
- In a comment: for a static list of 100k words that never changes, why might `sorted(words)` + `bisect` beat this trie?
