# spec_parser.review.targets._range_method 설계

상위 문서는 [../design.md](../design.md)이다.

## 요약

- 종류는 일반 함수이다.
- 이름은 `spec_parser.review.targets._range_method`이고 구현 위치는 [../../../../../../../src/spec_parser/review/targets.py](../../../../../../../src/spec_parser/review/targets.py)이다.
- 주소 열과 설명 열이 독립적으로 머리글의 의미를 입증하는지 검사한다.
- 수신 객체 없이 동기적으로 호출한다. 중간 값을 산출하지 않는다.

## 범위·전제·실행 환경

Python 3.12 가상환경에서 [../design.md](../design.md)의 경계를 따른다.

## 참조 계약

- [../../../01-types/22-tablecontent/design.md](../../../01-types/22-tablecontent/design.md)에서 확정한 표의 행과 열 계약을 따른다.
- [../../../01-types/21-cell/design.md](../../../01-types/21-cell/design.md)에서 행 머리와 본문 값 계약을 따른다.
- [../02-reading/design.md](../02-reading/design.md)에서 머리글과 값의 공백 비교 계약을 따른다.
- [../03-_sequence/design.md](../03-_sequence/design.md)에서 주소·값 연속성 판별 계약을 따른다.
- [../12-_offsets/design.md](../12-_offsets/design.md)에서 바이트 위치와 크기 대조 계약을 따른다.

## 사용 조건과 보장

- 사용 전 구조와 지적 기록 검사가 끝난 한 문서를 사용한다. 자유 JSON으로 보존한 후보 내부는 아직 신뢰하지 않는다.
- 표 머리글에 맞는 엄격한 본문 형식의 근거가 있으면 그 방법, 그 외는 visual이다.
- 대응이 모호하거나 후보의 자료 구조가 맞지 않으면 해당 표를 선별하지 않는다. 입력 문서와 검수 기록을 변경하지 않는다.
- 확인 대상은 해소 근거의 일부다. 검수 정책과 현재 성공 여부, 남은 충돌, 사람의 처리와 승인은 상태 계산에서 별도로 확인한다.

## 호출 정의

```python
def _range_method(table: TableContent) -> str:
    ...
```

암묵적으로 전달하는 인자와 가변 인자는 없다.

## 매개변수

### 필수 매개변수

| 이름 | 타입 | 전달 방식 | 의미·제약 |
| --- | --- | --- | --- |
| `table` | `TableContent` | 위치 또는 이름 | 현재 구조 검사에 통과한 표 |

## 반환값

반환 타입은 `str`이다. 표 머리글에 맞는 엄격한 본문 형식의 근거가 있으면 그 방법, 그 외는 visual이다.

## 상태·외부 변화

호출 안에서 만든 색인과 결과만 사용한다. PDF·저장본·네트워크·공유 캐시를 읽거나 쓰지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/22-tablecontent/design.md](../../../01-types/22-tablecontent/design.md) | 확정한 표의 행과 열 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/21-cell/design.md](../../../01-types/21-cell/design.md) | 행 머리와 본문 값 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../02-reading/design.md](../02-reading/design.md) | 머리글과 값의 공백 비교 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../03-_sequence/design.md](../03-_sequence/design.md) | 주소·값 연속성 판별 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../12-_offsets/design.md](../12-_offsets/design.md) | 바이트 위치와 크기 대조 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |

## 상세 동작

1. 열이 2개 또는 4개, 머리행은 0 한 행, 본문 두 행 이상이어야 한다. 행·열순으로 정렬한 각 칸에 결합·미독·빈 텍스트·중첩이 없어야 하며 원문·문자 ID·수평 내용 조각과 매핑이 모두 있어야 한다.
2. 머리글의 첫 칸이 Offset, Offsets, Byte offset이면 위치·크기 대조 결과만 적용한다.
3. 정규화한 머리글이 Bits와 Description 또는 Definition, Bytes와 Description, Value와 Definition 또는 Description, 또는 Bits·Type·Reset·Description인 경우에만 진행한다. 본문 끝 열은 매 행 영문자를 포함해야 한다.
4. 본문 첫 열 전체에 대응하는 연속 수열 판별 결과를 사용하고 조건을 만족하지 않으면 visual이다. 본문 값의 정확성까지 확정하지 않는다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| 01 비트 | Bits, Description과 31:16, 15:01, 00 | bit_ranges | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
| 02 바이트 | Bytes, Description과 03:00, 04, 07:05 | byte_ranges | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
| 03 비연속·내용 | 간격·중복·순서 반대·한 행·빈 설명·중첩 | visual | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
| 04 위치·크기 | Offset, Field, Size (bytes), Description과 두 개의 정상 필드 | byte_offsets | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
