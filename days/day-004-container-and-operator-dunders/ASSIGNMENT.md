# Assignment 004: Money arithmetic + a Wallet container (~15 min)

Create `solution.py` in this folder, push to this branch, and merge the PR.
Start from your Day 002 `Money` (immutable, `__slots__`, int cents, validated currency) and its REVIEW.md fixes.

**Part 1: operators on `Money`.**
1. `a + b` and `a - b` return a **new** `Money`.
   - Non-`Money` operand: **return `NotImplemented`** (so `Money(1, "USD") + 5` ends in `TypeError`).
   - Different currencies: raise `ValueError` naming both codes, e.g. `"cannot combine USD and EUR"`.
   - Subtraction that would go negative: raise `ValueError`, because Money can't be negative.
2. `m * k` and `k * m` for an `int` `k >= 0`. Reject `float` and `bool` by returning `NotImplemented`. Floats and cents don't mix; remember the Day 001 rounding problem.
3. `sum([...])` over a list of same-currency `Money` works **without** a `start=` argument (`__radd__`).
4. Ordering: `<`, `<=`, `>`, `>=` via `@functools.total_ordering`. Comparing different currencies raises `ValueError`. Your existing `__eq__` stays as it is: different currency means simply not equal, no error.
5. `bool(Money(0, "USD"))` is `False`, any other amount is `True`.

**Part 2: `Wallet`, a container of `Money`.**
`Wallet(*monies)` holds `Money` objects (any mix of currencies). Add `add(money)` to put one more in.
1. `len(w)`: the number of **distinct currencies** held.
2. `"EUR" in w`: `True` if the wallet holds any EUR. It should also accept lower case (`"eur" in w`).
3. `w["EUR"]`: the **total** EUR as one `Money` (use your `+`/`sum`). A currency it doesn't hold raises `KeyError`.
4. `for m in w`: yields one total `Money` per currency, sorted by currency code.
5. `bool(Wallet())` is `False`, and you get that for free from `__len__` (don't write `__bool__`).
6. `repr(w)` shows something like `Wallet(Money(1500, 'EUR'), Money(250, 'USD'))`.

Bonus: `w1 + w2` returns a new `Wallet` with everything from both. Also try `Money.__iadd__`: should you define it on an immutable type? Explain in a comment what `m += other` does without it.

End the file with an `if __name__ == "__main__":` block of **asserts plus prints** covering each numbered rule, including the errors (`try/except`). Before you run it, predict which of these raise and with which exception:
`Money(100, "USD") + 1`, `1 + Money(100, "USD")`, `Money(100, "USD") * 1.5`, `Money(100, "USD") == "100 USD"`, `Money(100, "USD") < Money(1, "EUR")`.

Run it: `python days/day-004-container-and-operator-dunders/solution.py`.
