# Day 040: Unicode & text normalization (~5 min)

A `str` is a sequence of **code points**, not bytes and not "characters as a human sees them". Two strings that look the same on screen can compare unequal, and `len()` can disagree with what you count by eye. Any code that compares, dedupes, searches or makes slugs from user text runs into this.

## 1. The same text, different code points

`é` can be one code point (U+00E9) or two: `e` + U+0301 COMBINING ACUTE ACCENT. macOS file names, copy-paste from PDFs and some keyboards produce the second form.

```python
import unicodedata as ud

a = "caf\u00e9"          # precomposed é
b = "cafe\u0301"         # e + combining accent
print(a, b, a == b)      # café café False
print(len(a), len(b))    # 4 5

nfc = ud.normalize("NFC", b)   # compose:   e + ◌́  -> é
nfd = ud.normalize("NFD", a)   # decompose: é -> e + ◌́
print(nfc == a, len(nfd))      # True 5
print([ud.name(c) for c in nfd[-2:]])
# ['LATIN SMALL LETTER E', 'COMBINING ACUTE ACCENT']
```

There are four normal forms:

| Form | What it does | Use it for |
|------|--------------|------------|
| **NFC** | canonical compose | storing and displaying text (the web default) |
| **NFD** | canonical decompose | getting at base letters + accents |
| **NFKC** | compatibility compose: also folds look-alikes (`ﬁ`→`fi`, full-width `Ａ`→`A`, `²`→`2`, `①`→`1`) | search keys, identifiers, matching user input |
| **NFKD** | compatibility decompose | same, decomposed |

NFKC loses information (`x²` becomes `x2`), so use it to build **keys**, not to overwrite what the user typed.

## 2. `lower()` is not case-insensitive comparison

```python
print("Straße".lower(), "STRASSE".lower())        # straße strasse
print("Straße".casefold() == "STRASSE".casefold())  # True ('ß' -> 'ss')
print("ΣΊΣΥΦΟΣ".lower(), "ΣΊΣΥΦΟΣ".casefold())   # σίσυφος σίσυφοσ
```

`casefold()` is the aggressive, comparison-only version of `lower()`. For a robust key you normalize, then casefold, then normalize again, because casefolding can produce text that isn't normalized: `ud.normalize("NFKC", ud.normalize("NFKC", s).casefold())`.

## 3. Stripping accents and remapping characters

Decompose, drop the combining marks (Unicode category `Mn`), then recompose:

```python
def strip_marks(s: str) -> str:
    decomposed = ud.normalize("NFD", s)
    kept = "".join(c for c in decomposed if ud.category(c) != "Mn")
    return ud.normalize("NFC", kept)

print(strip_marks("Crème Brûlée, Ångström"))   # Creme Brulee, Angstrom
print(strip_marks("Łódź, Øresund, Straße"))    # Łodz, Øresund, Straße  <- not decomposable
```

`Ł`, `Ø`, `ß`, `æ` are separate letters, not letter + accent, so you have to map them yourself. `str.translate` with a `str.maketrans` table is the fast way to do that:

```python
table = str.maketrans({"Ł": "L", "ł": "l", "Ø": "O", "ø": "o", "ß": "ss", "æ": "ae"})
print("Łódź Øresund Straße".translate(table))  # Lódź Oresund Strasse
print("a-b_c".translate(str.maketrans("-_", "  ")))  # 'a b c'  (two equal-length strings)
print("a1b2".translate(str.maketrans("", "", "0123456789")))  # 'ab' (third arg deletes)
```

## 4. `len()` counts code points, not what you see

```python
flag, family = "🇷🇴", "👩\u200d👩\u200d👧"
print(len(flag), len(family), len("cafe\u0301"))   # 2 5 5
print("cafe\u0301"[:4])                             # 'cafe' (cut off the accent)
print(ud.category("\u0301"), ud.combining("\u0301"))  # Mn 230
```

What a reader sees as one character is a **grapheme cluster**. The stdlib can't segment those (the third-party `regex` module's `\X` can), so never truncate user text at an arbitrary index and expect it to look right. Normalizing to NFC first fixes the common accent case.

## Pitfalls
- **Comparing without normalizing.** Dedupe, dict keys, DB uniqueness and file-name lookups all break on NFC vs NFD. Normalize at the boundary, as soon as text comes in.
- **`lower()` for comparisons.** Use `casefold()`.
- **NFKC on stored data.** It's lossy: build a separate key and keep the original.
- **`encode("ascii", "ignore")` to "strip accents".** It silently deletes `Ł`, `€` and every non-Latin script. Decompose and map deliberately instead.
- **`str.isdigit()` / `isalnum()` aren't ASCII-only.** `"²".isdigit()` and `"٣".isdigit()` are `True`, and `int("٣") == 3`. Use `s.isascii() and s.isdigit()` when you mean `[0-9]`.
- **`len()` for display width or truncation.** Combining marks, ZWJ emoji and flags make code-point counts wrong.
