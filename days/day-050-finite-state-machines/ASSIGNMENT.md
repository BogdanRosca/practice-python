# Assignment 050: a small state machine (~15 min)

Write everything in `solution.py` in this folder. Standard library only. Paste the self-check below under `if __name__ == "__main__":` and run `python solution.py`.

A transition table is a `dict[tuple[str, str], str]` mapping `(state, event)` to the next state.

**Part 1: `Machine(table, start)` (~9 min)**

- `state`: a read-only property with the current state.
- `allowed`: a read-only property with the events possible right now, as a sorted `list[str]`.
- `send(event) -> str`: makes the move and returns the new state.
- If the event isn't possible in the current state, `send` raises `InvalidTransition` and the state doesn't change.
- `InvalidTransition` is your own `ValueError` subclass with `state` and `event` attributes. Its message is exactly `cannot 'ship' while 'new' (allowed: cancel, pay)`, or `(allowed: none)` in a terminal state.
- Changing the original dict after creating a machine must not affect that machine.

**Part 2: `unreachable(table, start) -> set[str]` (~6 min)**

Returns the states mentioned anywhere in the table that can never be reached from `start`. The start state always counts as reached. Tables may contain loops.

**Bonus: `path_to(table, start, target) -> list[str] | None`**

Returns a shortest list of events leading from `start` to `target`: `[]` if they are the same, `None` if there is no way. With this you can generate the setup steps for a test that needs an order in a given state.

**Self-check, paste under `__main__`:**

```python
ORDER = {
    ("new", "pay"): "paid",
    ("new", "cancel"): "cancelled",
    ("paid", "ship"): "shipped",
    ("paid", "refund"): "cancelled",
    ("shipped", "deliver"): "delivered",
    ("shipped", "lose"): "paid",            # loop: ship it again
}

# Part 1
order = Machine(ORDER, "new")
assert order.state == "new"
assert order.allowed == ["cancel", "pay"]

try:
    order.send("ship")
except InvalidTransition as exc:
    assert isinstance(exc, ValueError)
    assert (exc.state, exc.event) == ("new", "ship")
    assert str(exc) == "cannot 'ship' while 'new' (allowed: cancel, pay)"
else:
    raise AssertionError("shipping an unpaid order should fail")
assert order.state == "new"                 # a rejected event changes nothing

assert order.send("pay") == "paid"
assert [order.send(e) for e in ("ship", "lose", "ship", "deliver")] == [
    "shipped", "paid", "shipped", "delivered",
]
assert order.allowed == []
try:
    order.send("pay")
except InvalidTransition as exc:
    assert str(exc) == "cannot 'pay' while 'delivered' (allowed: none)"
else:
    raise AssertionError("delivered is terminal")

try:
    order.state = "new"
except AttributeError:
    pass
else:
    raise AssertionError("state should be read-only")

rules = dict(ORDER)
first, second = Machine(rules, "new"), Machine(rules, "new")
rules.clear()
first.send("pay")
assert (first.state, second.state) == ("paid", "new")

# Part 2
assert unreachable(ORDER, "new") == set()
assert unreachable(ORDER, "shipped") == {"new"}
assert unreachable(ORDER, "delivered") == {"new", "paid", "shipped", "cancelled"}
typo = ORDER | {("payed", "hold"): "on hold"}
assert unreachable(typo, "new") == {"payed", "on hold"}
print("all checks passed")

# Bonus: uncomment when you get there
# assert path_to(ORDER, "new", "new") == []
# assert path_to(ORDER, "new", "delivered") == ["pay", "ship", "deliver"]
# assert path_to(ORDER, "new", "cancelled") == ["cancel"]     # not pay, refund
# assert path_to(ORDER, "delivered", "new") is None
# assert path_to(ORDER, "new", "nowhere") is None
```
