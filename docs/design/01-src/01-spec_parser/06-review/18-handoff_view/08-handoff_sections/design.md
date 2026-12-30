# spec_parser.review.handoff_view.handoff_sections 설계

상위 문서는 [../design.md](../design.md)이다.

## 요약

- 종류는 일반 함수이다.
- 이름은 `spec_parser.review.handoff_view.handoff_sections`이고 구현 위치는 [../../../../../../../src/spec_parser/review/handoff_view.py](../../../../../../../src/spec_parser/review/handoff_view.py)이다.
- 대조한 현황, 다음 행동과 판정 근거를 같은 순서의 표로 묶는다.
- 수신 객체 없이 동기적으로 호출한다. 중간 값을 산출하지 않는다.

## 범위·전제·실행 환경

Python 3.12 가상환경에서 [../design.md](../design.md)의 경계를 따른다.

## 참조 계약

- [../02-_next_steps/design.md](../02-_next_steps/design.md)에서 할 일 계약을 따른다.
- [../03-_counts/design.md](../03-_counts/design.md)에서 세대별 현황 계약을 따른다.
- [../06-_open_sections/design.md](../06-_open_sections/design.md)에서 지적별 근거 계약을 따른다.
- [../07-_review_sections/design.md](../07-_review_sections/design.md)에서 검수별 근거 계약을 따른다.
- [../05-_relation/design.md](../05-_relation/design.md)에서 질문과 지적 대조 계약을 따른다.
- [../01-_pages/design.md](../01-_pages/design.md)에서 원문 쪽 계약을 따른다.
- [../../16-preview_html/design.md](../../16-preview_html/design.md)에서 공통 표 구조 계약을 따른다.

## 사용 조건과 보장

- 사용 전 같은 계보의 세대를 확인한 `ReviewHandoff`를 준비한다.
- 화면과 HTML에서 함께 사용하는 제목·열·행·안내·접힌 상태의 순서 있는 튜플이다.
- 입력이나 표시 처리에 실패하면 예외를 전달하고 부분 보고서를 파일로 남기지 않는다.
- 호출자는 조회 시점과 버전을 표시하고 재검수·최종 승인 요청을 이 조회와 분리한다.

## 호출 정의

```python
def handoff_sections(report: ReviewHandoff) -> tuple[PreviewSection, ...]:
    ...
```

암묵적으로 전달하는 인자와 가변 인자는 없다.

## 매개변수

### 필수 매개변수

| 이름 | 타입 | 전달 방식 | 의미·제약 |
| --- | --- | --- | --- |
| `report` | `ReviewHandoff` | 위치 또는 이름 | 다시 열어 검증한 한 판의 인계 값이다. |

## 반환값

반환 타입은 `tuple[PreviewSection, ...]`이다. 화면과 HTML에서 함께 사용하는 제목·열·행·안내·접힌 상태의 순서 있는 튜플이다.

## 상태·외부 변화

호출에 전달한 값과 정적 표시 서식만 사용한다. 파일·네트워크·외부 프로세스·브라우저 저장소에 접근하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../02-_next_steps/design.md](../02-_next_steps/design.md) | 할 일 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../03-_counts/design.md](../03-_counts/design.md) | 세대별 현황 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../06-_open_sections/design.md](../06-_open_sections/design.md) | 지적별 근거 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../07-_review_sections/design.md](../07-_review_sections/design.md) | 검수별 근거 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../05-_relation/design.md](../05-_relation/design.md) | 질문과 지적 대조 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../01-_pages/design.md](../01-_pages/design.md) | 원문 쪽 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../16-preview_html/design.md](../../16-preview_html/design.md) | 공통 표 구조 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |

## 상세 동작

1. 다음 행동과 두 시점의 현황을 넣는다. 일반 지적 표와 단위별 검수 표를 이어 붙인다.
2. 제공한 원문 질문이 있을 때만 쪽·표제·질문·발행 당시 해석·확인 사유와 참고 관계를 넣는다. 미대조와 대조했으나 질문 없음은 따로 표시한다.
3. 판본과 원본 지문, 검수 정책·기존 승인·사람의 별도 결정 필요 여부가 담긴 마지막 표를 더한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| 01 질문 미대조 | 발행 목록 미제공 | 질문이 없다고 단정하지 않는다. | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
| 02 처리 뒤 | 지적이 처리된 관련 질문 | 질문은 계속 남고 지적에 더하지 않는다. | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
