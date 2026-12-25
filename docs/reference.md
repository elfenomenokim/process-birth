# process-birth reference

[README](https://github.com/elfenomenokim/process-birth/blob/main/README.md) · [한국어](https://github.com/elfenomenokim/process-birth/blob/main/docs/ko/reference.md)

```python
import process_birth
```

## Functions

| Function | Returns |
| --- | --- |
| `read(pid)` | Start time (UTC seconds) of a running process, or `None` if it is gone or unreadable |
| `same(a, b, first_zone="local", second_zone="local")` | `True` only if both values are readable and equal |
| `snapshot()` | `{pid: (start time, parent pid)}` from one look. Raises `OSError` on Windows |
| `epoch(value, legacy_zone="local")` | A saved value or `ps` text as seconds, or `None` |
| `target_text(value, render=None)` | The `ps`-shaped text older versions saved. Not for identity checks |

`pid` is an integer or a string of digits.

## Input to epoch

| Input | Result |
| --- | --- |
| Positive integer or digit string | itself |
| `Sat Sep 26 11:54:39 2026` | seconds for that instant |
| `2026년 9월 26일 토요일 11시 54분 39초` | the same instant |
| A weekday that does not fit the date, or any other text | `None` |

`legacy_zone` says which time zone the text is in: `"local"` (default) or `"UTC"`. Output from your own `ps` call is normally local time.

For `ps` in another language, pass `weekdays=` (seven names, Monday first) and `parse=`. `parse(text)` returns `(year, month, day, weekday or None, hour, minute, second)` or `None`.

## Command line

```sh
python3 -m process_birth snapshot
python3 -m process_birth read PID
python3 -m process_birth epoch "Sat Sep 26 11:54:39 2026" UTC
python3 -m process_birth same A B
python3 -m process_birth target-text 1790423679
```

Exit code 0 on success, 1 when a value is unknown or two values differ, 2 for a wrong command.

## Where the time comes from

- macOS and Linux: `ps -o lstart` with `LC_ALL=C` and `TZ=UTC`.
- Linux without `ps` (small containers): `/proc/<pid>/stat`, with the same arithmetic as procps.
- Windows: the creation time from `GetProcessTimes`. An exited process is `None`, even while a handle to it is open.

## Limits

- One-second resolution.
- There is a short gap between checking and signalling. On Linux, `os.pidfd_open` signals without it.
- A zombie process on macOS or Linux still reads.
- Linux derives the value from the boot time, so changing the system clock may change it.
- Local-time text from the repeated hour at the end of daylight saving resolves to one of the two instants. `read()` and `snapshot()` always use UTC.
- It is not an authorisation check: it does not prove who started a process.
- Windows has no `snapshot()`. Read one PID at a time with `read()`.

## Numbers

Measured on 2026-11-19 on macOS arm64 (M5 Pro), Python 3.12.8. See `docs/bench/identity.json`.

| What | Result |
| --- | --- |
| `epoch()` on one `ps` line | 3.46 µs min, 3.92 µs median (2000 runs) |
| `snapshot()` | 1077 processes in 51 ms |

## Other tools

| Need | Better fit |
| --- | --- |
| Reuse-checked kill inside one program, plus CPU and memory data | [psutil](https://psutil.io/api/#process-class) (`Process.kill()` checks for PID reuse) |
| Gap-free signals on Linux | [`os.pidfd_open`](https://docs.python.org/3/library/os.html#os.pidfd_open) |
| Starting and restarting services | systemd, launchd |
