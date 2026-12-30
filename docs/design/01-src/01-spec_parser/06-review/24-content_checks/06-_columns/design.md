# spec_parser.review.content_checks._columns 설계

상위 문서는 [../design.md](../design.md)이다.

## 요약

- 종류는 일반 함수이다.
- 이름은 `spec_parser.review.content_checks._columns`이고 구현 위치는 [../../../../../../../src/spec_parser/review/content_checks.py](../../../../../../../src/spec_parser/review/content_checks.py)이다.
- 한 쪽의 여러 단에서 원문에 보이는 줄과 현재 본문의 순서를 대응한다.
- 수신 객체 없이 동기적으로 호출한다. 중간 값을 산출하지 않는다.
- 분해 검토에서 같은 원문 줄·본문 대응을 보존하며 후보·소유자와 순서를 한 번에 대조한다. 기하 관계와 본문 확인은 별도 함수가 담당한다.

## 범위·전제·실행 환경

Python 3.12 가상환경에서 [../design.md](../design.md)의 경계를 따른다.

## 참조 계약

- [../../../01-types/04-issue/design.md](../../../01-types/04-issue/design.md)에서 근거와 지적된 위치 계약을 따른다.
- [../../19-targets/01-checktarget/design.md](../../19-targets/01-checktarget/design.md)에서 판독할 순서와 실제 위치 계약을 따른다.
- [../../19-targets/02-reading/design.md](../../19-targets/02-reading/design.md)에서 대소문자·구두점을 보존하는 공백과 유니코드 정규화 계약을 따른다.
- [../../../01-types/25-element/design.md](../../../01-types/25-element/design.md)에서 현재 분류와 원문 조각 계약을 따른다.
- [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md)에서 문자와 근거 위치 계약을 따른다.
- [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md)에서 원래 줄과 조각 계약을 따른다.
- [../../../04-structure/05-text/design.md](../../../04-structure/05-text/design.md)에서 원문 순서와 연결 매핑 계약을 따른다.
- [../../12-correction_io/04-_restore/design.md](../../12-correction_io/04-_restore/design.md)에서 필드와 자료형 복원 계약을 따른다.
- [../01-_locations/design.md](../01-_locations/design.md)에서 위치·근거 대조 계약을 따른다.
- [../02-_text_values/design.md](../02-_text_values/design.md)에서 본문·문자 대조 계약을 따른다.
- [../07-_parallel/design.md](../07-_parallel/design.md)에서 줄 사이의 겹침과 연결 계약을 따른다.

## 사용 조건과 보장

- 사용 전 구조와 지적 ID의 무결성을 확인한 문서를 전달한다. 원래 조립 단계에서 보존한 지적을 사용한다.
- 한 단위에서 모든 줄을 원문 읽기 순서와 대조하기 위한 대상이다.
- 일치하지 않으면 ValueError를 일으킨다. 잘못된 자료의 형식·참조 예외는 대상을 모으는 호출자에게 전달한다.
- 원문과 함께 요청할 수 있는 단위에만 연결한다. 실제 답변·기존 처리·충돌 및 승인은 별도로 검증한다.

## 호출 정의

```python
def _columns(
    issue: Issue, owners: dict[Fragment, Element | None], order: dict[str, int],
    rows_by_page: dict[int, list[Fragment]],
) -> CheckTarget:
    ...
```

암묵적으로 전달하는 인자와 가변 인자는 없다.

## 매개변수

### 필수 매개변수

| 이름 | 타입 | 전달 방식 | 의미·제약 |
| --- | --- | --- | --- |
| `issue` | `Issue` | 위치 또는 이름 | 원래 문서의 조립 지적 |
| `owners` | `dict[Fragment, Element \| None]` | 위치 또는 이름 | 현재 원문 조각마다 유일하게 대응한 요소. 중복은 None |
| `order` | `dict[str, int]` | 위치 또는 이름 | 문서에서 각 요소가 나타난 순번 |
| `rows_by_page` | `dict[int, list[Fragment]]` | 위치 또는 이름 | 현재 각 쪽에서 같은 방향으로 읽는 본문 조각들 |

## 반환값

반환 타입은 `CheckTarget`이다. 한 단위에서 모든 줄을 원문 읽기 순서와 대조하기 위한 대상이다.

## 상태·외부 변화

호출 중의 원문 위치와 문서 순서 색인만 사용한다. 입력·저장본·파일·외부 서비스를 변경하거나 호출하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/04-issue/design.md](../../../01-types/04-issue/design.md) | 근거와 지적된 위치 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../19-targets/01-checktarget/design.md](../../19-targets/01-checktarget/design.md) | 판독할 순서와 실제 위치 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../19-targets/02-reading/design.md](../../19-targets/02-reading/design.md) | 대소문자·구두점을 보존하는 공백과 유니코드 정규화 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/25-element/design.md](../../../01-types/25-element/design.md) | 현재 분류와 원문 조각 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md) | 문자와 근거 위치 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md) | 원래 줄과 조각 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../04-structure/05-text/design.md](../../../04-structure/05-text/design.md) | 원문 순서와 연결 매핑 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../12-correction_io/04-_restore/design.md](../../12-correction_io/04-_restore/design.md) | 필드와 자료형 복원 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../01-_locations/design.md](../01-_locations/design.md) | 위치·근거 대조 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../02-_text_values/design.md](../02-_text_values/design.md) | 본문·문자 대조 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../07-_parallel/design.md](../07-_parallel/design.md) | 줄 사이의 겹침과 연결 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |

## 상세 동작

1. 모든 후보를 줄 자료형으로 엄격히 복원한다. 조각과 후보의 정규 순서가 원래 지적과 같아야 한다. 같은 쪽의 서로 다른 가로줄 두 개 이상이며 원래 문자 ID에 대응하는 줄 ID와 표시 문자를 확인한다. 빈 줄, 중복 ID나 문구, 캡션·회전·비연속 글자 매핑은 보류한다.
2. 보존한 문자 전체의 위치에서 줄들을 다시 조립한다. 정규 JSON으로 줄·매핑·문자 순서와 모든 위치의 수치 표기까지 확인한다. 현재 각 줄마다 서로 다른 유일한 소유자가 있어야 하며 같은 절의 한 줄짜리 현재 본문과 정확히 일치해야 한다. 공통 줄 연결로 쪽·글자 중복을 재확인한다.
3. 같은 쪽에서 좌우로 떨어져 세로로 겹치는 줄을 연결했을 때 다른 본문 줄을 빠뜨리지 않은 한 묶음만 허용한다. 현재 문서 순서의 요소·조각을 채택한다. 각 줄의 본문을 원문에서 읽을 순서와 대조하며 개수나 순서·표기가 다르면 일치할 수 없다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| 01 좌우 열 | 보존된 후보 순서는 현재 문서 순서와 다름 | 문서 순서로 한 번만 사용한다. | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
| 02 불확실 | 중복 문구·불명확한 연결·빈 줄·서로 다른 절·순서가 바뀐 문자 | 배정하지 않는다. | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
| 03 재현 불일치 | 줄 안에서 글자의 좌표가 뒤집히거나 한쪽의 좌표만 정수로 바뀜 | 선별하지 않는다. | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
