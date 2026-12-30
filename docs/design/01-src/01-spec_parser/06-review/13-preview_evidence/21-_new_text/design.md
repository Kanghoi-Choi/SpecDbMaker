# spec_parser.review.preview_evidence._new_text 설계

상위 [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.review.preview_evidence._new_text`
- 구현 위치: [../../../../../../../src/spec_parser/review/preview_evidence.py](../../../../../../../src/spec_parser/review/preview_evidence.py)
- 동작: 명시 변경에서 추가되거나 달라진 문자·전사를 찾는다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출

## 범위·전제·실행 환경

[../design.md](../design.md)의 실행 환경을 따른다. 호출할 때 필요한 값은 아래 매개변수로 받는다.

## 참조 계약

- [../design.md](../design.md) · 수정 전 원문 조각과 지적별 근거 대조
- [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md) · 원문 쪽·위치·문자 ID·전사·역할·회전
- [../../../01-types/40-change/design.md](../../../01-types/40-change/design.md) · 컬렉션·키별 전체 값과 변경 방식
- [../03-_parts/design.md](../03-_parts/design.md) · 변경 대상 한 개가 실제로 보유한 원문 위치를 모은다.

## 사용 조건과 보장

- 사용 전 조건: 아래 매개변수에 지정한 값과 참조 계약을 따른다.
- 정상 완료 시 보장: 각 객체의 변경 전 조각과 다른 새 조각 중 문자 ID나 전사가 있는 대상을 돌려준다.
- 실패 시 보장: 확인할 수 없는 근거는 `CorrectionError`의 `INVALID_CORRECTION`과 해당 위치·사유로 거부한다. 검사 중 일부만 채택하지 않는다.
- 호출자 책임: 검사에 실패한 중간 값을 결과에 포함하지 않는다.

## 호출 정의

```python
def _new_text(pairs: tuple[tuple[Change, Change], ...]) -> set[Fragment]:
```

암묵적으로 전달되는 인자는 없다.

## 매개변수

### 필수 매개변수

| 이름 | 타입 | 전달 방식 | 의미·제약 |
| --- | --- | --- | --- |
| `pairs` | `tuple[tuple[Change, Change], ...]` | 위치 또는 이름 | 수정 요청 순서의 객체별 이전 값과 요청 값 |

## 반환값

`set[Fragment]` · 각 객체의 변경 전 조각과 다른 새 조각 중 문자 ID나 전사가 있는 대상을 돌려준다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md) | 원문 쪽·위치·문자 ID·전사·역할·회전 | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |
| [../../../01-types/40-change/design.md](../../../01-types/40-change/design.md) | 컬렉션·키별 전체 값과 변경 방식 | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |
| [../03-_parts/design.md](../03-_parts/design.md) | 변경 대상 한 개가 실제로 보유한 원문 위치를 모은다. | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |

## 상세 동작

1. 각 수정 객체의 원래 원문 조각을 집합으로 만든다.
2. 요청 값의 조각 중 원래 집합에 없는 문자·전사 조각을 새 검사 대상으로 모은다. 관련 지적이 없는 직접 변경도 같은 규칙을 적용한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| _new_text-1 숨은 변경 | 한 셀을 고치면서 머리글 전사까지 임의 변경 | 새 머리글도 대조한다. | 잘못된 문자 ID·전사·회전을 각각 주입한다. |
