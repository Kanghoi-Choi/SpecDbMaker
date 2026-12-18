# _wrapped_call 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose._wrapped_call`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: 서명 검증 함수를 두 행에 걸쳐 인쇄한 본문에서 원문과 두 배경의 방향 및 문맥을 대조한다.
- 호출 형태: 모듈 내부 일반 함수
- 실행 형태: 동기 일반 호출

## 범위·전제·실행 환경

[../design.md](../design.md)의 Python 3.12 가상환경을 사용한다.

## 참조 계약

- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)의 각 행의 코드 외곽 계약을 따른다.
- [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md)의 문자의 순번과 원래 위치 계약을 따른다.
- [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md)의 선의 방향과 범위 계약을 따른다.

## 사용 조건과 보장

- 사용 전 조건: 같은 쪽의 같은 확정 절 안에서 주변의 표·그림·제목과 겹치지 않은 두 행이다.
- 정상 완료 시 보장: 첫 행 끝부터 다음 행 처음까지 한 함수 호출이 이어지는 경우에만 참이다.
- 실패 시 보장: 입력을 수정하지 않는다. 계약 위반 등 예기치 않은 예외는 호출자에게 전달한다.
- 호출자 책임: 두 배경을 한꺼번에 본문에 반영하고 각 행에 자기 배경과 원문을 따로 남긴다.

## 호출 정의

```python
def _wrapped_call(
    first: Box, second: Box, head: tuple[Char, ...], tail: tuple[Char, ...], edges: tuple[Edge, ...], width: float,
) -> bool:
    ...
```

## 매개변수

### 필수 매개변수

- `first`
  - 타입: `Box`
  - 전달 방식: 위치 또는 이름
  - 의미: 첫 행의 오른쪽 배경
  - 제약: 연결 성분의 외곽이다.
- `second`
  - 타입: `Box`
  - 전달 방식: 위치 또는 이름
  - 의미: 둘째 행의 왼쪽 배경
  - 제약: 동일 쪽의 다른 연결 성분이다.
- `head`
  - 타입: `tuple[Char, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미: 위 행의 글자
  - 제약: 공백까지 원문 순서로 정렬했다.
- `tail`
  - 타입: `tuple[Char, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미: 아래 행의 글자
  - 제약: 공백까지 원문 순서로 정렬했다.
- `edges`
  - 타입: `tuple[Edge, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미: 해당 쪽의 모든 선
  - 제약: 중복이나 다른 영역의 선을 제거하지 않았다.
- `width`
  - 타입: `float`
  - 전달 방식: 위치 또는 이름
  - 의미: 쪽 너비
  - 제약: 양수다.

## 반환값

두 배경의 코드가 서명 확인 구문에서 연속하는 경우 True이며 나머지는 False다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md) | 각 행의 코드 외곽 | 계약·선언 | 구현 착수 전 |
| [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md) | 문자의 순번과 원래 위치 | 계약·선언 | 구현 착수 전 |
| [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md) | 선의 방향과 범위 | 계약·선언 | 구현 착수 전 |
| [../14-_source_sequence/design.md](../14-_source_sequence/design.md) | 원문 두 줄의 순번 연속성 대조 | 계약·선언 | 호출부 작성 전 |
| [../14-_source_sequence/design.md](../14-_source_sequence/design.md) | 원문 두 줄의 순번 연속성 대조 | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |
| [../198-_folded_frame/design.md](../198-_folded_frame/design.md) | 끝이 한쪽만 둥근 여섯 획 확인 | 계약·선언 | 호출부 작성 전 |
| [../198-_folded_frame/design.md](../198-_folded_frame/design.md) | 끝이 한쪽만 둥근 여섯 획 확인 | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |
| [../199-_folded_text/design.md](../199-_folded_text/design.md) | 배경 안의 코드 서체와 순번 및 간격 확인 | 계약·선언 | 호출부 작성 전 |
| [../199-_folded_text/design.md](../199-_folded_text/design.md) | 배경 안의 코드 서체와 순번 및 간격 확인 | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |

## 상세 동작

1. 첫 배경은 쪽 너비의 절반보다 오른쪽에서 시작해 80% 이상까지 이어진다. 둘째 배경은 10% 초과 15% 미만에서 시작하고 첫 배경의 왼쪽보다 앞에서 끝난다. 행간은 배경 기준 1.5~1.65포인트다. _source_sequence에서 수평 한 글자씩의 두 행이 연속해야 한다.
2. _folded_frame에 두 배경과 원래 선, 첫 행 여부를 각각 전달해 일치하는지 확인한다. _folded_text에 각 배경·해당 행 문자·첫 행 여부를 전달한다. 배경 문자는 각각 앞줄 끝과 뒷줄 처음에 해당하며 같은 서체이고 첫 글자 크기는 7.65포인트다. 좌표·크기 일치에는 0.001포인트, 일치 조건과 행간의 경계에는 10⁻⁹포인트의 반올림 오차를 더한다.
3. 두 배경 사이 세로 틈과 둘째 배경 왼쪽에서 첫 배경 오른쪽까지의 폭을 동시에 가로지르는 선이 있으면 보류한다. 앞뒤 일반 문맥에서 ASCII 공백을 빼고, 두 코드 조각은 한 칸으로 이어 확인한다.
4. 앞쪽은 Likewise, the Requester shall verify the KEY_EXCHANGE_RSP signature using 또는 Likewise, the Responder shall verify the FINISH signature using 으로 끝나야 한다. 뒤쪽은 쉼표가 있거나 없이 where transcript is 로 시작한다. 코드는 SPDMsignatureVerify의 인수 PubKey, signature, transcript와 큰따옴표로 감싼 key_exchange_rsp signing 또는 finish signing이 해당 순서로 일치해야 한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| call-rows | 인수에서 줄이 바뀌는 서명 확인 문장과 실제 표 | 원문과 양쪽 배경 및 역할이 모두 일치할 때만 참 | SPDM 1.3.0 152~153쪽, 1.2.0 116~117쪽에서 역할, 인수, 쪽 너비와 배경·사이 선·순번을 바꿔 대조한다. |
