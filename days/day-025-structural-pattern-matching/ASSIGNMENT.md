# Assignment 025: A tiny command parser and event router (~15 min)

Write everything in `solution.py` in this folder using `match` / `case`. No `if/elif` chains for the dispatch itself; guards are fine. Finish with asserts under `if __name__ == "__main__":` and run `python solution.py`.

**Part 1: `parse_command(text: str) -> tuple` (~7 min)**

Match on `text.split()` and return:

| Input | Return |
|-------|--------|
| `"go north"` (direction is one of north/south/east/west) | `("move", "north")` |
| `"go up"` (any other direction) | `("error", "bad direction: up")` |
| `"go"` | `("error", "go where?")` |
| `"take sword shield"` (1 or more items) | `("take", ["sword", "shield"])` |
| `"take"` | `("error", "take what?")` |
| `"walk 3"` (count is digits, 1–9) | `("walk", 3)` (an `int`) |
| `"quit"`, `"exit"` or `"q"` | `("quit",)` |
| `""` or only spaces | `("noop",)` |
| anything else | `("error", "unknown command: <original text stripped>")` |

Asserts to include (at least): every row above, plus `"walk 0"`, `"walk ten"` and `"walk 3 4"` all giving the unknown-command error.

**Part 2: `route(event) -> str` (~8 min)**

Define `@dataclass class Point: x: int; y: int`. `route` receives JSON-like dicts **or** a `Point`:

| Input | Return |
|-------|--------|
| `{"type": "click", "pos": [x, y]}` (list or tuple of 2 ints) | `"click x,y"` |
| `{"type": "key", "key": "esc"}` or `"q"` | `"close"` |
| `{"type": "key", "key": k}` (any other `str`) | `"key k"` |
| `{"type": "resize", "w": w, "h": h}` (both ints > 0) | `"resize wxh"` |
| `Point(0, 0)` | `"origin"` |
| `Point(x, y)` with `x == y` | `"diagonal x"` |
| `Point` otherwise | `"point x,y"` |
| anything else | raise `ValueError(f"unroutable: {event!r}")` |

Asserts to include (at least): one per row; a click with extra keys (`{"type": "click", "pos": (1, 2), "button": "left"}`) still routes; `{"type": "click", "pos": "12"}` raises `ValueError` (a string is not a sequence pattern!); `{"type": "resize", "w": 0, "h": 5}` raises.

**Bonus:**
- Add a module-level `class Dir(Enum)` with `NORTH = "north"` and so on, and make Part 1 return `("move", Dir.NORTH)`, matching against `Dir.*` values (dotted names, not bare captures).
- `{"type": "batch", "events": [first, *rest]}` routes every event and joins the results with `"; "`. An empty batch raises.
