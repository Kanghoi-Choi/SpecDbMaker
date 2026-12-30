# spec_parser.review.comment_lines._comment_group 설계

상위 문서는 [../design.md](../design.md)이다.

## 요약

- 종류는 일반 함수이다.
- 이름은 `spec_parser.review.comment_lines._comment_group`이고 구현 위치는 [../../../../../../../src/spec_parser/review/comment_lines.py](../../../../../../../src/spec_parser/review/comment_lines.py)이다.
- 한 상자 안의 주석 중 다른 판단을 침범하지 않는 완전한 줄만 제시한다.
- 수신 객체 없이 동기적으로 호출한다. 중간 값을 산출하지 않는다.

## 범위·전제·실행 환경

Python 3.12 가상환경에서 [../design.md](../design.md)의 경계를 따른다.

## 참조 계약

- [../../07-triage/01-reviewcase/design.md](../../07-triage/01-reviewcase/design.md)에서 한 요소에 대응하는 원래 지적 전체 계약을 따른다.
- [../../../01-types/25-element/design.md](../../../01-types/25-element/design.md)에서 정의 예시의 미확정 요소 계약을 따른다.
- [../../28-figure_cases/02-_figureindex/design.md](../../28-figure_cases/02-_figureindex/design.md)에서 같은 판의 원문·지적과 처리 색인 계약을 따른다.
- [../../../01-types/39-assessment/design.md](../../../01-types/39-assessment/design.md)에서 현재 열린 지적과 지문 계약을 따른다.
- [../../08-feedback/17-_canonical/design.md](../../08-feedback/17-_canonical/design.md)에서 원문 값의 정규 바이트 계약을 따른다.
- [../01-commentline/design.md](../01-commentline/design.md)에서 하나의 원문 주석과 모든 지적 계약을 따른다.
- [../02-_comment_box/design.md](../02-_comment_box/design.md)에서 한 상자의 종류와 배치 계약을 따른다.
- [../04-_comment_rows/design.md](../04-_comment_rows/design.md)에서 줄 경계와 지적 일대일 대응 계약을 따른다.
- [../03-_comment_text/design.md](../03-_comment_text/design.md)에서 한 줄의 문자와 행렬 검증 계약을 따른다.
- [../../28-figure_cases/07-_separate/design.md](../../28-figure_cases/07-_separate/design.md)에서 소유·원문·다른 지적 충돌 검사 계약을 따른다.

## 사용 조건과 보장

- 사용 전 현재 판의 검수 기록과 문서 및 원문 지적이 일치한다. 내부 함수에는 검증된 판의 자료를 전달한다.
- 직접 확인할 수 있는 원래 줄과 문자별 지적을 순서대로 돌려준다.
- 후보의 위치·번호·소유나 지적과 일치하지 않으면 해당 범위를 보류한다. 판의 무결성 오류는 ReviewError로 전파한다.
- 호출자가 원문 쪽·제목·상자·해당 줄과 공백을 포함한 내용을 보여 주고 한 줄마다 사람이 확인하도록 한다. 사람이 판단할 수 없는 줄은 기존 검수에서 따로 확인한다.

## 호출 정의

```python
def _comment_group(
    case: ReviewCase, element: Element, index: _FigureIndex, current: Assessment, height: float,
) -> tuple[CommentLine, ...]:
    ...
```

암묵적으로 전달하는 인자와 가변 인자는 없다.

## 매개변수

### 필수 매개변수

| 이름 | 타입 | 전달 방식 | 의미·제약 |
| --- | --- | --- | --- |
| `case` | `ReviewCase` | 위치 또는 이름 | 원래 한 대상에 속한 전체 지적 묶음 |
| `element` | `Element` | 위치 또는 이름 | 그 묶음의 유일한 대상 |
| `index` | `_FigureIndex` | 위치 또는 이름 | 같은 판의 검수·근거와 원문 충돌 색인 |
| `current` | `Assessment` | 위치 또는 이름 | 현재 판정과 지적별 지문 |
| `height` | `float` | 위치 또는 이름 | 해당 쪽의 높이 |

## 반환값

반환 타입은 `tuple[CommentLine, ...]`이다. 직접 확인할 수 있는 원래 줄과 문자별 지적을 순서대로 돌려준다.

## 상태·외부 변화

판독이나 수정·승인을 실행하지 않는다. 읽은 문서와 검수 상태를 바꾸지 않고 파일·네트워크에 접근하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../07-triage/01-reviewcase/design.md](../../07-triage/01-reviewcase/design.md) | 한 요소에 대응하는 원래 지적 전체 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/25-element/design.md](../../../01-types/25-element/design.md) | 정의 예시의 미확정 요소 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../28-figure_cases/02-_figureindex/design.md](../../28-figure_cases/02-_figureindex/design.md) | 같은 판의 원문·지적과 처리 색인 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/39-assessment/design.md](../../../01-types/39-assessment/design.md) | 현재 열린 지적과 지문 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../08-feedback/17-_canonical/design.md](../../08-feedback/17-_canonical/design.md) | 원문 값의 정규 바이트 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../01-commentline/design.md](../01-commentline/design.md) | 하나의 원문 주석과 모든 지적 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../02-_comment_box/design.md](../02-_comment_box/design.md) | 한 상자의 종류와 배치 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../04-_comment_rows/design.md](../04-_comment_rows/design.md) | 줄 경계와 지적 일대일 대응 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../03-_comment_text/design.md](../03-_comment_text/design.md) | 한 줄의 문자와 행렬 검증 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../28-figure_cases/07-_separate/design.md](../../28-figure_cases/07-_separate/design.md) | 소유·원문·다른 지적 충돌 검사 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |

## 상세 동작

1. 구조·종류 확인은 각각 한 건으로 모두 열려 있고 이전 판단이 없어야 한다. 나머지는 한 글자당 한 건인 원문 방향 지적만 허용한다. 다른 원문·쪽 오류·불분명한 소속과 관련 지적 충돌이 없어야 한다.
2. 상자 전체의 유일성을 대조할 때는 이미 확인한 방향 지적을 주변 충돌로 세지 않는다. 이전의 다른 판단이 있거나 닫힌 지적은 한 글자라도 속한 줄을 선택할 수 없게 한다. 다른 원문을 보류한 상태에서 줄 일부만 가져오지 않는다.
3. 첫 글자와 끝 글자를 포함한 모든 문자의 네 방향 끝을 구해 원문 줄의 전체 영역과 제목을 보존한다. 판의 문서·근거 지문, 전체 묶음 ID, 각 지적과 원문 및 지적별 결합 지문을 원문 순서대로 정규 직렬화하여 SHA-256 소문자 선택 지문을 만든다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| 01 이전 확인 | 한 줄 전체 또는 한 글자만 사람이 이미 처리 | 처리 이력이 없는 나머지 완전한 줄만 제시 | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
| 02 원문 공유 | 겹치는 다른 문단·자산·검수 실패·표제 지적 | 상자 전체 보류 | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
