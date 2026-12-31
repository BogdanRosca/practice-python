# Day 052: Content hashing & fingerprints (~5 min)

A content hash turns any amount of data into a short, fixed-size fingerprint. Same bytes, same fingerprint; change one byte and it looks completely different. Git commits, cache keys, download checksums and signed webhooks are all built on this.

## 1. `hash()` is not a fingerprint

On Day 001 you wrote `__hash__` so objects could live in sets and dict keys. That hash only makes sense inside one running process:

```
$ python -c "print(hash('hello'))"    # prints a different number on each run
```

Python randomises string hashes at startup. For anything you save, send or compare between runs, use `hashlib`:

```python
import hashlib

digest = hashlib.sha256("hello".encode("utf-8")).hexdigest()
assert digest.startswith("2cf24dba")   # the same on every machine, forever
assert len(digest) == 64
```

It takes **bytes**, so you choose the encoding for text. SHA-256 is a good default. MD5 and SHA-1 are broken: people can craft two different inputs with the same digest.

## 2. Hash big data in pieces

You don't need the whole input in memory. Feeding it in chunks gives the same digest:

```python
h = hashlib.sha256()
for chunk in (b"hel", b"lo"):
    h.update(chunk)
assert h.hexdigest() == hashlib.sha256(b"hello").hexdigest()
```

For files, `hashlib.file_digest` (Python 3.11+) does the loop for you. Open the file in binary mode:

```python
with open(__file__, "rb") as f:
    print(hashlib.file_digest(f, "sha256").hexdigest())
```

## 3. Hashing structured data: make it canonical first

These dicts are equal, but their text isn't, so their hashes wouldn't be either:

```python
import json

a = {"name": "Ana", "age": 30}
b = {"age": 30, "name": "Ana"}
assert a == b
assert json.dumps(a) != json.dumps(b)
```

Pick one official spelling for each value, then hash that:

```python
def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"))

assert canonical(a) == canonical(b) == '{"age":30,"name":"Ana"}'
```

`sort_keys` also applies to nested dicts. List order is kept, as it should be: `[1, 2]` and `[2, 1]` are different data.

## 4. A hash doesn't prove who sent it

Anyone can change a message and recompute its SHA-256. To detect tampering, mix in a secret key with `hmac`:

```python
import hmac

signature = hmac.new(b"secret-key", b"amount=10", "sha256").hexdigest()
expected = hmac.new(b"secret-key", b"amount=10", "sha256").hexdigest()
assert hmac.compare_digest(signature, expected)
```

Use `compare_digest`, not `==`. `==` can stop at the first difference, and that timing can leak how much of a guess was right.

## Pitfalls

- **Joining fields without a separator.** `"ab" + "c"` and `"a" + "bc"` are the same string, so they get the same hash. Hash a structure, such as the canonical JSON of a list.
- **Hashing `str(obj)` or `repr(obj)`.** The default repr contains a memory address, and set order can change between runs.
- **JSON quietly merges some values.** `{1: "x"}` and `{"1": "x"}` serialise identically, and so do `(1, 2)` and `[1, 2]`. On the other hand `1` and `1.0` are equal in Python but serialise differently.
- **`NaN` is not valid JSON**, but `json.dumps` writes it anyway. Pass `allow_nan=False` to get a `ValueError`.
- **Plain SHA-256 for passwords.** It's far too fast, so guessing is cheap. Use a slow, salted function such as `hashlib.scrypt`.
