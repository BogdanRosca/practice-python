# Day 043: sqlite3 & transactions (~5 min)

`sqlite3` ships with Python: a real SQL database in one file, or in memory, with no server. It suits small tools, caches, test data and result history. The part worth learning well is **transactions**: making several writes succeed or fail as one. This lesson needs only basic SQL and Day 002's idea of storing money as integer cents.

## 1. Connect, write, read

```python
import sqlite3

conn = sqlite3.connect(":memory:")        # or a file path, e.g. "app.db"
conn.execute("CREATE TABLE users (id INTEGER PRIMARY KEY, name TEXT NOT NULL UNIQUE)")

cur = conn.execute("INSERT INTO users (name) VALUES (?)", ("ana",))
print(cur.lastrowid)                      # 1
conn.commit()

print(conn.execute("SELECT id, name FROM users").fetchall())   # [(1, 'ana')]
print(conn.execute("SELECT name FROM users WHERE id = ?", (99,)).fetchone())  # None
```

- `fetchone()` returns a tuple, or `None` when there is no row. A cursor is also iterable: `for row in conn.execute(...)`.
- An `INTEGER PRIMARY KEY` column fills itself in.

## 2. Always use placeholders

```python
name = "x' OR '1'='1"
conn.execute(f"SELECT * FROM users WHERE name = '{name}'").fetchall()      # returns every user!
conn.execute("SELECT * FROM users WHERE name = ?", (name,)).fetchall()     # [] - correct
```

`?` sends the value separately from the SQL, so it can never be read as SQL. Named style works too: `"... WHERE name = :name", {"name": name}`. Placeholders stand for **values** only, not table or column names.

## 3. Transactions: all or nothing

By default, Python opens a transaction before your first `INSERT`/`UPDATE`/`DELETE`, and nothing is permanent until `commit()`. Use the connection as a context manager to get that right:

```python
try:
    with conn:                            # commit on success, rollback on exception
        conn.execute("INSERT INTO users (name) VALUES (?)", ("bob",))
        conn.execute("INSERT INTO users (name) VALUES (?)", ("ana",))   # duplicate!
except sqlite3.IntegrityError as err:
    print(err)                            # UNIQUE constraint failed: users.name

print(conn.execute("SELECT COUNT(*) FROM users").fetchone()[0])   # 1 - bob was undone too
```

The exception still propagates; `with` only decides between commit and rollback.

## 4. Let the database guard your rules

`NOT NULL`, `UNIQUE` and `CHECK (balance >= 0)` hold whichever code path does the writing. Breaking one raises `sqlite3.IntegrityError`. Translate it into your own exception at the boundary, so callers don't need to know about SQLite:

```python
try:
    with conn:
        conn.execute("INSERT INTO users (name) VALUES (?)", ("ana",))
except sqlite3.IntegrityError as err:
    raise ValueError("user already exists") from err
```

## 5. Rows by name

```python
conn.row_factory = sqlite3.Row
row = conn.execute("SELECT id, name FROM users").fetchone()
print(row["name"], dict(row))             # ana {'id': 1, 'name': 'ana'}
```

## Pitfalls
- **`("ana")` is not a tuple.** Write `("ana",)`. A bare string is treated as a sequence of characters, so you get "Incorrect number of bindings supplied".
- **`with conn` does not close the connection.** It only ends the transaction. Call `conn.close()`, or wrap it in `contextlib.closing`.
- **Forgetting to commit.** Your own connection sees the change, but it is gone after closing.
- **An `UPDATE` that matches nothing is not an error.** Check `cur.rowcount` when the row has to exist.
- **Foreign keys are off by default.** Run `PRAGMA foreign_keys = ON` on every connection.
