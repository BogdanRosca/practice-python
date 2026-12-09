# Assignment 030: A JSON round-trip for an invoice (~15 min)

Write everything in `solution.py` in this folder. Finish with asserts under `if __name__ == "__main__":` and run `python solution.py`.

Copy your Day 002 `Money` (immutable, int cents, `__eq__`/`__hash__`) into the file, and add this:

```python
from dataclasses import dataclass
from datetime import datetime, timezone
from decimal import Decimal

@dataclass(frozen=True)
class LineItem:
    sku: str
    price: Money
    quantity: int

@dataclass(frozen=True)
class Invoice:
    number: str
    issued_at: datetime          # always timezone-aware
    items: tuple[LineItem, ...]
    tax_rate: Decimal            # e.g. Decimal("0.19")
    tags: frozenset[str]
```

**Part 1: encode (~6 min)**

Write `def to_json(invoice: Invoice) -> str` using `json.dumps(..., default=..., sort_keys=True)`:
1. `Money` → `{"__type__": "Money", "amount": ..., "currency": ...}`.
2. `LineItem` and `Invoice` → a dict with a `"__type__"` tag plus their fields (`dataclasses.asdict` is a trap here: it turns the nested `Money` into a plain dict *without* its tag. Build the dicts yourself or use `dataclasses.fields`).
3. `datetime` → ISO-8601 string with offset, `Decimal` → string, `frozenset` → **sorted** list.
4. Any other unknown type raises `TypeError` naming the type.

**Part 2: decode (~6 min)**

Write `def from_json(text: str) -> Invoice` using `object_hook`:
1. Rebuild `Money`, `LineItem` and `Invoice` from the tag, using an explicit allow-list (a dict from tag to builder function). An unknown tag raises `ValueError`.
2. Restore `issued_at` with `datetime.fromisoformat`, `tax_rate` as `Decimal`, `items` as a `tuple`, `tags` as a `frozenset`.
3. Invalid data must still fail: `{"__type__": "Money", "amount": -5, ...}` should raise `ValueError` from your `Money` constructor.

**Part 3: asserts (~3 min)**

At least:
```python
inv = Invoice(
    number="INV-7",
    issued_at=datetime(2026, 12, 9, 9, 30, tzinfo=timezone.utc),
    items=(LineItem("A1", Money(1999, "eur"), 2), LineItem("B2", Money(500, "EUR"), 1)),
    tax_rate=Decimal("0.19"),
    tags=frozenset({"q4", "b2b"}),
)
assert from_json(to_json(inv)) == inv                       # full round-trip
assert to_json(inv) == to_json(from_json(to_json(inv)))     # output is deterministic
assert '"0.19"' in to_json(inv)                             # Decimal kept as a string
```
plus: `to_json` on an invoice containing an unsupported value (e.g. a `set` smuggled into `tags`, or `object()`) raises `TypeError`; a JSON text with `"__type__": "Evil"` raises `ValueError`; a negative amount raises `ValueError`.

**Bonus:**
- Add `def total(invoice) -> Money` (sum of `price.amount * quantity`, plus tax rounded half-up to whole cents using `Decimal.quantize`). Check that `Decimal` and `float` give different tax on `Money(150, "EUR")` at 19% (hint: compare against `round(150 * 0.19)`, and explain why).
- Rewrite Part 1 as a `json.JSONEncoder` subclass. Which version would you rather reuse in a test suite?
