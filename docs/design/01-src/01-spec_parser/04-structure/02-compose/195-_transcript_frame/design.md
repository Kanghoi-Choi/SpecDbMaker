# _transcript_frame 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose._transcript_frame`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: 서명·인증 목록의 굵은 코드 이름에서 낮은 배경과 실제 원문을 대조한다.
- 호출 형태: 모듈 내부 일반 함수
- 실행 형태: 동기 일반 호출

## 범위·전제·실행 환경

[../design.md](../design.md)의 Python 3.12 가상환경을 사용한다.

## 참조 계약

- [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md)의 행 표시와 위치 계약을 따른다.
- [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md)의 글꼴과 원문 순번 계약을 따른다.
- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)의 위치와 크기 계약을 따른다.
- [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md)의 각 선과 모서리 계약을 따른다.
- [../14-_source_sequence/design.md](../14-_source_sequence/design.md)의 원문 순서 대조 계약을 따른다.
- [../391-_consolas_frame/design.md](../391-_consolas_frame/design.md)의 자폭·배경 여덟 획 확인 계약을 따른다.

## 사용 조건과 보장

- 사용 전 조건: 같은 쪽에서 여백 번호와 조합한 글자 순서가 확인된 한 행이다.
- 정상 완료 시 보장: 위치와 문자가 일치한 배경 하나를 원래 선과 함께 반환하거나 빈 사전을 반환한다.
- 실패 시 보장: 입력을 수정하지 않는다. 계약 위반 등 예기치 않은 예외는 호출자에게 전달한다.
- 호출자 책임: 배경 밖의 본문 문자와 간격, 뒤따르는 VCA 항목 및 표시 전체의 형식을 확인한다.

## 호출 정의

```python
def _transcript_frame(row: Line, edges: tuple[Edge, ...]) -> dict[Box, tuple[Edge, ...]]:
    ...
```

## 매개변수

### 필수 매개변수

- `row`
  - 타입: `Line`
  - 전달 방식: 위치 또는 이름
  - 의미: 조합한 수평 한 줄
  - 제약: 제외한 글자가 없는 한 행이다.
- `edges`
  - 타입: `tuple[Edge, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미: 원래 쪽의 선
  - 제약: 코드 배경 안팎의 획을 모두 포함한다.

## 반환값

배경의 외접 영역을 키로 원래 선 여덟 개를 담은 사전이다. 불일치하면 빈 사전이다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md) | 행 표시와 위치 | 계약·선언 | 구현 착수 전 |
| [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md) | 글꼴과 원문 순번 | 계약·선언 | 구현 착수 전 |
| [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md) | 위치와 크기 | 계약·선언 | 구현 착수 전 |
| [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md) | 각 선과 모서리 | 계약·선언 | 구현 착수 전 |
| [../14-_source_sequence/design.md](../14-_source_sequence/design.md) | 배경 글자 원문 번호의 연속성 확인 | 계약·선언 | 호출부 작성 전 |
| [../14-_source_sequence/design.md](../14-_source_sequence/design.md) | 배경 글자 원문 번호의 연속성 확인 | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |
| [../391-_consolas_frame/design.md](../391-_consolas_frame/design.md) | 한 줄 코드의 7.65포인트 자폭과 낮은 둥근 배경의 여백 및 네 모서리를 확인한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../391-_consolas_frame/design.md](../391-_consolas_frame/design.md) | 한 줄 코드의 7.65포인트 자폭과 낮은 둥근 배경의 여백 및 네 모서리를 확인한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. 굵은 9포인트의 Transcript for 뒤에 한 칸이 있고 첫 문자는 Arial-BoldMT여야 한다. 이름은 Consolas-Bold로 인쇄된 KEY_EXCHANGE_RSP·FINISH·FINISH_RSP 중 하나이며 두 서체만 사용한다. 표시에서는 앞 문구와 이름 뒤에 각각 한 칸이 있고 원문에서는 첫 14자 뒤에 코드가 바로 이어져야 한다. 코드 전체의 원문 번호가 연속하는지 확인한다.
2. 확인한 코드 문자 묶음과 쪽의 모든 선을 [../391-_consolas_frame/design.md](../391-_consolas_frame/design.md)에 넘긴다. 여백·자폭과 실제 모서리가 확인된 배경 및 여덟 획을 반환한다. 판독 근거가 모자라면 빈 사전이다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| transcript-short | 코드가 낮은 배경 안에 있는 인증 방법 | 세 이름의 실제 배경과 코드가 일치하는 경우만 반환 | SPDM 1.3.1 154~156쪽과 같은 형식의 7개 판 42곳에서 글자·서체와 위치를 대조한다. |
| transcript-cross | 다른 높이, 모서리 누락, 추가 선·다른 이름과 잘린 원문 | 빈 사전 | 배경 안팎의 선과 코드 위치 및 이름을 변경해 확인한다. |
