# spec_parser.review.figure_cases._figure_case 설계

상위 문서는 [../design.md](../design.md)이다.

## 요약

- 종류는 일반 함수이다.
- 이름은 `spec_parser.review.figure_cases._figure_case`이고 구현 위치는 [../../../../../../../src/spec_parser/review/figure_cases.py](../../../../../../../src/spec_parser/review/figure_cases.py)이다.
- 단일 그림의 지적·구조·원문이 모두 일치할 때만 선택할 수 있는 후보를 만든다.
- 수신 객체 없이 동기적으로 호출한다. 중간 값을 산출하지 않는다.

## 범위·전제·실행 환경

Python 3.12 가상환경에서 [../design.md](../design.md)의 경계를 따른다.

## 참조 계약

- [../01-figurecase/design.md](../01-figurecase/design.md)에서 화면에 제시할 지적과 근거 계약을 따른다.
- [../02-_figureindex/design.md](../02-_figureindex/design.md)에서 판 전체의 소유·충돌·이력 계약을 따른다.
- [../../07-triage/01-reviewcase/design.md](../../07-triage/01-reviewcase/design.md)에서 원래 검수 묶음 계약을 따른다.
- [../../../01-types/25-element/design.md](../../../01-types/25-element/design.md)에서 현재 미확정 그림 계약을 따른다.
- [../../../01-types/39-assessment/design.md](../../../01-types/39-assessment/design.md)에서 열린 지적과 검수 상태 계약을 따른다.
- [../../08-feedback/17-_canonical/design.md](../../08-feedback/17-_canonical/design.md)에서 정규 바이트와 실제 숫자 구분 계약을 따른다.
- [../08-_figure_parts/design.md](../08-_figure_parts/design.md)에서 보존하는 캡션·자산과 내부 문자 계약을 따른다.
- [../07-_separate/design.md](../07-_separate/design.md)에서 독립 소유와 충돌 계약을 따른다.
- [../14-_figure_evidence/design.md](../14-_figure_evidence/design.md)에서 구조와 도형 계약을 따른다.
- [../13-_orientations/design.md](../13-_orientations/design.md)에서 방향 경고 전체 계약을 따른다.

## 사용 조건과 보장

- 사용 전 한 판의 검수 기록과 문서가 같은 버전이어야 한다. 내부 함수에는 검증된 판의 원문 위치·ID·지적을 넘긴다.
- 표 후보 수와 모든 원래 지적 및 선택 지문을 가진 후보 또는 None이다.
- 하나의 그림에 귀속할 수 없으면 해당 후보를 제외한다. 입력 무결성 오류는 ReviewError로 전파한다.
- 호출자가 앞뒤 원문 및 캡션과 그림 안의 글자를 모두 보여 주고, 사람이 확인한 각 그림과 판단 근거만 후속 절차에 전달한다.

## 호출 정의

```python
def _figure_case(
    case: ReviewCase, element: Element, index: _FigureIndex, current: Assessment,
) -> FigureCase | None:
    ...
```

암묵적으로 전달하는 인자와 가변 인자는 없다.

## 매개변수

### 필수 매개변수

| 이름 | 타입 | 전달 방식 | 의미·제약 |
| --- | --- | --- | --- |
| `case` | `ReviewCase` | 위치 또는 이름 | 열린 지적을 대상으로 만든 묶음 |
| `element` | `Element` | 위치 또는 이름 | 단일 그림으로 표시한 현재 요소 |
| `index` | `_FigureIndex` | 위치 또는 이름 | 같은 판에 대한 검사 자료 |
| `current` | `Assessment` | 위치 또는 이름 | 현재 검수 평가 |

## 반환값

반환 타입은 `FigureCase | None`이다. 표 후보 수와 모든 원래 지적 및 선택 지문을 가진 후보 또는 None이다.

## 상태·외부 변화

문서·원문 조각·지적·지문과 기존 판독 및 승인 기록을 변경하지 않는다. 파일·네트워크 접근이나 AI 호출이 없다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../01-figurecase/design.md](../01-figurecase/design.md) | 화면에 제시할 지적과 근거 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../02-_figureindex/design.md](../02-_figureindex/design.md) | 판 전체의 소유·충돌·이력 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../07-triage/01-reviewcase/design.md](../../07-triage/01-reviewcase/design.md) | 원래 검수 묶음 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/25-element/design.md](../../../01-types/25-element/design.md) | 현재 미확정 그림 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/39-assessment/design.md](../../../01-types/39-assessment/design.md) | 열린 지적과 검수 상태 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../08-feedback/17-_canonical/design.md](../../08-feedback/17-_canonical/design.md) | 정규 바이트와 실제 숫자 구분 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../08-_figure_parts/design.md](../08-_figure_parts/design.md) | 보존하는 캡션·자산과 내부 문자 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../07-_separate/design.md](../07-_separate/design.md) | 독립 소유와 충돌 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../14-_figure_evidence/design.md](../14-_figure_evidence/design.md) | 구조와 도형 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../13-_orientations/design.md](../13-_orientations/design.md) | 방향 경고 전체 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |

## 상세 동작

1. 종류 확인 및 활성 구조 지적은 각각 하나다. 캡션 부재는 최대 하나고 나머지는 전부 방향 지적이어야 한다. 이미 사람이 처리한 지적, 다른 소속·영역, 근거 누락과 원문 불일치를 배제한다.
2. 실제 캡션과 내부 글자는 문서 순서로 유지한다. 모든 방향 미상 문자와 관련 지적을 일대일로 대조한다.
3. 묶음 ID, 문서와 유효 근거의 지문 및 해당 묶음의 각 지적 유효성 지문을 버전 1 정규 JSON 배열로 만들어 SHA-256 소문자 16진 지문을 붙인다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| 01 경고 조합 | 방향 미상 글자와 제목이 붙은 한 그림 | 조각별 지적을 모두 가진 후보 하나 | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
| 02 상태 변화 | 판독이나 사용자 처리로 근거가 바뀜 | 기존 지문과 달라지거나 선택할 수 없다. | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
