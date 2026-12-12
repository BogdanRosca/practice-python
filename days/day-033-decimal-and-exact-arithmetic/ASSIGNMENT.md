# Assignment 033: exact money maths with `decimal` (~15 min)

Write everything in `solution.py` in this folder. It doesn't depend on earlier days. Use `from decimal import ...`. Do **not** use `float` anywhere. Finish with asserts under `if __name__ == "__main__":` and run `python solution.py`.

**Part 1: `parse_amount(value: str | int | Decimal) -> Decimal` (~6 min)**

Turns user input into an exact amount with exactly 2 decimal places:
1. Accept `str` (ignore surrounding whitespace), `int` and `Decimal`. Round to cents with `ROUND_HALF_UP`.
2. `float` and `bool` raise `TypeError`, with a message that says to pass a `str`.
3. Unparseable strings (`"abc"`, `""`, `"1,000.00"`) raise `ValueError`, **not** `InvalidOperation`. Convert the exception with `raise ... from None`.
4. `"NaN"` and `"Infinity"` raise `ValueError` too.

Also write `to_cents(value) -> int` on top of it. This is the fix for the Day 001 `from_decimal` bug.

```python
parse_amount("19.999")  == Decimal("20.00")
parse_amount(" 1.005 ") == Decimal("1.01")
str(parse_amount("2.5")) == "2.50"
parse_amount(7)          == Decimal("7.00")
to_cents("1.005")        == 101
to_cents(Decimal("0.1") + Decimal("0.2")) == 30
```

**Part 2: `split_evenly(total, n: int) -> list[Decimal]` (~5 min)**

Split a bill into `n` cent-exact shares. `total` goes through `parse_amount`, and `n < 1` raises `ValueError`.
- The shares **must sum to exactly `total`**.
- Shares differ by at most one cent, and the bigger shares come first.

```python
split_evenly("100", 3)   == [Decimal("33.34"), Decimal("33.33"), Decimal("33.33")]
split_evenly("0.05", 3)  == [Decimal("0.02"), Decimal("0.02"), Decimal("0.01")]
split_evenly("0.01", 3)  == [Decimal("0.01"), Decimal("0.00"), Decimal("0.00")]
split_evenly("10.00", 4) == [Decimal("2.50")] * 4
sum(split_evenly("1234.57", 7)) == Decimal("1234.57")
```

**Part 3: `add_vat(net, rate: str, rounding=ROUND_HALF_UP) -> Decimal` (~4 min)**

Return `net` plus VAT, where `rate` is a percentage string like `"19"`. Round **only the VAT amount** to cents with the given rounding mode, then add it to `net`.

```python
add_vat("10.25", "19") == Decimal("12.20")                    # VAT 1.9475 -> 1.95
add_vat("0.50", "5")   == Decimal("0.53")                     # VAT 0.025 -> 0.03
add_vat("0.50", "5", rounding=ROUND_HALF_EVEN) == Decimal("0.52")
```

**Bonus**
- Assert that `round(2.675, 2) == 2.67`, and add a comment explaining why.
- Show that `sum(Fraction(1, 3) for _ in range(3)) == 1`, but that the same sum with `Decimal(1) / 3` is not exactly `1`.
