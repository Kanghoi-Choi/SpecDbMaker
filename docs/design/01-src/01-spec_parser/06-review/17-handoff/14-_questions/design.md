# spec_parser.review.handoff._questions 설계

상위 문서는 [../design.md](../design.md)이다.

## 요약

- 종류는 일반 함수이다.
- 이름은 `spec_parser.review.handoff._questions`이고 구현 위치는 [../../../../../../../src/spec_parser/review/handoff.py](../../../../../../../src/spec_parser/review/handoff.py)이다.
- 원본 기준의 발행 질문과 현재 자료의 상태를 분리해 보존한다.
- 수신 객체 없이 동기적으로 호출한다. 중간 값을 산출하지 않는다.

## 범위·전제·실행 환경

Python 3.12 가상환경에서 [../design.md](../design.md)의 경계를 따른다.

## 참조 계약

- [../../../05-bundle_store/01-load/02-_load_version/design.md](../../../05-bundle_store/01-load/02-_load_version/design.md)에서 실제 발행 기준의 세대 계약을 따른다.
- [../../14-preview/04-_assessment/design.md](../../14-preview/04-_assessment/design.md)에서 원본 평가 계약을 따른다.
- [../13-_published/design.md](../13-_published/design.md)에서 발행 항목과 원본 대조 계약을 따른다.
- [../12-_question/design.md](../12-_question/design.md)에서 질문 상태 계약을 따른다.

## 사용 조건과 보장

- 사용 전 원본과 그 작업 사본을 준비한다. 특정 반영의 인계가 필요하면 그 결과의 확인 정보를 그대로 사용한다.
- 발행 목록 미지정은 None이다. 대조한 목록은 질문별 참고 관계를 포함한다.
- 출처·세대·자료가 다르거나 평가에 실패하면 불완전한 인계를 만들지 않는다. 기존 파일과 상태는 유지된다.
- 호출자는 필요한 재검수와 최종 승인을 각각 따로 요청한다. 이후 다른 세대가 게시됐다면 다시 확인한다.

## 호출 정의

```python
def _questions(
    publications: tuple[PublishedList, ...],
    slug: str | None,
    baseline: StoredSnapshot,
    origin: tuple[int, str],
    before: Assessment,
    after: Assessment,
) -> tuple[HandoffQuestion, ...] | None:
    ...
```

암묵적으로 전달하는 인자와 가변 인자는 없다.

## 매개변수

### 필수 매개변수

| 이름 | 타입 | 전달 방식 | 의미·제약 |
| --- | --- | --- | --- |
| `publications` | `tuple[PublishedList, ...]` | 위치 또는 이름 | 발행 목록이다. 제공하지 않을 때는 빈 튜플이다. |
| `slug` | `str \| None` | 위치 또는 이름 | 제공할 판을 명시하며 목록이 없을 때만 None이다. |
| `baseline` | `StoredSnapshot` | 위치 또는 이름 | 현재 또는 사본의 직전 세대다. |
| `origin` | `tuple[int, str]` | 위치 또는 이름 | 확인한 원본의 번호와 ID다. |
| `before` | `Assessment` | 위치 또는 이름 | 비교 기준의 평가다. |
| `after` | `Assessment` | 위치 또는 이름 | 현행 평가다. |

## 반환값

반환 타입은 `tuple[HandoffQuestion, ...] | None`이다. 발행 목록 미지정은 None이다. 대조한 목록은 질문별 참고 관계를 포함한다.

## 상태·외부 변화

기존 묶음을 읽고 호출 중에만 자료를 보유한다. 읽기가 끝나는 즉시 파일을 닫으며 원본·묶음·화면·검수 서비스에 쓰지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../05-bundle_store/01-load/02-_load_version/design.md](../../../05-bundle_store/01-load/02-_load_version/design.md) | 실제 발행 기준의 세대 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../14-preview/04-_assessment/design.md](../../14-preview/04-_assessment/design.md) | 원본 평가 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../13-_published/design.md](../13-_published/design.md) | 발행 항목과 원본 대조 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../12-_question/design.md](../12-_question/design.md) | 질문 상태 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |

## 상세 동작

1. 목록과 판이 모두 생략됐으면 None이다. 그 밖에는 비어 있지 않은 정확한 판 표기와 목록 튜플을 함께 요구한다.
2. 비교 기준이 원본이면 기존 평가를 재사용한다. 그렇지 않으면 사본에 보존된 원본 세대만 읽고 평가한다.
3. 발행 자료를 해당 원본으로 확인하고 현재의 관련 지적 상태를 질문별로 대조한다. 형식·판본·지문 오류는 `ReviewError`의 `INTEGRITY`와 `publications`로 전파한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| 01 미대조 | 두 인자를 모두 생략 | 질문 의무가 없다고 단정하지 않고 None | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
| 02 불완전 | 판 표기만 제공 | 무결성 오류 | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
