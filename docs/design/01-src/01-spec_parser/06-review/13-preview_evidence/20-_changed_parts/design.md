# spec_parser.review.preview_evidence._changed_parts 설계

상위 [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.review.preview_evidence._changed_parts`
- 구현 위치: [../../../../../../../src/spec_parser/review/preview_evidence.py](../../../../../../../src/spec_parser/review/preview_evidence.py)
- 동작: 특정 위치의 변경으로 볼 수 있는 원문 조각만 추린다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출

## 범위·전제·실행 환경

[../design.md](../design.md)의 실행 환경을 따른다. 호출할 때 필요한 값은 아래 매개변수로 받는다.

## 참조 계약

- [../design.md](../design.md) · 수정 전 원문 조각과 지적별 근거 대조
- [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md) · 원문 쪽·위치·문자 ID·전사·역할·회전
- [../../../01-types/21-cell/design.md](../../../01-types/21-cell/design.md) · 시작 행·열과 병합 범위·셀 상태
- [../../../01-types/40-change/design.md](../../../01-types/40-change/design.md) · 컬렉션·키별 전체 값과 변경 방식
- [../03-_parts/design.md](../03-_parts/design.md) · 변경 대상 한 개가 실제로 보유한 원문 위치를 모은다.
- [../22-_source_delta/design.md](../22-_source_delta/design.md) · 한 요소나 셀 안에서 실제 원문 위치 또는 전사 연결이 바뀐 조각을 찾는다.

## 사용 조건과 보장

- 사용 전 조건: 아래 매개변수에 지정한 값과 참조 계약을 따른다.
- 정상 완료 시 보장: 실제 변경에 참여한 조각을 중복 없이 모은다.
- 실패 시 보장: 확인할 수 없는 근거는 `CorrectionError`의 `INVALID_CORRECTION`과 해당 위치·사유로 거부한다. 검사 중 일부만 채택하지 않는다.
- 호출자 책임: 검사에 실패한 중간 값을 결과에 포함하지 않는다.

## 호출 정의

```python
def _changed_parts(
    before: Change,
    after: Change,
    chars: dict[str, tuple[str, Box, int | None]],
) -> set[Fragment]:
```

암묵적으로 전달되는 인자는 없다.

## 매개변수

### 필수 매개변수

| 이름 | 타입 | 전달 방식 | 의미·제약 |
| --- | --- | --- | --- |
| `before` | `Change` | 위치 또는 이름 | 기준의 해당 객체 또는 없음 |
| `after` | `Change` | 위치 또는 이름 | 동일 키의 수정 요청 |
| `chars` | `dict[str, tuple[str, Box, int \| None]]` | 위치 또는 이름 | 대조한 물리 쪽의 ID별 글자·표시 영역·회전 |

## 반환값

`set[Fragment]` · 실제 변경에 참여한 조각을 중복 없이 모은다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md) | 원문 쪽·위치·문자 ID·전사·역할·회전 | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |
| [../../../01-types/21-cell/design.md](../../../01-types/21-cell/design.md) | 시작 행·열과 병합 범위·셀 상태 | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |
| [../../../01-types/40-change/design.md](../../../01-types/40-change/design.md) | 컬렉션·키별 전체 값과 변경 방식 | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |
| [../03-_parts/design.md](../03-_parts/design.md) | 변경 대상 한 개가 실제로 보유한 원문 위치를 모은다. | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |
| [../22-_source_delta/design.md](../22-_source_delta/design.md) | 한 요소나 셀 안에서 실제 원문 위치 또는 전사 연결이 바뀐 조각을 찾는다. | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |

## 상세 동작

1. 쪽의 경우 여백·제외 조각의 추가와 제거만 살핀다. 인쇄 쪽 번호만 바꾼 경우 원문 문자 수정으로 간주하지 않는다.
2. 같은 요소를 비교하면 요소 자체의 조각과 전사 연결 차이만 고른다. 표는 셀 시작 위치별로 추가·삭제된 원문과 교체된 조각·전사 연결을 더한다. 다른 칸과 관계 ID, 머리글 지정만의 변화는 특정 문자의 변화로 간주하지 않는다.
3. 그 밖의 추가·삭제·변경 객체는 양쪽 원문 조각의 대칭 차집합을 사용한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| _changed_parts-1 이웃 | 같은 표에 원문 위치가 다른 두 칸 | 바뀐 위치의 조각만 포함한다. | 이전·이후와 무관한 글자의 ID를 따로 확인한다. |
