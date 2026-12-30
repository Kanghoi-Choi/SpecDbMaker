# spec_parser.review.content_checks._index 설계

상위 문서는 [../design.md](../design.md)이다.

## 요약

- 종류는 일반 함수이다.
- 이름은 `spec_parser.review.content_checks._index`이고 구현 위치는 [../../../../../../../src/spec_parser/review/content_checks.py](../../../../../../../src/spec_parser/review/content_checks.py)이다.
- 한 쪽짜리 현재 요소와 원문 조각의 소유자를 문서 순서대로 색인한다.
- 수신 객체 없이 동기적으로 호출한다. 중간 값을 산출하지 않는다.

## 범위·전제·실행 환경

Python 3.12 가상환경에서 [../design.md](../design.md)의 경계를 따른다.

## 참조 계약

- [../../../01-types/27-documentdata/design.md](../../../01-types/27-documentdata/design.md)에서 검증한 전체 문서 계약을 따른다.
- [../../../01-types/25-element/design.md](../../../01-types/25-element/design.md)에서 원문 소유자·소속과 쪽 계약을 따른다.
- [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md)에서 문자와 근거 위치 계약을 따른다.
- [../../../01-types/24-section/design.md](../../../01-types/24-section/design.md)에서 조상과 소속 계약을 따른다.
- [../../../01-types/22-tablecontent/design.md](../../../01-types/22-tablecontent/design.md)에서 표 안의 셀과 원래 영역 계약을 따른다.

## 사용 조건과 보장

- 사용 전 구조와 지적 ID의 무결성을 확인한 문서를 전달한다. 원래 조립 단계에서 보존한 지적을 사용한다.
- 대상 요소와 모든 본문 조각의 소유자, 문서 순서를 각 사전에 담는다.
- 근거가 불일치하면 해당 후보를 사용하지 않는다. 내부 판별 함수는 ValueError 등으로 불충분한 근거를 알리고 공개 함수에서 해당 지적만 보류한다. 문서 자체의 계약 위반은 호출자의 검증 책임이다.
- 원문과 함께 요청할 수 있는 단위에만 연결한다. 실제 답변·기존 처리·충돌 및 승인은 별도로 검증한다.

## 호출 정의

```python
def _index(
    document: DocumentData,
) -> tuple[dict[str, Element], dict[Fragment, Element | None], dict[str, int]]:
    ...
```

암묵적으로 전달하는 인자와 가변 인자는 없다.

## 매개변수

### 필수 매개변수

| 이름 | 타입 | 전달 방식 | 의미·제약 |
| --- | --- | --- | --- |
| `document` | `DocumentData` | 위치 또는 이름 | 쪽과 요소의 순서·소속을 검증한 문서 |

## 반환값

반환 타입은 `tuple[dict[str, Element], dict[Fragment, Element | None], dict[str, int]]`이다. 대상 요소와 모든 본문 조각의 소유자, 문서 순서를 각 사전에 담는다.

## 상태·외부 변화

호출 중의 원문 위치와 문서 순서 색인만 사용한다. 입력·저장본·파일·외부 서비스를 변경하거나 호출하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/27-documentdata/design.md](../../../01-types/27-documentdata/design.md) | 검증한 전체 문서 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/25-element/design.md](../../../01-types/25-element/design.md) | 원문 소유자·소속과 쪽 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md) | 문자와 근거 위치 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/24-section/design.md](../../../01-types/24-section/design.md) | 조상과 소속 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/22-tablecontent/design.md](../../../01-types/22-tablecontent/design.md) | 표 안의 셀과 원래 영역 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |

## 상세 동작

1. 대상 쪽에서 판독에 성공하고 확정한 절의 경로도 모두 확실한 경우만 확인한다. 앞부분이나 보조 자료 및 미확정·병합·여러 쪽에 걸친 요소는 제외한다.
2. 현재 절 앵커·본문·표 안의 조각을 인덱싱한다. 소유자가 여러 개거나 대조 대상이 아닌 조각은 None이다. 여러 항목이 같은 ID로 보존한 과거 요소 또는 병합에 사용한 출처를 재사용하지 않는다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| 01 정상 | 확정된 절에서 한 쪽의 본문이 여러 줄로 구성됨 | 본문과 원래 순서가 대응한다. | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
| 02 충돌 | 미확정 조상, 보조 쪽·병합 전 ID 재사용 또는 셀에도 같은 조각 | 대상 또는 유일한 소유자로 쓰지 않는다. | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
