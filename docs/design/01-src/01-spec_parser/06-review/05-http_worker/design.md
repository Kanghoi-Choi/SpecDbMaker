# http_worker.py 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 소스 파일
- 이름: `http_worker.py`
- 구현 위치: [../../../../../../src/spec_parser/review/http_worker.py](../../../../../../src/spec_parser/review/http_worker.py)
- 역할: http_worker 소스의 선언·import·파일 상태
- 모듈: `spec_parser.review.http_worker`.
- 직접 구현하는 범위: 하위 선언의 배치·import·파일 계약.
- 하위가 담당하는 범위: 아래 함수·자료형·클래스의 계약과 내부 처리.

## 범위·전제·실행 환경

[../../../../design.md](../../../../design.md#범위전제실행-환경)의 Python 3.12 가상환경과 지정 도구 버전을 따른다. 구현 경로는 예정 위치이며 소스·실행 검증 실적은 이 설계서에서 판정하지 않는다.

## 참조 계약

- [../../../../design.md](../../../../design.md): 전체 범위·실행 환경.
- [../../01-types/design.md](../../01-types/design.md): 자료 선언·정규 JSON·해시·불변 취급.

## 사용 조건과 보장

- 사용 전 조건: 참조 모듈의 계약·선언과 적용 라이브러리를 준비한다.
- 정상 완료 시 보장: 아래 공개 선언을 한 곳에서 제공한다. import만으로 PDF·저장·API 작업을 시작하지 않는다.
- 실패 시 보장: import 실패를 전파하며 입력 원문·게시 파일·외부 API를 변경하지 않는다.
- 사용자 책임: 실제 호출·자원 정리의 담당 계약은 각 하위 설계서를 따른다.

## 공개 인터페이스

| 공개 이름 | 종류·역할 | 정의 위치·계약 | 공개 방식 |
| --- | --- | --- | --- |
| `NoRedirect` | HTTP 리다이렉트 거부 | [01-no_redirect/design.md](01-no_redirect/design.md) | 직접 정의 |
| `main` | 파이프로 받은 검수 요청 하나를 전송하고 비밀값 없는 응답 하나를 출력한다. | [02-main/design.md](02-main/design.md) | 직접 정의 |

## import·참조

| 가져오는 대상 | 원본·경로 | 가져오는 조건·시점 | 용도 |
| --- | --- | --- | --- |
| sys; urllib.request; urllib.error; base64; json; email.message; typing.IO | Python 표준 라이브러리 | 항상·실행용 | 파이프·HTTP·타입 계약 |
| json; hashlib; dataclasses.fields, is_dataclass, replace | Python 표준 라이브러리 | C·H 계산 또는 불변 값 구성에 사용하는 실행용 선언 | 해당 함수의 정규 JSON·해시·새 값 구성 |
| spec_parser.types | `spec_parser.types`: [../../01-types/design.md](../../01-types/design.md) | 항상·실행용 | 계약·선언 또는 실제 하위 호출 |

표의 프로젝트 선언은 원본 모듈에서 같은 이름으로 가져온다. 별칭·TYPE_CHECKING 전용·함수 내부 지연 import로 순환을 숨기지 않는다. 타입 표기는 `from __future__ import annotations`로 지연 평가하되 의존 검사에는 포함한다.

## 초기화·진입점

import는 선언만 준비한다. `python -m spec_parser.review.http_worker` 실행 시에만 아래 진입문으로 main 한 번을 호출한다. 호출 하나당 새 프로세스이며 프로세스 내 자동 반복 실행을 하지 않는다.

```python
if __name__ == "__main__":
    raise SystemExit(main())
```

## 상태·외부 변화

HTTP·표준 입출력·종료 코드는 main이 소유한다. 부모 inspect_units가 프로세스·파이프·제한 시간을 관리한다.

## 외부 형식

[02-main/design.md](02-main/design.md)의 입력 길이 프레임과 출력 JSON 계약을 따른다.

## 하위 설계

| 번호·이름 | 종류 | 담당 범위 | 설계서 | 구현 위치 |
| --- | --- | --- | --- | --- |
| 01 `NoRedirect` | 클래스 | HTTP 리다이렉트 거부 | [01-no_redirect/design.md](01-no_redirect/design.md) | [../../../../../../src/spec_parser/review/http_worker.py](../../../../../../src/spec_parser/review/http_worker.py) |
| 02 `spec_parser.review.http_worker.main` | 함수 | 파이프로 받은 검수 요청 하나를 전송하고 비밀값 없는 응답 하나를 출력한다. | [02-main/design.md](02-main/design.md) | [../../../../../../src/spec_parser/review/http_worker.py](../../../../../../src/spec_parser/review/http_worker.py) |

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| `types.py`: [../../01-types/design.md](../../01-types/design.md) | 공통 자료형·예외 선언 및 직렬화 계산 계약 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |

구현 착수를 위해 사용 대상 전체의 구현 완료를 기다리지 않는다. 계약·선언으로 독립 구현하고 실제 연결 검증 시 필요한 구현만 준비한다. 문서 번호는 착수·호출 순서가 아니다.

## 상세 동작

1. 표준 라이브러리·공통 선언을 불러오고 NoRedirect와 main을 선언한다.
2. __name__가 __main__이면 main을 한 번 실행하고 반환 정수로 SystemExit한다. 그렇지 않으면 선언 준비로 종료한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| FILE-01 공개·소유 | 파일 선언과 하위 설계 | 직접 선언은 직속 하위 한 곳에 대응 | AST 선언·경로·문서 목록을 대조한다. |
| FILE-02 import·부작용 | 새 프로세스에서 import | 선언 준비; PDF·결과 저장·외부 API 호출 0회 | 자원 접근 관찰과 실제 소스 import 그래프 검사 |
| FILE-03 완료 조건 | 직속 하위 결과와 파일 연결 | 모든 하위와 파일 자체 구성·연결 검증 충족 | 실적은 설계서 밖에서 확인하며 하위 내부 검증을 중복 작성하지 않는다. |
| FILE-04 진입점 | 고정 프레임으로 -m 실행 | main 1회·정수 종료 코드·응답 한 개 | 로컬 고정 HTTP 서버와 파이프 입출력 대조 |
