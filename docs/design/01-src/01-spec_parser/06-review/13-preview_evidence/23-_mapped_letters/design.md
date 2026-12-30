# spec_parser.review.preview_evidence._mapped_letters 설계

상위 [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.review.preview_evidence._mapped_letters`
- 구현 위치: [../../../../../../../src/spec_parser/review/preview_evidence.py](../../../../../../../src/spec_parser/review/preview_evidence.py)
- 동작: 구간 분할과 무관한 실제 원문 글자별 출력 위치를 계산한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출

## 범위·전제·실행 환경

[../design.md](../design.md)의 실행 환경을 따른다. 호출할 때 필요한 값은 아래 매개변수로 받는다.

## 참조 계약

- [../design.md](../design.md) · 수정 전 원문 조각과 지적별 근거 대조
- [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md) · 원문 쪽·위치·문자 ID·전사·역할·회전
- [../../../01-types/21-cell/design.md](../../../01-types/21-cell/design.md) · 시작 행·열과 병합 범위·셀 상태
- [../../../01-types/18-textmap/design.md](../../../01-types/18-textmap/design.md) · 문자 출력과 원문 구간의 대응
- [../../../01-types/25-element/design.md](../../../01-types/25-element/design.md) · 요소별 문자 연결과 조각

## 사용 조건과 보장

- 사용 전 조건: 저장 묶음과 수정 후보는 해당 판본에서 검증한 값을 사용한다. 지적 식별자는 개별 지적 단위다.
- 정상 완료 시 보장: 출력 필드·문자 ID·그 문자 안의 코드 포인트 위치별로 물리 쪽을 반환한다.
- 실패 시 보장: 확인할 수 없는 근거는 `CorrectionError`의 `INVALID_CORRECTION`과 해당 위치·사유로 거부한다. 검사 중 일부만 채택하지 않는다.
- 호출자 책임: 검증된 현재 저장본을 사용하고 실제 PDF와 대조한 근거를 선택한다. 일치한다고 해석의 의미까지 자동 확정하지 않는다.

## 호출 정의

```python
def _mapped_letters(
    item: Element | Cell,
    chars: dict[str, tuple[str, Box, int | None]],
) -> dict[tuple[str, str, int], int]:
```

암묵적으로 전달되는 인자는 없다.

## 매개변수

### 필수 매개변수

| 이름 | 타입 | 전달 방식 | 의미·제약 |
| --- | --- | --- | --- |
| `item` | `Element \| Cell` | 위치 또는 이름 | 현재 또는 후보의 요소·셀 |
| `chars` | `dict[str, tuple[str, Box, int \| None]]` | 위치 또는 이름 | 대조한 물리 쪽의 ID별 글자·표시 영역·회전 |

## 반환값

`dict[tuple[str, str, int], int]` · 출력 필드·문자 ID·그 문자 안의 코드 포인트 위치별로 물리 쪽을 반환한다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md) | 원문 쪽·위치·문자 ID·전사·역할·회전 | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |
| [../../../01-types/21-cell/design.md](../../../01-types/21-cell/design.md) | 시작 행·열과 병합 범위·셀 상태 | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |
| [../../../01-types/18-textmap/design.md](../../../01-types/18-textmap/design.md) | 문자 출력과 원문 구간의 대응 | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |
| [../../../01-types/25-element/design.md](../../../01-types/25-element/design.md) | 요소별 문자 연결과 조각 | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |

## 상세 동작

1. 삽입 공백을 제외하고 연결된 원문 위치를 출력 필드와 조각 번호별로 모은다. 각 raw_start 이상 raw_end 미만의 위치를 중복 없이 보존한다.
2. 조각의 문자 ID 순서와 대조한 PDF 글자의 실제 문자열 길이를 이용해 위치를 문자 ID와 그 안의 인덱스로 바꾼다. 해당 쪽의 문자들을 확인할 수 없으면 그 조각만으로 문자 수정을 입증하지 않는다.
3. 표시 필드·실제 ID·문자 안의 인덱스로 키를 만든다. 표시 문자열의 시작 위치나 매핑 구간 수는 키에 넣지 않는다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| _mapped_letters-1 여러 글자 | 한 PDF 글자가 여러 코드 포인트를 이룸 | 바뀐 출력 위치만 해당 문자에 연결한다. | 두 번째 글자 앞에 실제 길이가 2인 글자를 둔다. |
| _mapped_letters-2 분할 | 하나의 대응을 같은 범위의 두 대응으로 나눔 | 같은 사전이다. | 분할 전후의 항목과 개수를 비교한다. |
