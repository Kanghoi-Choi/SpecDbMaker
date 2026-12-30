# spec_parser.review.draft._check_choice 설계

상위 [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.review.draft._check_choice`
- 구현 위치: [../../../../../../../src/spec_parser/review/draft.py](../../../../../../../src/spec_parser/review/draft.py)
- 동작: 한 의견과 처리 선택이 현재 판에서 유효한지 검사한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출

## 범위·전제·실행 환경

[../design.md](../design.md)의 실행 환경을 따른다. 호출할 때 필요한 값은 아래 매개변수로 받는다.

## 참조 계약

- [../design.md](../design.md) · 사람이 선택한 검수 의견으로 한 판의 수정안 구성
- [../../09-feedback_report/design.md](../../09-feedback_report/design.md) · 한 번의 대조 결과·의견과 전체 출처
- [../../08-feedback/design.md](../../08-feedback/design.md) · 원문·항목·발행 버전·현재 판정과 정규 JSON
- [../../../01-types/42-correctionset/design.md](../../../01-types/42-correctionset/design.md) · 한 판의 다섯 필드와 변경·처리 구조
- [../../../01-types/45-storedsnapshot/design.md](../../../01-types/45-storedsnapshot/design.md) · 기준 저장본의 판본과 원문
- [../01-draftchoice/design.md](../01-draftchoice/design.md) · 원문과 대조해 선택한 의견과 처리 의도

## 사용 조건과 보장

- 사용 전 조건: 아래 매개변수에 지정한 값과 참조 계약을 따른다.
- 정상 완료 시 보장: 현재 일치, 열린 지적, 선택된 유효 의견, 명시한 처리·이유·근거만 통과한다.
- 실패 시 보장: 입력·선택·변경 오류는 INVALID_CORRECTION의 경로와 사유를, 버전 차이는 STALE_SNAPSHOT을 전달한다. 부분 초안·게시·실제 승인은 없다.
- 호출자 책임: 검사에 실패한 중간 값을 결과에 포함하지 않는다.

## 호출 정의

```python
def _check_choice(base: StoredSnapshot, target: FeedbackTarget, choice: DraftChoice, parsed: str) -> None:
```

암묵적으로 전달되는 인자는 없다.

## 매개변수

### 필수 매개변수

| 이름 | 타입 | 전달 방식 | 의미·제약 |
| --- | --- | --- | --- |
| `base` | `StoredSnapshot` | 위치 또는 이름 | read_bundle로 확인한 현재 저장본과 원문 |
| `target` | `FeedbackTarget` | 위치 또는 이름 | 요청한 판·범위·지적에 대응한 대조 항목 |
| `choice` | `DraftChoice` | 위치 또는 이름 | 사람이 직접 지정한 의견과 처리 근거 |
| `parsed` | `str` | 위치 또는 이름 | 지적을 포함한 판독 문서 전체의 정규 지문 |

## 반환값

`None` · 현재 일치, 열린 지적, 선택된 유효 의견, 명시한 처리·이유·근거만 통과한다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../09-feedback_report/design.md](../../09-feedback_report/design.md) | 한 번의 대조 결과·의견과 전체 출처 | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |
| [../../08-feedback/design.md](../../08-feedback/design.md) | 원문·항목·발행 버전·현재 판정과 정규 JSON | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |
| [../../../01-types/42-correctionset/design.md](../../../01-types/42-correctionset/design.md) | 한 판의 다섯 필드와 변경·처리 구조 | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |
| [../../../01-types/45-storedsnapshot/design.md](../../../01-types/45-storedsnapshot/design.md) | 기준 저장본의 판본과 원문 | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |
| [../01-draftchoice/design.md](../01-draftchoice/design.md) | 원문과 대조해 선택한 의견과 처리 의도 | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |

## 상세 동작

1. 판정이 matched이고 사유가 없으며 현재 판독의 열린 지적이어야 한다. 발행 버전과 조회 버전이 현재와 다르면 STALE_SNAPSHOT으로 거절한다.
2. 규격 종류·버전, 원본, 발행 및 현재 판독 지문, 내용·지적 근거, 현재 세대와 참조를 대조한다. 다른 판 또는 불일치는 TARGET_MISMATCH다.
3. 원래의 출처까지 동일한 의견을 명시해야 한다. 보류·추가 대조·메모만 있는 의견과 현재 해석 유지 의견을 이용한 내용 변경은 거부한다. 출처는 양의 정수 두 개의 튜플 목록이어야 한다. 논리값과 실수는 비교 전에 거절한다.
4. 처리는 empty·fixed·rejected 중 하나다. empty에는 cells와 unread가 필요하다. 별도로 작성한 이유와 Fragment 튜플이 비면 거절한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| _check_choice-1 변경 | 기준 버전과 다른 이전 보고서 | 재확인 요구 | 새 세대와 같은 버전의 대상을 비교한다. |
| _check_choice-2 선택 | 상충 의견이 있되 한 개를 직접 선택 | 그 의견의 출처만 허용 | 임의로 만든 의견과 바꿔 대조한다. |
