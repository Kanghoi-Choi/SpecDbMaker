# spec_parser.review.content_checks._elements 설계

상위 문서는 [../design.md](../design.md)이다.

## 요약

- 종류는 일반 함수이다.
- 이름은 `spec_parser.review.content_checks._elements`이고 구현 위치는 [../../../../../../../src/spec_parser/review/content_checks.py](../../../../../../../src/spec_parser/review/content_checks.py)이다.
- 현재 요소와 보존한 조립 후보가 같고 쪽과 섹션 순서가 맞는지 대조한다.
- 수신 객체 없이 동기적으로 호출한다. 중간 값을 산출하지 않는다.

## 범위·전제·실행 환경

Python 3.12 가상환경에서 [../design.md](../design.md)의 경계를 따른다.

## 참조 계약

- [../../../01-types/25-element/design.md](../../../01-types/25-element/design.md)에서 현재 분류와 원문 조각 계약을 따른다.
- [../../../01-types/04-issue/design.md](../../../01-types/04-issue/design.md)에서 근거와 지적된 위치 계약을 따른다.
- [../../../04-structure/02-compose/design.md](../../../04-structure/02-compose/design.md)에서 후보 필드와 보존 순서 계약을 따른다.
- [../01-_locations/design.md](../01-_locations/design.md)에서 대상·원문 조각 전체 대조 계약을 따른다.

## 사용 조건과 보장

- 사용 전 구조와 지적 ID의 무결성을 확인한 문서를 전달한다. 원래 조립 단계에서 보존한 지적을 사용한다.
- 현재 문서 순서로 정렬된 요소 한 개 또는 두 개다.
- 일치하지 않으면 ValueError를 일으킨다. 잘못된 자료의 형식·참조 예외는 대상을 모으는 호출자에게 전달한다.
- 원문과 함께 요청할 수 있는 단위에만 연결한다. 실제 답변·기존 처리·충돌 및 승인은 별도로 검증한다.

## 호출 정의

```python
def _elements(
    issue: Issue, available: dict[str, Element], order: dict[str, int],
) -> tuple[Element, ...]:
    ...
```

암묵적으로 전달하는 인자와 가변 인자는 없다.

## 매개변수

### 필수 매개변수

| 이름 | 타입 | 전달 방식 | 의미·제약 |
| --- | --- | --- | --- |
| `issue` | `Issue` | 위치 또는 이름 | 원래 문서의 조립 지적 |
| `available` | `dict[str, Element]` | 위치 또는 이름 | 현재 단일 쪽에서 확인 가능한 ID별 요소 |
| `order` | `dict[str, int]` | 위치 또는 이름 | 현재 문서의 요소 ID별 순번 |

## 반환값

반환 타입은 `tuple[Element, ...]`이다. 현재 문서 순서로 정렬된 요소 한 개 또는 두 개다.

## 상태·외부 변화

호출 중의 원문 위치와 문서 순서 색인만 사용한다. 입력·저장본·파일·외부 서비스를 변경하거나 호출하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/25-element/design.md](../../../01-types/25-element/design.md) | 현재 분류와 원문 조각 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/04-issue/design.md](../../../01-types/04-issue/design.md) | 근거와 지적된 위치 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../04-structure/02-compose/design.md](../../../04-structure/02-compose/design.md) | 후보 필드와 보존 순서 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../01-_locations/design.md](../01-_locations/design.md) | 대상·원문 조각 전체 대조 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |

## 상세 동작

1. 수식·각주는 원래 후보 한 개를, 경계는 후보 두 개를 요구한다. 후보 ID마다 현재 요소 하나가 있어야 한다. 문서 순서로 요소를 배열한다. ID 중복·소속 불일치·서로 건너뛴 쪽이나 뒤집힌 순서가 없어야 한다.
2. 보존한 후보의 id·kind·section_id·ownership·fragments·caption·content·uncertain 여덟 필드를 현재 요소에서 뽑아 정규 JSON 문자열로 비교한다. 원래 배열과 같은 정렬과 필드 구성을 요구한다. 대상 위치와 원문 조각 전체의 대응도 확인한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| 01 단일·경계 | 유형 한 건과 두 쪽의 서로 다른 후보 | 현재 읽기 순서로 얻는다. | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
| 02 본문 변경 | 순번·쪽·절·크기 타입 변경, 후보 중복 또는 다른 칸 표기 | 거부한다. | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
