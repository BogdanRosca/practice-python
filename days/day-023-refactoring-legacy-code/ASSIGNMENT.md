# Assignment 023: Refactor the legacy results summariser (~15 min)

`legacy.py` in this folder holds a working but ugly `summarize(lines, ignore=[])`. **Don't edit it.** Write a clean version in `solution.py` that returns **exactly the same dict for every input**. Standard library only.

**Part 1: Pin the behaviour (~4 min)**

Read `legacy.py` and, under `if __name__ == "__main__":` in `solution.py`, build a list `CASES` of at least 8 inputs that exercise every branch. Include:
- empty input, blank lines, `#` comments (also indented ones, like `"   # note"`)
- wrong number of fields, a non-numeric time, a negative time, an unknown status
- lower-case or padded status (`" pass "`), a test listed in `ignore`
- a tie for slowest, and only-SKIP results (what are `pass_rate` and `slowest` then?)

Then `assert summarize(case) == legacy.summarize(case)` for each case. Also check at least one case with `ignore=...`.

**Part 2: Refactor (~11 min)**

1. `class Result(typing.NamedTuple)` with `name: str`, `status: str`, `seconds: float`.
2. `parse_line(line: str) -> Result | None`: parses one non-blank, non-comment line. Returns `None` if it's malformed. Use guard clauses, no nesting deeper than 2 levels, and `except ValueError` (not bare).
3. `summarize(lines: Iterable[str], ignore: Iterable[str] = ()) -> dict`: same output as the legacy one. Requirements:
   - no `global`, no mutable default, `is None` instead of `== None`
   - statuses in one constant (e.g. `VALID = {"PASS", "FAIL", "SKIP"}`)
   - counts via `collections.Counter`, slowest via `max(..., key=..., default=None)`
   - results returned as `(name, seconds)` for `slowest`, just like the legacy code
4. In a comment at the top, list **two real bugs or quirks** you found in the legacy behaviour that you preserved on purpose (hint: try an empty name like `",PASS,1"`, and times like `"inf"`, `"nan"` or `"1e3"`).

**Bonus:**
- `summarize_v2` that fixes one of those quirks, with an assert that shows `summarize` and `summarize_v2` now differ on that input.
- In `v2` only, make `ignore` match case-insensitively (`"TEST_A"` ignores `test_a`).
