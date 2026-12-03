# Assignment 026: Self-registering exporters with typed fields (~15 min)

Write everything in `solution.py` in this folder. Finish with asserts under `if __name__ == "__main__":` and run `python solution.py`. No metaclasses.

**Part 1: `Exporter` base with `__init_subclass__` (~8 min)**

```python
class Exporter:
    registry: dict[str, type["Exporter"]] = {}
    def export(self, rows: list[dict]) -> str: ...
```

Requirements:
1. Every subclass registers itself in `Exporter.registry` under a key passed as a class keyword: `class CsvExporter(Exporter, fmt="csv")`.
2. If `fmt` is omitted, use the class name lowercased with a trailing `"exporter"` removed (`JsonExporter` → `"json"`).
3. Registering an already-used key raises `TypeError` that names the key. The registry must be unchanged after the failure.
4. A subclass passing `abstract=True` is **not** registered (an intermediate base, for example `class TextExporter(Exporter, abstract=True)`). Its own subclasses still are.
5. Every registered (non-abstract) subclass must define its own `export` method. Inheriting `Exporter.export` is not enough, so raise `TypeError` at class creation if it is missing. Hint: look in `cls.__dict__` or compare against `Exporter.export`.
6. Add a classmethod `Exporter.for_format(fmt) -> Exporter` that returns an **instance** of the registered class, or raises `KeyError` with a helpful message.
7. Implement `CsvExporter` (header line from the first row's keys, then one comma-separated line per row, `"\n"`-joined; empty rows give `""`) and `JsonExporter` (`json.dumps(rows)`).

Asserts to include (at least): both keys present, `for_format("csv").export([{"a": 1, "b": 2}]) == "a,b\n1,2"`, duplicate `fmt` raises `TypeError`, a subclass without `export` raises `TypeError`, an abstract intermediate base is absent from the registry while its child is present, and an unknown format raises `KeyError`.

**Part 2: `Typed` descriptor using `__set_name__` (~7 min)**

```python
class Typed:
    def __init__(self, kind: type): ...
```

1. Uses `__set_name__` to learn the attribute name. Stores the value on the instance under a private name.
2. `__set__` raises `TypeError(f"{name} must be {kind.__name__}, got {type(value).__name__}")` on a wrong type. `bool` must **not** be accepted for `int` (remember `isinstance(True, int)` is `True`).
3. Reading an attribute that was never set raises `AttributeError` mentioning the attribute name (Day 002 review point!).
4. Accessed on the class (`Report.title`), it returns the descriptor itself.

Use it in a `Report` class with `title = Typed(str)` and `pages = Typed(int)`.

Asserts to include (at least): a valid `Report("Q4", 12)`, `Report("Q4", "12")` raises `TypeError` with the message above, `Report("Q4", True)` raises, `isinstance(Report.title, Typed)`, and a `Report` created via `Report.__new__(Report)` raises `AttributeError` on `.title`.

**Bonus:**
- Make `Exporter.registry` per-hierarchy: an `abstract=True` base gets its own fresh registry, so `TextExporter.registry` only holds text formats while `Exporter.registry` still holds everything.
- Write a class decorator `@register_fields` that collects every `Typed` attribute of a class into `cls.__fields__: tuple[str, ...]` in definition order and adds a `__repr__` like `Report(title='Q4', pages=12)`.
