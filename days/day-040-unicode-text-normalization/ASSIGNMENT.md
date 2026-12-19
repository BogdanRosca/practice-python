# Assignment 040: matching keys, accent stripping & slugs (~15 min)

Write everything in `solution.py` in this folder. Standard library only (`unicodedata`, `re`). Finish with the asserts below under `if __name__ == "__main__":` and run `python solution.py`.

**Part 1: a matching key (~4 min)**

```python
def match_key(s: str) -> str: ...
```

Build a key for comparing and deduping user-typed names. It must:
- apply NFKC, then `casefold()`, then NFKC again (see Lesson §2)
- collapse every run of whitespace (including `\u00a0` no-break space and tabs) into one space and strip both ends

Then write `dedupe(names: list[str]) -> list[str]`, which keeps the **first original spelling** of each distinct key, in input order.

**Part 2: accent stripping with a fallback table (~5 min)**

```python
def to_ascii_letters(s: str) -> str: ...
```

- Decompose with NFD, drop combining marks (`unicodedata.combining(c)` is non-zero, or category `Mn`), then recompose with NFC.
- Then apply a module-level `str.maketrans` table for letters that don't decompose. At least: `Ł/ł → L/l`, `Ø/ø → O/o`, `Đ/đ → D/d`, `ß → ss`, `Æ/æ → AE/ae`, `Œ/œ → OE/oe`.
- Leave any other character (digits, punctuation, `€`, CJK) **unchanged**. This function doesn't delete anything.

**Part 3: `slugify` (~6 min)**

```python
def slugify(s: str, max_len: int = 40) -> str: ...
```

- Start from `to_ascii_letters(ud.normalize("NFKC", s))`, then lower-case it.
- Every run of characters that isn't `[a-z0-9]` becomes one `-`. No leading or trailing `-`.
- If the result is longer than `max_len`, cut it at the last `-` that fits within `max_len` so no word is split. If even the first word is longer than `max_len`, hard-cut that word. Never end on `-`.
- Return `"n-a"` if nothing is left (for example input that is entirely CJK or emoji).

**Self-check, paste under `__main__`:**

```python
import unicodedata as ud

# Part 1
assert match_key("Café") == match_key("CAFE\u0301")
assert match_key("Straße") == match_key("STRASSE")
assert match_key("  Ｊｏｈｎ\u00a0\tＳｍｉｔｈ ") == "john smith"
assert match_key("ﬁle") == "file"
assert dedupe(["Zoë", "zoe\u0308", "ZOË", "Zoe", "  zoë "]) == ["Zoë", "Zoe"]

# Part 2
assert to_ascii_letters("Crème Brûlée") == "Creme Brulee"
assert to_ascii_letters("cafe\u0301") == "cafe"
assert to_ascii_letters("Łódź, Øresund, Đakovo") == "Lodz, Oresund, Dakovo"
assert to_ascii_letters("Straße & Æsir, œuvre") == "Strasse & AEsir, oeuvre"
assert to_ascii_letters("€5 東京") == "€5 東京"   # nothing deleted

# Part 3
assert slugify("Crème Brûlée: The Recipe!") == "creme-brulee-the-recipe"
assert slugify("  --Hello,   World--  ") == "hello-world"
assert slugify("Ｆｕｌｌ－ｗｉｄｔｈ ①") == "full-width-1"
assert slugify("Łódź Straße 2026") == "lodz-strasse-2026"
assert slugify("東京 🎉") == "n-a"
assert slugify("") == "n-a"
assert slugify("one two three four", max_len=12) == "one-two"
assert slugify("one two three", max_len=13) == "one-two-three"
assert slugify("supercalifragilistic word", max_len=10) == "supercalif"
assert all(len(slugify("a b " * 50, max_len=n)) <= n for n in range(1, 20))
assert all(not slugify("a b " * 50, max_len=n).endswith("-") for n in range(1, 20))
print("all good")
```

**Bonus (if time remains)**
1. `visible_len(s)`: an approximate count of what a reader sees. NFC first, then don't count combining marks, `\u200d` (ZWJ) or the code point right after a ZWJ, or variation selectors `\ufe0e`/`\ufe0f`. Check `visible_len("cafe\u0301") == 4` and `visible_len("👩\u200d👩\u200d👧") == 1`. Why does `"🇷🇴"` still come out as 2?
2. Make `slugify` accept `allowed="a-z0-9"` as an extra regex character class, and explain why building that pattern from user input needs `re.escape` everywhere except the range dash.
