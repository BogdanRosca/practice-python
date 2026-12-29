# Day 050: Finite state machines (~5 min)

Many bugs come from an object being in a situation nobody planned for: an order that is both cancelled and shipped, a test run that finishes before it starts. A state machine makes those situations impossible to reach, or at least loud when something tries.

## 1. The problem with flags

```python
class Job:
    def __init__(self):
        self.started = False
        self.finished = False
        self.cancelled = False
```

Three booleans give 8 combinations, and only about 4 mean anything. What is `finished=True, started=False`? Every method has to defend itself against the nonsense ones, and one of them will forget.

Use **one** state instead, and list the moves that are legal. A finite state machine is just:

- a fixed set of **states** (`queued`, `running`, `done`)
- **events** that may happen (`start`, `finish`)
- **transitions**: "in this state, this event leads to that state"

## 2. Put the rules in data

You could write an `if`/`elif` chain, but a dict keyed by `(state, event)` is shorter and shows every rule in one place:

```python
JOB = {
    ("queued", "start"): "running",
    ("queued", "cancel"): "cancelled",
    ("running", "finish"): "done",
    ("running", "cancel"): "cancelled",
}

state = "queued"
for event in ["start", "finish"]:
    state = JOB[state, event]
assert state == "done"
```

A pair that is missing from the table is an illegal move. `done` never appears on the left, so nothing can happen after it: it is a **terminal** state.

## 3. The table can answer questions

Because the rules are data, you can inspect them without running anything:

```python
def events_from(table, state):
    return sorted(event for (source, event) in table if source == state)

assert events_from(JOB, "queued") == ["cancel", "start"]
assert events_from(JOB, "done") == []

states = {source for source, _ in JOB} | set(JOB.values())
terminal = states - {source for source, _ in JOB}
assert terminal == {"done", "cancelled"}
```

The table is also a graph: states are nodes, events are labelled arrows. Follow the arrows from the start state and you find every state that can really happen. Any state you didn't visit is dead, usually because of a typo or a forgotten transition. To follow them, keep a `seen` set and a list of states still to visit.

## Pitfalls

- **Ignoring illegal events.** `table.get((state, event), state)` stays put and hides the bug. Raise an error that names both the state and the event.
- **Changing state before the lookup succeeds.** A rejected event must leave the machine exactly as it was.
- **A public, writable `state`.** If callers can assign `job.state = "done"`, the table protects nothing. Expose a read-only property, like `Money.amount` on Day 002.
- **Collecting states only from the left side.** Terminal states appear only as targets, so you'd miss them.
- **Using one for everything.** Two states and one event is a boolean. Reach for a machine when you have several flags that depend on each other.

In larger code, make the states an `Enum`, so that a typo fails immediately. Plain strings keep today's exercise short.
