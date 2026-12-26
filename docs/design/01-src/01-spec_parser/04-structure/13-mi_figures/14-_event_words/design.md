# spec_parser.structure.mi_figures._event_words 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.mi_figures._event_words`
- 구현 위치: [../../../../../../../src/spec_parser/structure/mi_figures.py](../../../../../../../src/spec_parser/structure/mi_figures.py)
- 동작: 알림 예시의 실제 문자와 상태·번호·설명의 인쇄 위치를 확인한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출. 제너레이터가 아니다.

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md#범위전제실행-환경)의 Python 3.12 가상환경과 도구 버전을 적용한다.

## 참조 계약

- [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md)의 `Char` PDF에서 직접 읽은 문자와 배치
- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)의 `Box` 원문 좌표 네 개로 나타낸 영역
- [../12-_event_acknowledgement/design.md](../12-_event_acknowledgement/design.md)의 세 사건과 수신 확인의 설명 배치
- [../13-_event_attempts/design.md](../13-_event_attempts/design.md)의 재전송 시도 및 재동기화 설명 위치

## 사용 조건과 보장

- 사용 전 조건: 모든 원문 자료는 한 문서에서 읽은 가시 좌표와 식별자를 유지한다.
- 정상 완료 시 보장: 지정한 모든 조건을 만족할 때에만 참이다.
- 실패 시 보장: 근거가 모자라거나 충돌하면 거짓이다. 예기치 않은 내부 예외는 호출자에게 전달한다.
- 호출자 책임: 입력 자료를 보존하고 보류 시 기존 후보를 사용한다.

## 호출 정의

```python
def _event_words(chars: tuple[Char, ...], box: Box, retry: bool) -> bool:
    ...
```

모듈 함수이므로 암묵적인 수신 객체가 없다. 모든 인자는 선언 순서를 따르며 생략할 수 없다.

## 매개변수

### 필수 매개변수

- `chars`
  - 타입: `tuple[Char, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 알림 예시 위아래의 설명을 포함한 글자 전체를 원문 번호순으로 정렬한 값
- `box`
  - 타입: `Box`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 현재 쪽의 닫힌 도해 외곽
- `retry`
  - 타입: `bool`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 전송 시도 번호가 있는 두 번째 예시면 참

## 반환값

- 정확한 타입: `bool`
- 지정한 모든 조건을 만족할 때에만 참이다.
- 근거가 모자라거나 충돌하면 거짓이다.

## 상태·외부 변화

입력과 그 내부 자료를 변경하지 않는다. 파일이나 네트워크에 접근하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md) | `Char` PDF에서 직접 읽은 문자와 배치 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md) | `Box` 원문 좌표 네 개로 나타낸 영역 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../12-_event_acknowledgement/design.md](../12-_event_acknowledgement/design.md) | 세 사건과 수신 확인의 설명 배치 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../12-_event_acknowledgement/design.md](../12-_event_acknowledgement/design.md) | 세 사건과 수신 확인의 설명 배치 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../13-_event_attempts/design.md](../13-_event_attempts/design.md) | 재전송 시도 및 재동기화 설명 위치 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../13-_event_attempts/design.md](../13-_event_attempts/design.md) | 재전송 시도 및 재동기화 설명 위치 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. 첫 예시 399자는 [../12-_event_acknowledgement/design.md](../12-_event_acknowledgement/design.md), 두 번째 예시 287자는 [../13-_event_attempts/design.md](../13-_event_attempts/design.md)의 표기에 대응해야 한다.
2. 각 줄의 실제 글자, 처음과 끝의 가로 위치 및 각 글자의 위쪽, 크기와 높이를 대조한다. 좌표와 크기 오차는 0.001포인트 이내다. 부분 집합 이름을 제외하면 ArialMT의 회전이 없는 한 글자여야 한다.
3. 너비 1.93~10.86포인트, 각 줄의 바로 이웃한 글자와의 간격 및 겹침은 0.8포인트 이내다. 좌표·크기와 범위의 허용 오차에 계산 오차 10억분의 1포인트를 더한다. 글자가 남으면 보류한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| event-words | 그림 오른쪽과 아래에 별도 설명을 포함한 사건 시간축 | 각 줄과 번호가 인쇄 위치에 맞으면 참 | 회전 미상·번호 변경·부분 글꼴·글자 사이·끝의 너비와 줄 일부 유실 및 마지막 별도 공백 혼입을 대조한다. |
