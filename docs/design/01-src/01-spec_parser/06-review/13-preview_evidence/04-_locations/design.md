# spec_parser.review.preview_evidence._locations 설계

상위 [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.review.preview_evidence._locations`
- 구현 위치: [../../../../../../../src/spec_parser/review/preview_evidence.py](../../../../../../../src/spec_parser/review/preview_evidence.py)
- 동작: 지적 유형에 맞춰 수정 전의 대상 위치를 색인한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출

## 범위·전제·실행 환경

[../design.md](../design.md)의 실행 환경을 따른다. 호출할 때 필요한 값은 아래 매개변수로 받는다.

## 참조 계약

- [../design.md](../design.md) · 수정 전 원문 조각과 지적별 근거 대조
- [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md) · 원문 쪽·위치·문자 ID·전사·역할·회전
- [../../../01-types/27-documentdata/design.md](../../../01-types/27-documentdata/design.md) · 판독 문서가 가진 객체와 원문 조각
- [../03-_parts/design.md](../03-_parts/design.md) · 변경 대상 한 개가 실제로 보유한 원문 위치를 모은다.
- [../02-_cells/design.md](../02-_cells/design.md) · 문서의 모든 표를 시작 행·열 기준으로 색인한다.

## 사용 조건과 보장

- 사용 전 조건: 아래 매개변수에 지정한 값과 참조 계약을 따른다.
- 정상 완료 시 보장: 대상 ID 또는 쪽 번호, 선택적인 행·열에 해당하는 원문 조각 목록이다.
- 실패 시 보장: 저장·렌더링을 하지 않는다. 계약에 맞지 않는 입력의 오류를 호출자에게 전달한다.
- 호출자 책임: 검사에 실패한 중간 값을 결과에 포함하지 않는다.

## 호출 정의

```python
def _locations(
    document: DocumentData,
    pages: set[int],
) -> dict[tuple[str | int, int | None, int | None], tuple[Fragment, ...]]:
```

암묵적으로 전달되는 인자는 없다.

## 매개변수

### 필수 매개변수

| 이름 | 타입 | 전달 방식 | 의미·제약 |
| --- | --- | --- | --- |
| `document` | `DocumentData` | 위치 또는 이름 | 수정 전 또는 후보의 검증된 문서 |
| `pages` | `set[int]` | 위치 또는 이름 | 쪽 단위로 대조할 물리 쪽 번호 |

## 반환값

`dict[tuple[str | int, int | None, int | None], tuple[Fragment, ...]]` · 대상 ID 또는 쪽 번호, 선택적인 행·열에 해당하는 원문 조각 목록이다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md) | 원문 쪽·위치·문자 ID·전사·역할·회전 | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |
| [../../../01-types/27-documentdata/design.md](../../../01-types/27-documentdata/design.md) | 판독 문서가 가진 객체와 원문 조각 | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |
| [../03-_parts/design.md](../03-_parts/design.md) | 변경 대상 한 개가 실제로 보유한 원문 위치를 모은다. | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |
| [../02-_cells/design.md](../02-_cells/design.md) | 문서의 모든 표를 시작 행·열 기준으로 색인한다. | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |

## 상세 동작

1. 섹션·요소·그림의 키를 (ID, None, None)으로 만든다. 표의 셀별 조각은 (표 ID, 행, 열)로 따로 보관한다.
2. 쪽 대조가 필요하면 쪽의 여백·제외 조각과 각 객체의 원문 조각을 해당 쪽에 모은다. 쪽의 키는 (쪽 번호, None, None)이다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| _locations-1 셀 범위 | 표에 두 칸과 전체 테두리 | 각 셀은 자기 조각만, 표는 전체 조각을 가진다. | 셀 키와 표 키의 반환값을 비교한다. |
