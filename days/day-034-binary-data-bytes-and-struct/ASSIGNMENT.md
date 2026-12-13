# Assignment 034: a tiny binary record format (~15 min)

Write everything in `solution.py` in this folder. Use only the standard library (`struct`, and `memoryview` if you like). Finish with asserts under `if __name__ == "__main__":` and run `python solution.py`.

You are serialising **transactions** for a compact log file. Every number is **big-endian**.

```
offset  size  field
0       2     magic  = b"TX"
2       1     version = 1
3       8     amount_cents   signed 64-bit   (q)
11      3     currency       3 raw ASCII bytes, e.g. b"EUR"   (3s)
14      2     note_len       unsigned 16-bit (H), length of note in BYTES
16      N     note           UTF-8 encoded
```

So the fixed header is `">2sBq3sH"` (16 bytes), followed by `note_len` bytes of UTF-8.

**Part 1: `encode_tx(amount_cents: int, currency: str, note: str = "") -> bytes` (~5 min)**
1. `currency` must be exactly 3 ASCII uppercase letters, otherwise `ValueError`.
2. The note is UTF-8 encoded. If the encoded note is longer than 65535 bytes, raise `ValueError`.
3. If `amount_cents` doesn't fit in a signed 64-bit integer, raise `ValueError`, **not** `struct.error`. Convert it with `raise ... from None`.

```python
encode_tx(1999, "EUR", "café")[:2] == b"TX"
len(encode_tx(1999, "EUR", "café")) == 16 + 5     # 'é' is 2 bytes
encode_tx(-50, "USD").hex() == "5458" "01" "ffffffffffffffce" "555344" "0000"
```

**Part 2: `decode_tx(data: bytes, offset: int = 0) -> tuple[tuple[int, str, str], int]` (~6 min)**

Parse one record starting at `offset`. Return `((amount_cents, currency, note), next_offset)`, where `next_offset` is the offset right after the record.
- Wrong magic or a version other than 1: `ValueError`.
- Too few bytes for the header, or for the note that `note_len` promises: `ValueError("truncated record")`.
- Accept `bytes`, `bytearray` and `memoryview`. (`struct.unpack_from` handles all three.)

```python
rec = encode_tx(1999, "EUR", "café")
decode_tx(rec) == ((1999, "EUR", "café"), 21)
decode_tx(b"xx" + rec, offset=2) == ((1999, "EUR", "café"), 23)
decode_tx(rec[:-1])          # ValueError: truncated record
decode_tx(b"TX\x02" + rec[3:])  # ValueError (bad version)
```

**Part 3: `decode_all(data: bytes) -> list[tuple[int, str, str]]` (~4 min)**

Decode records packed back-to-back until the buffer is used up. An empty buffer gives `[]`. Trailing garbage or a partial record raises `ValueError`.

```python
blob = encode_tx(100, "EUR") + encode_tx(-5, "GBP", "refund") + encode_tx(0, "JPY", "🎉")
decode_all(blob) == [(100, "EUR", ""), (-5, "GBP", "refund"), (0, "JPY", "🎉")]
decode_all(b"") == []
```

**Bonus**
- Define the header once as a module-level `struct.Struct` and use `.size`, `.pack` and `.unpack_from` instead of repeating the format string.
- Make `decode_all` work on a `memoryview` without copying the buffer per record.
- Write `assert struct.calcsize("BQ") != struct.calcsize(">BQ")` and add a comment explaining why the two differ.
