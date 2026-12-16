# Day 037: Tries & prefix search (~5 min)

You have 100k words and want "everything starting with `pre`", fast, on every keystroke. A sorted list plus `bisect` works. A **trie** (prefix tree) is the structure built for the job. Each edge is one character, so all words that share a prefix share a path, and finding the prefix costs `O(len(prefix))` no matter how many words you store.

```
root
 └─ c
     └─ a ── r*  ── t*        * = a word ends here
         └── t*                words: car, cart, cat
```

## A node is just a dict plus a flag

```python
from dataclasses import dataclass, field

@dataclass
class Node:
    children: dict[str, "Node"] = field(default_factory=dict)
    terminal: bool = False          # does a word end exactly here?

class Trie:
    def __init__(self) -> None:
        self._root = Node()

    def insert(self, word: str) -> None:
        node = self._root
        for ch in word:
            node = node.children.setdefault(ch, Node())   # walk, creating as needed
        node.terminal = True

    def _find(self, prefix: str) -> Node | None:
        node = self._root
        for ch in prefix:
            node = node.children.get(ch)
            if node is None:
                return None
        return node

    def __contains__(self, word: str) -> bool:           # enables `"cat" in trie`
        node = self._find(word)
        return node is not None and node.terminal
```

`_find` does the walking for every query. Membership, "is this a prefix?" and enumeration are all `_find` plus a little extra.

## Enumerate with a generator

Return words lazily. An autocomplete box that shows 5 results shouldn't build a list of 10,000.

```python
from collections.abc import Iterator

def _walk(node: Node, path: str) -> Iterator[str]:
    if node.terminal:
        yield path
    for ch in sorted(node.children):        # sorted -> alphabetical output
        yield from _walk(node.children[ch], path + ch)

def starts_with(self, prefix: str) -> Iterator[str]:
    node = self._find(prefix)
    if node is not None:
        yield from _walk(node, prefix)

# first five, without visiting the rest of the subtree:
from itertools import islice
list(islice(trie.starts_with("ca"), 5))
```

Because this is pre-order (yield the node before its children) with sorted children, results come out in **lexicographic order**. `"car"` comes before `"cart"` comes before `"cat"`.

## Deleting: unmark, then prune

Removing `"cart"` means clearing `terminal` and then deleting nodes that no longer lead to any word. Don't delete `"car"` along the way. The recursive form reads well: recurse down, and on the way back up ask each child "are you now empty and non-terminal?"

```python
def _delete(node: Node, word: str, i: int) -> bool:
    """Return True if `node` can be pruned by its parent."""
    if i == len(word):
        node.terminal = False
    else:
        child = node.children[word[i]]
        if _delete(child, word, i + 1):
            del node.children[word[i]]
    return not node.terminal and not node.children
```

## Pitfalls
- **The empty string.** `insert("")` marks the root as terminal. Decide whether that's allowed and make `len`, `in` and enumeration agree with each other.
- **Prefix vs word.** `"ca"` can be a valid prefix without being a word. `_find` returning a node does **not** mean the word is present. Check `terminal`.
- **Double inserts.** If you keep a size counter, only increment it when `terminal` flips from `False` to `True`.
- **Recursion depth.** Recursion is fine for words (depth = word length). For pathological keys (100k-char strings) use an explicit stack.
- **Unsorted dicts.** Dicts keep insertion order, not alphabetical order. Sort the children if callers expect sorted output.
- **Memory.** One dict per node is heavy. For static word lists, a sorted list + `bisect` often wins, and it's worth knowing both.
