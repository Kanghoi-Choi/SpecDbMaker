# spec_parser.review.preview_evidence._source_delta 설계

상위 [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.review.preview_evidence._source_delta`
- 구현 위치: [../../../../../../../src/spec_parser/review/preview_evidence.py](../../../../../../../src/spec_parser/review/preview_evidence.py)
- 동작: 한 요소나 셀 안에서 실제 원문 위치 또는 전사 연결이 바뀐 조각을 찾는다.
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
- [../23-_mapped_letters/design.md](../23-_mapped_letters/design.md) · 구간 분할과 무관한 실제 원문 글자별 출력 위치를 계산한다.

## 사용 조건과 보장

- 사용 전 조건: 구조와 문자 연결이 검증된 기존 객체와 교체할 객체를 전달한다.
- 정상 완료 시 보장: 두 값의 원문 조각과 실제로 사용하는 원문 구간을 비교해 차이만 반환한다.
- 실패 시 보장: 연결이 잘못된 값은 상위 구조 검사에서 거절된다.
- 호출자 책임: 영역을 특정한 지적에는 해당 위치의 실제 변화만 사용한다.

## 호출 정의

```python
def _source_delta(
    old: Element | Cell,
    new: Element | Cell,
    chars: dict[str, tuple[str, Box, int | None]],
) -> set[Fragment]:
```

암묵적으로 전달되는 인자는 없다.

## 매개변수

### 필수 매개변수

| 이름 | 타입 | 전달 방식 | 의미·제약 |
| --- | --- | --- | --- |
| `old` | `Element \| Cell` | 위치 또는 이름 | 기준 요소 또는 셀 |
| `new` | `Element \| Cell` | 위치 또는 이름 | 같은 대상의 후보 |
| `chars` | `dict[str, tuple[str, Box, int \| None]]` | 위치 또는 이름 | 대조한 물리 쪽의 ID별 글자·표시 영역·회전 |

## 반환값

`set[Fragment]` · 원문 조각 자체가 달라졌거나 실제로 참조하는 원문 범위가 달라진 조각이다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md) | 원문 쪽·위치·문자 ID·전사·역할·회전 | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |
| [../../../01-types/21-cell/design.md](../../../01-types/21-cell/design.md) | 시작 행·열과 병합 범위·셀 상태 | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |
| [../../../01-types/18-textmap/design.md](../../../01-types/18-textmap/design.md) | 문자 출력과 원문 구간의 대응 | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |
| [../../../01-types/25-element/design.md](../../../01-types/25-element/design.md) | 요소별 문자 연결과 조각 | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |
| [../23-_mapped_letters/design.md](../23-_mapped_letters/design.md) | 구간 분할과 무관한 실제 원문 글자별 출력 위치를 계산한다. | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |

## 상세 동작

1. 두 값에서 실제 출력 필드와 PDF 문자 ID·문자 안의 원문 오프셋을 대응시킨다. 매핑 구간을 같은 위치에서 단순 분할하거나 합쳤을 때 같은 대응이 남아야 한다.
2. 전후 조각의 대칭 차집합에 전사 연결이 달라진 실제 글자의 위치를 더한다. 해당 글자 하나의 ID·영역·원문·회전으로 구성하는 비교용 조각은 수정안과 처리 근거에 추가하지 않는다. 지적의 대상 위치를 찾을 때만 사용한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| _source_delta-1 분리 | 같은 문단에 A·B 조각과 다음 쪽 C 조각이 있고 B만 변경 | B의 전후 조각만 포함한다. | 각 글자의 쪽과 근거 후보를 대조한다. |
| _source_delta-2 연결 | 같은 원문 조각에서 전사 범위를 바꿈 | 해당 조각이 포함된다. | 삽입 공백 및 단순 순번 이동과 구별한다. |
| _source_delta-3 복합 조각 | 한 조각 AB의 구간만 분리하거나 B만 이동 | A에 대한 수정으로 인정하지 않는다. | A를 실제로 이동한 경우와 비교한다. |
