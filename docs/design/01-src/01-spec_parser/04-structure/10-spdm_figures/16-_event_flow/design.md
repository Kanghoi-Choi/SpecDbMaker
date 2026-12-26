# spec_parser.structure.spdm_figures._event_flow 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.spdm_figures._event_flow`
- 구현 위치: [../../../../../../../src/spec_parser/structure/spdm_figures.py](../../../../../../../src/spec_parser/structure/spdm_figures.py)
- 동작: 두 참여자 사이의 이벤트 흐름과 세션 범례를 한 그림으로 확인한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출. 제너레이터가 아니다.

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md#범위전제실행-환경)의 Python 3.12 가상환경과 도구 버전을 적용한다.

## 참조 계약

- [../01-diagram/design.md](../01-diagram/design.md)의 `Diagram` 보존할 영역과 표제 및 원문 근거
- [../../../01-types/08-tablecandidate/design.md](../../../01-types/08-tablecandidate/design.md)의 `TableCandidate` 원문 격자와 표의 칸 후보
- [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md)의 `Line` 원문 문자와 줄의 배치
- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)의 `Box` 원문 좌표 네 개로 나타낸 영역
- [../14-_event_marks/design.md](../14-_event_marks/design.md)의 수평이 아닌 원문 표시와 배치 확인
- [../15-_event_arrows/design.md](../15-_event_arrows/design.md)의 세로선과 메시지별 방향 대조
- [../17-_event_notes/design.md](../17-_event_notes/design.md)의 이벤트의 각 설명 위치와 번호 대조

## 사용 조건과 보장

- 사용 전 조건: 모든 원문 자료는 한 문서에서 읽은 가시 좌표와 식별자를 유지한다.
- 정상 완료 시 보장: 지정한 모든 조건을 만족할 때에만 참이다.
- 실패 시 보장: 근거가 모자라거나 충돌하면 거짓이다. 예기치 않은 내부 예외는 호출자에게 전달한다.
- 호출자 책임: 입력 자료를 보존하고 보류 시 기존 후보를 사용한다.

## 호출 정의

```python
def _event_flow(diagram: Diagram) -> bool:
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
| [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md) | `Line` 원문 문자와 줄의 배치 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md) | `Box` 원문 좌표 네 개로 나타낸 영역 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../14-_event_marks/design.md](../14-_event_marks/design.md) | 수평이 아닌 원문 표시와 배치 확인 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../14-_event_marks/design.md](../14-_event_marks/design.md) | 수평이 아닌 원문 표시와 배치 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../15-_event_arrows/design.md](../15-_event_arrows/design.md) | 세로선과 메시지별 방향 대조 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../15-_event_arrows/design.md](../15-_event_arrows/design.md) | 세로선과 메시지별 방향 대조 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../17-_event_notes/design.md](../17-_event_notes/design.md) | 이벤트의 각 설명 위치와 번호 대조 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../17-_event_notes/design.md](../17-_event_notes/design.md) | 이벤트의 각 설명 위치와 번호 대조 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. 50줄과 249획, 위에서부터 3칸과 2칸씩 다섯 개의 누락 없는 격자가 있어야 한다. 첫 후보의 양쪽 윗칸은 표의 위쪽 끝과 각 바깥 끝에 맞고 중앙 영역을 위에서 양옆으로 감싼다. 중앙 영역 아랫변은 첫 후보의 아랫변이며, 윗변은 두 번째 격자의 아랫변이다.
2. 각 두 칸 후보는 중앙 영역의 가로 범위 안에 있고 두 칸이 세로로 붙어 해당 격자를 채운다. 분할점은 세로 중심에서 1포인트 미만이어야 한다.
3. 수평 줄을 위에서 아래로 살펴 윗칸 안의 `Event Recipient`와 `Event Notifier`를 확인한다. 각 줄의 양끝 공백을 뺀 뒤 한 공백으로 잇는다. 중앙 영역 왼쪽 아래의 범례는 `Legend:`와 `Secure Session`이다.
4. 지원 여부와 등록을 나타내는 `GET_SUPPORTED_EVENTS`, `SUPPORTED_EVENTS`, `SUBSCRIBE_EVENTS`, `SUBSCRIBE_EVENTS_ACK`가 있고 `SEND_EVENT`와 `EVENT_ACK`가 두 번 더 이어져야 한다. 마지막 네 줄은 대응하는 두 칸 후보의 가로 범위와 세로 안쪽에 있어야 한다.
5. [../17-_event_notes/design.md](../17-_event_notes/design.md)에 수평 줄·흐름 영역·메시지를 주어 설명의 소속과 번호를 대조한다. [../14-_event_marks/design.md](../14-_event_marks/design.md)에 전체 줄·띠·흐름 영역·메시지를 주고 [../15-_event_arrows/design.md](../15-_event_arrows/design.md)에 흐름 영역·전체 선·메시지를 준다. 세 결과가 모두 참이어야 한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| event-flow | 두 참여자와 범례가 있는 이벤트 흐름도 | 참 | SPDM의 직전 쪽 제목과 아래쪽 제목을 모두 확인한다. |
| event-part | 일부가 바뀐 참여자·격자·범례·화살표, 손상된 방향 근거 | 거짓 | 겹치거나 분리된 칸, 다른 제목과 메시지 순서, 끊긴 선의 조건을 바꿔 대조한다. |
