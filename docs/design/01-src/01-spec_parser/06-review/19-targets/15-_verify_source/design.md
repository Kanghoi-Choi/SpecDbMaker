# spec_parser.review.targets._verify_source 설계

상위 문서는 [../design.md](../design.md)이다.

## 요약

- 종류는 일반 함수이다.
- 이름은 `spec_parser.review.targets._verify_source`이고 구현 위치는 [../../../../../../../src/spec_parser/review/targets.py](../../../../../../../src/spec_parser/review/targets.py)이다.
- 보존된 물리 표의 필드와 실제 표 영역을 대조한다.
- 수신 객체 없이 동기적으로 호출한다. 중간 값을 산출하지 않는다.

## 범위·전제·실행 환경

Python 3.12 가상환경에서 [../design.md](../design.md)의 경계를 따른다.

## 참조 계약

- [../../../01-types/25-element/design.md](../../../01-types/25-element/design.md)에서 표의 현재 원문 계약을 따른다.
- [../../../01-types/19-textcontent/design.md](../../../01-types/19-textcontent/design.md)에서 캡션 내용 계약을 따른다.
- [../../../01-types/22-tablecontent/design.md](../../../01-types/22-tablecontent/design.md)에서 물리 표 계약을 따른다.
- [../../12-correction_io/04-_restore/design.md](../../12-correction_io/04-_restore/design.md)에서 정확한 키와 필드 타입 복원 계약을 따른다.
- [../14-_grid/design.md](../14-_grid/design.md)에서 전체 격자와 본문 대조 계약을 따른다.

## 사용 조건과 보장

- 사용 전 구조와 지적 기록 검사가 끝난 한 문서를 사용한다. 자유 JSON으로 보존한 후보 내부는 아직 신뢰하지 않는다.
- 현재 표와의 연결을 확인하면 None이다.
- 복원할 수 없거나 근거가 다르면 해당 표를 제외하도록 오류를 전달한다.
- 확인 대상은 해소 근거의 일부다. 검수 정책과 현재 성공 여부, 남은 충돌, 사람의 처리와 승인은 상태 계산에서 별도로 확인한다.

## 호출 정의

```python
def _verify_source(element: Element, candidate: dict[str, JsonValue], page: int, first: bool) -> None:
    ...
```

암묵적으로 전달하는 인자와 가변 인자는 없다.

## 매개변수

### 필수 매개변수

| 이름 | 타입 | 전달 방식 | 의미·제약 |
| --- | --- | --- | --- |
| `element` | `Element` | 위치 또는 이름 | 현재 문서의 표 |
| `candidate` | `dict[str, JsonValue]` | 위치 또는 이름 | 해당 지적의 표 후보 하나 |
| `page` | `int` | 위치 또는 이름 | 해당 물리 쪽 |
| `first` | `bool` | 위치 또는 이름 | 첫 물리 표 여부 |

## 반환값

반환 타입은 `None`이다. 현재 표와의 연결을 확인하면 None이다.

## 상태·외부 변화

호출 안에서 만든 색인과 결과만 사용한다. PDF·저장본·네트워크·공유 캐시를 읽거나 쓰지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/25-element/design.md](../../../01-types/25-element/design.md) | 표의 현재 원문 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/19-textcontent/design.md](../../../01-types/19-textcontent/design.md) | 캡션 내용 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/22-tablecontent/design.md](../../../01-types/22-tablecontent/design.md) | 물리 표 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../12-correction_io/04-_restore/design.md](../../12-correction_io/04-_restore/design.md) | 정확한 키와 필드 타입 복원 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../14-_grid/design.md](../14-_grid/design.md) | 전체 격자와 본문 대조 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |

## 상세 동작

1. 보존된 후보의 키는 id, kind, section_id, ownership, fragments, caption, content, uncertain만 받는다. 단일 표는 현재 요소의 같은 여덟 필드를 정규 JSON으로 비교하여 모든 본문 값과 숫자 타입까지 일치해야 한다.
2. 병합한 경우 플래그와 소속·절·출처는 호출 측에서 검사한다. caption이 있으면 텍스트 자료형으로 복원하고 첫 쪽은 현재 캡션과 같아야 한다. 후속 캡션 조각은 근거 역할로 바꾸어 비교한다.
3. 반복 머리글을 제외한 현재 쪽 표 조각과 물리 조각이 같아야 한다. 물리 표의 모든 칸과 매핑을 엄격 복원하고 격자와 본문 근거를 대조한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| 01 단일 | 숫자 0 대신 false 또는 예상하지 않은 키 | 실패 | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
| 02 병합 | 매핑 필드가 빠지거나 표 전체 조각을 중복한 후보 | 실패 | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
