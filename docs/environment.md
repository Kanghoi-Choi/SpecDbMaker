# Python 3.12 환경 준비

## 관리 대상

- 직접 의존성과 패키지 정의의 단일 원본: [../pyproject.toml](../pyproject.toml).
- Windows Python 3.12 실행 의존성 lock 파일: [../requirements-win-py312.lock](../requirements-win-py312.lock).
- 환경 계약: [design/design.md](design/design.md#python-312-환경과-의존성-관리).
- 검증 기록·상세 JSON·로그는 `.work/` 아래에 로컬로 보관하고 Git에 커밋하지 않는다. 원본 PDF는 `.sources/`에 둔다.

Python 범위는 `>=3.12,<3.13`이다. 가상환경의 기반은 프로젝트 외부에 독립적으로 설치한 Python이어야 한다. 앱 캐시·다른 가상환경을 기반으로 사용하거나 시스템 site-packages를 공유하지 않는다. 생성한 가상환경을 다른 경로로 옮겨 사용하지 않는다.

[../src/spec_parser/api.py](../src/spec_parser/api.py)의 `parse_pdf`는 기존 Python 3.12 가상환경과 고정 실행 의존성을 사용한다. [../src/spec_parser/bundle_store](../src/spec_parser/bundle_store)의 저장·재읽기와 [../src/spec_parser/review](../src/spec_parser/review)의 상태 계산에도 추가 설치가 필요 없다. 사용 예시는 [../README.md](../README.md)에 있다. 출력 경로의 부모에 쓰기 권한이 필요하며, 같은 묶음에 대한 쓰기는 Windows에서 `msvcrt`, POSIX에서 `fcntl`의 비차단 잠금으로 제어한다. 제품 UI와 CLI는 아직 제공하지 않는다.

하위 패키지만 사용할 때는 [../src/spec_parser/types.py](../src/spec_parser/types.py)의 공통 자료형을 준비하고 [../src/spec_parser/structure](../src/spec_parser/structure)와 [../src/spec_parser/pdf_source](../src/spec_parser/pdf_source)의 `resolve_profile → read_pdf → parse_document → render_regions` 순서로 호출한다. 대표 7종 1,303쪽 검증은 이 하위 구조 파싱과 무결성 검사에 해당한다. 상세 원문 대조·영역 결과와 남은 미확정 항목은 로컬 검토 기록에서 구분한다.

배포 식별자는 `spec-parser`, 초기 패키징 버전은 `0.0.0`이며 전체 기능 구현 완료나 외부 배포를 뜻하지 않는다. 빌드 도구는 pyproject.toml의 별도 build-system에 고정하며 실행 의존성 lock 파일에 섞지 않는다. 검증은 기존 `.venv/Scripts/python.exe`를 명시해 실행하고 원문·중간 JSON·검토 이미지·로그는 각각 `.sources/`와 `.work/`에 보존한다. 구조 결과의 유효한 uncertain/unread와 원문 정답 재현 성공은 구분한다.

## Windows 설치

PowerShell에서 프로젝트 루트로 이동해 실행한다. 명령마다 종료 코드가 0인지 확인한다.

1. 독립 Python 설치를 확인한다. Python 설치 관리자를 사용하는 PC라면 다음과 같이 설치·확인할 수 있다. `py list --online 3.12`에서 실제 제공 패치 버전을 확인한다. 특정 버전 고정이 필요한 검증은 기록과 같은 패치·아키텍처를 사용한다.

```powershell
py list --online 3.12
py install 3.12-64
$basePython = (& py -V:3.12-64 -c 'import sys; print(sys.executable)').Trim()
& $basePython -c 'import sys; assert sys.version_info[:2] == (3, 12); assert sys.prefix == sys.base_prefix; print(sys.version); print(sys.executable)'
```

2. 기존 `.venv`가 있으면 먼저 pyvenv.cfg, 설치 목록, 사용자 파일·추가 도구를 조사한다. 교체 대상의 절대경로가 현재 프로젝트의 `.venv`인지와 링크 여부를 확인하고, 필요한 내용 또는 폴더 전체를 `.work/`에 보존한 다음 기존 폴더를 제거한다. 백업은 보관용이며 이동한 가상환경을 실행하지 않는다. 아래 명령은 기존 폴더를 자동 삭제하지 않는다.

```powershell
if (Test-Path -LiteralPath .venv) { throw '기존 .venv의 경로와 보존 내용을 확인한 뒤 교체하세요.' }
& $basePython -m venv .venv
& .venv\Scripts\python.exe -m pip --isolated install --index-url https://pypi.org/simple --only-binary=:all: -r requirements-win-py312.lock
& .venv\Scripts\python.exe -m pip check
```

3. 프로젝트 설치 전에 lock 파일과 설치 버전의 일치 여부 및 환경 격리를 확인한다. 표준 라이브러리를 기반 설치에서 읽는 것은 정상이다. 외부 site-packages가 경로에 들어가면 안 된다.

```powershell
@"
import site
import subprocess
import sys
from pathlib import Path

assert sys.version_info[:2] == (3, 12)
assert Path(sys.prefix) == Path('.venv').resolve()
assert sys.prefix != sys.base_prefix
assert not (Path(sys.base_prefix) / 'pyvenv.cfg').exists()
assert not site.ENABLE_USER_SITE
assert 'include-system-site-packages = false' in (Path(sys.prefix) / 'pyvenv.cfg').read_text(encoding='utf-8')
assert all(Path(p).is_relative_to(Path(sys.prefix)) for p in sys.path if 'site-packages' in p.lower())
actual = subprocess.check_output([sys.executable, '-m', 'pip', 'freeze'], text=True).splitlines()
assert actual == Path('requirements-win-py312.lock').read_text(encoding='utf-8').splitlines()
print(sys.version, sys.base_prefix, sep='\n')
"@ | & .venv\Scripts\python.exe -
```

4. 최소 패키지를 같은 환경에 설치한다. `--no-deps`로 검증된 실행 의존성을 유지한다. setuptools는 격리된 임시 빌드 환경에서만 설치된다. 아래 코드의 임시 빌드 위치도 `.work/`다.

```powershell
@"
import os
import subprocess
import sys
from pathlib import Path

work = Path('.work/package-build').resolve()
work.mkdir(parents=True, exist_ok=True)
environment = dict(os.environ, TEMP=str(work), TMP=str(work))
subprocess.run([sys.executable, '-m', 'pip', '--isolated', 'install', '--index-url', 'https://pypi.org/simple', '--no-deps', '-e', '.'], env=environment, check=True)
"@ | & .venv\Scripts\python.exe -
& .venv\Scripts\python.exe -I -c 'import spec_parser; print(spec_parser.__file__)'
& .venv\Scripts\python.exe -m pip check
```

프로젝트 설치 후에는 `pip freeze --exclude spec-parser`의 결과를 lock 파일과 비교한다. 빌드 백엔드·개발 도구를 최종 환경에 추가할 필요는 없다. 이후 도구를 추가한 환경의 freeze로 실행 의존성 lock 파일을 덮어쓰지 않는다. 활성화 여부나 PATH에 의존하지 않고 `.venv\Scripts\python.exe`를 명시한다.

## 직접 의존성 갱신과 lock 파일 생성

1. 각 패키지의 공식 PyPI JSON 배포 목록과 공식 문서에서 Python 3.12 지원을 확인한다. PEP 440 사전 공개판·개발판을 제외하고, 파일별 yanked=false·Requires-Python·Windows AMD64 wheel 태그를 확인한다. 이 조건을 만족하는 최신 정식판을 실제 설치 후보로 선정한다.
2. [../pyproject.toml](../pyproject.toml)의 dependencies만 수정한다. lock 파일의 직접 의존성 줄을 따로 편집하지 않는다.
3. 비어 있는 새 경로에 검증 환경을 만든다. 아래 환경에는 프로젝트·개발 도구를 설치하지 않는다. 이미 경로가 있으면 새 검증 경로를 선택한다.

```powershell
if (Test-Path -LiteralPath .work\dependency-check) { throw '새 검증 경로를 사용하세요.' }
& $basePython -m venv .work\dependency-check
@"
import subprocess
import sys
import tomllib
from pathlib import Path

project = tomllib.loads(Path('pyproject.toml').read_text(encoding='utf-8'))
subprocess.run([sys.executable, '-m', 'pip', '--isolated', 'install', '--index-url', 'https://pypi.org/simple', '--only-binary=:all:', *project['project']['dependencies']], check=True)
"@ | & .work\dependency-check\Scripts\python.exe -
& .work\dependency-check\Scripts\python.exe -m pip check
```

4. 설계의 ENV-01과 원문 추출·영역 생성에서 사용하는 API를 검증한다. 고정 자료의 페이지 Rotate 0/90/180/270, 문자 방향 0/90/180/270, 비영점 CropBox, UserUnit=2, 원본 불변, 영역 PDF·PNG와 대표 원문·TCG 세로 표 제목을 확인한다. 검증에 사용한 절차·정답·원문 해시·결과는 `.work/` 아래에 기록한다. 패키지 import 성공만으로 완료 판정하지 않는다.
5. 검증을 통과한 깨끗한 환경에서 다음과 같이 pip freeze 출력을 그대로 쓴다. Python 3.12의 pip 자체는 freeze 기본 출력에서 제외된다. 간접 의존성은 포함되며 프로젝트·개발 도구는 아직 설치되지 않아야 한다.

```powershell
& .work\dependency-check\Scripts\python.exe -c 'import pathlib,subprocess,sys; pathlib.Path("requirements-win-py312.lock").write_bytes(subprocess.check_output([sys.executable,"-m","pip","freeze"]))'
```

6. 위 Windows 설치 절차대로 최종 `.venv`를 그 경로에서 재생성하고 lock 파일로 재설치한다. lock 파일과 설치 버전의 일치 여부·환경 격리·pip check·PDF 검증을 반복한다. 직접 버전이 바뀌면 관련 설계의 버전 표도 함께 갱신한다.

이 lock 파일은 설치된 배포 버전을 고정한 pip freeze 생성물이다. wheel 해시를 강제하는 설치 파일은 아니며, 검증 시 실제 받은 wheel의 해시는 별도 기록한다. pip·빌드 도구·Python 패치 버전은 실행 의존성 lock 파일과 구분해 기록한다.

## Linux 후속 작업

Linux에서는 독립 Python 3.12로 깨끗한 환경을 만들고 같은 직접 명세를 설치·검증한 뒤 `requirements-linux-py312.lock`을 생성한다. Windows lock 파일을 복사해 Linux 검증 완료로 취급하지 않는다. 현재 Linux lock 파일은 생성하지 않는다.
