# spec_parser.review.preflight_view.preflight_sections 설계

상위 문서는 [../design.md](../design.md)이다.

## 요약

- 종류는 일반 함수이다.
- 이름은 `spec_parser.review.preflight_view.preflight_sections`이고 구현 위치는 [../../../../../../../src/spec_parser/review/preflight_view.py](../../../../../../../src/spec_parser/review/preflight_view.py)이다.
- 전송 범위 요약과 현재 상태, 상태별 단위, 근거를 화면과 HTML에서 같은 순서로 제공한다.
- 수신 객체 없이 동기적으로 호출한다. 중간 값을 산출하지 않는다.

## 범위·전제·실행 환경

Python 3.12 가상환경에서 [../design.md](../design.md)의 경계를 따른다.

## 참조 계약

- [../../26-preflight/02-reviewplan/design.md](../../26-preflight/02-reviewplan/design.md)에서 동일한 세대의 전송 추산과 비교 계약을 따른다.
- [../../26-preflight/01-plannedunit/design.md](../../26-preflight/01-plannedunit/design.md)에서 단위별 결과 계약을 따른다.
- [../../16-preview_html/design.md](../../16-preview_html/design.md)에서 표시 자료형과 보고서 스타일 계약을 따른다.
- [../01-_summary/design.md](../01-_summary/design.md)에서 한도와 상한 계약을 따른다.
- [../02-_policies/design.md](../02-_policies/design.md)에서 평가 비교 계약을 따른다.
- [../03-_row/design.md](../03-_row/design.md)에서 단위별 자료 계약을 따른다.

## 사용 조건과 보장

- 사용 전 한 판의 동일한 저장 세대와 정책으로 계산한 로컬 미리보기를 준비한다.
- 호출 상한부터 세대 지문까지 순서대로 놓은 표 튜플이다.
- 입력 계약 밖의 자료는 표시를 보장하지 않으며 예기치 않은 예외를 전파한다. 파일과 저장 이력을 변경하지 않는다.
- 표시를 실행 결과나 전송 허가로 사용하지 않는다. 실제 검수 전에는 원문 범위, 서비스의 제약과 비용을 별도로 확인한다.

## 호출 정의

```python
def preflight_sections(plan: ReviewPlan) -> tuple[PreviewSection, ...]:
    ...
```

암묵적으로 전달하는 인자와 가변 인자는 없다.

## 매개변수

### 필수 매개변수

| 이름 | 타입 | 전달 방식 | 의미·제약 |
| --- | --- | --- | --- |
| `plan` | `ReviewPlan` | 위치 또는 이름 | 선택한 정책의 전송 예상 결과 |

## 반환값

반환 타입은 `tuple[PreviewSection, ...]`이다. 호출 상한부터 세대 지문까지 순서대로 놓은 표 튜플이다.

## 상태·외부 변화

주어진 값만 읽는다. 호출 사이에 가변 정보를 공유하지 않는다. 인증 정보·파일·네트워크에 접근하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../26-preflight/02-reviewplan/design.md](../../26-preflight/02-reviewplan/design.md) | 동일한 세대의 전송 추산과 비교 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../26-preflight/01-plannedunit/design.md](../../26-preflight/01-plannedunit/design.md) | 단위별 결과 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../16-preview_html/design.md](../../16-preview_html/design.md) | 표시 자료형과 보고서 스타일 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../01-_summary/design.md](../01-_summary/design.md) | 한도와 상한 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../02-_policies/design.md](../02-_policies/design.md) | 평가 비교 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../03-_row/design.md](../03-_row/design.md) | 단위별 자료 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |

## 상세 동작

1. 두 요약에 이어 크기 초과, 렌더 실패, 준비, 미측정, 호출 한도 이후, 성공 재사용, 선택 범위 밖 순으로 단위를 모은다. 각 그룹에서 원래 순서를 유지하며 항목이 없는 표는 생략한다.
2. 세대 번호와 ID, 문서 원본 및 정책 지문을 마지막 표에 둔다. 쪽 이미지와 실제 요청·응답·설정 문자열을 추가하지 않는다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| 01 전체 상태 | 기본 여섯 상태와 범위 밖 단위가 교차 | 단위별로 일치하는 상태 표에만 한 번씩 표시한다. | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
| 02 빈 계획 | 단위 없음 | 요약과 세대 표는 조회할 수 있다. | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
