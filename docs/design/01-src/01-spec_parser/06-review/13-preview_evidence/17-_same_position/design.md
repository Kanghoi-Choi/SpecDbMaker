# spec_parser.review.preview_evidence._same_position 설계

상위 [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.review.preview_evidence._same_position`
- 구현 위치: [../../../../../../../src/spec_parser/review/preview_evidence.py](../../../../../../../src/spec_parser/review/preview_evidence.py)
- 동작: 다른 식별자로 옮긴 미확정의 원문 위치를 비교한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출

## 범위·전제·실행 환경

[../design.md](../design.md)의 실행 환경을 따른다. 호출할 때 필요한 값은 아래 매개변수로 받는다.

## 참조 계약

- [../design.md](../design.md) · 수정 전 원문 조각과 지적별 근거 대조
- [../../../01-types/04-issue/design.md](../../../01-types/04-issue/design.md) · 개별 지적의 대상과 근거

## 사용 조건과 보장

- 사용 전 조건: 아래 매개변수에 지정한 값과 참조 계약을 따른다.
- 정상 완료 시 보장: 같은 물리 쪽의 문자 ID를 공유하거나 각 사각형의 중심이 상대 안에 들어가는 경우 True다.
- 실패 시 보장: 확인할 수 없는 근거는 `CorrectionError`의 `INVALID_CORRECTION`과 해당 위치·사유로 거부한다. 검사 중 일부만 채택하지 않는다.
- 호출자 책임: 검사에 실패한 중간 값을 결과에 포함하지 않는다.

## 호출 정의

```python
def _same_position(left: dict[str, JsonValue], right: dict[str, JsonValue]) -> bool:
```

암묵적으로 전달되는 인자는 없다.

## 매개변수

### 필수 매개변수

| 이름 | 타입 | 전달 방식 | 의미·제약 |
| --- | --- | --- | --- |
| `left` | `dict[str, JsonValue]` | 위치 또는 이름 | 기존 활성 지적의 원문 조각 |
| `right` | `dict[str, JsonValue]` | 위치 또는 이름 | 후보 활성 지적의 원문 조각 |

## 반환값

`bool` · 같은 물리 쪽의 문자 ID를 공유하거나 각 사각형의 중심이 상대 안에 들어가는 경우 True다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/04-issue/design.md](../../../01-types/04-issue/design.md) | 개별 지적의 대상과 근거 | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |

## 상세 동작

1. 쪽이 다르면 False다. 같은 실제 문자 ID가 하나라도 있으면 True다.
2. 두 사각형의 중심을 구해 서로 상대 영역의 경계 안에 있는지 확인한다. 한쪽만 포함되는 주변 영역은 제외한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| _same_position-1 같은 쪽 | 인접한 두 셀과 가장자리만 바꾼 원래 위치 | 이웃은 다르고 원래 위치는 같다. | 합성 좌표의 공통 위치를 대조한다. |
