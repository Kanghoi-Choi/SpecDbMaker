# spec_parser.review.feedback.PublishedItem 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 자료형(dataclass)
- 이름: `spec_parser.review.feedback.PublishedItem`
- 구현 위치: [../../../../../../../src/spec_parser/review/feedback.py](../../../../../../../src/spec_parser/review/feedback.py)
- 용도: 한 번 발행된 지적·미판독 칸·원문 질문 중 하나의 위치와 당시 해석을 보존한다.
- Python 버전: 3.12 가상환경

## 참조 계약

- [../design.md](../design.md)의 ‘발행 자료의 출처’와 ‘화면별 항목과 목록’에서 참조 필드, 위치와 허용 선택지를 정한다.
- [../../../01-types/01-jsonvalue/design.md](../../../01-types/01-jsonvalue/design.md)의 JSON 값 범위와 문자열 키를 따른다.
- [../../../01-types/14-documentspec/design.md](../../../01-types/14-documentspec/design.md)의 규격 종류·표시 이름·판본을 사용한다.
- [../../../01-types/45-storedsnapshot/design.md](../../../01-types/45-storedsnapshot/design.md)의 저장 버전 식별자와 세대의 의미를 따른다.
- [../../../01-types/design.md](../../../01-types/design.md)의 정규 JSON `C`를 목록 사이의 항목 대조에 쓴다.

## 사용 조건과 보장

- 사용 전 조건: 발행 자료 제공자가 원본·저장 버전·화면 지문과 항목의 근거를 확인한다. 발행 때 기록한 값만 제공한다.
- 정상 완료 시 보장: 한 항목의 참조를 화면 문구·위치·선택지와 함께 보존한다. 현재의 해석이나 검토자의 의견은 포함하지 않는다.
- 실패 시 보장: 필수 인자 누락·중복 등 잘못된 호출은 `TypeError`로 실패한다. 입력과 외부 자료는 그대로다. 타입 주석과 의미 제약을 자동 생성자가 검사하지는 않는다.
- 사용자 책임: 소속 목록에서 `scope`와 `bundle`을 제공하고, 화면에서 읽은 사전과 배열을 공유한 뒤에는 수정하지 않는다.

## 선언·생성 설정

```python
@dataclass(frozen=True, slots=True)
class PublishedItem:
    ref: dict[str, str | int | None]
    spec: DocumentSpec
    snapshot_id: str
    question: str
    current: str
    reason: str
    choices: dict[str, str]
    location: dict[str, JsonValue]
    related_issue_id: str | None
    related_binding: str | None
```

- 생성자: 선언 순서대로 모든 필드를 위치 또는 이름으로 받는 자동 생성자다. `None`을 허용한 자리도 생략하지 않는다.
- 생성 기능: Python 3.12의 `init=True, repr=True, eq=True, order=False, unsafe_hash=False`를 적용한다. 직접 작성한 메서드와 상속 필드는 없다.
- 변경·저장 방식: `frozen=True, slots=True, weakref_slot=False`다. 별도 인스턴스 사전 없이 선언한 슬롯에 보관한다.
- 호출·패턴 대응: `kw_only=False, match_args=True`다. 위치 패턴은 필드 선언 순서를 따른다.

## 필드

모두 인스턴스에 저장하는 필수 인자다. 기본값과 `default_factory`가 없고 고정 상수를 대신 넣지 않는다. 모든 필드가 생성·표시·동등 비교에 참여하고 해시 참여는 비교 설정을 따른다. 정렬 연산은 생성하지 않는다.

| 이름 | 타입 | 의미 | 제약 |
| --- | --- | --- | --- |
| `ref` | `dict[str, str \| int \| None]` | 내보내기에 쓰인 전체 참조 | 공통 여덟 키와 범위별 추가 키만 둔다. 아래 표의 정수에서 `bool`은 제외한다. |
| `spec` | `DocumentSpec` | 발행 규격 | `ref.slug`의 판본 기록과 세 필드가 모두 같다. |
| `snapshot_id` | `str` | 발행 때 사용한 저장 버전 | 해당 판의 저장 기록에서 가져온 64자리 소문자 16진수다. |
| `question` | `str` | 검토자가 받은 질문 | 비어 있지 않은 발행 문구다. |
| `current` | `str` | 발행 때의 판독 내용 | 당시 문구를 그대로 둔다. 발행 값이 빈 문자열이면 그대로 보존한다. |
| `reason` | `str` | 당시 판단이 필요했던 이유 | 발행 설명을 보존한다. 값이 없다고 임의로 질문을 복제하지 않는다. |
| `choices` | `dict[str, str]` | 코드와 화면 표시 문구 | 범위별로 발행한 비어 있지 않은 코드와 문구의 대응이다. 직접 입력용 빈 코드는 넣지 않는다. |
| `location` | `dict[str, JsonValue]` | 발행 당시의 모든 원문 위치 | PDF 물리 쪽은 1부터 센다. 아래의 키와 원래 배열 순서를 보존한다. |
| `related_issue_id` | `str \| None` | 질문이 명시한 관련 지적 | 같은 판에서 확인한 비어 있지 않은 지적 ID 또는 `None`이다. |
| `related_binding` | `str \| None` | 관련 지적의 발행 당시 근거 | 그 지적의 64자리 소문자 16진수 지문 또는 `None`이다. |

## 필드 간 제약

