# Assignment 041: a small, safe command runner (~15 min)

Write everything in `solution.py` in this folder. Standard library only. Finish with the asserts below under `if __name__ == "__main__":` and run `python solution.py`. All the commands are run with `sys.executable`, so this works the same on any OS.

**Part 1: result type and exceptions (~3 min)**

```python
@dataclass(frozen=True)
class CmdResult:
    args: tuple[str, ...]
    returncode: int
    stdout: str
    stderr: str

    @property
    def ok(self) -> bool: ...          # True when returncode == 0
```

An exception hierarchy:
- `CommandError(Exception)`: the base class
- `CommandNotFound(CommandError)`: the program doesn't exist
- `CommandTimeout(CommandError)`: has a `.timeout` attribute (the float you passed)
- `CommandFailed(CommandError)`: has a `.result` attribute (the `CmdResult`)

**Part 2: `run` (~9 min)**

```python
def run(
    args: Sequence[str | os.PathLike[str]],
    *,
    timeout: float = 10.0,
    input: str | None = None,
    env: Mapping[str, str] | None = None,
    cwd: str | os.PathLike[str] | None = None,
    check: bool = False,
) -> CmdResult: ...
```

- If `args` is a `str` (or `bytes`), raise `TypeError`. You want an argument list, never a shell string.
- Convert each argument with `os.fspath`, so `Path` objects work. `CmdResult.args` holds a tuple of `str`.
- Capture output as text. Never use `shell=True`.
- `env` holds **extra** variables layered on top of `os.environ` (the child still sees `PATH`).
- `FileNotFoundError` → raise `CommandNotFound`. `subprocess.TimeoutExpired` → raise `CommandTimeout`. In both cases chain the original exception with `raise ... from e`.
- With `check=True` and a non-zero exit, raise `CommandFailed`. Its message must be:
  `"<shlex.join(args)> exited with <code>: <last 5 lines of stderr, joined with ' | '>"`.
  Otherwise return the `CmdResult` whatever the exit code.

**Part 3: `describe` (~3 min)**

```python
def describe(args: Sequence[str | os.PathLike[str]]) -> str: ...
```

Returns a copy-pasteable shell string for logs (hint: one call to `shlex`).

**Self-check, paste under `__main__`:**

```python
import sys, tempfile
from pathlib import Path

PY = sys.executable

# Part 1 + basic run
r = run([PY, "-c", "print('hi')"])
assert r.ok and r.returncode == 0 and r.stdout == "hi\n" and r.stderr == ""
assert isinstance(r.args, tuple) and r.args[0] == PY

# non-zero exit doesn't raise without check
r = run([PY, "-c", "import sys; sys.stderr.write('bad'); sys.exit(3)"])
assert (r.ok, r.returncode, r.stderr) == (False, 3, "bad")

# stdin, extra env merged with os.environ, cwd
assert run([PY, "-c", "import sys; print(sys.stdin.read().upper())"], input="abc").stdout == "ABC\n"
out = run([PY, "-c", "import os; print(os.environ['GREETING'], 'PATH' in os.environ)"],
          env={"GREETING": "hello"}).stdout
assert out == "hello True\n", out
with tempfile.TemporaryDirectory() as d:
    script = Path(d) / "where.py"
    script.write_text("import os; print(os.path.basename(os.getcwd()))")
    r = run([PY, script], cwd=d)                 # Path argument + cwd
    assert r.stdout.strip() == Path(d).name and r.args[1] == str(script)

# shell strings are rejected
try:
    run("echo hi")
    raise AssertionError("expected TypeError")
except TypeError:
    pass

# missing program
try:
    run(["definitely-not-a-real-command-041"])
    raise AssertionError("expected CommandNotFound")
except CommandNotFound as e:
    assert isinstance(e, CommandError) and isinstance(e.__cause__, FileNotFoundError)

# timeout
try:
    run([PY, "-c", "import time; time.sleep(5)"], timeout=0.3)
    raise AssertionError("expected CommandTimeout")
except CommandTimeout as e:
    assert e.timeout == 0.3 and isinstance(e, CommandError)

# check=True: message has the command, the code and only the stderr tail
noisy = "import sys; [print(f'line{i}', file=sys.stderr) for i in range(10)]; sys.exit(4)"
try:
    run([PY, "-c", noisy], check=True)
    raise AssertionError("expected CommandFailed")
except CommandFailed as e:
    msg = str(e)
    assert e.result.returncode == 4 and not e.result.ok
    assert "exited with 4" in msg and msg.endswith("line5 | line6 | line7 | line8 | line9"), msg
    assert "line4" not in msg
    assert describe([PY, "-c", noisy]) in msg

# a shell-looking argument is just data
assert run([PY, "-c", "import sys; print(sys.argv[1])", "$HOME; echo pwned"]).stdout == "$HOME; echo pwned\n"

# Part 3
assert describe(["echo", "hello world", "it's"]) == "echo 'hello world' 'it'\"'\"'s'"
assert describe(["ls", Path("/tmp")]) == "ls /tmp"
print("all good")
```

**Bonus (if time remains)**
1. Add `stream(args, on_line: Callable[[str], None], *, timeout: float) -> int` using `Popen` that calls `on_line` for each stdout line as it arrives and returns the exit code. How do you enforce the timeout when you're blocked in `for line in p.stdout`? (Hint: a deadline check per line isn't enough if the child goes quiet.)
2. Add a `retries: int = 0` option to `run` that retries only on `CommandFailed`, never on `CommandNotFound`. Why is retrying a timeout a judgement call?
