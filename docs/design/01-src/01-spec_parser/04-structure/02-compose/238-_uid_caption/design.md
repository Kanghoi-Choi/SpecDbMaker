# spec_parser.structure.compose._uid_caption 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose._uid_caption`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: 쪽 끝의 LifeCycle 변경 표제가 다음 쪽에서 복원한 UID 표에 해당하는지 확인한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출. 제너레이터가 아니다.

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md#범위전제실행-환경)의 Python 3.12 가상환경과 도구 버전을 적용한다.

## 참조 계약

- [../../../01-types/25-element/design.md](../../../01-types/25-element/design.md)의 `Element` 파싱한 문단·그림·표 등 요소
- [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md)의 `Line` 배치 분석의 줄
- [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md)의 `LayoutPage` 한 페이지의 배치 분석 결과
- [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md)의 `Fragment` 출력과 연결하는 원문 조각
- [../../../01-types/22-tablecontent/design.md](../../../01-types/22-tablecontent/design.md)의 `TableContent` 표의 의미 구조
- [../../../01-types/21-cell/design.md](../../../01-types/21-cell/design.md)의 `Cell` 병합·중첩을 표현하는 표 셀
- [../237-_table_context/design.md](../237-_table_context/design.md)의 번호 표제와 설명·표가 같은 절에 있으며 원문 한 줄과 일치하는지 대조한다.

## 사용 조건과 보장

- 사용 전 조건: 본문 구성 뒤 미연결된 단독 표제와 바로 앞 설명, UID·설명 열을 복원한 바로 다음 표의 계약을 적용한다.
- 정상 완료 시 보장: 앞쪽 하단의 표제와 도입부, 바로 다음 쪽 상단의 표에서 소속과 이름·형식·위치가 함께 맞으면 참이다.
- 실패 시 보장: 근거가 하나라도 맞지 않으면 거짓이다. 예상하지 않은 내부 예외는 전달한다.
- 호출자 책임: 입력 계약을 지키고 결과와 입력의 내부 자료를 불변으로 취급한다.

## 호출 정의

```python
def _uid_caption(
    intro: Element, label: Element, target: Element, line: Line, first: LayoutPage, last: LayoutPage,
) -> bool:
    ...
```

암묵적인 수신 객체와 기본값·가변 인자가 없다. 모든 인자는 위치 또는 이름으로 제공한다.

## 매개변수

### 필수 매개변수

- `intro`
  - 타입: `Element`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 번호 표제 바로 앞의 설명 후보이다.
- `label`
  - 타입: `Element`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 미연결 제목이 본문 문단으로 남은 후보이다.
- `target`
  - 타입: `Element`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 제목 바로 다음의 표 후보이다.
- `line`
  - 타입: `Line`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 번호 표제의 원래 한 줄이다.
- `first`
  - 타입: `LayoutPage`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 제목이 인쇄된 쪽이다.
- `last`
  - 타입: `LayoutPage`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 표가 있는 쪽이다.

## 반환값

- 정확한 타입: `bool`
- 앞쪽 하단의 표제와 도입부, 바로 다음 쪽 상단의 표에서 소속과 이름·형식·위치가 함께 맞으면 참이다.
- 근거가 하나라도 맞지 않으면 거짓이다. 예상하지 않은 내부 예외는 전달한다.

## 상태·외부 변화

입력의 내부 값까지 보존하고 지역 자료만 만든다. 파일·네트워크와 전역 상태에 영향을 주지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/25-element/design.md](../../../01-types/25-element/design.md) | `Element` 파싱한 문단·그림·표 등 요소 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md) | `Line` 배치 분석의 줄 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md) | `LayoutPage` 한 페이지의 배치 분석 결과 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md) | `Fragment` 출력과 연결하는 원문 조각 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/22-tablecontent/design.md](../../../01-types/22-tablecontent/design.md) | `TableContent` 표의 의미 구조 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/21-cell/design.md](../../../01-types/21-cell/design.md) | `Cell` 병합·중첩을 표현하는 표 셀 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../237-_table_context/design.md](../237-_table_context/design.md) | 번호 표제와 설명·표가 같은 절에 있으며 원문 한 줄과 일치하는지 대조한다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../237-_table_context/design.md](../237-_table_context/design.md) | 앞뒤 문단과 표의 독립성·공통 소속·원문 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. 두 쪽 번호가 연속이고 _table_context에 인자를 그대로 보낸 결과가 참이어야 한다.
2. 제목 전체는 `Table `에 0으로 시작하지 않는 양의 ASCII 십진 정수와 ` LifeCycle Type Table Modification`을 붙인 값이다. 뒤의 일반 공백은 허용한다. 도입부에는 단어 경계의 `life_cycle_state type` 다음에 한 글자 이상이 나오고, 단어 경계의 `Table `, 같은 번호, 콜론, 선택적인 일반 공백으로 끝나야 한다.
3. 표의 좌우 경계 안쪽에 제목이 엄격히 포함되고 각각의 가로 중심 차이는 제목 글자 크기의 절반 이하다. 설명 끝은 제목 위에 닿지 않는다. 제목 아래는 앞쪽 높이의 85% 이상, 표 위쪽은 뒤쪽 높이의 15% 이하다.
4. 행·열 순서로 정렬한 표 내용이 두 행과 다섯 열의 열 칸이며 머리행은 첫 행뿐이다. 순서대로 인덱스를 5로 나눈 몫과 나머지가 행과 열이어야 한다. 각 칸은 행·열 크기가 1이며 하위 표나 unread 상태가 없어야 한다.
5. 본문 두 번째 칸과 세 번째 칸의 문구에서 각각 앞뒤 공백을 뺀 후 이름은 `life_cycle_state`이고 형식은 `Enumeration_Type,`로 시작할 때만 참이다. 값이 없으면 빈 문자열로 본다. 어느 단계에서든 조건이 맞지 않으면 거짓이다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| _uid_caption-01 1~2단계 표제 | 연속 쪽의 같은 번호·다른 번호·비슷한 이름·본문 인용 | 단독 표제와 실제 같은 참조만 인정 | Opal 2.02 88~89쪽에서 번호·소개·제목 문구 변형 |
| _uid_caption-02 3단계 배치 | 같은 절의 연속 표제와 다른 절 또는 수평 중심이 다른 표 | 실제 정렬과 쪽 높이가 맞을 때만 참 | 위아래 비율 및 중심 차이의 양끝 대조 |
| _uid_caption-03 4~5단계 본문 | 열거형의 다른 이름, 머리글 차이, 미판독·하위 표·누락 | 거짓 | 같은 표제에 연결하려는 내용만 변경 |
