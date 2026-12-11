# Assignment 032: Money that formats itself, plus an aligned receipt (~15 min)

Write everything in `solution.py` in this folder. Copy in your Day 002 `Money`. Finish with asserts under `if __name__ == "__main__":` and run `python solution.py`.

**Part 1: `Money.__format__` (~7 min)**

Add `__format__(self, spec: str) -> str` to `Money`, using this mini-language:

```
[number-spec][style]      style: "c" = code (default), "s" = symbol
```
1. Empty spec: `f"{m}"` and `format(m)` must equal `str(m)`, for example `"1234.56 EUR"`.
2. If the **last character** is `c` or `s`, it selects the style and is removed from the spec. `c` gives `"1234.56 EUR"`. `s` gives `"€1234.56"`, using `SYMBOLS = {"EUR": "€", "USD": "$", "GBP": "£"}`. A currency with no symbol falls back to code style.
3. Whatever is left is a standard float spec for the amount in units (`amount / 100`). Append the `f` type yourself. If the spec has no precision (no `.`), use 2.
4. Don't validate the spec yourself. Delegate to the built-in `format()` and let it raise `ValueError` for nonsense like `"?"` or `"x"`.

Examples with `m = Money(123456, "eur")`:
```python
f"{m:,c}"   == "1,234.56 EUR"
f"{m:,s}"   == "€1,234.56"
f"{m:,.0s}" == "€1,235"
f"{m:_.1c}" == "1_234.6 EUR"
f"{Money(500, 'chf'):s}" == "5.00 CHF"     # no symbol, so code style
f"{Money(5, 'usd'):s}"   == "$0.05"
```

**Part 2: `receipt(lines: list[tuple[str, Money]]) -> str` (~6 min)**

Build an aligned receipt using **nested format fields** (`{x:<{width}}`), not `ljust` or manual spaces:
- One row per item: the name **left-aligned** and padded to the longest name, two spaces, then the amount formatted as `,c` and **right-aligned** to the widest amount.
- A last row `TOTAL` with the sum, laid out the same way (count it when computing both widths).
- Rows joined with `"\n"`, with no trailing newline.
- Raise `ValueError` for an empty list or for mixed currencies.

```python
receipt([("coffee", Money(350, "EUR")),
         ("sandwich", Money(690, "EUR")),
         ("laptop", Money(129900, "EUR"))])
```
```
coffee        3.50 EUR
sandwich      6.90 EUR
laptop    1,299.00 EUR
TOTAL     1,309.40 EUR
```

**Part 3: asserts (~2 min)**

At least:
```python
m = Money(123456, "eur")
assert f"{m}" == format(m) == str(m) == "1234.56 EUR"
assert f"{m:,s}" == "€1,234.56" and f"{m:,.0s}" == "€1,235"
assert f"{m:_.1c}" == "1_234.6 EUR"
assert f"{Money(500, 'chf'):s}" == "5.00 CHF"
assert receipt([("coffee", Money(350, "EUR")), ("sandwich", Money(690, "EUR")),
                ("laptop", Money(129900, "EUR"))]).splitlines()[-1] == "TOTAL     1,309.40 EUR"
```
Also check that `format(m, "?")` raises `ValueError`, and that `receipt([])` and a receipt with EUR and USD lines both raise `ValueError`.

**Bonus:**
- Temporarily delete your `__format__`. What do `f"{m}"` and `f"{m:,c}"` do now, and why do they behave differently?
- Predict, then check: `f"{m=:s}"`, `f"{m!r:>30}"`, and `f"{Money(250, 'usd'):.0s}"`. Is the last one `$2` or `$3`? Why? How would `Decimal` with `ROUND_HALF_UP` change it?
