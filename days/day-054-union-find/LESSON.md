# Day 054: Union-find (~5 min)

You have a pile of things and a stream of facts like "A goes with B". You want to know which things end up in the same group. Examples: duplicate customer records that share an email, test failures with the same cause, servers that can reach each other.

The links are **transitive**: if A goes with B, and B goes with C, then A goes with C, even though nobody said so. **Union-find** (also called a *disjoint set*) handles this with one dictionary and two small operations.

## 1. Why the obvious approach is slow

You could store a group label for every item:

```python
label = {"a": 1, "b": 1, "c": 2, "d": 2}

def merge(x, y):
    old, new = label[x], label[y]
    for item in label:              # looks at every item, on every merge
        if label[item] == old:
            label[item] = new

merge("a", "c")
assert len(set(label.values())) == 1
```

It works, but each merge scans everything. With n items and n merges, that is O(n²).

## 2. Point to a parent instead

Give each item a **parent**. An item that is its own parent is a **root**, and the root stands for the whole group. Two items are in the same group when they lead to the same root.

```python
parent = {x: x for x in "abcd"}     # everyone starts alone

def find(x):
    while parent[x] != x:           # walk up to the root
        x = parent[x]
    return x

def union(x, y):
    parent[find(x)] = find(y)       # link root to root

union("a", "b")
union("c", "d")
assert find("a") != find("c")
union("a", "c")
assert find("b") == find("d")       # never linked directly
```

A merge now changes one entry. Note that `union` links the two **roots**, not `x` and `y` themselves.

## 3. Keep the trees flat

Unlucky merges can build one long chain, and then `find` is slow again. Two small fixes prevent that:

- **Union by size**: hang the smaller group under the larger one. Depth then never exceeds about log₂(n).
- **Path compression**: while walking up, move items closer to the root, so the next walk is shorter.

The simplest form of compression skips one level at each step:

```python
parent = {1: 2, 2: 3, 3: 4, 4: 5, 5: 5}     # a chain

def find(x):
    while parent[x] != x:
        parent[x] = parent[parent[x]]       # point to the grandparent
        x = parent[x]
    return x

assert find(1) == 5
assert parent == {1: 3, 2: 3, 3: 5, 4: 5, 5: 5}     # already flatter
```

With both fixes, each operation takes practically constant time, even with millions of items.

## 4. When to use something else

| Need | Use |
|------|-----|
| Groups, while links keep arriving | union-find |
| Groups, once, from a complete set of links | union-find or BFS/DFS |
| The actual path from A to B | BFS: union-find only knows *whether* they connect |
| Removing links | rebuild: union-find can't undo a merge |

## Pitfalls

- **Linking items instead of roots.** `parent[x] = y` pulls `x` out of its group and leaves the others behind.
- **Comparing parents.** `parent[a] == parent[b]` can be `False` for two items in the same group. Compare `find(a) == find(b)`.
- **Recursive `find`.** It's shorter, but a long chain hits Python's recursion limit (1,000 by default). Use a loop.
- **Relying on which item is the root.** It depends on the order of merges. Don't show it to callers as if it meant something.
- **Mixing two kinds of things in one structure.** If a user is called `"admin"` and a team is also called `"admin"`, a plain dict treats them as one item.
