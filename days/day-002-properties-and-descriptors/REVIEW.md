# Review: Day 002 - Properties, descriptors & encapsulation

**Tests:** none (assignment is self-checked via the `__main__` demo). I ran your demo plus extra probes; everything in Parts 1-2 behaves as specified.

## Done well
- `Bounded` is a correct data descriptor: `__set_name__`, per-instance storage on `obj` (not on `self`), returns itself on class access, inclusive bounds.
- `type(value) is not int` rejects `bool` (`True` is an `int` subclass) - a subtle edge case handled, intentionally or not.
- `Money` is now genuinely immutable: getter-only properties + `__slots__`, `with_amount` returns a new object, and the set-membership demo proves hashing is safe. Day 001's review points (strip/validate currency, reject floats) are all fixed.

## Improvements
1. **Bonus half-done.** `Discount` exists but `Money.apply(discount)` is missing. Also, in the demo, `e = Discount()` is unused and the `TypeError` case assigns to `d` instead.
2. **Reading an unset descriptor leaks internals.** `Discount().percent` raises `AttributeError: ... no attribute '_percent'`. Pass a default to `getattr`, or raise a message naming the public attribute:
   ```python
   def __get__(self, obj, objtype=None):
       if obj is None:
           return self
       try:
           return getattr(obj, self.name)
       except AttributeError:
           raise AttributeError(f"{self.name[1:]!r} has not been set") from None
   ```
3. **Validate the descriptor itself, and clearer messages.** `Bounded(10, 1)` is accepted and then rejects everything; check `minimum <= maximum` in `__init__`. Messages should say what was wrong: `f"percent must be in [0, 100], got {value}"` / `f"expected int, got {type(value).__name__}"` (instead of `<class 'int'>`).

Note: `Bounded` stores `_name` on the instance, so it can't be used in a class with `__slots__` unless that slot is declared (`__slots__ = ("_percent",)`). Worth knowing when combining the two techniques.

Style: PEP 8 spacing in signatures (`minimum: int, maximum: int`, `obj, value`) and trailing whitespace.
