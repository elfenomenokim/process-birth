<div align="center">

<img src="https://raw.githubusercontent.com/elfenomenokim/process-birth/main/docs/logo.svg" width="96" height="96" alt="process-birth logo">

# process-birth

**저장해 둔 PID가 아직 그 프로세스인지 확인합니다.**

[English](https://github.com/elfenomenokim/process-birth/blob/main/README.md) · [설치](#설치) · [처음 쓰기](#처음-쓰기) · [참고 문서](https://github.com/elfenomenokim/process-birth/blob/main/docs/ko/reference.md)

[![PyPI](https://img.shields.io/pypi/v/process-birth?label=pypi)](https://pypi.org/project/process-birth/)
[![tests](https://github.com/elfenomenokim/process-birth/actions/workflows/tests.yml/badge.svg)](https://github.com/elfenomenokim/process-birth/actions/workflows/tests.yml)
[![license](https://img.shields.io/github/license/elfenomenokim/process-birth)](https://github.com/elfenomenokim/process-birth/blob/main/LICENSE)

</div>

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/elfenomenokim/process-birth/main/docs/demo/dark.gif">
    <img src="https://raw.githubusercontent.com/elfenomenokim/process-birth/main/docs/demo/light.gif" width="820" alt="저장한 프로세스는 잠시 뒤에도 같다고 나옵니다. 그 뒤에 시작한 프로세스, 끝난 프로세스, 두 번 다 읽지 못한 경우는 같지 않다고 나옵니다.">
  </picture>
</p>

운영체제는 프로세스 번호를 다시 씁니다. 한 시간 전에 저장한 PID가 지금은 다른 프로그램일 수 있고, `kill`은 그걸 모릅니다. process-birth는 프로세스가 언제 시작했는지를 정수 하나로 읽어서 둘을 구별하게 해 주는 작은 파이썬 모듈입니다.

이럴 때 씁니다.

- 저장해 둔 PID에 신호를 보내거나 종료하기 전에 확인할 때
- 프로세스를 파일에 적어 두고, 내 프로그램이 다시 켜진 뒤에 비교할 때
- 오래된 PID 파일이 아직 내 프로그램을 가리키는지 볼 때

## 왜 쓰나

- **평범한 정수입니다.** UTC 기준 Unix 시간(초)이라서 JSON에 저장하고 나중에 비교하기 쉽습니다.
- **확인할 수 없으면 `False`입니다.** 한쪽이라도 읽지 못하면 `same()`은 `False`입니다. 둘 다 실패해도 그렇습니다.
- **파일 하나입니다.** 파이썬 3.9 이상의 표준 라이브러리만 써서, 서버에 복사해도 됩니다. macOS, Linux, Windows에서 검사합니다.

컴파일된 패키지를 설치할 수 있다면 psutil이 더 많은 일을 합니다. PID 재사용을 스스로 확인하는 `kill()`도 있습니다. [다른 도구 비교](https://github.com/elfenomenokim/process-birth/blob/main/docs/ko/reference.md#다른-도구)를 보세요.

## 설치

```sh
python3 -m venv .venv
.venv/bin/pip install process-birth
```

Windows PowerShell에서는 `py -m venv .venv`, `.venv\Scripts\pip install process-birth` 순서로 설치합니다.

## 처음 쓰기

**1. 아래 내용을 `check.py`로 저장합니다.** 연습용 작업 프로세스 두 개를 띄워 비교합니다.

```python
import subprocess
import sys
import time
import process_birth

COMMAND = [sys.executable, "-c", "import time; time.sleep(60)"]
worker = subprocess.Popen(COMMAND)
saved = process_birth.read(worker.pid)  # PID와 함께 저장해 둘 숫자
print("same worker:", process_birth.same(saved, process_birth.read(worker.pid)))
time.sleep(1.1)
newcomer = subprocess.Popen(COMMAND)  # 같은 PID를 이어받은 프로세스라고 칩니다
print("newcomer:   ", process_birth.same(saved, process_birth.read(newcomer.pid)))
worker.kill()
worker.wait()
print("after exit: ", process_birth.same(saved, process_birth.read(worker.pid)))
newcomer.kill()
```

**2. 실행합니다.** Windows에서는 `.venv\Scripts\python check.py`입니다. 이 예제에서는 저장한 프로세스만, 실행 중일 때만 같다고 나옵니다.

```sh
.venv/bin/python check.py
```

```text
same worker: True
newcomer:    False
after exit:  False
```

**3. 시작 시각을 저장하고, 종료 전에 확인합니다.** `stop.py`로 저장해 같은 방법으로 실행합니다.

```python
import json
import os
import signal
import subprocess
import sys
import process_birth

worker = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(60)"])
with open("worker.json", "w") as file:  # 프로세스를 띄울 때 적어 둡니다
    json.dump({"pid": worker.pid, "born": process_birth.read(worker.pid)}, file)
with open("worker.json") as file:  # 나중에, 종료하기 전에 읽습니다
    saved = json.load(file)
if process_birth.same(saved["born"], process_birth.read(saved["pid"])):
    os.kill(saved["pid"], signal.SIGTERM)  # Windows에서는 바로 강제 종료됩니다
    print("stopped", saved["pid"])
```

## 알아 둘 것

- `None`이나 `False`가 종료의 증거는 아닙니다. 읽지 못했을 수도 있으니, 그것만 보고 저장한 기록을 지우지 마세요.
- 시작 시각은 초 단위입니다. 같은 초에 시작한 두 프로세스는 값이 같습니다.
- 확인과 종료는 두 단계라 아주 짧은 틈이 남습니다. Linux에서는 `os.pidfd_open`을 먼저 열고 확인한 뒤, 그것으로 신호를 보내세요.
- macOS와 Linux에서는 끝난 프로세스도 부모 프로세스가 회수하기 전까지 읽힙니다.
- Linux에서 시스템 시각을 바꾸면, 실행 중인 같은 프로세스가 다르게 보일 수 있습니다.

모든 함수와 입력 형식, 한계는 [참고 문서](https://github.com/elfenomenokim/process-birth/blob/main/docs/ko/reference.md)에 있습니다.

[변경 기록](https://github.com/elfenomenokim/process-birth/blob/main/CHANGELOG.md) · [기여하기](https://github.com/elfenomenokim/process-birth/blob/main/CONTRIBUTING.md) · [보안](https://github.com/elfenomenokim/process-birth/blob/main/SECURITY.md) · [문제 알리기](https://github.com/elfenomenokim/process-birth/issues/new/choose)

---

엉뚱한 프로세스를 종료하지 않게 해 줬다면 [별](https://github.com/elfenomenokim/process-birth) 하나가 다른 사람이 찾는 데 도움이 됩니다.

[MIT 라이선스](https://github.com/elfenomenokim/process-birth/blob/main/LICENSE)
