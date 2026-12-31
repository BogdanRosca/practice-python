# Assignment 052: fingerprints and duplicates (~15 min)

Write everything in `solution.py` in this folder. Standard library only. Paste the self-check below under `if __name__ == "__main__":` and run `python solution.py`.

**Part 1: `fingerprint(value: object) -> str` (~5 min)**

Returns a SHA-256 hex digest for JSON-like data (dicts with string keys, lists, strings, numbers, booleans, `None`), nested to any depth. You could use it as a cache key for a request payload.

- Dict key order must not matter, at any level. List order must.
- The result must be the same on every run and every machine.
- Raise `ValueError` for `NaN` and infinity.
- Let the `TypeError` through for values JSON can't represent, such as a `set`.

**Part 2: `find_duplicates(root, digest=file_digest) -> list[list[Path]]` (~10 min)**

First write `file_digest(path: Path) -> str`, the SHA-256 hex digest of a file's contents, without loading the whole file into memory.

Then `find_duplicates(root: Path, digest: Callable[[Path], str] = file_digest)` finds files with identical contents anywhere under `root`.

- Return one list for each set of identical files. Leave out files that have no duplicate.
- Sort the paths inside each group, and sort the groups by their first path.
- Reading files is slow. Files of different sizes can't be identical, so only call `digest` on a file if another file has the same size, and at most once per file.
- Empty files count as identical to each other. You can assume there are no symlinks.

**Bonus: `sign(payload: dict, key: bytes) -> str` and `verify(payload: dict, signature: str, key: bytes) -> bool`**

Sign a payload with HMAC-SHA256 so that a changed payload or the wrong key fails verification. As in Part 1, key order must not matter. Compare signatures safely.

**Self-check, paste under `__main__`:**

```python
import tempfile

# Part 1
a = {"user": "ana", "filters": {"min": 1, "max": 5}, "tags": ["x", "y"]}
b = {"tags": ["x", "y"], "filters": {"max": 5, "min": 1}, "user": "ana"}
assert fingerprint(a) == fingerprint(b)
assert len(fingerprint(a)) == 64
assert fingerprint([1, 2]) != fingerprint([2, 1])
assert fingerprint(["ab", "c"]) != fingerprint(["a", "bc"])
assert fingerprint(1) != fingerprint("1")
assert fingerprint(None) != fingerprint("null")
assert fingerprint({"a": None}) != fingerprint({})
for bad, error in [(float("nan"), ValueError), ([float("inf")], ValueError), ({1, 2}, TypeError)]:
    try:
        fingerprint(bad)
    except error:
        pass
    else:
        raise AssertionError(f"{bad!r} should raise {error.__name__}")

# Part 2
with tempfile.TemporaryDirectory() as tmp:
    root = Path(tmp)
    (root / "sub" / "deep").mkdir(parents=True)
    contents = {
        "b.txt": b"hello",
        "sub/a.txt": b"hello",
        "sub/deep/c.txt": b"hello",
        "same_size.txt": b"world",      # same size as "hello", different contents
        "unique.txt": b"nobody else has this length",
        "a.bin": b"\x00\xff" * 100_000,
        "sub/z.bin": b"\x00\xff" * 100_000,
        "empty1": b"",
        "sub/empty2": b"",
    }
    for name, data in contents.items():
        (root / name).write_bytes(data)

    assert file_digest(root / "b.txt").startswith("2cf24dba")
    assert file_digest(root / "b.txt") == file_digest(root / "sub/a.txt")

    calls = []

    def spy(path):
        calls.append(path)
        return file_digest(path)

    assert find_duplicates(root, digest=spy) == [
        [root / "a.bin", root / "sub/z.bin"],
        [root / "b.txt", root / "sub/a.txt", root / "sub/deep/c.txt"],
        [root / "empty1", root / "sub/empty2"],
    ]
    assert root / "unique.txt" not in calls, "no other file has this size"
    assert len(calls) == len(set(calls)), "each file should be hashed at most once"
    assert find_duplicates(root / "sub" / "deep") == []
print("all checks passed")

# Bonus: uncomment when you get there
# key = b"secret-key"
# signature = sign({"amount": 10, "to": "ana"}, key)
# assert verify({"to": "ana", "amount": 10}, signature, key)
# assert not verify({"to": "ana", "amount": 1000}, signature, key)
# assert not verify({"to": "ana", "amount": 10}, signature, b"wrong-key")
# assert signature != fingerprint({"amount": 10, "to": "ana"})
```
