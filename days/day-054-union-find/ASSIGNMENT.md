# Assignment 054: group things that belong together (~15 min)

Write everything in `solution.py` in this folder. Standard library only. Paste the self-check below under `if __name__ == "__main__":` and run `python solution.py`. It should finish in about a second. If it seems stuck, your trees are turning into long chains (lesson, section 3).

**Part 1: `class DisjointSet` (~8 min)**

Items can be anything hashable.

- `add(item)`: adds `item` in a group of its own. Does nothing if it is already there.
- `find(item)`: returns the root of the item's group. Raises `KeyError` if the item was never added. Use a loop, not recursion.
- `union(a, b) -> bool`: merges the two groups, adding `a` or `b` first if they are new. Returns `True` if two groups became one, and `False` if they were already together.
- `count`: a read-only property with the current number of groups.
- `groups() -> list[set]`: all the groups, in any order. Changing the returned sets must not affect the object.

**Part 2: `group_failures(failures: dict[str, list[str]]) -> list[list[str]]` (~7 min)**

Maps each failed test's name to the error signatures found in its log. Two tests belong together if they share a signature, directly or through other tests.

- Return the test names only, without signatures.
- Sort the names inside each group. Put the largest group first, and order groups of equal size by their first name.
- A test with no signatures is a group of its own.
- A test name may happen to be the same text as a signature. That must not link anything.

**Bonus: `cheapest_network(links: list[tuple[str, str, int]]) -> list[tuple[str, str, int]]`**

Each link is `(a, b, cost)`. Choose links so that every name is connected, at the lowest total cost. Return the chosen links, cheapest first. Raise `ValueError` if the links can't connect everyone. An empty list gives `[]`.

Hint: go through the links from cheapest to most expensive. What does `union` returning `False` tell you about a link? (This is Kruskal's algorithm.)

**Self-check, paste under `__main__`:**

```python
# Part 1
ds = DisjointSet()
assert ds.count == 0 and ds.groups() == []
ds.add("a")
ds.add("a")
assert ds.count == 1 and ds.find("a") == "a"

assert ds.union("a", "b") is True
assert ds.union("c", "d") is True
assert ds.count == 2
assert ds.find("a") == ds.find("b") != ds.find("c")
assert ds.union("b", "d") is True
assert ds.union("a", "c") is False      # already together
assert ds.find("a") == ds.find("c") and ds.count == 1

ds.union("x", "x")                      # an item with itself: one new group
ds.add("a")                             # must not pull "a" out of its group
assert ds.count == 2
assert sorted(map(sorted, ds.groups())) == [["a", "b", "c", "d"], ["x"]]
ds.groups()[0].clear()
assert sorted(map(len, ds.groups())) == [1, 4]

try:
    ds.find("nobody")
except KeyError:
    pass
else:
    raise AssertionError("unknown item should raise KeyError")
try:
    ds.count = 5
except AttributeError:
    pass
else:
    raise AssertionError("count should be read-only")

# long chains, built in both directions
n = 20_000
for pairs in (
    [(0, i) for i in range(1, n)],
    [(i, 0) for i in range(1, n)],
    [(i, i + 1) for i in range(n - 1)],
    [(i + 1, i) for i in range(n - 1)],
):
    big = DisjointSet()
    assert all(big.union(a, b) for a, b in pairs)
    assert big.count == 1 and big.find(0) == big.find(n - 1)

# Part 2
assert group_failures({}) == []
failures = {
    "test_search": ["IndexError"],
    "test_login": ["Timeout db-1"],
    "test_pay": ["Timeout db-1", "HTTP 502"],
    "test_about": [],
    "test_cart": ["HTTP 502"],
}
assert group_failures(failures) == [
    ["test_cart", "test_login", "test_pay"],    # login and cart meet through pay
    ["test_about"],
    ["test_search"],
]
assert failures["test_pay"] == ["Timeout db-1", "HTTP 502"]     # input untouched

# a test that has the same name as another test's signature
assert group_failures({"timeout": ["disk full"], "test_a": ["timeout"]}) == [
    ["test_a"],
    ["timeout"],
]
# two empty tests are not "the same"
assert group_failures({"b": [], "a": []}) == [["a"], ["b"]]
print("all checks passed")

# Bonus: uncomment when you get there
# links = [("a", "b", 4), ("b", "c", 1), ("a", "c", 2), ("c", "d", 7), ("b", "d", 9)]
# assert cheapest_network(links) == [("b", "c", 1), ("a", "c", 2), ("c", "d", 7)]
# assert cheapest_network([]) == []
# try:
#     cheapest_network([("a", "b", 1), ("c", "d", 1)])
# except ValueError:
#     pass
# else:
#     raise AssertionError("two separate islands should raise ValueError")
# print("bonus checks passed")
```
