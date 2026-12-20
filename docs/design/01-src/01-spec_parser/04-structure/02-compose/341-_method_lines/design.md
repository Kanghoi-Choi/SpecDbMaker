# spec_parser.structure.compose._method_lines 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose._method_lines`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: TCG Core의 한 호출과 응답이 들어 있는 표제 없는 도형에서 실제 근거 행을 확인한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출. 제너레이터가 아니다.

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md#범위전제실행-환경)의 Python 3.12 가상환경과 도구 버전을 적용한다.

## 참조 계약

- [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md)의 `LayoutPage` 한 페이지의 배치 분석 결과
- [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md)의 `Line` 배치 분석의 줄
- [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md)의 `Edge` 선·도형의 선 조각
- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)의 `Box` 가시 페이지 위치의 네 좌표
- [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md)의 `Fragment` 출력과 연결하는 원문 조각
- [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md)의 `Char` PDF에서 직접 추출한 문자
- [../14-_source_sequence/design.md](../14-_source_sequence/design.md)의 도형 전체의 실제 원문 문자 순서를 확인한다.
- [../338-_tcg_rectangles/design.md](../338-_tcg_rectangles/design.md)의 대상 도형의 모든 획과 실제 인쇄 순서의 직사각형을 대조한다.
- [../339-_method_bands/design.md](../339-_method_bands/design.md)의 TCG Core 호출 예시 상자의 네 모서리와 분할된 양옆 테두리에서 물리 행을 찾는다.
- [../340-_method_row/design.md](../340-_method_row/design.md)의 TCG Core 호출 상자의 인쇄 행에서 별도 공백을 실제 글자와 함께 원문 순서로 읽는다.

## 사용 조건과 보장

- 사용 전 조건: 규격과 표제 유무 및 상자의 종류·중첩은 호출자가 확인한다. 입력 줄의 원문과 쪽, 상자의 단일성을 보장한다.
- 정상 완료 시 보장: 확인한 경우 실제 인쇄 행 기준으로 공백을 모은 줄 전체다. 표시나 표기를 새로 만들지 않는다.
- 실패 시 보장: 근거가 부족하면 입력을 그대로 돌려준다. 예상하지 않은 내부 예외는 전달한다.
- 호출자 책임: 입력 계약을 지키고 결과와 입력의 내부 자료를 불변으로 취급한다.

## 호출 정의

```python
def _method_lines(
    page: LayoutPage, box: Box, lines: tuple[Line, ...], strokes: tuple[Edge, ...],
) -> tuple[Line, ...]:
    ...
```

암묵적인 수신 객체와 기본값·가변 인자가 없다. 모든 인자는 위치 또는 이름으로 제공한다.

## 매개변수

### 필수 매개변수

- `page`
  - 타입: `LayoutPage`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 원문 쪽과 실제 인쇄 획
- `box`
  - 타입: `Box`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 배치에서 정한 단독 상자 외곽
- `lines`
  - 타입: `tuple[Line, ...]`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 도형 안의 원문 글자만 모아 만든 줄
- `strokes`
  - 타입: `tuple[Edge, ...]`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 도형 후보의 원래 획 전체

## 반환값

- 정확한 타입: `tuple[Line, ...]`
- 확인한 경우 실제 인쇄 행 기준으로 공백을 모은 줄 전체다. 표시나 표기를 새로 만들지 않는다.
- 근거가 부족하면 입력을 그대로 돌려준다. 예상하지 않은 내부 예외는 전달한다.

## 상태·외부 변화

입력의 내부 값까지 보존하고 지역 자료만 만든다. 파일·네트워크와 전역 상태에 영향을 주지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md) | `LayoutPage` 한 페이지의 배치 분석 결과 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md) | `Line` 배치 분석의 줄 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md) | `Edge` 선·도형의 선 조각 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md) | `Box` 가시 페이지 위치의 네 좌표 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md) | `Fragment` 출력과 연결하는 원문 조각 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md) | `Char` PDF에서 직접 추출한 문자 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../14-_source_sequence/design.md](../14-_source_sequence/design.md) | 도형 전체의 실제 원문 문자 순서를 확인한다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../14-_source_sequence/design.md](../14-_source_sequence/design.md) | 호출 결과와 보류 조건 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../338-_tcg_rectangles/design.md](../338-_tcg_rectangles/design.md) | 대상 도형의 모든 획과 실제 인쇄 순서의 직사각형을 대조한다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../338-_tcg_rectangles/design.md](../338-_tcg_rectangles/design.md) | 네 획씩 묶은 실제 도형 전체 대조 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../339-_method_bands/design.md](../339-_method_bands/design.md) | TCG Core 호출 예시 상자의 네 모서리와 분할된 양옆 테두리에서 물리 행을 찾는다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../339-_method_bands/design.md](../339-_method_bands/design.md) | 외곽과 물리 행 구간 대조 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../340-_method_row/design.md](../340-_method_row/design.md) | TCG Core 호출 상자의 인쇄 행에서 별도 공백을 실제 글자와 함께 원문 순서로 읽는다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../340-_method_row/design.md](../340-_method_row/design.md) | 한 행의 원문 조각과 공백 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. 실패하지 않은 612×792pt 쪽에서 수평 content 역할의 줄이 네 개 이상이며 실제 쪽·영역과 같고 공백 하나짜리 줄이 있어야 한다. 표 후보·이미지·여백 번호·제외 근거가 상자에 닿으면 보류한다.
2. _tcg_rectangles와 _method_bands를 순서대로 적용한다. 실제 구간이 셋 이상이고 원래 줄 수보다 적어야 한다. 각 구간 위아래 사이에 윗변이 있는 줄을 _method_row로 대조한다.
3. 사용한 원래 줄들이 입력과 순서·내용이 같아야 한다. 새 순서에서 모든 글자가 같은 쪽에 연속해 있는지 _source_sequence로 대조한다.
4. 행마다 양끝 공백을 뺀 원문을 공백으로 이은 뒤 호출과 응답 사이에 단독 => 행이 한 번인지 확인한다. 호출은 영문자로 시작하는 영숫자·밑줄 이름 두 개를 점으로 잇거나 <InvokingID>.<MethodName>이고 그 뒤에 여는 대괄호가 있다. 응답은 같은 형식의 이름이 선택적으로 앞서며 대괄호로 시작하고 끝난다. 호출부의 실제 괄호 수가 맞지 않아도 원문을 그대로 둔다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| _method_lines-01 evidence | 호출과 응답, 별도 들여쓰기·기울임 공백 | 근거 행 단위 복원 | 세 공백 배치와 원래 인쇄가 불균형한 괄호 포함 |
| _method_lines-02 hold | 별개 표·이미지·중복 화살표·부정확한 글자 순서 | 원래 줄 전체 유지 | 실제 배치와 한 조건씩 다른 자료를 대조한다. |
