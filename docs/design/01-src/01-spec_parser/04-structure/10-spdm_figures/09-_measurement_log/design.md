# spec_parser.structure.spdm_figures._measurement_log 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.spdm_figures._measurement_log`
- 구현 위치: [../../../../../../../src/spec_parser/structure/spdm_figures.py](../../../../../../../src/spec_parser/structure/spdm_figures.py)
- 동작: SPDM 측정 응답과 로그 표의 열과 행을 연결하는 그림을 확인한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출. 제너레이터가 아니다.

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md#범위전제실행-환경)의 Python 3.12 가상환경과 도구 버전을 적용한다.

## 참조 계약

- [../01-diagram/design.md](../01-diagram/design.md)의 `Diagram` 보존할 영역과 표제 및 원문 근거
- [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md)의 `Line` 원문 문자와 줄의 배치
- [../../../01-types/08-tablecandidate/design.md](../../../01-types/08-tablecandidate/design.md)의 `TableCandidate` 원문 격자와 표의 칸 후보
- [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md)의 `Edge` 선 조각과 방향
- [../08-_log_indices/design.md](../08-_log_indices/design.md)의 두 격자에서 맞물리는 행의 인쇄된 번호와 위치 확인

## 사용 조건과 보장

- 사용 전 조건: 모든 원문 자료는 한 문서에서 읽은 가시 좌표와 식별자를 유지한다.
- 정상 완료 시 보장: 지정한 모든 조건을 만족할 때에만 참이다.
- 실패 시 보장: 근거가 모자라거나 충돌하면 거짓이다. 예기치 않은 내부 예외는 호출자에게 전달한다.
- 호출자 책임: 입력 자료를 보존하고 보류 시 기존 후보를 사용한다.

## 호출 정의

```python
def _measurement_log(diagram: Diagram) -> bool:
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
| [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md) | `Line` 원문 문자와 줄의 배치 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/08-tablecandidate/design.md](../../../01-types/08-tablecandidate/design.md) | `TableCandidate` 원문 격자와 표의 칸 후보 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md) | `Edge` 선 조각과 방향 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../08-_log_indices/design.md](../08-_log_indices/design.md) | 두 격자에서 맞물리는 행의 인쇄된 번호와 위치 확인 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../08-_log_indices/design.md](../08-_log_indices/design.md) | 두 격자에서 맞물리는 행의 인쇄된 번호와 위치 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. 두 격자·66줄·371획을 확인한다. 왼쪽은 9칸, 오른쪽은 74칸이며 두 격자 사이 거리가 25 초과 32 미만 포인트다. 오른쪽이 위아래로 더 길다.
2. 각 격자의 왼쪽 경계에서 2포인트 미만에 정렬된 위의 굵은 원문 제목을 각각 `SPDM MEASUREMENTS response`, `DMTF Measurement Extension Log MELEntriesField`와 비교한다. 줄의 양끝 공백을 제거해 하나의 공백으로 연결하고 격자 윗변과의 수직 거리는 5포인트 이하여야 한다.
3. [../08-_log_indices/design.md](../08-_log_indices/design.md)에 두 격자와 내부 줄, 첫 열의 인쇄된 머리글 `Index`와 `MELIndex`, 각각 2와 11개의 번호를 전달하고 번호별 위치를 얻는다.
4. 양쪽 좌표가 모두 변하는 일곱 획에 대해 각 끝의 가로 좌표가 대응 격자와 0.6포인트 미만으로 가깝고 위아래 좌표가 두 번호 행 안쪽에 속하는지 확인한다. 선의 영역만 주어지므로 두 수직 방향을 모두 비교한다. 응답 1에 로그 2·3·9, 응답 2에 5·6·7·11이 중복 없이 한 획씩 연결되어야 한다. 좌표는 비교할 때만 사용하고 획·문자·셀은 수정하지 않는다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| log-linked | 두 응답에서 11행 중 7행으로 이어진 선 | 참 | SPDM 1.3.0~1.3.2와 1.4.0~1.4.1에서 원문 그림의 위치와 표제를 대조한다. |
| log-conflict | 격자·제목·번호 불일치, 선 누락이나 중복, 다른 행의 연결 | 거짓 | 실제 선 하나의 끝점과 대응 번호를 이동시켜 확인한다. |
