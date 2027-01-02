# Progress

| Day | Date | Topic | Result | Notes |
|-----|------|-------|--------|-------|
| 001 | 2026-11-02 | Classes & the object model | All 6 requirements met, bonus skipped | Hashable but mutable; validation + float-rounding gaps (see REVIEW.md) |
| 002 | 2026-11-03 | Properties, descriptors & encapsulation | All requirements met, bonus half done (no `Money.apply`) | Great Bounded/immutable Money; unset-descriptor error message, subclass-friendly `with_amount` (see REVIEW.md) |
| 003 | 2026-11-08 | Inheritance, super() & MRO | skipped | PR not merged |
| 004 | 2026-11-11 | Container & operator dunders | skipped | PR not merged |
| 005 | 2026-11-12 | Iterators & generators | skipped | PR not merged |
| 006 | 2026-11-13 | Dataclasses & type hints | skipped | PR not merged |
| 007 | 2026-11-14 | Context managers & decorators | skipped | PR not merged |
| 008 | 2026-11-15 | Exceptions & custom exception hierarchies | skipped | PR not merged |
| 009 | 2026-11-16 | Protocols, ABCs & duck typing | skipped | PR not merged |
| 010 | 2026-11-17 | collections, itertools & functools | skipped | PR not merged |
| 011 | 2026-11-18 | pathlib, file I/O & logging | skipped | PR not merged |
| 012 | 2026-11-19 | Closures & advanced decorators | skipped | PR not merged |
| 013 | 2026-11-20 | asyncio basics | skipped | PR not merged |
| 014 | 2026-11-21 | Concurrency: threads vs processes | skipped | PR not merged |
| 015 | 2026-11-22 | Enums | skipped | PR not merged |
| 016 | 2026-11-23 | Performance, big-O & profiling | skipped | PR not merged |
| 017 | 2026-11-24 | Regular expressions (`re`) | skipped | PR not merged |
| 018 | 2026-11-25 | `datetime` & time zones | skipped | PR not merged |
| 019 | 2026-11-26 | Modules, packages & imports | skipped | PR not merged |
| 020 | 2026-11-27 | Generics & advanced typing | skipped | PR not merged |
| 021 | 2026-11-28 | `heapq` & `bisect`: priority queues & sorted data | skipped | PR not merged |
| 022 | 2026-11-29 | Graphs: BFS, DFS & topological sort | skipped | PR not merged |
| 023 | 2026-11-30 | Refactoring legacy code safely | skipped | PR not merged |
| 024 | 2026-12-01 | Caching & memoization (`lru_cache`, `cached_property`, LRU with `OrderedDict`) | skipped | PR not merged |
| 025 | 2026-12-02 | Structural pattern matching (`match`/`case`) | skipped | PR not merged |
| 026 | 2026-12-03 | Class creation hooks: `__init_subclass__`, `__set_name__`, class decorators | skipped | PR not merged |
| 027 | 2026-12-04 | Attribute access hooks: `__getattr__`, `__getattribute__`, `__setattr__`, `__delattr__` | skipped | PR not merged |
| 028 | 2026-12-05 | `__slots__`, weak references & object lifetime | skipped | PR not merged |
| 029 | 2026-12-08 | Sorting & key functions (`sorted`, stability, `operator`, `cmp_to_key`, `total_ordering`) | skipped | PR not merged |
| 030 | 2026-12-09 | JSON serialization: custom encoders, decoders & round-trips | skipped | PR not merged |
| 031 | 2026-12-10 | `functools.singledispatch`: generic functions & type dispatch | skipped | PR not merged |
| 032 | 2026-12-11 | `__format__` & the format-spec mini-language | skipped | PR not merged |
| 033 | 2026-12-12 | `decimal` & exact arithmetic: `quantize`, rounding modes, contexts, `Fraction` | skipped | PR not merged |
| 034 | 2026-12-13 | Binary data: `bytes`, `bytearray`, `struct` & `memoryview` | skipped | PR not merged |
| 035 | 2026-12-14 | Intervals & sweep-line algorithms (merge, gaps, peak overlap) | skipped | PR not merged |
| 036 | 2026-12-15 | Command-line tools with `argparse` (subcommands, types, exit codes, testable `main(argv)`) | skipped | PR not merged |
| 037 | 2026-12-16 | Tries & prefix search (nested dicts, `__contains__`/`__len__`, autocomplete, generator traversal) | skipped | PR not merged |
| 038 | 2026-12-17 | Mutability, aliasing & copying (`copy`/`deepcopy`, `__copy__`/`__deepcopy__`, defensive copies, `MappingProxyType`) | skipped | PR not merged |
| 039 | 2026-12-18 | Dynamic programming: memoization to tabulation (edit distance with reconstruction, coin change, LIS with `bisect`) | skipped | PR not merged |
| 040 | 2026-12-19 | Unicode & text normalization (`unicodedata.normalize`, `casefold`, `str.translate`, combining marks, `len` vs graphemes) | skipped | PR not merged |
| 041 | 2026-12-20 | Running external commands with `subprocess` (`run`, `check`, `timeout`, `capture_output`, env/cwd, `shlex`, never `shell=True` with input) | skipped | PR not merged |
| 042 | 2026-12-21 | Rate limiting & clocks (`time.monotonic`, injectable clocks, token bucket, sliding window with `deque`) | skipped | PR not merged |
| 043 | 2026-12-22 | `sqlite3` & transactions (placeholders, `with conn`, constraints, `row_factory`, all-or-nothing transfers) | skipped | PR not merged |
| 044 | 2026-12-23 | Backtracking (choose/explore/undo, pruning, skipping duplicates, lazy solutions with generators) | skipped | PR not merged |
| 045 | 2026-12-24 | Randomness & sampling (injected `random.Random`, weighted choice with `accumulate`/`bisect`, reservoir sampling) | skipped | PR not merged |
| 046 | 2026-12-25 | Layered configuration (`tomllib`, deep merge, typed environment overrides, precedence) | skipped | PR not merged |
| 047 | 2026-12-26 | Tokenizers & recursive descent (named-group tokenizer, grammar layers for precedence, syntax trees, a pytest `-m` style filter) | skipped | PR not merged |
| 048 | 2026-12-27 | Recursion over nested data (walks with `yield from`, paths, sentinels, a structural diff for API responses) | skipped | PR not merged |
| 049 | 2026-12-28 | Warnings & deprecations (`warnings.warn`, categories, `stacklevel`, filters, `catch_warnings`, renaming an argument safely) | skipped | PR not merged |
| 050 | 2026-12-29 | Finite state machines (transition tables, rejecting invalid events, finding unreachable states) | skipped | PR not merged |
| 051 | 2026-12-30 | Sliding windows & two pointers (running totals, grow/shrink windows, smallest covering slice, closest pair) | skipped | PR not merged |
| 052 | 2026-12-31 | Content hashing with `hashlib` (`hash()` vs SHA-256, canonical JSON fingerprints, finding duplicate files, HMAC signatures) | skipped | PR not merged |
| 053 | 2027-01-01 | Retries & backoff (transient vs permanent errors, exponential backoff with a cap, jitter, injected `sleep`, polling with a deadline) | skipped | PR not merged |
| 054 | 2027-01-02 | Union-find (disjoint sets, path compression, union by size, grouping records that share a value) | | |
