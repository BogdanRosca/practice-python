# Assignment 038: aliasing bugs, copy protocols & deep freezing (~15 min)

Write everything in `solution.py` in this folder. Use only the standard library. Finish with asserts under `if __name__ == "__main__":` and run `python solution.py`.

**Part 1: fix two classic aliasing bugs (~3 min)**

Copy these into `solution.py`, then fix them without changing their signatures (beyond the default value):

```python
def add_tag(tag: str, tags: list[str] = []) -> list[str]:
    tags.append(tag)
    return tags

def make_grid(rows: int, cols: int, fill=0) -> list[list]:
    return [[fill] * cols] * rows
```

**Part 2: a `Playlist` with its own copy semantics (~8 min)**

`Player` is given. It holds a `threading.Lock`, which can't be deep-copied (try `copy.deepcopy(threading.Lock())`).

```python
import threading

class Player:
    def __init__(self) -> None:
        self.lock = threading.Lock()
        self.played: list[str] = []
```

```python
class Playlist:
    def __init__(self, name: str, titles: Iterable[str] = (), *, player: Player | None = None) -> None: ...
    @property
    def titles(self) -> tuple[str, ...]: ...
    def add(self, title: str) -> None: ...
    def play(self, title: str) -> None: ...
    def plays(self, title: str) -> int: ...
    def __copy__(self) -> "Playlist": ...
    def __deepcopy__(self, memo: dict) -> "Playlist": ...
```

- Store each track internally as a small mutable dict `{"title": ..., "plays": 0}` in a list. If no `player` is passed, create one.
- `titles` returns a **tuple**, so callers can't mutate your internal list through it.
- `play(title)` takes the player's lock, increments that track's `plays` and appends the title to `player.played`. An unknown title raises `KeyError`.
- `copy.copy(p)`: the copy gets its **own track list** (adding to it doesn't touch the original), but the track dicts and the player are **shared**. The default shallow copy would share the list too, so implement `__copy__`.
- `copy.deepcopy(p)`: tracks are **fully independent**, but the player is **shared** (same object). The default would crash on the lock. Implement `__deepcopy__` and register the new object in `memo` before copying the rest.

**Part 3: `freeze(obj)` (~4 min)**

Return a read-only version of nested data. Convert recursively:
- `dict` → `types.MappingProxyType` over a **new** dict whose values are frozen. The proxy is a live view, so wrapping the original dict leaks later changes.
- `list` / `tuple` → `tuple` of frozen items
- `set` → `frozenset`
- anything else → returned unchanged

Checks to put in your asserts:

```python
import copy

# Part 1
assert add_tag("a") == ["a"] and add_tag("b") == ["b"]
mine = ["x"]
assert add_tag("y", mine) is mine and mine == ["x", "y"]
g = make_grid(2, 3)
g[0][0] = 9
assert g == [[9, 0, 0], [0, 0, 0]]

# Part 2
src = ["intro", "song"]
p = Playlist("mix", src)
src.append("ghost")
assert p.titles == ("intro", "song")
p.play("song")

shallow = copy.copy(p)
shallow.add("outro")
assert p.titles == ("intro", "song") and shallow.titles == ("intro", "song", "outro")
shallow.play("song")
assert p.plays("song") == 2              # track dicts are shared
assert shallow.player is p.player

deep = copy.deepcopy(p)
deep.play("intro")
assert p.plays("intro") == 0 and deep.plays("intro") == 1
assert deep.player is p.player and p.player.played == ["song", "song", "intro"]

both = copy.deepcopy([p, p])              # memo keeps the aliasing
assert both[0] is both[1] and both[0] is not p
try:
    p.play("nope")
    raise AssertionError("expected KeyError")
except KeyError:
    pass

# Part 3
cfg = {"hosts": ["a", "b"], "ports": {80, 443}, "db": {"user": "admin"}}
frozen = freeze(cfg)
cfg["db"]["user"] = "root"
cfg["hosts"].append("c")
assert frozen["db"]["user"] == "admin" and frozen["hosts"] == ("a", "b")
assert frozen["ports"] == frozenset({80, 443})
for target in (frozen, frozen["db"]):
    try:
        target["x"] = 1
        raise AssertionError("expected TypeError")
    except TypeError:
        pass
assert freeze(42) == 42 and freeze("s") == "s"
```

**Bonus**
- Turn `Playlist` into a `@dataclass` and use `copy.replace(p, name="new")` (Python 3.13+). Is the result a shallow or a deep copy?
- In a comment, explain why `t = ([1],); t[0] += [2]` raises `TypeError` **and** still leaves `t == ([1, 2],)`.
- Make `freeze` return something **hashable** for dicts too (hint: `frozenset(d.items())` loses something. What?).
