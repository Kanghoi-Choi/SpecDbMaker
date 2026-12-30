# spec_parser.review.handoff._question 설계

상위 문서는 [../design.md](../design.md)이다.

## 요약

- 종류는 일반 함수이다.
- 이름은 `spec_parser.review.handoff._question`이고 구현 위치는 [../../../../../../../src/spec_parser/review/handoff.py](../../../../../../../src/spec_parser/review/handoff.py)이다.
- 한 원문 질문의 발행 위치와 현재 관련 지적을 대조한다.
- 수신 객체 없이 동기적으로 호출한다. 중간 값을 산출하지 않는다.

## 범위·전제·실행 환경

Python 3.12 가상환경에서 [../design.md](../design.md)의 경계를 따른다.

## 참조 계약

- [../03-handoffquestion/design.md](../03-handoffquestion/design.md)에서 질문의 참고 관계 계약을 따른다.
- [../../08-feedback/design.md](../../08-feedback/design.md)에서 검증된 발행 위치 계약을 따른다.
- [../../01-state/design.md](../../01-state/design.md)에서 현재 근거와 지적 계약을 따른다.

## 사용 조건과 보장

- 사용 전 원본과 그 작업 사본을 준비한다. 특정 반영의 인계가 필요하면 그 결과의 확인 정보를 그대로 사용한다.
- 질문과 관련 지적의 유효성을 분리한 정보다.
- 출처·세대·자료가 다르거나 평가에 실패하면 불완전한 인계를 만들지 않는다. 기존 파일과 상태는 유지된다.
- 호출자는 필요한 재검수와 최종 승인을 각각 따로 요청한다. 이후 다른 세대가 게시됐다면 다시 확인한다.

## 호출 정의

```python
def _question(item: PublishedItem, after: Assessment) -> HandoffQuestion:
    ...
```

암묵적으로 전달하는 인자와 가변 인자는 없다.

## 매개변수

### 필수 매개변수

| 이름 | 타입 | 전달 방식 | 의미·제약 |
| --- | --- | --- | --- |
| `item` | `PublishedItem` | 위치 또는 이름 | 발행 당시 원문과 관련 근거를 확인한 질문이다. |
| `after` | `Assessment` | 위치 또는 이름 | 현재 상태와 지적의 근거 지문이다. |

## 반환값

반환 타입은 `HandoffQuestion`이다. 질문과 관련 지적의 유효성을 분리한 정보다.

## 상태·외부 변화

기존 묶음을 읽고 호출 중에만 자료를 보유한다. 읽기가 끝나는 즉시 파일을 닫으며 원본·묶음·화면·검수 서비스에 쓰지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../03-handoffquestion/design.md](../03-handoffquestion/design.md) | 질문의 참고 관계 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../08-feedback/design.md](../../08-feedback/design.md) | 검증된 발행 위치 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../01-state/design.md](../../01-state/design.md) | 현재 근거와 지적 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |

## 상세 동작

1. 발행한 캡처들의 PDF 쪽을 중복 제거해 정렬한다. 관련 ID가 없으면 `independent`다.
2. 현재 근거가 없으면 missing, 발행 때와 다르면 changed다. 같으면 현재 자동 해소 ID는 automatic, 그 외 열린 ID는 open, 닫힌 항목은 closed다.
3. 원래 물음과 제목·당시 해석·사유·참고할 ID를 바꾸지 않고 반환한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| 01 변경 | 관련 지적 ID는 같고 내용이 바뀜 | changed, 발행 문구 보존 | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
| 02 독립 | 관련 ID 없음 | independent | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
