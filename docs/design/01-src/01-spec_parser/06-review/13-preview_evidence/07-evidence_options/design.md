# spec_parser.review.preview_evidence.evidence_options 설계

상위 [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.review.preview_evidence.evidence_options`
- 구현 위치: [../../../../../../../src/spec_parser/review/preview_evidence.py](../../../../../../../src/spec_parser/review/preview_evidence.py)
- 동작: 사람이 선택할 수 있는 수정 전 원문 조각을 찾는다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출

## 범위·전제·실행 환경

[../design.md](../design.md)의 실행 환경을 따른다. 호출할 때 필요한 값은 아래 매개변수로 받는다.

## 참조 계약

- [../design.md](../design.md) · 수정 전 원문 조각과 지적별 근거 대조
- [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md) · 원문 쪽·위치·문자 ID·전사·역할·회전
- [../../../01-types/04-issue/design.md](../../../01-types/04-issue/design.md) · 개별 지적의 대상과 근거
- [../../../01-types/44-snapshot/design.md](../../../01-types/44-snapshot/design.md) · 기록된 지적과 현재 문서
- [../01-current_issues/design.md](../01-current_issues/design.md) · 보존 지적과 평가 때 생긴 구조 지적을 ID로 모은다.
- [../04-_locations/design.md](../04-_locations/design.md) · 지적 유형에 맞춰 수정 전의 대상 위치를 색인한다.
- [../06-_options/design.md](../06-_options/design.md) · 해당 지적의 수정 전 근거 후보를 정한다.

## 사용 조건과 보장

- 사용 전 조건: 저장 묶음의 검증된 현재 값과 아래 입력을 준비한다.
- 정상 완료 시 보장: 해당 대상의 실제 조각만 반환한다. 지적이나 확정 가능한 근거가 없으면 빈 튜플이다.
- 실패 시 보장: 저장·렌더링을 하지 않는다. 계약에 맞지 않는 입력의 오류를 호출자에게 전달한다.
- 호출자 책임: 반환된 정보를 원문과 대조하며 근거 선택만으로 처리 기록을 변경하지 않는다.

## 호출 정의

```python
def evidence_options(snapshot: Snapshot, issue_id: str) -> tuple[Fragment, ...]:
```

암묵적으로 전달되는 인자는 없다.

## 매개변수

### 필수 매개변수

| 이름 | 타입 | 전달 방식 | 의미·제약 |
| --- | --- | --- | --- |
| `snapshot` | `Snapshot` | 위치 또는 이름 | 수정 전의 한 판 |
| `issue_id` | `str` | 위치 또는 이름 | 대상 판본의 개별 지적 ID |

## 반환값

`tuple[Fragment, ...]` · 해당 대상의 실제 조각만 반환한다. 지적이나 확정 가능한 근거가 없으면 빈 튜플이다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md) | 원문 쪽·위치·문자 ID·전사·역할·회전 | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |
| [../../../01-types/04-issue/design.md](../../../01-types/04-issue/design.md) | 개별 지적의 대상과 근거 | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |
| [../../../01-types/44-snapshot/design.md](../../../01-types/44-snapshot/design.md) | 기록된 지적과 현재 문서 | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |
| [../01-current_issues/design.md](../01-current_issues/design.md) | 보존 지적과 평가 때 생긴 구조 지적을 ID로 모은다. | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |
| [../04-_locations/design.md](../04-_locations/design.md) | 지적 유형에 맞춰 수정 전의 대상 위치를 색인한다. | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |
| [../06-_options/design.md](../06-_options/design.md) | 해당 지적의 수정 전 근거 후보를 정한다. | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |

## 상세 동작

1. 현재 지적에서 요청 ID를 하나 찾는다. 없으면 빈 튜플이다.
2. 지적이 요구하는 쪽 번호의 집합을 준비하고 현재 문서의 대상 위치에서 선택지를 얻는다. 처리가 가능한 열린 지적인지는 미리보기에서 다시 검사한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| evidence_options-1 대상 부재 | 별도 질문 ID | 빈 튜플 | 질문과 연결 지적을 각각 조회한다. |
| evidence_options-2 미판독 | 문자 없는 셀 | 빈 전사의 셀 조각을 유지한다. | 원문과 셀의 위치를 대조한다. |
