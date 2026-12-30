# spec_parser.review.feedback.CurrentEvidence 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 자료형(dataclass)
- 이름: `spec_parser.review.feedback.CurrentEvidence`
- 구현 위치: [../../../../../../../src/spec_parser/review/feedback.py](../../../../../../../src/spec_parser/review/feedback.py)
- 용도: 한 항목을 대조할 때 실제로 읽은 현재 버전과 확인 가능한 지적·칸 상태만 담는다.
- Python 버전: 3.12 가상환경

## 참조 계약

- [../design.md](../design.md)의 ‘현재 근거 판정표’와 ‘결과 형식’에서 조회 단계에 따른 값의 유무를 정한다.
- [../../../01-types/14-documentspec/design.md](../../../01-types/14-documentspec/design.md)의 규격 종류·표시 이름·판본을 사용한다.
- [../../../01-types/45-storedsnapshot/design.md](../../../01-types/45-storedsnapshot/design.md)의 저장 버전 식별자와 세대의 의미를 따른다.
- [../../../01-types/39-assessment/design.md](../../../01-types/39-assessment/design.md)의 문서 지문과 지적별 열린 상태·근거를 읽는다.
- [../../../01-types/21-cell/design.md](../../../01-types/21-cell/design.md)의 시작 좌표와 값 상태를 구분한다.

## 사용 조건과 보장

- 사용 전 조건: 현재 저장 묶음 한 버전의 읽기가 성공했다. 해당 버전에서 확인한 값만 제공한다.
- 정상 완료 시 보장: 현재 버전과 발행 버전의 차이, 지적의 존재와 칸의 상태를 별도로 대조할 수 있다. 전체 저장본을 참조하지 않는다.
- 실패 시 보장: 필수 인자 누락·중복 등 잘못된 호출은 `TypeError`로 실패한다. 입력과 외부 자료는 그대로다. 타입 주석과 의미 제약을 자동 생성자가 검사하지는 않는다.
- 사용자 책임: 읽기 전 차단과 읽은 뒤 대조 실패를 구별하고, 확인하지 못한 상태를 처리 완료로 해석하지 않는다.

## 선언·생성 설정

```python
@dataclass(frozen=True, slots=True)
class CurrentEvidence:
    snapshot_id: str
    generation: int
    spec: DocumentSpec
    source: str
    parsed: str | None
    doc: str | None
    issue_status: Literal["unknown", "open", "closed", "automatic", "missing", "none"]
    binding: str | None
    cell_state: Literal["present", "empty", "unread"] | None
```

- 생성자: 선언 순서대로 모든 필드를 위치 또는 이름으로 받는 자동 생성자다. `None`을 허용한 자리도 생략하지 않는다.
- 생성 기능: Python 3.12의 `init=True, repr=True, eq=True, order=False, unsafe_hash=False`를 적용한다. 직접 작성한 메서드와 상속 필드는 없다.
- 변경·저장 방식: `frozen=True, slots=True, weakref_slot=False`다. 별도 인스턴스 사전 없이 선언한 슬롯에 보관한다.
- 호출·패턴 대응: `kw_only=False, match_args=True`다. 위치 패턴은 필드 선언 순서를 따른다.

## 필드

모두 인스턴스에 저장하는 필수 인자다. 기본값과 `default_factory`가 없고 고정 상수를 대신 넣지 않는다. 모든 필드가 생성·표시·동등 비교에 참여하고 해시 참여는 비교 설정을 따른다. 정렬 연산은 생성하지 않는다.

| 이름 | 타입 | 의미 | 제약 |
| --- | --- | --- | --- |
| `snapshot_id` | `str` | 현재 저장 버전 | 읽은 버전의 64자리 소문자 16진수다. |
| `generation` | `int` | 저장 세대 | 1 이상이다. `bool`은 제외한다. |
| `spec` | `DocumentSpec` | 읽은 규격 | 현재 문서에 기록된 그대로다. |
| `source` | `str` | 현재 원본 PDF의 지문 | 읽은 문서의 `doc_id`다. |
| `parsed` | `str \| None` | 지적 포함 문서 지문 | 상태 계산 성공 시 `H(snapshot.document)`다. |
| `doc` | `str \| None` | 지적 제외 문서 지문 | 상태 계산 성공 시 `document_hash`다. |
| `issue_status` | `Literal["unknown", "open", "closed", "automatic", "missing", "none"]` | 대조한 개별 지적 상태 | 차례로 미조회, 열림, 처리됨, 자동 해소, 근거 없음, 대상 지적 없음이다. |
| `binding` | `str \| None` | 현재 지적의 근거 | 해당 지적이 확인되면 지문을 둔다. 질문 지문을 대입하지 않는다. |
| `cell_state` | `Literal["present", "empty", "unread"] \| None` | 현재 표의 같은 시작 칸 상태 | 해당 칸을 찾았을 때만 값이 있다. |

