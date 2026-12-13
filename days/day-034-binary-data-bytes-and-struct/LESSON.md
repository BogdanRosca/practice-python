# Day 034: Binary data with `bytes`, `bytearray`, `struct` & `memoryview` (~5 min)

Text is `str`. Anything on the wire or on disk is `bytes`: network packets, file headers, hardware registers, protobuf payloads. Python makes the boundary explicit. Today covers how to build, slice and parse raw bytes without guesswork.

## 1. `bytes` vs `bytearray`, and the `str` boundary

```python
>>> b = b"\x01\x02AB"          # immutable, a sequence of ints 0..255
>>> b[0], b[2:]
(1, b'AB')                     # indexing gives an int, slicing gives bytes
>>> ba = bytearray(b)          # mutable twin
>>> ba[0] = 0xFF; ba += b"!"
>>> ba
bytearray(b'\xffAB!')
>>> "héllo".encode("utf-8")    # str -> bytes: ALWAYS name the encoding
b'h\xc3\xa9llo'
>>> b'h\xc3\xa9llo'.decode()   # bytes -> str (utf-8 is the default)
'héllo'
>>> bytes.fromhex("de ad be ef").hex(" ")
'de ad be ef'
```

`len("héllo") == 5` but `len("héllo".encode()) == 6`. A length prefix on the wire counts **bytes**, not characters.

## 2. `struct`: fixed layouts in one line

`struct` converts between Python values and C-style binary records using a format string:

| char | meaning | size |
|------|---------|------|
| `>` / `<` / `!` | big-endian / little-endian / network (= big) | n/a |
| `B` / `b` | unsigned / signed 8-bit | 1 |
| `H` / `h` | unsigned / signed 16-bit | 2 |
| `I` / `i` | unsigned / signed 32-bit | 4 |
| `Q` / `q` | unsigned / signed 64-bit | 8 |
| `d` | float64 | 8 |
| `4s` | 4 raw bytes | 4 |

```python
import struct

HEADER = struct.Struct(">4sBHI")      # magic, version, flags, payload length
assert HEADER.size == 11              # with '>' there is no padding

raw = HEADER.pack(b"PKT1", 2, 0x0003, 512)
magic, version, flags, length = HEADER.unpack(raw)

# parse a header at an offset inside a bigger buffer, no slicing needed
HEADER.unpack_from(raw + b"payload...", 0)
```

Always put a byte-order prefix first. Without one you get **native** order *and* native alignment padding: `struct.calcsize("BI")` is 8 on most machines, `struct.calcsize(">BI")` is 5.

`struct.error` is raised when a value doesn't fit (`struct.pack(">B", 256)`) or the buffer is too short.

## 3. `int.to_bytes` / `int.from_bytes` for single integers

```python
>>> (1000).to_bytes(2, "big")
b'\x03\xe8'
>>> int.from_bytes(b"\x03\xe8", "big")
1000
>>> (-1).to_bytes(2, "big", signed=True)
b'\xff\xff'
```

## 4. `memoryview`: zero-copy slices

Slicing `bytes` copies the data. A `memoryview` slice is a window onto the same buffer. This matters when you walk a large buffer record by record:

```python
data = bytearray(b"hello world")
mv = memoryview(data)
mv[0:5] = b"HELLO"            # writes through to data
assert data == b"HELLO world"
assert bytes(mv[6:]) == b"world"
```

## Common pitfalls
- Forgetting `>`/`<`: you get silent padding and the host's byte order.
- Measuring a length prefix with `len(text)` instead of `len(text.encode())`.
- Iterating `bytes` and expecting 1-char strings. You get ints (`for x in b"AB"` -> `65, 66`).
- `bytes(5)` is **five zero bytes**, not `b"5"`. Use `str(5).encode()` or `bytes([5])`.
- Treating truncated input as valid. Check that the buffer has enough bytes before you unpack, and raise a clear error.
