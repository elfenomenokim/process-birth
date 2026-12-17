#!/usr/bin/env python3
"""Follow one process from start to exit and compare it by birth second.

Run from the repository root: python3 docs/demo/identity.py
"""
import subprocess
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import process_birth

worker = subprocess.Popen(["sleep", "60"])
saved = process_birth.read(worker.pid)
print(f"saved    pid {worker.pid}  born {saved}", flush=True)

time.sleep(1.2)
now = process_birth.read(worker.pid)
print(f"later    pid {worker.pid}  born {now}  same process: {process_birth.same(saved, now)}", flush=True)

# The OS reuses numbers; a process born later stands in for the next owner of that PID.
newcomer = subprocess.Popen(["sleep", "60"])
other = process_birth.read(newcomer.pid)
print(f"newcomer pid {newcomer.pid}  born {other}  same process: {process_birth.same(saved, other)}", flush=True)
time.sleep(0.8)

for process in (worker, newcomer):
    process.terminate()
    process.wait()
gone = process_birth.read(worker.pid)
print(f"exited   pid {worker.pid}  born {str(gone):<10}  same process: {process_birth.same(saved, gone)}")
print(f"two failed reads                     same process: {process_birth.same(None, None)}")
