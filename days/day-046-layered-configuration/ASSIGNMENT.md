# Assignment 046: a config loader (~15 min)

Write everything in `solution.py` in this folder. Standard library only. Paste the self-check below under `if __name__ == "__main__":` and run `python solution.py`.

**Part 1: `deep_merge(base: dict, override: dict) -> dict` (~5 min)**

Return a new dict with `override` applied on top of `base`.

1. When both sides have a dict under the same key, merge those dicts, at any depth.
2. Otherwise the value from `override` wins, including `0`, `False`, `""` and `[]`. Lists are replaced, not joined.
3. Don't modify either input. Changing the result later must not change the inputs either, not even inside a nested dict or list.

**Part 2: `env_overrides(environ: Mapping[str, str], defaults: dict, prefix: str = "APP_") -> dict` (~7 min)**

Turn environment variables into a nested dict: `{"APP_SERVER__PORT": "9000"}` becomes `{"server": {"port": 9000}}`.

- Ignore variables that don't start with `prefix`. Remove the prefix, lower-case the rest, and split it on `__`.
- Convert each value to the type of the matching default: `str`, `int`, `float` or `bool`.
- For `bool`, accept `true`/`1`/`yes` and `false`/`0`/`no`, in any letter case.
- Raise `ValueError` with the full variable name in the message if the setting isn't in `defaults`, if the name points at a whole table (`APP_SERVER`), or if the value can't be converted.

Hint: write a small `convert(raw, default)` helper first.

**Part 3: `load_config(defaults: dict, toml_text: str, environ: Mapping[str, str]) -> dict` (~3 min)**

Combine the pieces: defaults < TOML < environment.

**Bonus:** write `explain(defaults, toml_text, environ) -> dict[str, str]`, which says where each final value came from, for example `{"server.port": "env", "server.host": "default"}`. It is the first thing you want when a setting has the wrong value in CI.

**Self-check, paste under `__main__`:**

```python
def error_from(func, *args) -> str:
    try:
        func(*args)
    except ValueError as err:
        return str(err)
    raise AssertionError("expected ValueError")

defaults = {
    "name": "demo",
    "max_retries": 3,
    "tags": ["a", "b"],
    "server": {"host": "localhost", "port": 8000, "debug": True, "timeout": 1.5, "tls": {"on": False, "ca": ""}},
}
original = repr(defaults)

# Part 1
merged = deep_merge(defaults, {"max_retries": 0, "tags": [], "server": {"tls": {"on": True}}})
assert merged["server"]["tls"] == {"on": True, "ca": ""}
assert merged["server"]["host"] == "localhost"
assert merged["max_retries"] == 0 and merged["tags"] == []
assert deep_merge({"a": 1}, {"a": {"b": 2}}) == {"a": {"b": 2}}
assert deep_merge({"a": {"b": 2}}, {"a": 1}) == {"a": 1}
untouched, extra = deep_merge(defaults, {}), {"new": {"items": [1]}}
untouched["server"]["tls"]["on"] = True
untouched["tags"].append("c")
deep_merge(defaults, extra)["new"]["items"].append(2)
assert repr(defaults) == original and extra == {"new": {"items": [1]}}

# Part 2
env = {"PATH": "/bin", "APP_MAX_RETRIES": "5", "APP_SERVER__DEBUG": "False", "APP_SERVER__TIMEOUT": "2", "APP_SERVER__TLS__ON": "YES"}
result = env_overrides(env, defaults)
assert result == {"max_retries": 5, "server": {"debug": False, "timeout": 2.0, "tls": {"on": True}}}
assert type(result["server"]["timeout"]) is float and result["server"]["debug"] is False
assert env_overrides({"X_NAME": "Zed", "APP_NAME": "no"}, defaults, "X_") == {"name": "Zed"}
for name, value in [
    ("APP_SERVER__PROT", "9000"),        # typo
    ("APP_SERVER", "x"),                 # a whole table
    ("APP_NAME__FIRST", "x"),            # goes deeper than the defaults do
    ("APP_SERVER__PORT", "many"),
    ("APP_SERVER__DEBUG", "maybe"),
]:
    assert name in error_from(env_overrides, {name: value}, defaults), name

# Part 3
toml = """
name = "from-file"
[server]
port = 9000
debug = false
"""
config = load_config(defaults, toml, {"APP_SERVER__PORT": "9999"})
assert config["name"] == "from-file"                 # file beats default
assert config["server"]["port"] == 9999              # environment beats file
assert config["server"]["debug"] is False
assert config["server"]["host"] == "localhost"       # default survives
assert repr(defaults) == original
print("all checks passed")
```
