# spec_parser.structure.compose._notation_grid 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose._notation_grid`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: 기호 정의의 두 열과 마지막 두 행에서 세 아래첨자와 원래 격자를 함께 확인한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출. 제너레이터가 아니다.

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md#범위전제실행-환경)의 Python 3.12 가상환경과 도구 버전을 적용한다.

## 참조 계약

- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)의 `Box` 가시 페이지 위치의 네 좌표
- [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md)의 `Char` PDF에서 직접 추출한 문자
- [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md)의 `Edge` 선·도형의 선 조각
- [../../../01-types/57-textrun/design.md](../../../01-types/57-textrun/design.md)의 `TextRun` 공통 줄 연결이 생성하는 문자열·원문 조각·매핑
- [../55-_script_cell/design.md](../55-_script_cell/design.md)의 마지막 두 칸의 원문 순서 및 조각별 표시
- [../87-_plain_rows/design.md](../87-_plain_rows/design.md)의 모든 경계가 맞는 직사각 격자 확인
- [../240-_notation_box/design.md](../240-_notation_box/design.md)의 기호 정의의 완전한 한 줄을 둘러싼 원래 여덟 획과 안쪽 글자를 확인한다.
- [../241-_notation_fold/design.md](../241-_notation_fold/design.md)의 세 줄에 나뉜 중괄호와 Payload의 실제 배경 세 개와 아래첨자 위치를 대조한다.

## 사용 조건과 보장

- 사용 전 조건: 다른 표·이미지와 겹치지 않고 셀 위치의 판정이 끝난 단일 표 후보를 받는다.
- 정상 완료 시 보장: 같은 쪽의 두 기호·설명이 서로 맞을 때만 기호 배경의 둥근 모서리 영역을 반환한다.
- 실패 시 보장: 조건이 하나라도 맞지 않으면 빈 튜플이다. 예상하지 않은 오류는 전달한다.
- 호출자 책임: 입력 계약을 지키고 결과와 입력의 내부 자료를 불변으로 취급한다.

## 호출 정의

```python
def _notation_grid(
    page: int, box: Box, cells: tuple[Box, ...], edges: tuple[Edge, ...], chars: tuple[Char, ...],
) -> tuple[Box, ...]:
    ...
```

암묵적인 수신 객체와 기본값·가변 인자가 없다. 모든 인자는 위치 또는 이름으로 제공한다.

## 매개변수

### 필수 매개변수

- `page`
  - 타입: `int`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 1 이상의 대상 쪽 번호다.
- `box`
  - 타입: `Box`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 실제 표의 외곽이다.
- `cells`
  - 타입: `tuple[Box, ...]`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 각 글자가 한 칸 안에 있는 온전한 격자다.
- `edges`
  - 타입: `tuple[Edge, ...]`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 해당 쪽의 선과 곡선 전체다.
- `chars`
  - 타입: `tuple[Char, ...]`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 배치에서 제외한 문자 외에 해당 쪽에서 남은 원문 문자 전체다.

## 반환값

- 정확한 타입: `tuple[Box, ...]`
- 같은 쪽의 두 기호·설명이 서로 맞을 때만 기호 배경의 둥근 모서리 영역을 반환한다.
- 조건이 하나라도 맞지 않으면 빈 튜플이다. 예상하지 않은 오류는 전달한다.

## 상태·외부 변화

입력의 내부 값까지 보존하고 지역 자료만 만든다. 파일·네트워크와 전역 상태에 영향을 주지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md) | `Box` 가시 페이지 위치의 네 좌표 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md) | `Char` PDF에서 직접 추출한 문자 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md) | `Edge` 선·도형의 선 조각 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/57-textrun/design.md](../../../01-types/57-textrun/design.md) | `TextRun` 공통 줄 연결이 생성하는 문자열·원문 조각·매핑 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../55-_script_cell/design.md](../55-_script_cell/design.md) | 마지막 두 칸의 원문 순서 및 조각별 표시 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../55-_script_cell/design.md](../55-_script_cell/design.md) | 호출 결과와 보류 조건 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../87-_plain_rows/design.md](../87-_plain_rows/design.md) | 모든 경계가 맞는 직사각 격자 확인 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../87-_plain_rows/design.md](../87-_plain_rows/design.md) | 호출 결과와 보류 조건 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../240-_notation_box/design.md](../240-_notation_box/design.md) | 기호 정의의 완전한 한 줄을 둘러싼 원래 여덟 획과 안쪽 글자를 확인한다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../240-_notation_box/design.md](../240-_notation_box/design.md) | 해당 기호의 원문과 모서리 수 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../241-_notation_fold/design.md](../241-_notation_fold/design.md) | 세 줄에 나뉜 중괄호와 Payload의 실제 배경 세 개와 아래첨자 위치를 대조한다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../241-_notation_fold/design.md](../241-_notation_fold/design.md) | 해당 기호의 원문과 모서리 수 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. 칸 수가 18 또는 20인 표의 외곽과 칸을 _plain_rows에 보내 9행 또는 10행 두 열을 확인한다.
2. 머리행 양쪽, 끝에서 두 번째 행 왼쪽, 맨 끝 행 양쪽의 각 칸 안과 경계에 중심이 있는 글자를 ID 길이와 ID 오름차순으로 모은다. 빈 칸이 없고 해당 쪽 번호 접두사에 이어 c가 오는 ID, 한 글자, 0도여야 한다.
3. 원문을 붙여 머리글은 `Notation`, `Description`이며 왼쪽 기호는 차례로 `{ Payload }`, `{ Payload }::[[SX]]`이다. 두 기호 모두 중괄호 안에 공백이 없으면 접힌 경우로 대조한다. 끝 설명에는 `{ HEARTBEAT }::[[S2]]`가 한 번, `S2`가 두 번 나오고 `secretS2.`로 끝나야 한다.
4. 설명의 HEARTBEAT 예 전체와 맨 끝 S2 각각의 글자에 선과 쪽 글자 전체를 함께 _notation_box에 보낸다. 접힌 기호 둘은 각각 같은 방식으로 _notation_fold에 넘긴다. 접히지 않았으면 끝 행 왼쪽만 _notation_box에 넘긴다. 반환된 모서리 영역은 모두 달라야 하며 접힌 경우 16개, 한 줄인 경우 12개다.
5. 마지막 행 양쪽을 쪽 번호와 함께 _script_cell에 보낸다. 왼쪽의 표시는 `{ Payload }::[[SX]]`이고 설명에는 위의 HEARTBEAT 예가 한 번 나오며 `major secret S2.`로 끝나야 한다. 모두 맞으면 모은 순서대로 반환한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| _notation_grid-01 1~3단계 격자 | 두 열 기호 표, 빠진 칸·병합·머리글 오류·다른 쪽 | 실제 기호 표만 대조 | 열과 행, 글자와 번호를 하나씩 바꾼다. |
| _notation_grid-02 4단계 배경 | 예와 설명 중 하나의 테두리나 표기 오류 | 빈 튜플 | 단독 예와 접힌 예에서 각 배경·간격을 바꾼다. |
| _notation_grid-03 5단계 내용 | 설명 중간 순서가 달라지거나 나뉜 첨자 | 세 첨자의 조각과 원문을 보존할 때만 인정 | SPDM의 줄 수가 다른 기호 표를 실물과 대조한다. |
