<div align="center">

<img src="https://raw.githubusercontent.com/elfenomenokim/process-birth/main/docs/logo.svg" width="96" height="96" alt="process-birth logo">

# process-birth

**Check that a PID still belongs to the process you saved.**

[한국어](https://github.com/elfenomenokim/process-birth/blob/main/README.ko.md) · [Install](#install) · [First use](#first-use) · [Reference](https://github.com/elfenomenokim/process-birth/blob/main/docs/reference.md)

[![PyPI](https://img.shields.io/pypi/v/process-birth?label=pypi)](https://pypi.org/project/process-birth/)
[![tests](https://github.com/elfenomenokim/process-birth/actions/workflows/tests.yml/badge.svg)](https://github.com/elfenomenokim/process-birth/actions/workflows/tests.yml)
[![license](https://img.shields.io/github/license/elfenomenokim/process-birth)](https://github.com/elfenomenokim/process-birth/blob/main/LICENSE)

</div>

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/elfenomenokim/process-birth/main/docs/demo/dark.gif">
    <img src="https://raw.githubusercontent.com/elfenomenokim/process-birth/main/docs/demo/light.gif" width="820" alt="A saved process still matches a moment later. A process started after it, the exited process and two failed reads do not match.">
  </picture>
</p>

The system reuses process numbers. A PID you saved an hour ago can now be someone else's program, and `kill` will not notice. process-birth is a small Python module that reads when a process started, as one whole number, so you can tell the two apart.

Use it to:

- check a saved PID before you signal or kill it
- keep a process's identity in a file and compare it after your program restarts
- tell whether an old PID file still points at your program

## Why use it

- **A plain integer.** Unix seconds in UTC, easy to save in JSON and compare later.
- **Unknown never matches.** If either read fails, `same()` is `False`, even when both fail.
- **One file.** Python 3.9+, standard library only; you can copy it to a server. CI tests macOS, Linux and Windows.

If you can install a compiled package, psutil does more, including a `kill()` that checks for reuse itself: see the [comparison](https://github.com/elfenomenokim/process-birth/blob/main/docs/reference.md#other-tools).

## Install

```sh
python3 -m venv .venv
.venv/bin/pip install process-birth
```

In Windows PowerShell, install with `py -m venv .venv` and `.venv\Scripts\pip install process-birth`.

## First use

**1. Put this in `check.py`.** It starts two throwaway workers and compares them.

```python
import subprocess
import sys
import time
import process_birth

COMMAND = [sys.executable, "-c", "import time; time.sleep(60)"]
worker = subprocess.Popen(COMMAND)
saved = process_birth.read(worker.pid)  # keep this number with the PID
print("same worker:", process_birth.same(saved, process_birth.read(worker.pid)))
time.sleep(1.1)
newcomer = subprocess.Popen(COMMAND)  # stands in for the next owner of the PID
print("newcomer:   ", process_birth.same(saved, process_birth.read(newcomer.pid)))
worker.kill()
worker.wait()
print("after exit: ", process_birth.same(saved, process_birth.read(worker.pid)))
newcomer.kill()
```

**2. Run it** (Windows: `.venv\Scripts\python check.py`). Here only the saved worker matches, and only while it runs.

```sh
.venv/bin/python check.py
```

```text
same worker: True
newcomer:    False
after exit:  False
```

**3. Save it, then check before you stop.** Put this in `stop.py` and run it the same way:

```python
import json
import os
import signal
import subprocess
import sys
import process_birth

worker = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(60)"])
with open("worker.json", "w") as file:  # when you start a process
    json.dump({"pid": worker.pid, "born": process_birth.read(worker.pid)}, file)
with open("worker.json") as file:  # later, before you stop it
    saved = json.load(file)
if process_birth.same(saved["born"], process_birth.read(saved["pid"])):
    os.kill(saved["pid"], signal.SIGTERM)  # on Windows this ends it at once
    print("stopped", saved["pid"])
```

## Before you use it

- `None` or `False` does not prove the process ended: it may be unreadable. Do not delete records because of it.
- Start times are whole seconds. Two processes started in the same second have the same value.
- The check and the kill are two steps, so a tiny gap remains. On Linux, open `os.pidfd_open` first, check, then signal through it.
- On macOS and Linux, a finished process still reads until its parent collects it.
- On Linux, changing the system clock may make a running process look like a different one.

Every function, format and limit is in the [reference](https://github.com/elfenomenokim/process-birth/blob/main/docs/reference.md).

[Changelog](https://github.com/elfenomenokim/process-birth/blob/main/CHANGELOG.md) · [Contributing](https://github.com/elfenomenokim/process-birth/blob/main/CONTRIBUTING.md) · [Security](https://github.com/elfenomenokim/process-birth/blob/main/SECURITY.md) · [Report a problem](https://github.com/elfenomenokim/process-birth/issues/new/choose)

---

If it kept you from killing the wrong process, a [star](https://github.com/elfenomenokim/process-birth) helps others find it.

[MIT licence](https://github.com/elfenomenokim/process-birth/blob/main/LICENSE)
