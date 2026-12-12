# Day 033: `decimal` & exact arithmetic (~5 min)

Your Day 001 review flagged `round(1.005 * 100)` giving `100` cents instead of `101`. Today is the proper fix: the `decimal` module, plus a quick look at `fractions`.

## 1. Why floats lie about money

A `float` is a binary fraction. Most decimal numbers (`0.1`, `1.005`) have no exact binary form, so you store the nearest neighbour:

```python
>>> 0.1 + 0.2
0.30000000000000004
>>> round(2.675, 2)          # the stored value is 2.67499999...
2.67
>>> from decimal import Decimal
>>> Decimal(1.1)             # shows what the float REALLY holds
Decimal('1.100000000000000088817841970012523233890533447265625')
```

`Decimal` stores base-10 digits exactly. **Build it from `str` or `int`, never from `float`**, because the float error is already baked in by the time `Decimal` sees it:

```python
>>> Decimal("0.1") + Decimal("0.2")
Decimal('0.3')
>>> Decimal("2.50")          # trailing zeros are kept: the exponent is part of the value
Decimal('2.50')
>>> Decimal("2.50") == Decimal("2.5")
True
```

## 2. `quantize`: rounding to a fixed number of places

`quantize(exp, rounding=...)` rounds to the exponent of `exp`. For money, that is `Decimal("0.01")`:

```python
from decimal import Decimal, ROUND_HALF_UP, ROUND_HALF_EVEN, ROUND_DOWN

CENT = Decimal("0.01")
Decimal("1.005").quantize(CENT, rounding=ROUND_HALF_UP)    # Decimal('1.01')
Decimal("0.025").quantize(CENT, rounding=ROUND_HALF_EVEN)  # Decimal('0.02')  banker's rounding
Decimal("0.025").quantize(CENT, rounding=ROUND_HALF_UP)    # Decimal('0.03')  "school" rounding
Decimal("33.339").quantize(CENT, rounding=ROUND_DOWN)      # Decimal('33.33') truncate toward zero
```

The default (and the built-in `round()`) is `ROUND_HALF_EVEN`. It avoids an upward bias when you sum many rounded values, which is why banks and IEEE use it. Invoices and tax rules often require `ROUND_HALF_UP`. **Always pass `rounding=` explicitly** so the reader knows which one you meant.

## 3. Contexts, precision & errors

Arithmetic uses a *context*: precision (significant digits, default 28), rounding and traps. Change it locally, never globally:

```python
from decimal import localcontext

with localcontext() as ctx:
    ctx.prec = 5
    print(Decimal(1) / Decimal(7))    # 0.14286
print(Decimal(1) / Decimal(7))        # 0.1428571428571428571428571429
```

Bad input raises `decimal.InvalidOperation`. That is an `ArithmeticError`, **not** a `ValueError`, so `except ValueError` won't catch it. Also, `Decimal("NaN")` and `Decimal("Infinity")` parse without error, so check `d.is_finite()` if you need a real number.

## 4. Splitting without losing a cent

`100 / 3` can't be split exactly into cents. The fix is to round every share **down**, then hand the leftover cents out one at a time:

```python
>>> share = (Decimal("100") / 3).quantize(CENT, rounding=ROUND_DOWN)   # 33.33
>>> leftover = Decimal("100") - share * 3                                # 0.01
```

The rule: the parts must always sum to the total.

## 5. `fractions.Fraction`: exact rationals

`Fraction` is useful when the value really is a ratio and you only round at the very end:

```python
>>> from fractions import Fraction
>>> sum(Fraction(1, 3) for _ in range(3)) == 1
True
>>> Fraction("0.1") + Fraction("0.2") == Fraction(3, 10)
True
```

## Pitfalls
- `Decimal(0.1)`: built from a float, so the error is already there. Use `Decimal("0.1")`.
- Mixing types: `Decimal("1") + 0.5` raises `TypeError`, while `Decimal + int` is fine. That is deliberate.
- `bool` is an `int`, so `Decimal(True) == 1`. Reject it explicitly if that matters.
- Only round **at the boundary** (display, storage, the tax line). If you round intermediate results, the errors add up.
- Storing money as integer cents (as your `Money` does) is still a great choice. `Decimal` is the tool for getting *into* cents correctly.
