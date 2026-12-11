# Day 032: `__format__` & the Format-Spec Mini-Language (~5 min)

Every f-string, `str.format()` and `format()` call goes through the same machinery: a **format spec** (the part after `:`) that is handed to the object's `__format__` method. Once you can read specs fluently, you can line up tables and log output without manual padding. Your own classes can also accept their own specs, the way `datetime` understands `%Y-%m-%d`.

## 1. Anatomy of a replacement field
```
{ expression ! conversion : format_spec }
     m          r / s / a    >12,.2f
```
- `!r` / `!s` / `!a` convert first with `repr()` / `str()` / `ascii()`, then format the result.
- `f"{x=}"` (3.8+) prints `x=<repr>`, which helps in quick debugging. `f"{x=:.2f}"` uses the spec instead of the repr.

## 2. The standard spec (numbers & strings)
```
[[fill]align][sign][z][#][0][width][grouping][.precision][type]
```
```python
f"{'ok':*^8}"        # '***ok***'     fill=*, align=^ (also < and >), width=8
f"{-3:+} {3:+}"      # '-3 +3'        sign: always show
f"{1234567:,}"       # '1,234,567'    grouping: , or _
f"{1234567:_}"       # '1_234_567'
f"{1234.5:,.2f}"     # '1,234.50'     precision + type f
f"{0.256:.1%}"       # '25.6%'        multiply by 100, add %
f"{255:#06x}"        # '0x00ff'       # adds the 0x prefix, 0 pads with zeros
f"{-0.0001:z.2f}"    # '0.00'         z (3.11+): no ugly '-0.00'
```
Widths and precisions can be **nested fields**, which helps with tables whose column widths you only know at runtime:
```python
w = max(len(n) for n in names)
for name, price in rows:
    print(f"{name:<{w}}  {price:>10,.2f}")
```

## 3. What `format()` actually does
`format(obj, spec)` (and so `f"{obj:spec}"`) calls `type(obj).__format__(obj, spec)`. The method gets the spec as a **plain string** and must return a `str`.

- `object.__format__` handles only the empty spec, by returning `str(obj)`. Any other spec raises
  `TypeError: unsupported format string passed to Money.__format__`.
- Each type defines its own mini-language. `int`/`float`/`str` use the one above. `datetime` passes the spec to `strftime`:
```python
from datetime import date
f"{date(2026, 12, 11):%d %b %Y}"     # '11 Dec 2026'
```

## 4. Writing your own `__format__`
The usual pattern is: **peel off the part of the spec you own, and delegate the rest to a built-in type**.
```python
class Temperature:
    def __init__(self, celsius: float):
        self.celsius = celsius

    def __str__(self) -> str:
        return format(self, "")              # one source of truth

    def __format__(self, spec: str) -> str:
        unit = "C"
        if spec[-1:] in ("C", "F"):          # [-1:] is safe on ""
            spec, unit = spec[:-1], spec[-1]
        value = self.celsius if unit == "C" else self.celsius * 9 / 5 + 32
        number = format(value, (spec or ".1") + "f")   # we always own the type
        return f"{number}°{unit}"

t = Temperature(21.456)
f"{t}"        # '21.5°C'
f"{t:.0F}"    # '71°F'
f"{t:>8.2C}"  # '   21.46°C'  the width applies to the number part only
f"{t:?C}"     # ValueError: Invalid format specifier '?f' for object of type 'float'
```
Delegating gets you grouping, precision and padding for free, and an invalid spec raises a `ValueError` with no extra code.

## Pitfalls
- **Returning a non-`str`** from `__format__` raises `TypeError`.
- **Empty spec**: `f"{obj}"` calls `__format__(obj, "")`. Make sure it matches `str(obj)`, or readers will be confused.
- **Rounding**: `f"{2.675:.2f}"` is `'2.67'`, because 2.675 is really 2.67499... in binary. `f"{0.5:.0f}"` is `'0'` and `f"{1.5:.0f}"` is `'2'`, because exact halves round to even. Use `Decimal` when cents matter.
- **`%` vs `f`**: `.1%` multiplies by 100. Don't divide by 100 first.
- **Old-style `"%s" % x`** never calls `__format__`, only `__str__`.
- A `'.'` in a spec could be a fill character (`f"{x:.>8}"`), so a quick check like `"." in spec` is only an approximation.
