# spec_parser.structure.spdm_figures._log_example 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.spdm_figures._log_example`
- 구현 위치: [../../../../../../../src/spec_parser/structure/spdm_figures.py](../../../../../../../src/spec_parser/structure/spdm_figures.py)
- 동작: 측정 로그 확인 예시의 두 열과 표처럼 탐지된 안쪽 상자들을 함께 확인한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출. 제너레이터가 아니다.

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md#범위전제실행-환경)의 Python 3.12 가상환경과 도구 버전을 적용한다.

## 참조 계약

- [../01-diagram/design.md](../01-diagram/design.md)의 `Diagram` 보존할 영역과 표제 및 원문 근거
- [../../../01-types/08-tablecandidate/design.md](../../../01-types/08-tablecandidate/design.md)의 `TableCandidate` 원문 격자와 표의 칸 후보
- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)의 `Box` 원문 좌표 네 개로 나타낸 영역
- [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md)의 `Line` 원문 문자와 줄의 배치
- [../02-_rectangles/design.md](../02-_rectangles/design.md)의 내부 상자의 경계 수집
- [../11-_inset_sequence/design.md](../11-_inset_sequence/design.md)의 한 열의 도형 대조

## 사용 조건과 보장

- 사용 전 조건: 모든 원문 자료는 한 문서에서 읽은 가시 좌표와 식별자를 유지한다.
- 정상 완료 시 보장: 지정한 모든 조건을 만족할 때에만 참이다.
- 실패 시 보장: 근거가 모자라거나 충돌하면 거짓이다. 예기치 않은 내부 예외는 호출자에게 전달한다.
- 호출자 책임: 입력 자료를 보존하고 보류 시 기존 후보를 사용한다.

## 호출 정의

```python
def _log_example(diagram: Diagram) -> bool:
    ...
```

모듈 함수이므로 암묵적인 수신 객체가 없다. 모든 인자는 선언 순서를 따르며 생략할 수 없다.

## 매개변수

### 필수 매개변수

- `diagram`
  - 타입: `Diagram`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 해당 쪽과 표제의 위치 및 간섭을 확인한 그림 후보

## 반환값

- 정확한 타입: `bool`
- 지정한 모든 조건을 만족할 때에만 참이다.
- 근거가 모자라거나 충돌하면 거짓이다.

## 상태·외부 변화

입력과 그 내부 자료를 변경하지 않는다. 파일이나 네트워크에 접근하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../01-diagram/design.md](../01-diagram/design.md) | `Diagram` 보존할 영역과 표제 및 원문 근거 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/08-tablecandidate/design.md](../../../01-types/08-tablecandidate/design.md) | `TableCandidate` 원문 격자와 표의 칸 후보 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md) | `Box` 원문 좌표 네 개로 나타낸 영역 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md) | `Line` 원문 문자와 줄의 배치 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../02-_rectangles/design.md](../02-_rectangles/design.md) | 내부 상자의 경계 수집 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../02-_rectangles/design.md](../02-_rectangles/design.md) | 내부 상자의 경계 수집 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../11-_inset_sequence/design.md](../11-_inset_sequence/design.md) | 한 열의 도형 대조 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../11-_inset_sequence/design.md](../11-_inset_sequence/design.md) | 한 열의 도형 대조 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. 원문 96획과 13줄, 셋씩 나뉜 다섯 표 후보를 요구한다. 누락된 칸이 있으면 보류한다.
2. [../02-_rectangles/design.md](../02-_rectangles/design.md)에서 도해의 닫힌 상자를 구한 뒤 외곽 자체를 뺀다. 외곽의 가로 중심을 기준으로 상자·줄·표의 가로 중심이 왼쪽에 있는지 나눈다. 줄은 위쪽 기준으로 정렬한다.
3. [../11-_inset_sequence/design.md](../11-_inset_sequence/design.md)에 각 열의 상자·줄·표 후보, 그림 전체의 선과 큰 상자 개수를 전달한다. 왼쪽 3개와 오른쪽 4개의 상자 열을 모두 확인해야 한다. 글이나 기호의 값을 계산하거나 고치지 않는다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| example-pair | 인쇄된 예시의 두 열 | 참 | 실제 판본의 바깥 사각형과 안쪽의 선·표 후보를 대조한다. |
| example-ambiguous | 다른 표제, 열 간에 잘못 이동한 상자, 끊긴 연결 | 거짓 또는 상위 단계에서 보류 | 열 구분과 상자 안팎을 바꿔 비교한다. |
