# spec_parser.review.automatic._related 설계

상위 문서는 [../design.md](../design.md)이다.

## 요약

- 종류는 일반 함수이다.
- 이름은 `spec_parser.review.automatic._related`이고 구현 위치는 [../../../../../../../src/spec_parser/review/automatic.py](../../../../../../../src/spec_parser/review/automatic.py)이다.
- 지적을 함께 대조해야 하는 소속과 요소 연결을 구한다.
- 수신 객체 없이 동기적으로 호출한다. 중간 값을 산출하지 않는다.

## 범위·전제·실행 환경

Python 3.12 가상환경에서 [../design.md](../design.md)의 경계를 따른다.

## 참조 계약

- [../../../01-types/27-documentdata/design.md](../../../01-types/27-documentdata/design.md)에서 문서 쪽과 요소 계약을 따른다.
- [../../../01-types/22-tablecontent/design.md](../../../01-types/22-tablecontent/design.md)에서 칸과 중첩 표 계약을 따른다.
- [../../../01-types/24-section/design.md](../../../01-types/24-section/design.md)에서 절 소속 경로 계약을 따른다.
- [../../../01-types/20-figurecontent/design.md](../../../01-types/20-figurecontent/design.md)에서 그림 자산 ID 계약을 따른다.

## 사용 조건과 보장

- 사용 전 구조 검사와 검수 단위 구성을 마친 같은 문서의 자료를 준다.
- 현재 요소 ID에서 연관된 ID 집합으로 이어지는 색인이다.
- 요청할 단위를 확정하지 못한 지적은 자동 처리에서 제외한다. 유효 기록으로 분류되기 전인 응답을 직접 넘기지 않는다.
- 호출자는 일치한 대상 중 현재 열려 있고 사람이 처리한 적 없는 ID만 해소한다. 승인과 실제 수정은 별도 호출에서 수행한다.

## 호출 정의

```python
def _related(document: DocumentData) -> dict[str, set[str]]:
    ...
```

암묵적으로 전달하는 인자와 가변 인자는 없다.

## 매개변수

### 필수 매개변수

| 이름 | 타입 | 전달 방식 | 의미·제약 |
| --- | --- | --- | --- |
| `document` | `DocumentData` | 위치 또는 이름 | 문서와 파서가 남긴 지적 |

## 반환값

반환 타입은 `dict[str, set[str]]`이다. 현재 요소 ID에서 연관된 ID 집합으로 이어지는 색인이다.

## 상태·외부 변화

입력과 저장 내용을 변경하지 않는다. 재구성 가능한 판정과 호출 범위의 색인만 만든다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/27-documentdata/design.md](../../../01-types/27-documentdata/design.md) | 문서 쪽과 요소 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/22-tablecontent/design.md](../../../01-types/22-tablecontent/design.md) | 칸과 중첩 표 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/24-section/design.md](../../../01-types/24-section/design.md) | 절 소속 경로 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/20-figurecontent/design.md](../../../01-types/20-figurecontent/design.md) | 그림 자산 ID | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |

## 상세 동작

1. 현재 요소의 related_ids와 셀 내부 표 참조를 현존 ID에 한정해 양방향으로 잇는다.
2. 방문을 마친 요소는 다시 순회하지 않는다. 각 연결 성분에서 현재 ID 전부와 물리 출처, 소속 절 전체 경로와 그림 영역 ID를 모아 성분 내 각 요소에 대응한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| 01 포함 | 부모 표와 연결된 미확정 중첩 표의 원래 출처 | 부모에서도 조회 | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
| 02 순환 | 쌍방 연결 | 유한하게 종료 | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
