# process-birth 참고 문서

[README](https://github.com/elfenomenokim/process-birth/blob/main/README.ko.md) · [English](https://github.com/elfenomenokim/process-birth/blob/main/docs/reference.md)

```python
import process_birth
```

## 함수

| 함수 | 돌려주는 것 |
| --- | --- |
| `read(pid)` | 실행 중인 프로세스의 시작 시각(UTC 초). 끝났거나 읽지 못하면 `None` |
| `same(a, b, first_zone="local", second_zone="local")` | 두 값이 모두 읽히고 같으면 `True` |
| `snapshot()` | 한 번에 읽은 `{pid: (시작 시각, 부모 pid)}`. Windows에서는 `OSError` |
| `epoch(value, legacy_zone="local")` | 저장한 값이나 `ps` 문자열을 초로 바꾼 것. 모르면 `None` |
| `target_text(value, render=None)` | 예전 버전이 저장하던 `ps` 모양 문자열. 신원 비교용이 아닙니다 |

`pid`는 정수나 숫자만 있는 문자열입니다.

## epoch의 입력

| 입력 | 결과 |
| --- | --- |
| 양의 정수, 숫자 문자열 | 그대로 |
| `Sat Sep 26 11:54:39 2026` | 그 시각의 초 |
| `2026년 9월 26일 토요일 11시 54분 39초` | 같은 시각 |
| 요일이 날짜와 다르거나 그 밖의 문자열 | `None` |

`legacy_zone`은 문자열이 어느 시간대인지 알려 줍니다. `"local"`(기본) 또는 `"UTC"`입니다. 직접 `ps`를 실행한 결과는 보통 현지 시각입니다.

다른 언어의 `ps`는 `weekdays=`(월요일부터 요일 이름 일곱 개)와 `parse=`로 읽습니다. `parse(text)`는 `(년, 월, 일, 요일 또는 None, 시, 분, 초)`나 `None`을 돌려줍니다.

## 명령줄

```sh
python3 -m process_birth snapshot
python3 -m process_birth read PID
python3 -m process_birth epoch "Sat Sep 26 11:54:39 2026" UTC
python3 -m process_birth same A B
python3 -m process_birth target-text 1790423679
```

종료 코드는 성공 0, 값을 모르거나 두 값이 다르면 1, 명령을 잘못 쓰면 2입니다.

## 시각을 읽는 곳

- macOS, Linux: `LC_ALL=C`, `TZ=UTC`로 실행한 `ps -o lstart`.
- `ps`가 없는 Linux(작은 컨테이너): `/proc/<pid>/stat`을 procps와 같은 계산으로 읽습니다.
- Windows: `GetProcessTimes`의 생성 시각. 끝난 프로세스는 handle이 남아 있어도 `None`입니다.

## 한계

- 1초 단위입니다.
- 확인과 신호 사이에 짧은 틈이 있습니다. Linux의 `os.pidfd_open`은 틈 없이 신호를 보냅니다.
- macOS와 Linux의 zombie 프로세스는 시작 시각이 읽힙니다.
- Linux는 부팅 시각에서 계산하므로, 시스템 시각을 바꾸면 값이 달라질 수 있습니다.
- 서머타임이 끝나며 겹치는 한 시간의 현지 시각 문자열은 두 시각 중 하나로 풀립니다. `read()`와 `snapshot()`은 늘 UTC라 영향이 없습니다.
- 권한 확인 수단이 아닙니다. 누가 띄웠는지는 증명하지 않습니다.
- Windows에서는 `snapshot()`을 쓸 수 없습니다. `read()`로 하나씩 읽습니다.

## 잰 값

2026-11-19, macOS arm64(M5 Pro), Python 3.12.8. `docs/bench/identity.json`.

| 항목 | 결과 |
| --- | --- |
| `ps` 한 줄 `epoch()` | 최소 3.46µs, 중앙값 3.92µs (2000번) |
| `snapshot()` | 1077개를 51ms에 |

## 다른 도구

| 필요한 것 | 더 맞는 도구 |
| --- | --- |
| 한 프로그램 안에서 재사용 확인까지 해 주는 종료, CPU·메모리 정보 | [psutil](https://psutil.io/api/#process-class) (`Process.kill()`이 PID 재사용을 확인) |
| Linux에서 틈 없는 신호 | [`os.pidfd_open`](https://docs.python.org/3/library/os.html#os.pidfd_open) |
| 서비스를 띄우고 다시 띄우기 | systemd, launchd |
