# _code_row 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose._code_row`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: 여백 번호와 코드 배경 유무를 확인해 한 줄의 표제나 소개 문장을 조합한다.
- 호출 형태: 모듈 내부 일반 함수
- 실행 형태: 동기 일반 호출
- 분해 검토: 한 행의 원래 글자와 간격을 유지하며 배경 확인 결과와 첫 항목 판정을 조합한다. 이때 제외 문자와 세로 구간의 공통 검사를 같은 곳에 둔다.

## 범위·전제·실행 환경

[../design.md](../design.md)의 Python 3.12 가상환경을 사용한다.

## 참조 계약

- [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md)의 원문 줄과 표시 매핑 계약을 따른다.
- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)의 쪽의 영역 좌표 계약을 따른다.
- [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md)의 글꼴과 위치 계약을 따른다.
- [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md)의 한 쪽의 배치와 여백 번호 계약을 따른다.
- [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md)의 모서리와 직선 계약을 따른다.

## 사용 조건과 보장

- 사용 전 조건: 가로줄 배치와 제외된 원문 문자 ID 집합을 전달한다.
- 정상 완료 시 보장: 확인한 행은 표시와 원문 양쪽을 보존하고 코드의 선을 구분한다.
- 실패 시 보장: 입력을 수정하지 않는다. 계약 위반 등 예기치 않은 예외는 호출자에게 전달한다.
- 호출자 책임: 통과한 결과만 표시 줄과 그림 판정에 적용하고 제목과 표 본문은 따로 대조한다.

## 호출 정의

```python
def _code_row(
    seed: Line, page: LayoutPage, lines: tuple[Line, ...], excluded: set[str],
    following: LayoutPage | None = None,
) -> tuple[Line, dict[Box, tuple[Edge, ...]]] | None:
    ...
```

## 매개변수

### 필수 매개변수

- `seed`
  - 타입: `Line`
  - 전달 방식: 위치 또는 이름
  - 의미: 행의 시작
  - 제약: 후보가 있는 쪽에서 선택한 원래 줄이다.
- `page`
  - 타입: `LayoutPage`
  - 전달 방식: 위치 또는 이름
  - 의미: 쪽 배치
  - 제약: 모든 원래 선을 포함해야 한다.
