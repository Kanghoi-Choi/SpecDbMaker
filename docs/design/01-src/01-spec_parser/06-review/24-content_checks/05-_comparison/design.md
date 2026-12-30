# spec_parser.review.content_checks._comparison 설계

상위 문서는 [../design.md](../design.md)이다.

## 요약

- 종류는 일반 함수이다.
- 이름은 `spec_parser.review.content_checks._comparison`이고 구현 위치는 [../../../../../../../src/spec_parser/review/content_checks.py](../../../../../../../src/spec_parser/review/content_checks.py)이다.
- 수식·각주 또는 쪽 경계의 유형별 원문 판독 기준을 만든다.
- 수신 객체 없이 동기적으로 호출한다. 중간 값을 산출하지 않는다.

## 범위·전제·실행 환경

Python 3.12 가상환경에서 [../design.md](../design.md)의 경계를 따른다.

## 참조 계약

- [../../../01-types/04-issue/design.md](../../../01-types/04-issue/design.md)에서 근거와 지적된 위치 계약을 따른다.
- [../../19-targets/01-checktarget/design.md](../../19-targets/01-checktarget/design.md)에서 판독할 순서와 실제 위치 계약을 따른다.
- [../../../01-types/25-element/design.md](../../../01-types/25-element/design.md)에서 현재 분류와 원문 조각 계약을 따른다.
- [../02-_text_values/design.md](../02-_text_values/design.md)에서 전체 본문과 표식 계약을 따른다.
- [../03-_table_values/design.md](../03-_table_values/design.md)에서 표의 행·열과 양끝 인쇄값 계약을 따른다.

## 사용 조건과 보장

- 사용 전 구조와 지적 ID의 무결성을 확인한 문서를 전달한다. 원래 조립 단계에서 보존한 지적을 사용한다.
- 수식·각주의 한 쪽 단위 또는 두 쪽의 경계 단위에 보낼 한 건의 대조 대상이다.
- 일치하지 않으면 ValueError를 일으킨다. 잘못된 자료의 형식·참조 예외는 대상을 모으는 호출자에게 전달한다.
- 원문과 함께 요청할 수 있는 단위에만 연결한다. 실제 답변·기존 처리·충돌 및 승인은 별도로 검증한다.

## 호출 정의

```python
def _comparison(issue: Issue, elements: tuple[Element, ...]) -> CheckTarget:
    ...
```

암묵적으로 전달하는 인자와 가변 인자는 없다.

## 매개변수

### 필수 매개변수

| 이름 | 타입 | 전달 방식 | 의미·제약 |
| --- | --- | --- | --- |
| `issue` | `Issue` | 위치 또는 이름 | 원래 문서의 조립 지적 |
| `elements` | `tuple[Element, ...]` | 위치 또는 이름 | 원래 후보와 대응한 문서 순서의 현재 요소 |

## 반환값

반환 타입은 `CheckTarget`이다. 수식·각주의 한 쪽 단위 또는 두 쪽의 경계 단위에 보낼 한 건의 대조 대상이다.

## 상태·외부 변화

호출 중의 원문 위치와 문서 순서 색인만 사용한다. 입력·저장본·파일·외부 서비스를 변경하거나 호출하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/04-issue/design.md](../../../01-types/04-issue/design.md) | 근거와 지적된 위치 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../19-targets/01-checktarget/design.md](../../19-targets/01-checktarget/design.md) | 판독할 순서와 실제 위치 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/25-element/design.md](../../../01-types/25-element/design.md) | 현재 분류와 원문 조각 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../02-_text_values/design.md](../02-_text_values/design.md) | 전체 본문과 표식 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../03-_table_values/design.md](../03-_table_values/design.md) | 표의 행·열과 양끝 인쇄값 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |

## 상세 동작

1. 각 요소의 조각 위치를 보존한다. 분류 확인은 math와 footnote만 가능하다. 한 쪽 단위 page에 배정하고 종류와 전체 글자를 판독하도록 한다.
2. 경계에는 연속한 두 쪽이 필요하다. PARAGRAPH_CONTINUATION은 양쪽 문단, TABLE_CONTINUATION은 양쪽 표로 한정한다. CONTINUATION_CONFIRM은 양쪽이 문단·목록·각주·수식·표에 속하면 각각의 종류에 맞는 근거를 요구한다. 양쪽 중 그림이 있으면 보류한다.
3. 두 쪽 모두 확실히 분리된 점을 확인할 수 있는 경우에만 일치로 볼 수 있게 separate, 앞쪽과 다음 쪽의 종류 및 판독 기준을 순서대로 넣고 boundary와 첫 쪽 번호로 단위를 구별한다. 대조 방법은 양쪽 모두 문단·목록·표인 경우와 여러 종류가 섞인 경우를 구분한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| 01 유형 | 한 쪽의 수식과 양쪽 표 | 유형별 순서로 실제 판독할 근거를 정한다. | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
| 02 분리 | 문단과 목록 경계, 그림과 목록, 표와 문단인 표 확인 코드 | 첫 경우만 두 쪽의 대조 대상이다. | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
