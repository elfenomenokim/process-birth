# Changelog

All notable changes to this project are documented here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this project uses
[Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.2.1] - 2026-12-26

### Fixed

- A mistyped or incomplete command (`reed 123`, `read`) now prints the usage and exits 2. Before, an unknown
  command printed its argument as if it were a start time, and a missing argument raised a traceback.
- Windows: `read()` returns `None` for an exited process even while a handle to it is open, such as a parent's
  `Popen`. Before, it still returned the start time.

### Changed

- README rewritten in English and Korean; functions, input formats, limits and measurements moved to
  `docs/reference.md` and `docs/ko/reference.md`.
- `AGENTS.md` no longer says to copy this file over the host copy, which has its own functions now.

## [0.2.0] - 2026-11-20

### Added

- Windows: `read()` returns the creation second from GetProcessTimes. `snapshot()` raises
  `OSError` there instead of failing to find `ps`.
- Linux without `ps`: `read()` and `snapshot()` fall back to `/proc` with the procps
  arithmetic, so the values match `ps -o lstart`.
- `read()` accepts a decimal string PID (`"123"`), as JSON often stores it; booleans
  stay rejected.
- A test suite and the tests workflow on Ubuntu, macOS and Windows.

### Fixed

- `docs/bench/identity.py` no longer rewrites the committed measurement unless run
  with `--write`.
- The package no longer claims "OS Independent"; it lists macOS, Linux and Windows.

## [0.1.0] - 2026-11-19

### Notes

- `feno-remote/host/process_birth.py` stays a byte-identical copy of this file. The release bundler reads host
  modules as Git blobs, so a symlink there would ship the link text instead of the module.

### Added

- `epoch(value, legacy_zone=..., weekdays=None, parse=None)` reduces a `ps` start time, a saved epoch or a
  Korean-locale `ps` line to one UTC second, rejecting a line whose weekday contradicts its date.
- `read(pid)` runs one `ps -p` call under `LC_ALL=C` and `TZ=UTC`; `snapshot()` reads every process in one
  call as `{pid: (birth_epoch, parent_pid)}`.
- `same(first, second)` is true only when both values parse and match; two missing values never match.
- `target_text(value, render=None)` keeps the saved address text shape stable for older values, and can
  render another shape.
- Weekday names and extra date formats are caller arguments (`weekdays=`, `parse=`) instead of a Korean-locale
  assumption, so another `ps` locale is configured rather than patched.
- The module stays one standard-library file, so it can be dropped into a bundle and executed directly.

[Unreleased]: https://github.com/elfenomenokim/process-birth/compare/v0.1.0...HEAD
[0.1.0]: https://github.com/elfenomenokim/process-birth/releases/tag/v0.1.0