- `lines`
  - 타입: `tuple[Line, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미: 원래 줄
  - 제약: 제외할 글자를 확인할 수 있는 같은 쪽의 배치 줄이다.
- `excluded`
  - 타입: `set[str]`
  - 전달 방식: 위치 또는 이름
  - 의미: 제외할 문자 ID
  - 제약: 절 제목과 여백 번호 및 제외 영역을 포함한다.

### 기본값이 있는 매개변수

- `following`
  - 타입: `LayoutPage | None`
  - 전달 방식: 위치 또는 이름
  - 의미: 이어지는 목록의 첫 줄을 확인할 바로 뒤쪽
  - 기본값: `None`으로 정의할 때 정한다.
  - 제약: 다음 쪽이 없거나 다음 쪽에서 표 추출에 실패하면 생략하거나 None을 전달한다.

## 반환값

`tuple[Line, dict[Box, tuple[Edge, ...]]] | None`이다. 같은 행과 배경별 원래 선들을 반환하며 판단할 수 없으면 None이다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md) | 원문 줄과 표시 매핑 | 계약·선언 | 구현 착수 전 |
| [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md) | 쪽의 영역 좌표 | 계약·선언 | 구현 착수 전 |
| [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md) | 글꼴과 위치 | 계약·선언 | 구현 착수 전 |
| [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md) | 한 쪽의 배치와 여백 번호 | 계약·선언 | 구현 착수 전 |
| [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md) | 모서리와 직선 | 계약·선언 | 구현 착수 전 |
| [../04-_restore_row/design.md](../04-_restore_row/design.md) | 원문 글자와 간격으로 한 행 복원 | 계약·선언 | 호출부 작성 전 |
| [../04-_restore_row/design.md](../04-_restore_row/design.md) | 원문 글자와 간격으로 한 행 복원 | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |
| [../14-_source_sequence/design.md](../14-_source_sequence/design.md) | 원문 번호 연속성 | 계약·선언 | 호출부 작성 전 |
| [../14-_source_sequence/design.md](../14-_source_sequence/design.md) | 원문 번호 연속성 | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |
| [../189-_code_boxes/design.md](../189-_code_boxes/design.md) | 한 행의 배경과 선 검증 | 계약·선언 | 호출부 작성 전 |
| [../189-_code_boxes/design.md](../189-_code_boxes/design.md) | 한 행의 배경과 선 검증 | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |
| [../190-_code_role/design.md](../190-_code_role/design.md) | 실제 표제와 소개 문장 구분 | 계약·선언 | 호출부 작성 전 |
| [../190-_code_role/design.md](../190-_code_role/design.md) | 실제 표제와 소개 문장 구분 | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |
| [../194-_transcript_items/design.md](../194-_transcript_items/design.md) | 인증 목록의 첫 항목과 도입구가 같은 쪽 또는 바로 뒤쪽에서 이어지는지 대조한다. | 계약·선언 | 호출부 작성 전 |
| [../194-_transcript_items/design.md](../194-_transcript_items/design.md) | 인증 목록의 첫 항목과 도입구가 같은 쪽 또는 바로 뒤쪽에서 이어지는지 대조한다. | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |
| [../195-_transcript_frame/design.md](../195-_transcript_frame/design.md) | 서명·인증 목록의 굵은 코드 이름에서 낮은 배경과 실제 원문을 대조한다. | 계약·선언 | 호출부 작성 전 |
| [../195-_transcript_frame/design.md](../195-_transcript_frame/design.md) | 서명·인증 목록의 굵은 코드 이름에서 낮은 배경과 실제 원문을 대조한다. | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |

## 상세 동작

1. 크기 8 초과 10 미만이고 쪽 너비의 8~25% 사이에서 시작한 Transcript for, Figure, Table 캡션 후보를 검사한다. 왼쪽에 세로 중심과 대응하는 숫자 여백 표식이 정확히 하나 있어야 한다.
2. 행 세로 구간 안에 중심이 있는 줄 중 통째로 제외된 줄을 빼고 모은다. 원래 시작 줄을 포함하고 회전·빈 줄·부분 제외·앞선 글자가 없어야 한다. 위쪽 차이는 시작 크기의 0.2배 이하다.
3. 줄들을 원문 가로 위치에 맞춰 조합해 원문 번호가 연속이고 크기·굵기가 시작과 일치하며 글자 사이 차이가 −0.1포인트 이상 글자 크기 미만인지 확인한다. 실제 표·이미지와 겹치면 보류한다. 같은 크기·기준선의 동일 SegoeUI 또는 SegoeUI-Bold에서 영문자와 다음 영문자 또는 이음표의 자간 조정을 허용한다. 부분 글꼴 접두사는 대문자 여섯 자와 더하기 기호로 제한한다. 위와 아래 위치 차이가 각각 0.001포인트 이하이면 겹침의 상한은 글자 크기의 11%와 양쪽 글자 폭의 절반 중 가장 작은 값이다. 줄 위쪽 차이, 기준선 차이와 두 글자 사이의 겹침 한계에는 10⁻⁹포인트의 반올림 오차를 둔다. 굵은 Transcript for 행의 첫 Tr가 모두 Arial-BoldMT이면 동일한 기준선과 겹침 제한을 적용한다.
4. 가로 폭은 그대로, 위아래는 한 글자 크기씩 늘려 코드의 배경과 모서리를 대조한다. 목록용 근거는 [../194-_transcript_items/design.md](../194-_transcript_items/design.md)에 조합한 행과 쪽·바로 뒤쪽, 제외 ID를 전달해 구한다. 뒤쪽을 생략하거나 None을 주면 같은 쪽에서만 확인한다. 행 자체와 교차하는 다른 선이 있거나 용도를 정할 수 없으면 보류한다. 번호 제목만 캡션으로 지정해 줄과 배경을 반환한다. 여백 번호가 있고 배경이 없는 서명 목록의 도입구도 [../190-_code_role/design.md](../190-_code_role/design.md)에서 확인되면 선을 담은 빈 사전과 함께 반환한다. 높은 코드 배경이 없으면 [../195-_transcript_frame/design.md](../195-_transcript_frame/design.md)에 조합한 행과 쪽의 모든 선을 전달해 낮은 코드 배경을 확인한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| code-row | 서로 다른 세 줄 조각의 본문 명칭과 굵은 표제 | 행 하나로 복원하고 표제만 캡션 | 분리됐던 94자의 ID와 표시 위치를 대조한다. |
| code-row-guard | 다른 글꼴·방향·가로 거리·표·이미지·추가 선·누락한 글자 | 대조 실패 | 각 조건과 여백 숫자 유무를 바꿔 확인한다. |
| code-row-kerning | 동일 서체의 Ta·Tr·AC·r-와 다른 서체·기준선, 자폭 절반 및 크기 제한의 안팎 | 일반 글자끼리 인쇄 위치를 조정한 경우만 허용 | 두 서체와 본문·제목의 경계값, 코드 글꼴의 겹침을 바꿔 확인한다. |
| code-row-support | 목록의 1. VCA 글자가 제외되었거나 표와 이미지 안에 포함되는 경우 | 근거에서 제외 | 실제 목록의 이름을 그대로 두고 첫 항목 범위에 장애물과 제외 ID를 추가한다. |
| code-row-short | 낮은 배경과 첫 Tr 겹침, 같은 제목의 다른 글꼴·끼어든 선 | 굵은 서명의 실제 원문만 분리 | SPDM 1.3.1~3의 18개 이름이 그림으로 돌아가지 않는지와 Tr의 허용 폭을 확인한다. |
