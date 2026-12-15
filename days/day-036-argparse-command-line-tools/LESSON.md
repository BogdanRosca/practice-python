# Day 036: Command-line tools with `argparse` (~5 min)

Most scripts start life as `sys.argv[1]` and a few `if`s. `argparse` gives you parsing, validation, `--help` and sensible error messages for free. Build it in a way you can call from code too, not just from a shell.

## The testable shape: `main(argv) -> int`

```python
import argparse
import sys

def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="greet", description="Say hello.")
    p.add_argument("name")                                  # positional, required
    p.add_argument("-n", "--times", type=int, default=1)    # option with conversion
    p.add_argument("--shout", action="store_true")          # flag: False unless given
    return p

def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)   # argv=None means "use sys.argv[1:]"
    msg = f"Hello, {args.name}!"
    for _ in range(args.times):
        print(msg.upper() if args.shout else msg)
    return 0

if __name__ == "__main__":
    sys.exit(main())
```

`main(["Ana", "-n", "2", "--shout"])` runs without a shell. The return value is the **exit code**: `0` means success, anything else means failure. Shells and CI read it.

## The building blocks

| Want | Write |
|---|---|
| required positional | `add_argument("path")` |
| optional with default | `add_argument("--limit", type=int, default=10)` |
| boolean flag | `action="store_true"` |
| fixed set of values | `choices=["json", "csv"]` |
| one or more values | `nargs="+"` (`"*"` = zero or more, `"?"` = optional single) |
| repeatable option | `action="append"` → list, or `action="count"` for `-vvv` |
| custom validation | `type=my_func`; raise `argparse.ArgumentTypeError` inside it |
| either/or options | `p.add_mutually_exclusive_group()` |

`--dry-run` becomes `args.dry_run` (dashes turn into underscores). Use `dest=` to rename it.

```python
def positive_int(text: str) -> int:
    value = int(text)                       # ValueError is also reported nicely
    if value <= 0:
        raise argparse.ArgumentTypeError(f"must be > 0, got {value}")
    return value

p.add_argument("--workers", type=positive_int, default=4)
```

## Subcommands (`git commit`, `docker run` style)

```python
p = argparse.ArgumentParser(prog="todo")
sub = p.add_subparsers(dest="command", required=True)

add = sub.add_parser("add", help="add an item")
add.add_argument("text")
add.set_defaults(func=cmd_add)               # attach a handler to this subcommand

ls = sub.add_parser("list")
ls.add_argument("--done", action="store_true")
ls.set_defaults(func=cmd_list)

args = p.parse_args(argv)
return args.func(args)                       # dispatch without an if/elif chain
```

## Errors and `SystemExit`

When parsing fails, or the user passes `--help`, argparse prints a message and calls `sys.exit(2)` (or `0` for help). That raises **`SystemExit`**, which is an exception, not a hard stop. In code that calls `main(...)` directly, catch it:

```python
try:
    main(["--times", "abc"])
except SystemExit as e:
    assert e.code == 2
```

For errors you find **after** parsing (file missing, bad combination), use `parser.error("message")` to get the same usage + exit-2 behaviour. Or return your own non-zero code and print the problem to `sys.stderr`.

## Pitfalls
- Calling `parse_args()` with no arguments inside `main(argv)`. It silently reads the real `sys.argv`, so your calls from code ignore their input.
- `type=bool`: `bool("False")` is `True`. Use `store_true` / `store_false` (or `argparse.BooleanOptionalAction` for `--x/--no-x`).
- Mutable `default=[]` with `action="append"`: appends go into the default list. Use `default=None` and handle `None`.
- Printing errors to stdout. Normal output goes to stdout and diagnostics go to stderr, so pipes like `tool | jq` keep working.
- Forgetting `required=True` on subparsers. Without it, running with no subcommand leaves `args.command` as `None` and you hit an `AttributeError` later.
