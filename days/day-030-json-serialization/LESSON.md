# Day 030: JSON Serialization – Custom Encoders, Decoders & Round-Trips (~5 min)

You built an immutable `Money` on Day 002. Today: getting objects like that **out** of Python as JSON and **back in** without losing type or precision. You'll do this constantly in API tests and fixtures.

## 1. What `json` handles by itself
| Python | JSON |
|---|---|
| `dict` (str keys) | object |
| `list`, `tuple` | array (tuples come back as **lists**) |
| `str`, `int`, `float`, `True/False`, `None` | string, number, `true/false`, `null` |

Anything else (`datetime`, `Decimal`, `set`, your classes) raises `TypeError: Object of type X is not JSON serializable`.

Quiet surprises:
```python
import json
json.loads(json.dumps({1: "a"}))      # {'1': 'a'}: int keys become strings
json.loads(json.dumps((1, 2)))        # [1, 2]: the tuple is gone
json.dumps(float("nan"))              # 'NaN': not valid JSON! Use allow_nan=False to refuse it
```

## 2. Encoding: `default=`, the easy hook
`dumps` calls `default(obj)` **only for objects it can't handle**. Return something it *can* handle, or raise `TypeError`.

```python
from datetime import date
from decimal import Decimal

def to_jsonable(obj):
    if isinstance(obj, date):
        return obj.isoformat()
    if isinstance(obj, Decimal):
        return str(obj)                 # a string keeps precision; float(obj) would not
    if isinstance(obj, set):
        return sorted(obj)              # sorted, so the output is deterministic
    raise TypeError(f"Can't serialize {type(obj).__name__}")   # don't return None!

json.dumps({"on": date(2026, 12, 9), "tags": {"b", "a"}}, default=to_jsonable)
# '{"on": "2026-12-09", "tags": ["a", "b"]}'
```
A subclass of `json.JSONEncoder` that overrides `default(self, obj)` does the same and is passed as `cls=`. Use it when you want to reuse the encoder or configure it. Either way, call `super().default(obj)` (or raise) as the fallback.

## 3. Decoding: `object_hook`, turning dicts back into objects
JSON has no types, so a decoder can't know that `{"amount": 1234, "currency": "USD"}` was a `Money`. A common fix is a **type tag**:

```python
def encode(obj):
    if isinstance(obj, Money):
        return {"__type__": "Money", "amount": obj.amount, "currency": obj.currency}
    raise TypeError(type(obj).__name__)

def decode(d: dict):
    if d.get("__type__") == "Money":
        return Money(d["amount"], d["currency"])   # the constructor validates again
    return d                                       # leave other dicts alone

text = json.dumps([Money(1234, "usd")], default=encode)
json.loads(text, object_hook=decode)               # [Money(1234, 'USD')]
```
`object_hook` runs **bottom-up** on every decoded dict, so nested objects are rebuilt before their parents.
Related hooks: `parse_float=Decimal` (never lose cents to binary floats) and `object_pairs_hook` (sees duplicate keys and their order).

## 4. Output options worth knowing
```python
json.dumps(data, indent=2, sort_keys=True)      # stable, diff-friendly (snapshots, fixtures)
json.dumps(data, separators=(",", ":"))        # compact, e.g. for signing or hashing payloads
json.dumps("Straße", ensure_ascii=False)       # '"Straße"' instead of '"Stra\\u00dfe"'
```
For files, use `json.dump(obj, f)` / `json.load(f)`. Open the file with `encoding="utf-8"`.

## Pitfalls
- **`default` returning `None`** quietly writes `null`. Always raise for types you don't know.
- **Floats for money**: `json.loads("0.1")` is a binary float. Use int cents, strings, or `parse_float=Decimal`.
- **Naive datetimes**: `isoformat()` without an offset can't be told apart from local time. Serialize aware datetimes.
- **Trusting input**: `object_hook` + a type tag must only build types from an **allow-list**. Never `eval` or `getattr(module, d["__type__"])` on data you don't control. (This is also why `pickle` is unsafe for untrusted data.)
- **Round-trip ≠ identity**: tuples, int keys and sets all change shape. Test `loads(dumps(x)) == x` explicitly.
