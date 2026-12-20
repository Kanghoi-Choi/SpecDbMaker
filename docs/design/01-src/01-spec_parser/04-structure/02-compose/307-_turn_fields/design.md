# spec_parser.structure.compose._turn_fields 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose._turn_fields`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: 다음 쪽 첫 글자부터 실제 행의 셀 내용과 원문 근거가 같은 순서로 이어지는지 확인한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출. 제너레이터가 아니다.

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md#범위전제실행-환경)의 Python 3.12 가상환경과 도구 버전을 적용한다.

## 참조 계약

- [../../../01-types/22-tablecontent/design.md](../../../01-types/22-tablecontent/design.md)의 `TableContent` 표의 의미 구조
- [../../../01-types/21-cell/design.md](../../../01-types/21-cell/design.md)의 `Cell` 병합·중첩을 표현하는 표 셀
- [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md)의 `Fragment` 출력과 연결하는 원문 조각
- [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md)의 `LayoutPage` 한 페이지의 배치 분석 결과
- [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md)의 `Line` 배치 분석의 줄
- [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md)의 `Char` PDF에서 직접 추출한 문자
- [../333-_byte_heading/design.md](../333-_byte_heading/design.md)의 바이트 표의 네 열 이름과 쪽 첫 39자의 서체 구성이 일치하는지 확인한다.

## 사용 조건과 보장

- 사용 전 조건: 다음 쪽 표에 제목을 연결하기 전 이미 구성된 셀과 원문을 준다.
- 정상 완료 시 보장: 표의 첫 두 행 또는 세 행을 실제 인쇄 문자열로 돌려준다.
- 실패 시 보장: 문자열이나 순번이 다르면 빈 튜플이다. 예상하지 않은 내부 예외는 전달한다.
- 호출자 책임: 입력 계약을 지키고 결과와 입력의 내부 자료를 불변으로 취급한다.

## 호출 정의

```python
def _turn_fields(table: TableContent, page: LayoutPage, count: int, byte_header: bool = False) -> tuple[tuple[str, ...], ...]:
    ...
```

암묵적인 수신 객체와 가변 인자가 없다. 모든 인자는 위치 또는 이름으로 제공한다.

## 매개변수

### 필수 매개변수

- `table`
  - 타입: `TableContent`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 다음 쪽 맨 위에서 확인한 표
- `page`
  - 타입: `LayoutPage`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 표를 읽은 쪽
- `count`
  - 타입: `int`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 머리를 포함한 필수 행 수

### 기본값이 있는 매개변수

- `byte_header`
  - 타입: `bool`
  - 전달 방식: 위치 또는 이름
  - 의미: 반복된 4열 바이트 표의 추가 인쇄 양식을 확인할지 여부
  - 기본값: 함수 정의 시의 불변값 `False`
  - 제약: 바이트 위치와 반복 머리를 대조한 표에서만 참으로 전달한다.

## 반환값

- 정확한 타입: `tuple[tuple[str, ...], ...]`
- 표의 첫 두 행 또는 세 행을 실제 인쇄 문자열로 돌려준다.
- 문자열이나 순번이 다르면 빈 튜플이다. 예상하지 않은 내부 예외는 전달한다.

## 상태·외부 변화

입력의 내부 값까지 보존하고 지역 자료만 만든다. 파일·네트워크와 전역 상태에 영향을 주지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/22-tablecontent/design.md](../../../01-types/22-tablecontent/design.md) | `TableContent` 표의 의미 구조 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/21-cell/design.md](../../../01-types/21-cell/design.md) | `Cell` 병합·중첩을 표현하는 표 셀 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md) | `Fragment` 출력과 연결하는 원문 조각 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md) | `LayoutPage` 한 페이지의 배치 분석 결과 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md) | `Line` 배치 분석의 줄 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md) | `Char` PDF에서 직접 추출한 문자 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../333-_byte_heading/design.md](../333-_byte_heading/design.md) | 바이트 표의 네 열 이름과 쪽 첫 39자의 서체 구성이 일치하는지 확인한다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../333-_byte_heading/design.md](../333-_byte_heading/design.md) | 네 열 머리의 39개 글자별 원문과 서체 배열 대조 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. 첫 행만 머리다. 자료형 표는 두 열 네 행이며 네 행을 모두 요청한다. 다른 표는 3~4열이고 2~3행을 요청하며 표에 그 수 이상의 행이 있다. 원래 줄의 모든 문자 ID는 유일해야 한다.
2. 칸을 행과 열 순으로 확인한다. 실제 행마다 열 수와 같은 개수의 칸이 있고 병합·내포·공란·미판독이 없어야 한다. 내용 조각마다 쪽·회전·문자 ID와 원문을 확인한다. 두 조각 사이의 문자가 이동해 칸 전체의 합만 같을 때도 보류한다.
3. 모든 내용 글자는 수평이고 이 쪽의 c0부터 마지막 칸까지 끊김 없이 이어져야 한다. 기본 머리 글꼴은 Helvetica-Bold 7.5pt이며 크기 허용차는 반올림 1e-9pt를 포함해 0.01pt에 해당 오차를 더한다. 표시용 공백은 근거에 넣지 않는다.
4. byte_header가 참이고 두 행을 요청하면 [../333-_byte_heading/design.md](../333-_byte_heading/design.md)에 표와 해당 쪽 원문 문자 사전 및 쪽 번호를 준다. 이 함수가 참일 때만 그 머리 글꼴도 허용한다. 생략하거나 거짓일 때에는 기존 Helvetica-Bold만 허용한다. 본문의 문자 순번과 원문 검사는 그대로 유지한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| _turn_fields-01 정상 | 맨 위의 두 열 자료형 표, 세 열 또는 네 열 표 | 셀 순서에 따른 인쇄 원문이다. | 실제 첫 문자와 행 근거, 여러 줄로 꺾인 셀을 대조한다. |
| _turn_fields-02 보류 | 같은 쪽의 앞 문장이 있거나 근거 단절·다른 머리·누락·겹침 | 빈 튜플이다. | 첫 ID와 조각 내용, 쪽과 칸 순서를 달리한다. |
| _turn_fields-03 바이트 표 | 4열·2행 요청, 괄호만 다른 글꼴 또는 동일 Arial 머리 | 별도 인자가 참일 때에만 새 양식을 확인한다. | 인자 생략과 거짓, 혼합·세 행·서체 반례 및 이전 표제 연결을 대조한다. |
