# spec_parser.review.automatic._owners 설계

상위 문서는 [../design.md](../design.md)이다.

## 요약

- 종류는 일반 함수이다.
- 이름은 `spec_parser.review.automatic._owners`이고 구현 위치는 [../../../../../../../src/spec_parser/review/automatic.py](../../../../../../../src/spec_parser/review/automatic.py)이다.
- 절·요소·표의 칸에서 정확히 한 소유자에 속한 원문 위치를 찾는다.
- 수신 객체 없이 동기적으로 호출한다. 중간 값을 산출하지 않는다.

## 범위·전제·실행 환경

Python 3.12 가상환경에서 [../design.md](../design.md)의 경계를 따른다.

## 참조 계약

- [../../../01-types/27-documentdata/design.md](../../../01-types/27-documentdata/design.md)에서 문서 쪽과 요소 계약을 따른다.
- [../../../01-types/22-tablecontent/design.md](../../../01-types/22-tablecontent/design.md)에서 칸과 중첩 표 계약을 따른다.
- [../../../01-types/24-section/design.md](../../../01-types/24-section/design.md)에서 절 소속 경로 계약을 따른다.

## 사용 조건과 보장

- 사용 전 구조 검사와 검수 단위 구성을 마친 같은 문서의 자료를 준다.
- 쪽·영역을 유일한 ID 또는 모호성을 뜻하는 None에 연결한다.
- 요청할 단위를 확정하지 못한 지적은 자동 처리에서 제외한다. 유효 기록으로 분류되기 전인 응답을 직접 넘기지 않는다.
- 호출자는 일치한 대상 중 현재 열려 있고 사람이 처리한 적 없는 ID만 해소한다. 승인과 실제 수정은 별도 호출에서 수행한다.

## 호출 정의

```python
def _owners(document: DocumentData) -> dict[tuple[int, Box], str | None]:
    ...
```

암묵적으로 전달하는 인자와 가변 인자는 없다.

## 매개변수

### 필수 매개변수

| 이름 | 타입 | 전달 방식 | 의미·제약 |
| --- | --- | --- | --- |
| `document` | `DocumentData` | 위치 또는 이름 | 문서와 파서가 남긴 지적 |

## 반환값

반환 타입은 `dict[tuple[int, Box], str | None]`이다. 쪽·영역을 유일한 ID 또는 모호성을 뜻하는 None에 연결한다.

## 상태·외부 변화

입력과 저장 내용을 변경하지 않는다. 재구성 가능한 판정과 호출 범위의 색인만 만든다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/27-documentdata/design.md](../../../01-types/27-documentdata/design.md) | 문서 쪽과 요소 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/22-tablecontent/design.md](../../../01-types/22-tablecontent/design.md) | 칸과 중첩 표 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/24-section/design.md](../../../01-types/24-section/design.md) | 절 소속 경로 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |

## 상세 동작

1. 절의 제목을 먼저, 다음에 요소와 칸 조각을 문서 순서대로 모은다. 칸은 소유한 표 ID를 사용한다.
2. 같은 쪽과 같은 영역을 둘 이상의 ID가 사용하면 그 위치에 None을 둔다. 같은 ID의 반복은 허용한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| 01 모호 | 다른 요소가 똑같은 원문 위치 사용 | None | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
| 02 반복 | 같은 표 조각과 칸 | 표 ID | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
