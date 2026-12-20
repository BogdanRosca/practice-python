# Day 041: Running external commands with `subprocess` (~5 min)

Test harnesses, build scripts and tooling spend a lot of time shelling out to `git`, `docker`, `kubectl` or another Python. `subprocess.run` is the one entry point you need for 95% of that. Most bugs come from the defaults: output isn't captured, failures don't raise, nothing times out, and `shell=True` invites injection.

## 1. `run` with an argument list

```python
import subprocess, sys

r = subprocess.run(
    [sys.executable, "-c", "print('hi'); import sys; sys.exit(2)"],
    capture_output=True,   # stdout/stderr -> r.stdout / r.stderr (else they go to your terminal)
    text=True,             # str instead of bytes (decoded with the locale encoding; pass encoding="utf-8" to pin it)
    timeout=5,             # seconds; without it a hung child hangs you forever
)
print(r.returncode, repr(r.stdout), r.args)   # 2 'hi\n' [...]
```

- `args` is a **list**: each element reaches the program as exactly one `argv` entry. Spaces, quotes and `$` inside an element are just characters.
- `r` is a `CompletedProcess`. A non-zero exit code **does not raise** unless you pass `check=True`.
- `sys.executable` is the current interpreter. Use it instead of `"python"` so you get the same venv.

## 2. The exceptions you will actually see

```python
import subprocess, sys

try:
    subprocess.run(["no-such-tool"], capture_output=True)
except FileNotFoundError as e:          # the program itself isn't on PATH
    print("missing:", e.filename)

try:
    subprocess.run([sys.executable, "-c", "import sys; sys.exit(3)"], check=True)
except subprocess.CalledProcessError as e:   # only raised with check=True
    print(e.returncode, e.cmd, e.stderr)

try:
    subprocess.run([sys.executable, "-c", "import time; time.sleep(10)"], timeout=0.5)
except subprocess.TimeoutExpired as e:  # run() has already killed the child for you
    print("timed out after", e.timeout, "partial output:", e.output)
```

Both `CalledProcessError` and `TimeoutExpired` subclass `subprocess.SubprocessError`. `FileNotFoundError` does **not**: it's an `OSError`. Libraries usually wrap all three in their own exception hierarchy (see Day 008) so callers catch one base class and still get a useful message.

## 3. stdin, environment and working directory

```python
import os, subprocess, sys

r = subprocess.run(
    [sys.executable, "-c", "import os, sys; print(os.getcwd(), os.environ['MODE'], sys.stdin.read())"],
    input="from stdin",                       # written to the child's stdin, then stdin is closed
    env={**os.environ, "MODE": "test"},       # MERGE: env= replaces the whole environment
    cwd="/tmp",
    capture_output=True, text=True, timeout=5,
)
print(r.stdout)
```

`env={"MODE": "test"}` on its own wipes `PATH`, `HOME`, `VIRTUAL_ENV`, ... and things break in confusing ways. Always start from `os.environ`.

## 4. `shell=True` and `shlex`

```python
import shlex

user_file = "notes.txt; rm -rf ~"
# subprocess.run(f"cat {user_file}", shell=True)   # runs BOTH commands
# subprocess.run(["cat", user_file])               # one odd filename, nothing else runs

print(shlex.join(["git", "commit", "-m", "it's done"]))   # git commit -m 'it'"'"'s done'
print(shlex.split("grep -n 'hello world' a.txt"))         # ['grep', '-n', 'hello world', 'a.txt']
```

- Use `shell=True` only for a fixed command string that really needs pipes or globs, and never with interpolated input.
- `shlex.join` turns an argument list into a copy-pasteable string for logs and error messages. `shlex.split` goes the other way for config values like `"pytest -x -q"`.

## 5. When `run` isn't enough: `Popen`

`run` waits for the child and buffers all output. To stream a long-running process line by line, use `Popen` as a context manager:

```python
with subprocess.Popen(args, stdout=subprocess.PIPE, text=True) as p:
    for line in p.stdout:
        print("child:", line, end="")
print(p.returncode)
```

## Pitfalls
- Forgetting `timeout`: CI jobs hang for hours on a prompt waiting for stdin.
- Ignoring `returncode` without `check=True`: the step "passes" while the tool failed.
- `capture_output=True` without `text=True` gives you `bytes`, and `"error" in r.stdout` raises `TypeError`.
- Using `stdout=PIPE` with `Popen` and then only calling `wait()`: if the pipe buffer fills, both processes deadlock. Use `communicate()` or `run`.
- Passing a single string without `shell=True` (`run("git status")`) on POSIX looks for a program literally named `git status`.
