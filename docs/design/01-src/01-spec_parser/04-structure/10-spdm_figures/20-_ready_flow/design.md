# spec_parser.structure.spdm_figures._ready_flow 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.spdm_figures._ready_flow`
- 구현 위치: [../../../../../../../src/spec_parser/structure/spdm_figures.py](../../../../../../../src/spec_parser/structure/spdm_figures.py)
- 동작: 응답 준비 요청과 응답이 오가는 네 화살표와 대기 조건이 같은 그림에 속하는지 확인한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출. 제너레이터가 아니다.

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md#범위전제실행-환경)의 Python 3.12 가상환경과 도구 버전을 적용한다.

## 참조 계약

- [../01-diagram/design.md](../01-diagram/design.md)의 `Diagram` 보존할 영역과 표제 및 원문 근거
- [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md)의 `Line` 원문 문자와 줄의 배치
- [../../../01-types/08-tablecandidate/design.md](../../../01-types/08-tablecandidate/design.md)의 `TableCandidate` 원문 격자와 표의 칸 후보
- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)의 `Box` 원문 좌표 네 개로 나타낸 영역
- [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md)의 `Edge` 선 조각과 방향
- [../18-_ready_lanes/design.md](../18-_ready_lanes/design.md)의 참여자와 활동 구간의 대응 및 세로선 확인
- [../19-_ready_arrows/design.md](../19-_ready_arrows/design.md)의 메시지 상자·긴 선 및 화살촉 확인

## 사용 조건과 보장

- 사용 전 조건: 모든 원문 자료는 한 문서에서 읽은 가시 좌표와 식별자를 유지한다.
- 정상 완료 시 보장: 지정한 모든 조건을 만족할 때에만 참이다.
- 실패 시 보장: 근거가 모자라거나 충돌하면 거짓이다. 예기치 않은 내부 예외는 호출자에게 전달한다.
- 호출자 책임: 입력 자료를 보존하고 보류 시 기존 후보를 사용한다.

## 호출 정의

```python
def _ready_flow(diagram: Diagram) -> bool:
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
| [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md) | `Box` 원문 좌표 네 개로 나타낸 영역 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md) | `Edge` 선 조각과 방향 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../18-_ready_lanes/design.md](../18-_ready_lanes/design.md) | 참여자와 활동 구간의 대응 및 세로선 확인 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../18-_ready_lanes/design.md](../18-_ready_lanes/design.md) | 참여자와 활동 구간의 대응 및 세로선 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../19-_ready_arrows/design.md](../19-_ready_arrows/design.md) | 메시지 상자·긴 선 및 화살촉 확인 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../19-_ready_arrows/design.md](../19-_ready_arrows/design.md) | 메시지 상자·긴 선 및 화살촉 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. 도해 안 수평 20줄과 70획에서 첫 두 줄은 굵은 Requester와 Responder다. 위쪽과 왼쪽 순으로 정렬한 표 후보와 모든 획을 [../18-_ready_lanes/design.md](../18-_ready_lanes/design.md)에 넘겨 축과 격자를 확인한다. 두 제목은 대응하는 참여자 칸의 전체 외곽 안에 있어야 한다.
2. 세로로 정렬한 4·11·16·20번째 줄은 CHALLENGE, ERROR, RESPOND_IF_READY, CHALLENGE_AUTH의 인쇄 메시지다. 0x83, ResponseNotReady, 0x7, 8, 4 등의 대응과 괄호 안 공백 및 순서를 대조한다. 활동 구간의 아래쪽은 해당 메시지의 높이 안에 들어가야 한다.
3. 왼쪽 다섯 줄에는 RTT와 WT·WTMax의 시간 조건이 있고 오른쪽 일곱 줄에는 CT 조건, 토큰 및 지수, 배율과 처리 완료 설명이 있어야 한다. 8·19번째 줄은 두 축 사이에서 CT보다 짧은 시간을 나타내며 공백 두 개를 포함한다. 설명 양끝 공백만 대조에서 제외한다.
4. [../19-_ready_arrows/design.md](../19-_ready_arrows/design.md)에서 두 축과 원문 획, 차례로 읽은 네 메시지의 화살표와 배경을 확인한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| ready-flow | 다른 두 조판의 응답 준비 도해 | 닫힌 한 그림으로 확인 | 표제 위아래와 쪽 경계, 원문 참여자·메시지·설명, 격자의 위치를 대조한다. |
| ready-flow-hold | 응답 이름·값·반복 조건 불일치, 원문 위치나 선 변형 | 거짓 | 토큰·지수·왼쪽 시간·오른쪽 응답, 화살표 순서와 메시지 높이를 따로 바꾼다. |
