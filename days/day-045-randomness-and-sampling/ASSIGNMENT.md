# Assignment 045: a fair Secret Santa (~15 min)

Write everything in `solution.py` in this folder. Standard library only. Every function takes the generator as `rng: random.Random`; never call the module-level `random.xxx()` functions. Paste the self-check below under `if __name__ == "__main__":` and run `python solution.py`.

**Part 1: `secret_santa(people: list[str], rng: random.Random) -> dict[str, str]` (~5 min)**

Return who gives a present to whom, as `{giver: receiver}`. Names are unique.

1. Everyone gives exactly once and receives exactly once, and nobody draws themselves.
2. Fewer than 2 people raises `ValueError`.
3. Don't modify the caller's list.

Hint: you don't need to retry until it works. Imagine everybody standing in a circle in random order.

**Part 2: `weighted_pick(weights: dict[str, int], rng: random.Random) -> str` (~5 min)**

Return one key, chosen with probability proportional to its weight. Write it yourself, without `rng.choices`.

- Weights are `int`s `>= 0`. A key with weight 0 is never picked, wherever it is in the dict.
- An empty dict, or weights that are all 0, raises `ValueError`.

**Part 3: `reservoir_sample(items: Iterable[T], k: int, rng: random.Random) -> list[T]` (~5 min)**

Return `k` items chosen uniformly from any iterable, including a generator, in one pass. Never store more than `k` items. If there are fewer than `k` items, return them all. Assume `k >= 0`.

**Bonus:** add `couples: list[set[str]]` to `secret_santa`, so that partners never draw each other. What should happen when no valid draw exists, for example with only one couple? How would you make sure it doesn't loop forever?

**Self-check, paste under `__main__`** (with `import random` and `from collections import Counter` at the top of the file):

```python
def raises_value_error(func, *args) -> bool:
    try:
        func(*args)
    except ValueError:
        return True
    return False

rng = random.Random(2024)

# Part 1
people = ["ana", "bob", "cat", "dan"]
for _ in range(500):
    draw = secret_santa(people, rng)
    assert set(draw) == set(draw.values()) == set(people)
    assert all(giver != receiver for giver, receiver in draw.items())
assert people == ["ana", "bob", "cat", "dan"]                   # input untouched
assert secret_santa(["ana", "bob"], rng) == {"ana": "bob", "bob": "ana"}
assert secret_santa(people, random.Random(1)) == secret_santa(people, random.Random(1))
assert raises_value_error(secret_santa, ["ana"], rng)
ana = Counter(secret_santa(people, rng)["ana"] for _ in range(6000))
assert all(1750 < ana[name] < 2250 for name in ("bob", "cat", "dan"))        # fair: about 2000 each

# Part 2
picks = Counter(weighted_pick({"no": 0, "a": 1, "never": 0, "b": 3, "zero": 0}, rng) for _ in range(8000))
assert set(picks) == {"a", "b"}
assert 1750 < picks["a"] < 2250                                 # about 1 in 4
assert raises_value_error(weighted_pick, {}, rng)
assert raises_value_error(weighted_pick, {"a": 0}, rng)

# Part 3
assert sorted(reservoir_sample([1, 2], 5, rng)) == [1, 2]
assert reservoir_sample(iter("abc"), 0, rng) == []
assert len(set(reservoir_sample((n for n in range(1000)), 10, rng))) == 10
seen = Counter()
for _ in range(10_000):
    seen.update(reservoir_sample(iter(range(10)), 3, rng))
assert all(2700 < seen[n] < 3300 for n in range(10))            # fair: about 3000 each
print("all checks passed")
```
