# spec_parser.review.handoff_view._review_sections 설계

상위 문서는 [../design.md](../design.md)이다.

## 요약

- 종류는 일반 함수이다.
- 이름은 `spec_parser.review.handoff_view._review_sections`이고 구현 위치는 [../../../../../../../src/spec_parser/review/handoff_view.py](../../../../../../../src/spec_parser/review/handoff_view.py)이다.
- 필수 단위의 검수 상태와 만료된 실패 표시를 분리한다.
- 수신 객체 없이 동기적으로 호출한다. 중간 값을 산출하지 않는다.

## 범위·전제·실행 환경

Python 3.12 가상환경에서 [../design.md](../design.md)의 경계를 따른다.

## 참조 계약

- [../../17-handoff/04-reviewhandoff/design.md](../../17-handoff/04-reviewhandoff/design.md)에서 현재 표와 실패 이력 계약을 따른다.
- [../01-_pages/design.md](../01-_pages/design.md)에서 원문 쪽 계약을 따른다.
- [../04-_unit_reason/design.md](../04-_unit_reason/design.md)에서 검수 사유 계약을 따른다.
- [../../16-preview_html/design.md](../../16-preview_html/design.md)에서 공통 표 계약을 따른다.

## 사용 조건과 보장

- 사용 전 같은 계보의 세대를 확인한 `ReviewHandoff`를 준비한다.
- 실패·나머지 미검수·유효 검수·사라진 실패를 각각 구분한 비어 있지 않은 표들이다.
- 입력이나 표시 처리에 실패하면 예외를 전달하고 부분 보고서를 파일로 남기지 않는다.
- 호출자는 조회 시점과 버전을 표시하고 재검수·최종 승인 요청을 이 조회와 분리한다.

## 호출 정의

```python
def _review_sections(report: ReviewHandoff) -> tuple[PreviewSection, ...]:
    ...
```

암묵적으로 전달하는 인자와 가변 인자는 없다.

## 매개변수

### 필수 매개변수

| 이름 | 타입 | 전달 방식 | 의미·제약 |
| --- | --- | --- | --- |
| `report` | `ReviewHandoff` | 위치 또는 이름 | 다시 열어 검증한 한 판의 인계 값이다. |

## 반환값

반환 타입은 `tuple[PreviewSection, ...]`이다. 실패·나머지 미검수·유효 검수·사라진 실패를 각각 구분한 비어 있지 않은 표들이다.

## 상태·외부 변화

호출에 전달한 값과 정적 표시 서식만 사용한다. 파일·네트워크·외부 프로세스·브라우저 저장소에 접근하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../17-handoff/04-reviewhandoff/design.md](../../17-handoff/04-reviewhandoff/design.md) | 현재 표와 실패 이력 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../01-_pages/design.md](../01-_pages/design.md) | 원문 쪽 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../04-_unit_reason/design.md](../04-_unit_reason/design.md) | 검수 사유 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../16-preview_html/design.md](../../16-preview_html/design.md) | 공통 표 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |

## 상세 동작

1. 실패와 미검수, 두 종류의 유효한 성공을 세 그룹으로 나눈다. 단위의 쪽·ID·사유·내용 지문을 표시한다.
2. 이전 실패가 현재 사라졌을 경우 별도 표에 표시하고 실제 성공과 동일시하지 않는다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| 01 만료 | 정책 변경으로 실패 신호가 사라짐 | 성공으로 표시하지 않는다. | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