## 필드 간 제약

- 규격·원본이 다르거나 검수 상태 계산이 실패하면 `issue_status="unknown"`이고 `parsed, doc, binding, cell_state`는 모두 `None`이다. 계산 성공이면 문서 지문은 둘 다 있다. 모든 지문은 64자리 소문자 16진수다.
- 상태가 `open, closed, automatic`일 때만 `binding`이 있다. `missing`은 조회할 지적이 있으나 근거가 없고, `none`은 독립 질문이다. 연결 질문은 관련 지적 상태를 기록한다.
- 미판독 지적이 사라져도 해당 칸을 찾아 상태를 남긴다. 병합된 다른 칸의 내부 좌표만 남으면 `cell_state=None`이다.

## 생성·변경 규칙

1. 조회자가 저장본·상태 계산·위치 조회 중 완료한 단계에 맞춰 한 객체를 구성한다. 묶음을 읽지 못했다면 이 객체를 만들지 않는다.
2. 자동 생성자는 인자를 선언 순서대로 저장한다. 복사·정규화·후처리를 하지 않으므로 같은 객체를 넘긴 경우에만 참조를 공유한다.
3. 생성 후 필드 재대입과 삭제는 `FrozenInstanceError`로 거절한다. 참조한 객체의 내부 값도 변경하지 않는다.
4. 같은 클래스의 모든 필드로 동등성을 비교한다. 모든 필드가 해시 가능하므로 자동 해시를 사용할 수 있다. 해시의 숫자를 영구 식별자로 쓰지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../design.md](../design.md) | ‘현재 근거 판정표’와 ‘결과 형식’에서 조회 단계에 따른 값의 유무를 정한다. | 형식과 값 계약 확정 | 자료형 구현 전 |
| [../../../01-types/14-documentspec/design.md](../../../01-types/14-documentspec/design.md) | 규격 종류·표시 이름·판본을 사용한다. | 값 계약과 선언 준비 | 필드 선언 전 |
| [../../../01-types/45-storedsnapshot/design.md](../../../01-types/45-storedsnapshot/design.md) | 저장 버전 식별자와 세대의 의미를 따른다. | 값 계약과 선언 준비 | 필드 선언 전 |
| [../../../01-types/39-assessment/design.md](../../../01-types/39-assessment/design.md) | 문서 지문과 지적별 열린 상태·근거를 읽는다. | 값 계약과 선언 준비 | 필드 선언 전 |
| [../../../01-types/21-cell/design.md](../../../01-types/21-cell/design.md) | 시작 좌표와 값 상태를 구분한다. | 값 계약과 선언 준비 | 필드 선언 전 |

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| CE-1 부분 조회 | 다른 PDF를 연 경우 | 세대·원본은 있고 지적은 `unknown`이다. | 두 문서 지문과 지적 지문이 `None`인지 확인한다. |
| CE-2 독립 질문 | 현재 지적을 참조하지 않음 | `none`과 문서 지문 둘을 갖는다. | 지적 지문과 칸 상태의 부재를 확인한다. |
| CE-3 지적 소실 | 같은 표 위치에 빈칸만 남음 | `missing`과 `empty`를 함께 보존한다. | 시작 좌표로 얻은 칸 상태와 비교한다. |
| CE-4 생성·불변 | 최소 유효 인자 전부, 마지막 필드 생략, 생성 후 첫 필드 재대입 | 위치·이름 호출 결과가 같고 생략은 `TypeError`, 재대입은 `FrozenInstanceError`다. 원래 값은 유지된다. | 두 호출 결과와 필드 순서, 예외 전후 값을 비교한다. |
