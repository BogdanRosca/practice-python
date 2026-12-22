# Assignment 043: an all-or-nothing ledger (~15 min)

Write everything in `solution.py` in this folder. Standard library only. Paste the self-check below under `if __name__ == "__main__":` and run `python solution.py`. Amounts are `int` cents, as in Day 002's `Money`.

Start from this:

```python
import sqlite3

SCHEMA = """
CREATE TABLE IF NOT EXISTS accounts (
    name    TEXT PRIMARY KEY,
    balance INTEGER NOT NULL CHECK (balance >= 0)
);
CREATE TABLE IF NOT EXISTS transfers (
    id     INTEGER PRIMARY KEY,
    source TEXT NOT NULL,
    target TEXT NOT NULL,
    amount INTEGER NOT NULL
);
"""

class UnknownAccount(Exception): ...
class InsufficientFunds(Exception): ...

class Ledger:
    def __init__(self, conn: sqlite3.Connection) -> None:
        self._conn = conn
        conn.executescript(SCHEMA)               # runs several statements at once
```

**Part 1: accounts (~5 min)**

- `open_account(name: str, balance: int = 0) -> None`: a duplicate name or a negative balance raises `ValueError`. Let the table's constraints detect both, and translate the `IntegrityError`.
- `balance(name: str) -> int`: raises `UnknownAccount` if there is no such account.

**Part 2: `transfer(source: str, target: str, amount: int) -> None` (~7 min)**

1. `amount <= 0` or `source == target` → `ValueError`, before touching the database.
2. In **one transaction**: take from `source`, add to `target`, and insert a row into `transfers`.
3. If either account doesn't exist → `UnknownAccount`. Hint: `cur.rowcount`.
4. If `source` can't afford it → `InsufficientFunds`. Let the `CHECK` constraint catch it.
5. After any failure both balances and the `transfers` table are exactly as before.

**Part 3: `history(name: str) -> list[dict]` (~3 min)**

- Every transfer where `name` is the source or the target, oldest first, as dicts with the keys `source`, `target` and `amount`.
- An account with no transfers gives `[]`; an unknown account raises `UnknownAccount`.

Use placeholders for every value; no f-strings in SQL.

**Bonus:** `transfer_many(transfers: list[tuple[str, str, int]]) -> None` applies the whole batch or none of it. Careful: calling `transfer` in a loop inside an outer `with self._conn:` doesn't work, because the first inner `with` already commits. How would you restructure the code?

**Self-check, paste under `__main__`:**

```python
def expect(exc, func, *args):
    try:
        func(*args)
    except exc:
        return
    raise AssertionError(f"{func.__name__}{args} should raise {exc.__name__}")

conn = sqlite3.connect(":memory:")
bank = Ledger(conn)
Ledger(conn)                                     # creating the tables twice is fine

# Part 1
bank.open_account("ana", 1000)
bank.open_account("bob")
assert bank.balance("ana") == 1000 and bank.balance("bob") == 0
expect(ValueError, bank.open_account, "ana")     # duplicate
expect(ValueError, bank.open_account, "eve", -1)
expect(UnknownAccount, bank.balance, "eve")      # the failed open left nothing behind
expect(UnknownAccount, bank.balance, "x' OR '1'='1")

# Part 2
bank.transfer("ana", "bob", 300)
assert (bank.balance("ana"), bank.balance("bob")) == (700, 300)
expect(InsufficientFunds, bank.transfer, "ana", "bob", 701)
expect(UnknownAccount, bank.transfer, "ana", "eve", 100)
expect(UnknownAccount, bank.transfer, "eve", "ana", 100)
expect(ValueError, bank.transfer, "ana", "bob", 0)
expect(ValueError, bank.transfer, "ana", "ana", 5)
assert (bank.balance("ana"), bank.balance("bob")) == (700, 300)   # no failure moved money
bank.transfer("bob", "ana", 300)                 # emptying an account is allowed
assert bank.balance("bob") == 0
assert not conn.in_transaction                   # everything was committed or rolled back

# Part 3
assert bank.history("bob") == [
    {"source": "ana", "target": "bob", "amount": 300},
    {"source": "bob", "target": "ana", "amount": 300},
]
bank.open_account("cat")
assert bank.history("cat") == []
expect(UnknownAccount, bank.history, "eve")
conn.close()
print("all checks passed")
```