- `ref`의 `slug, id, source, parsed, doc, revision, group, binding`은 문자열이다. 빈 `group`은 별도 질문만 허용한다. 네 지문 `source, parsed, doc, binding`은 각 64자리 소문자 16진수다. `revision`은 발행 커밋 전체를 보존한다.
- `edition`은 추가 참조 없이 묶음과 개별 지적을 잇는다. `location`은 `boxes, targets, parts`로 구성하고 `parts`의 0 기반 위치가 `boxes`를 가리킨다. 선택지는 `same, change, hold`다.
- `cells`는 비어 있지 않은 `owner`와 1 이상의 `row, col`을 추가한다. `location`의 `page, cellBox, shots`는 시작 칸의 근거와 비교 위치를 담는다. 발행 당시 지적과 표의 `(owner, row-1, col-1)`이 일치해야 하며 한 칸의 선택지만 둔다.
- `source`는 `question:` 뒤에 서명이 붙은 ID, 빈 `group`, 문자열 `owner`, `row=None, col=None`을 쓴다. `location`의 `title, shots`와 `hold` 선택지만 둔다. 칸과 질문의 `shots`에서 `src, full, view`는 제거한다.
- 질문에 관련 지적이 명시된 경우에만 두 `related_` 필드를 함께 채운다. `owner`가 비어도 연결될 수 있다. 명시되지 않았거나 다른 범위면 둘 다 `None`이다. 질문 자체의 `binding`은 유지한다.

## 생성·변경 규칙

1. 발행 자료 제공자가 생성 전 지적·묶음·미판독 위치·질문 색인·관련 지적의 공통 쪽을 해당 범위에서 확인한다. 근거를 확인할 수 없으면 그 화면을 제공하지 않는다. 발행 목록을 대조할 때 형태 오류와 목록 간 모순은 `PUBLICATION`으로 처리한다.
2. 자동 생성자는 인자를 선언 순서대로 저장한다. 복사·정규화·후처리를 하지 않으므로 같은 객체를 넘긴 경우에만 참조를 공유한다.
3. 생성 후 필드 재대입과 삭제는 `FrozenInstanceError`로 거절한다. 참조한 객체의 내부 값도 변경하지 않는다.
4. 같은 클래스의 모든 필드로 동등성을 비교한다. 내부 사전 때문에 인스턴스를 해시 키로 쓸 수 없다. 조회에는 소속 범위와 `slug, id`를 쓰고 같은 키의 내용은 `C`로 전체를 대조한다. Python의 `1 == True`를 참조 일치로 인정하지 않는다.

## 외부 형식

[../design.md](../design.md)의 ‘화면별 항목과 목록’에서 각 값을 읽는다. 답변 행의 `ref`만 이 객체의 `ref`에 직접 대응한다. 질문·문구·위치·선택지와 두 관련 필드는 답변 파일에서 복원하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../design.md](../design.md) | ‘발행 자료의 출처’와 ‘화면별 항목과 목록’에서 참조 필드, 위치와 허용 선택지를 정한다. | 형식과 값 계약 확정 | 자료형 구현 전 |
| [../../../01-types/01-jsonvalue/design.md](../../../01-types/01-jsonvalue/design.md) | JSON 값 범위와 문자열 키를 따른다. | 값 계약과 선언 준비 | 필드 선언 전 |
| [../../../01-types/14-documentspec/design.md](../../../01-types/14-documentspec/design.md) | 규격 종류·표시 이름·판본을 사용한다. | 값 계약과 선언 준비 | 필드 선언 전 |
| [../../../01-types/45-storedsnapshot/design.md](../../../01-types/45-storedsnapshot/design.md) | 저장 버전 식별자와 세대의 의미를 따른다. | 값 계약과 선언 준비 | 필드 선언 전 |
| [../../../01-types/design.md](../../../01-types/design.md) | 정규 JSON `C`를 목록 사이의 항목 대조에 쓴다. | 값 계약과 선언 준비 | 필드 선언 전 |

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| PI-1 다른 판 | 같은 ID를 가진 두 판의 발행 지적 | 위치가 같아도 서로 다른 항목이다. | 판본 키와 `spec, ref, snapshot_id`를 대조한다. |
| PI-2 같은 칸 | 한 표의 15행 8열을 두 목록에 넣고 9열도 추가 | 8열의 두 값만 같은 대상으로 조회된다. | 목록 키와 항목 키, `C`를 각각 비교한다. |
| PI-3 문자 없는 칸 | 5행 3열에 문자 없이 표 근거와 대조 쪽만 존재 | (4, 2)와 대응하고 가상 문자를 만들지 않는다. | 위치와 대조 쪽의 순서를 확인한다. |
| PI-4 명시적 연결 | 빈 소유자의 연결 질문, 소유자 있는 독립 질문, 지문만 빠진 연결 질문 | 앞의 두 경우만 유효하다. 첫 질문만 두 관련 값이 있다. | 발행 경계에서 누락된 관계로 만든 화면을 제외하는지 확인한다. |
| PI-5 생성·불변 | 최소 유효 인자 전부, 마지막 필드 생략, 생성 후 첫 필드 재대입 | 위치·이름 호출 결과가 같고 생략은 `TypeError`, 재대입은 `FrozenInstanceError`다. 원래 값은 유지된다. | 두 호출 결과와 필드 순서, 예외 전후 값을 비교한다. |
