# Assignment 036: a tiny `notes` CLI (~15 min)

Write everything in `solution.py` in this folder. Use only the standard library. The notes live **in memory**: a module-level `list[dict]` that `main` gets passed, so there are no files to clean up. Finish with asserts under `if __name__ == "__main__":` and run `python solution.py`.

```python
def build_parser() -> argparse.ArgumentParser: ...
def main(argv: list[str], store: list[dict]) -> int: ...
```

A note is `{"id": int, "text": str, "tags": list[str], "priority": str}`. IDs start at 1; a new note gets the highest existing id + 1.

**Part 1: `add` (~5 min)**

`notes add TEXT [--tag TAG]... [--priority {low,normal,high}]`

- `--tag` can be repeated (`--tag work --tag urgent`). With no tags the note gets `[]`.
- `--priority` defaults to `normal`. Any other value is a parse error (exit code 2).
- Empty or whitespace-only `TEXT` is rejected with exit code 2 and a usage-style message. Use a custom `type=` function that raises `argparse.ArgumentTypeError`.
- Prints `added #<id>` and returns `0`.

**Part 2: `list` (~5 min)**

`notes list [--tag TAG] [--limit N] [--format {text,json}]`

- Filters by tag if given. `--limit` must be a positive int (reuse the `type=` idea); default is no limit.
- `text` format prints one line per note: `#1 [high] buy milk (home, urgent)`. Leave out the parentheses when there are no tags.
- `json` prints the matching notes as a JSON list.
- Returns `0`, even when nothing matches.

**Part 3: `done` + wiring (~5 min)**

`notes done ID`: removes the note and prints `done #<id>`. If there's no such note, print `no note #<id>` to **stderr** and return `1` (a runtime error, not a parse error).

- Use subparsers with `required=True` and dispatch with `set_defaults(func=...)`, with no `if/elif` on the command name.
- `notes` with no subcommand → exit code 2.

Checks to put in your asserts (catch `SystemExit` for the parse errors):

```python
store = []
assert main(["add", "buy milk", "--tag", "home", "--tag", "urgent", "--priority", "high"], store) == 0
assert main(["add", "write report"], store) == 0
assert store[1] == {"id": 2, "text": "write report", "tags": [], "priority": "normal"}
assert main(["list", "--tag", "home"], store) == 0       # prints: #1 [high] buy milk (home, urgent)
assert main(["done", "1"], store) == 0
assert main(["done", "1"], store) == 1                   # already gone
# each of these should raise SystemExit with code 2:
#   ["add", "   "]   ["add", "x", "--priority", "asap"]   ["list", "--limit", "0"]   []
```

Tip: use `contextlib.redirect_stdout(io.StringIO())` to check what got printed.

**Bonus**
- Add a global `-v/--verbose` flag (`action="count"`) before the subcommand, and log the parsed namespace to stderr when it's `>= 1`.
- Make `--limit` and `--format json` work together, and make the JSON output stable (`sort_keys=True`).
- In one sentence in a comment: why does `main` take `argv` and `store` as parameters instead of reading `sys.argv` and a global?
