# spec_parser.review.handoff_view._open_sections 설계

상위 문서는 [../design.md](../design.md)이다.

## 요약

- 종류는 일반 함수이다.
- 이름은 `spec_parser.review.handoff_view._open_sections`이고 구현 위치는 [../../../../../../../src/spec_parser/review/handoff_view.py](../../../../../../../src/spec_parser/review/handoff_view.py)이다.
- 일반 지적을 진행 상태별로 분리해 원문과 근거를 보인다.
- 수신 객체 없이 동기적으로 호출한다. 중간 값을 산출하지 않는다.

## 범위·전제·실행 환경

Python 3.12 가상환경에서 [../design.md](../design.md)의 경계를 따른다.

## 참조 계약

- [../01-_pages/design.md](../01-_pages/design.md)에서 쪽 표시 계약을 따른다.
- [../../16-preview_html/design.md](../../16-preview_html/design.md)에서 공통 표 계약을 따른다.
- [../../17-handoff/04-reviewhandoff/design.md](../../17-handoff/04-reviewhandoff/design.md)에서 일반 지적 계약을 따른다.

## 사용 조건과 보장

- 사용 전 같은 계보의 세대를 확인한 `ReviewHandoff`를 준비한다.
- 재개·추가·계속 열림·현재 닫힘 중 내용이 있는 표들이다.
- 입력이나 표시 처리에 실패하면 예외를 전달하고 부분 보고서를 파일로 남기지 않는다.
- 호출자는 조회 시점과 버전을 표시하고 재검수·최종 승인 요청을 이 조회와 분리한다.

## 호출 정의

```python
def _open_sections(report: ReviewHandoff) -> tuple[PreviewSection, ...]:
    ...
```

암묵적으로 전달하는 인자와 가변 인자는 없다.

## 매개변수

### 필수 매개변수

| 이름 | 타입 | 전달 방식 | 의미·제약 |
| --- | --- | --- | --- |
| `report` | `ReviewHandoff` | 위치 또는 이름 | 다시 열어 검증한 한 판의 인계 값이다. |

## 반환값

반환 타입은 `tuple[PreviewSection, ...]`이다. 재개·추가·계속 열림·현재 닫힘 중 내용이 있는 표들이다.

## 상태·외부 변화

호출에 전달한 값과 정적 표시 서식만 사용한다. 파일·네트워크·외부 프로세스·브라우저 저장소에 접근하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../01-_pages/design.md](../01-_pages/design.md) | 쪽 표시 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../16-preview_html/design.md](../../16-preview_html/design.md) | 공통 표 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../17-handoff/04-reviewhandoff/design.md](../../17-handoff/04-reviewhandoff/design.md) | 일반 지적 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |

## 상세 동작

1. 고정한 상태 순서로 해당 행만 고르고 입력의 쪽 순서를 보존한다.
2. 지적의 코드·쪽·메시지·ID와 이전·현재의 근거 지문을 묶어 만든다. 사라진 일반 지적은 검수 성공으로 세지 않는다. 자동 해소는 별도 접힌 표에 두고 사람의 승인과 구분한다. 지적에 직접 기록한 쪽이 전체 원문 쪽과 다르면 해당 쪽을 먼저 표시하고 함께 볼 원문 범위를 명시한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| 01 위치 | 동일 묶음에 지적 두 건 | 각 ID가 한 번씩 나온다. | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
