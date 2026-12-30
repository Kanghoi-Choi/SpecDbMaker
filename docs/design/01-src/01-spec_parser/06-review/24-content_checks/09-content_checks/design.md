# spec_parser.review.content_checks.content_checks 설계

상위 문서는 [../design.md](../design.md)이다.

## 요약

- 종류는 일반 함수이다.
- 이름은 `spec_parser.review.content_checks.content_checks`이고 구현 위치는 [../../../../../../../src/spec_parser/review/content_checks.py](../../../../../../../src/spec_parser/review/content_checks.py)이다.
- 한 쪽의 유형·단 순서와 맞닿은 두 쪽의 분리 여부를 확인할 지적을 찾는다.
- 수신 객체 없이 동기적으로 호출한다. 중간 값을 산출하지 않는다.

## 범위·전제·실행 환경

Python 3.12 가상환경에서 [../design.md](../design.md)의 경계를 따른다.

## 참조 계약

- [../../../01-types/27-documentdata/design.md](../../../01-types/27-documentdata/design.md)에서 검증한 전체 문서 계약을 따른다.
- [../../../01-types/25-element/design.md](../../../01-types/25-element/design.md)에서 원문 소유자·소속과 쪽 계약을 따른다.
- [../../../01-types/04-issue/design.md](../../../01-types/04-issue/design.md)에서 근거와 지적된 위치 계약을 따른다.
- [../../19-targets/01-checktarget/design.md](../../19-targets/01-checktarget/design.md)에서 판독할 순서와 실제 위치 계약을 따른다.
- [../08-_index/design.md](../08-_index/design.md)에서 원문과 소유자 계약을 따른다.
- [../06-_columns/design.md](../06-_columns/design.md)에서 여러 단의 순서 계약을 따른다.
- [../04-_elements/design.md](../04-_elements/design.md)에서 유형과 경계의 현재 후보 계약을 따른다.
- [../05-_comparison/design.md](../05-_comparison/design.md)에서 각 항목 판독 기준 계약을 따른다.
- [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md)에서 같은 쪽의 수평 본문 조각 계약을 따른다.
- [../../../01-types/19-textcontent/design.md](../../../01-types/19-textcontent/design.md)에서 본문 종류 계약을 따른다.
- [../11-_edges/design.md](../11-_edges/design.md)에서 첫·끝에 남은 요소 쌍 계약을 따른다.

## 사용 조건과 보장

- 사용 전 구조와 지적 ID의 무결성을 확인한 문서를 전달한다. 원래 조립 단계에서 보존한 지적을 사용한다.
- 원래 지적 순서로 대조할 대상이다. 한 지적은 최대 한 번만 반환한다.
- 근거가 불일치하면 해당 후보를 사용하지 않는다. 내부 판별 함수는 ValueError 등으로 불충분한 근거를 알리고 공개 함수에서 해당 지적만 보류한다. 문서 자체의 계약 위반은 호출자의 검증 책임이다.
- 원문과 함께 요청할 수 있는 단위에만 연결한다. 실제 답변·기존 처리·충돌 및 승인은 별도로 검증한다.

## 호출 정의

```python
def content_checks(document: DocumentData) -> tuple[CheckTarget, ...]:
    ...
```

암묵적으로 전달하는 인자와 가변 인자는 없다.

## 매개변수

### 필수 매개변수

| 이름 | 타입 | 전달 방식 | 의미·제약 |
| --- | --- | --- | --- |
| `document` | `DocumentData` | 위치 또는 이름 | 구조와 원래 지적의 무결성을 확인한 현재 문서 |

## 반환값

반환 타입은 `tuple[CheckTarget, ...]`이다. 원래 지적 순서로 대조할 대상이다. 한 지적은 최대 한 번만 반환한다.

## 상태·외부 변화

호출 중의 원문 위치와 문서 순서 색인만 사용한다. 입력·저장본·파일·외부 서비스를 변경하거나 호출하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/27-documentdata/design.md](../../../01-types/27-documentdata/design.md) | 검증한 전체 문서 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/25-element/design.md](../../../01-types/25-element/design.md) | 원문 소유자·소속과 쪽 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/04-issue/design.md](../../../01-types/04-issue/design.md) | 근거와 지적된 위치 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../19-targets/01-checktarget/design.md](../../19-targets/01-checktarget/design.md) | 판독할 순서와 실제 위치 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../08-_index/design.md](../08-_index/design.md) | 원문과 소유자 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../06-_columns/design.md](../06-_columns/design.md) | 여러 단의 순서 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../04-_elements/design.md](../04-_elements/design.md) | 유형과 경계의 현재 후보 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../05-_comparison/design.md](../05-_comparison/design.md) | 각 항목 판독 기준 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md) | 같은 쪽의 수평 본문 조각 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/19-textcontent/design.md](../../../01-types/19-textcontent/design.md) | 본문 종류 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../11-_edges/design.md](../11-_edges/design.md) | 첫·끝에 남은 요소 쌍 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |

## 상세 동작

1. 현재 요소를 문서 순서로 색인한다. 중복 ID를 가진 지적은 모두 보류한다. 원래 파서 지적 중 TYPE_CONFIRM, COLUMN_LAYOUT, PARAGRAPH_CONTINUATION, CONTINUATION_CONFIRM, TABLE_CONTINUATION만 본다. 저장 뒤 추가된 검수 의견은 이 대조의 대상이 아니다.
2. 쪽별로 수평 본문 조각을 모아 단 순서 지적의 후보를 빠짐없이 확인한다. 그 밖에는 원래 후보와 현재 요소 전체를 비교하고 종류·쪽·내용을 검사한다. 조각의 소유자가 분명하지 않거나 근거가 빠지면 보류한다. 같은 위치에 다른 조각이 걸리는 문제는 단위 배정 시에도 다시 확인한다. 두 쪽 경계의 요소가 현재의 첫·끝 쌍에 속하는지도 검사한다.
3. 원문이 일치하지 않거나 후보를 복원할 수 없는 경우 해당 지적만 제외한다. 실제 단위에 포함되는지와 다른 지적과의 충돌 및 마지막 응답은 호출자가 따로 확인한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| 01 혼합 | 현재 내용·위치가 일치하는 지적과 손상된 지적, 다른 코드 | 대조 가능한 지적만 원래 순서로 반환한다. | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
| 02 실행 독립 | 같은 문서와 판독 기록의 유무 | 기존 응답과 무관한 동일 결과다. | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
| 03 중복 | 같은 지적 ID가 둘 이상 존재 | 해당 ID 모두 제외한다. | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
