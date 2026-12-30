# spec_parser.review.audit_view._priority 설계

상위 문서는 [../design.md](../design.md)이다.

## 요약

- 종류는 일반 함수이다.
- 이름은 `spec_parser.review.audit_view._priority`이고 구현 위치는 [../../../../../../../src/spec_parser/review/audit_view.py](../../../../../../../src/spec_parser/review/audit_view.py)이다.
- 보류의 실제 원인을 한 곳에서 찾도록 판별 확인 순서와 이동 번호를 만든다.
- 수신 객체 없이 동기적으로 호출한다. 중간 값을 산출하지 않는다.

## 범위·전제·실행 환경

Python 3.12 가상환경에서 [../design.md](../design.md)의 경계를 따른다.

## 참조 계약

- [../../22-audit/04-reviewaudit/design.md](../../22-audit/04-reviewaudit/design.md)에서 현재 목록 계약을 따른다.
- [../../32-conflicts/04-conflict_batches/design.md](../../32-conflicts/04-conflict_batches/design.md)에서 충돌 사유별 연결 범위 계약을 따른다.
- [../14-_batch_links/design.md](../14-_batch_links/design.md)에서 개별 묶음 양방향 링크 계약을 따른다.
- [../../18-handoff_view/01-_pages/design.md](../../18-handoff_view/01-_pages/design.md)에서 위치 요약 계약을 따른다.

## 사용 조건과 보장

- 사용 전 review_audit에서 얻은 현재 결과를 사용한다. 원문을 함께 표시할 때는 동일한 판본의 PDF 전체 바이트가 필요하다.
- 확인 순서 HTML과 원래 묶음별 이동 번호다. 충돌이 없으면 빈 문자열과 빈 사전이다.
- 원문 지문이나 반환한 영역의 연결이 다르면 ValueError로 보고서 생성을 중단한다. 외부에 게시하거나 검수 결과를 변경하지 않는다.
- 원문과 검사 사유가 포함될 수 있으므로 보관과 공유는 사용자가 결정한다. 현재 평가가 바뀌면 다시 만든다.

## 호출 정의

```python
def _priority(report: ReviewAudit) -> tuple[str, dict[str, int]]:
    ...
```

암묵적으로 전달하는 인자와 가변 인자는 없다.

## 매개변수

### 필수 매개변수

| 이름 | 타입 | 전달 방식 | 의미·제약 |
| --- | --- | --- | --- |
| `report` | `ReviewAudit` | 위치 또는 이름 | 한 번 계산한 검수 보고서 |

## 반환값

반환 타입은 `tuple[str, dict[str, int]]`이다. 확인 순서 HTML과 원래 묶음별 이동 번호다. 충돌이 없으면 빈 문자열과 빈 사전이다.

## 상태·외부 변화

메모리에서 문자열을 생성한다. 추가 검수, 저장·승인·수정 또는 원문 전송을 실행하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../22-audit/04-reviewaudit/design.md](../../22-audit/04-reviewaudit/design.md) | 현재 목록 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../32-conflicts/04-conflict_batches/design.md](../../32-conflicts/04-conflict_batches/design.md) | 충돌 사유별 연결 범위 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../14-_batch_links/design.md](../14-_batch_links/design.md) | 개별 묶음 양방향 링크 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../18-handoff_view/01-_pages/design.md](../../18-handoff_view/01-_pages/design.md) | 위치 요약 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |

## 상세 동작

1. 직접 확인 목록의 보류 관계에서 연결 범위와 그 안의 원인을 구한다. 다른 사유와 함께 볼 묶음과 다시 계산할 묶음 수를 구별한다.
2. 확인 순서와 전체 위치 사이를 오갈 수 있도록 각 묶음에 한 번씩 일련번호를 만든다. 보류 해소를 보장하지 않으며 실제 처리 뒤 새 사본 기준으로 다시 계산하도록 안내한다.
3. 재계산할 묶음이 많은 범위부터 제목에서 원문 위치와 개수를 알 수 있게 한다. 실제 결정이나 별도의 지적은 만들지 않는다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| 01 범위 없음 | 보류 항목 없음 | 링크 없음 | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
| 02 공통 원인 | 한 묶음이 여러 표와 연결됨 | 한 확인 범위와 직접 확인 위치별 양방향 순번 | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
