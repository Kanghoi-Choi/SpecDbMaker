# _framed_formula 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose._framed_formula`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: 둥근 배경에 놓인 독립 식의 원문과 글꼴·위치·구문을 확인한다.
- 호출 형태: 모듈 내부 일반 함수
- 실행 형태: 동기 일반 호출

## 범위·전제·실행 환경

[../design.md](../design.md)의 Python 3.12 가상환경을 사용한다.

## 참조 계약

- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)의 쪽에서의 좌표와 영역 크기 계약을 따른다.
- [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md)의 줄의 글자 크기·본문·방향과 위치 계약을 따른다.
- [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md)의 선의 방향과 범위 계약을 따른다.
- [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md)의 문자의 번호·영역·방향·크기와 글꼴 계약을 따른다.
- [../../../01-types/18-textmap/design.md](../../../01-types/18-textmap/design.md)의 원문 문자 대응과 합성 공백 계약을 따른다.
- [../14-_source_sequence/design.md](../14-_source_sequence/design.md)의 같은 쪽 연속 문자 번호 확인 계약을 따른다.
- [../73-_rounded_frame/design.md](../73-_rounded_frame/design.md)의 둥근 사각형의 경계 확인 계약을 따른다.
- [../74-_function_lines/design.md](../74-_function_lines/design.md)의 독립적인 호출 또는 대입식 대조 계약을 따른다.

## 사용 조건과 보장

- 사용 전 조건: 다른 이미지나 표, 절 제목과 겹치지 않고 캡션이 인접하지 않은 넓은 영역이다.
- 정상 완료 시 보장: 여백·방향·문자 순서와 구문이 확인된 코드 배경에 한해 수식으로 인정한다.
- 실패 시 보장: 입력을 수정하지 않는다. 계약 위반 등 예기치 않은 예외는 호출자에게 전달한다.
- 호출자 책임: 해당 줄에 같은 배경 위치를 연결하고 열·쪽·소속 및 외부 본문 경계를 지킨다.

## 호출 정의

```python
def _framed_formula(
    box: Box, lines: tuple[Line, ...], edges: tuple[Edge, ...], excluded_ids: set[str],
) -> bool:
    ...
```

## 매개변수

### 필수 매개변수

- `box`
  - 타입: `Box`
  - 전달 방식: 위치 또는 이름
  - 의미: 임시 영역의 사각형
  - 제약: 두 축 길이가 양수다.
- `lines`
  - 타입: `tuple[Line, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미: 배경에서 문자가 나온 줄들
  - 제약: 같은 쪽에서 원문 순서대로 전달한다.
- `edges`
  - 타입: `tuple[Edge, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미: 배경을 이루는 선분
  - 제약: 연결된 배경 안의 선 전체다.
- `excluded_ids`
  - 타입: `set[str]`
  - 전달 방식: 위치 또는 이름
  - 의미: 제외할 원문 문자 번호
  - 제약: 페이지에서 미리 제외한 문자 번호의 집합이다.

## 반환값

확인한 독립 식인지 나타내는 `bool`이다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md) | 쪽에서의 좌표와 영역 크기 | 계약·선언 | 구현 착수 전 |
| [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md) | 줄의 글자 크기·본문·방향과 위치 | 계약·선언 | 구현 착수 전 |
| [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md) | 선의 방향과 범위 | 계약·선언 | 구현 착수 전 |
| [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md) | 문자의 번호·영역·방향·크기와 글꼴 | 계약·선언 | 구현 착수 전 |
| [../../../01-types/18-textmap/design.md](../../../01-types/18-textmap/design.md) | 원문 문자 대응과 합성 공백 | 계약·선언 | 구현 착수 전 |
| [../14-_source_sequence/design.md](../14-_source_sequence/design.md) | 같은 쪽 연속 문자 번호 확인 | 계약·선언 | 구현 착수 전 |
| [../14-_source_sequence/design.md](../14-_source_sequence/design.md) | 호출 결과 대조 | 구현 완료·개별 검증 통과 | 연결 검증 전 |
| [../73-_rounded_frame/design.md](../73-_rounded_frame/design.md) | 둥근 사각형의 경계 확인 | 계약·선언 | 구현 착수 전 |
| [../73-_rounded_frame/design.md](../73-_rounded_frame/design.md) | 호출 결과 대조 | 구현 완료·개별 검증 통과 | 연결 검증 전 |
| [../74-_function_lines/design.md](../74-_function_lines/design.md) | 독립적인 호출 또는 대입식 대조 | 계약·선언 | 구현 착수 전 |
| [../74-_function_lines/design.md](../74-_function_lines/design.md) | 호출 결과 대조 | 구현 완료·개별 검증 통과 | 연결 검증 전 |

## 상세 동작

1. 줄은 1~4개이고 _rounded_frame으로 배경을 확인한다. 전체 문자 번호는 같은 쪽에서 줄 순서대로 이어진다.
2. 첫 글꼴은 Consolas이며 여섯 대문자와 더하기 기호로 시작하는 부분 글꼴도 허용한다. 첫 문자 크기는 양수이며 이 크기를 기준으로 첫 줄 위쪽은 1.7~1.9배, 왼쪽은 1.5~3.5배, 마지막 줄 아래쪽 여백은 위쪽 여백과 0.01포인트 이내로 같아야 한다.
3. 모든 줄은 보통체 비캡션 수평 줄이며 문자가 있다. 문자는 모두 같은 수평 글꼴이고 첫 글자와 크기 차이가 0.01포인트 이내이며 제외 번호가 없고 너비와 높이가 양수이고 배경 내부에 들어간다. 줄 사이 간격은 첫 글자 크기의 0.4~2배다. 크기·간격·여백과 표시 공백 폭의 포함 경계에는 실수 표현 오차 10⁻⁹포인트를 더한다.
4. 줄 안의 매핑 중 원문에 대응하는 글자가 전체 원문과 같아야 한다. 합성 공백은 실제 원문 위치가 맞닿는 쉼표와 큰따옴표 사이에서 가로 간격이 첫 문자 크기의 0.45~0.65배일 때만 허용한다. 이때 표시 공백 한 칸과 합성 표시는 유지한다. _function_lines로 전체 호출 구문이 맞는지 확인한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| framed-prose | 여러 줄 함수와 따옴표·쉼표, 서체나 간격이 다른 배경 | 확인한 함수의 원문 공백·철자와 조각 위치를 유지한다. | SPDM 74쪽과 126~127쪽의 실문자·합성 공백과 ID를 대조한다. |
| framed-image | 추가 선이나 문장·그림·불연속 글자·제외 문자 | 배경 안 글자를 독립 식으로 인정하지 않는다. | 122쪽 도해와 130~131쪽 인증서 및 합성 경계 자료를 대조한다. |
