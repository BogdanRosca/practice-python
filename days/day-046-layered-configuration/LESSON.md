# Day 046: Layered configuration (~5 min)

Most tools read settings from several places: defaults in the code, a config file, and environment variables that CI can change without editing anything. pytest, pip and Docker Compose all do this. The idea is simple, but three details cause most of the bugs: precedence, nested merging and types.

## 1. Pick one order and keep it

The usual order, weakest to strongest, is **defaults < file < environment**. The more specific to this one run a source is, the later it applies.

Python reads TOML out of the box (3.11+), and the values arrive with real types:

```python
import tomllib

text = """
[server]
port = 9000
debug = true
"""
assert tomllib.loads(text) == {"server": {"port": 9000, "debug": True}}
```

For a file, open it in binary mode: `with open("app.toml", "rb") as f: tomllib.load(f)`. The module only reads TOML; it can't write it.

## 2. Nested settings need a recursive merge

`|` and `dict.update` replace whole values, so a nested table loses its other keys:

```python
defaults = {"server": {"host": "localhost", "port": 8000}}
override = {"server": {"port": 9000}}

print(defaults | override)     # {'server': {'port': 9000}}   host is gone!
```

`collections.ChainMap(override, defaults)` looks up keys layer by layer without copying, which is great for flat settings. It has the same limit, though: `["server"]` returns the first table it finds.

To merge properly, go key by key. When **both** sides hold a dict, merge those two dicts the same way. Otherwise the override wins.

## 3. Environment variables are always strings

They are also flat. A common convention is a prefix plus a double underscore for nesting: `APP_SERVER__PORT=9000` means `server.port`. The single underscore stays available for names such as `max_retries`.

The type has to come from somewhere, and the default value is a handy source. Booleans need special care:

```python
print(int("9000"))       # 9000
print(bool("false"))     # True, because any non-empty string is truthy
```

So parse booleans explicitly, from a list of accepted words, and reject everything else.

## 4. Take the environment as an argument

```python
from collections.abc import Mapping

def is_ci(environ: Mapping[str, str]) -> bool:
    return environ.get("CI") == "true"

assert is_ci({"CI": "true"})        # a plain dict is enough to try it out
```

In production, pass `os.environ`. Nothing needs patching to test it, and the signature shows where the data comes from.

## Pitfalls
- **Changing the defaults by accident.** `merged = dict(defaults)` is a shallow copy, so `merged["server"]["port"] = 9000` also edits `defaults`.
- **`value = env_value or default`.** This throws away valid settings such as `0`, `False` and `""`. Check whether the key is present instead.
- **Silently ignoring typos.** If `APP_SERVER__PROT=9000` does nothing, someone loses an hour. Raise an error that names the variable.
- **`isinstance(True, int)` is `True`.** When you choose a parser by type, check `bool` before `int`.
- **Reading `os.environ` at import time.** The value is fixed before your tests or `main()` can change it.
- **Putting secrets in error messages.** Name the variable; think twice before printing its value.
