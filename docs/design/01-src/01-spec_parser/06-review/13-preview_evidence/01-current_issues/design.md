# spec_parser.review.preview_evidence.current_issues 설계

상위 [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.review.preview_evidence.current_issues`
- 구현 위치: [../../../../../../../src/spec_parser/review/preview_evidence.py](../../../../../../../src/spec_parser/review/preview_evidence.py)
- 동작: 보존 지적과 평가 때 생긴 구조 지적을 ID로 모은다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출

## 범위·전제·실행 환경

[../design.md](../design.md)의 실행 환경을 따른다. 호출할 때 필요한 값은 아래 매개변수로 받는다.

## 참조 계약

- [../design.md](../design.md) · 수정 전 원문 조각과 지적별 근거 대조
- [../../../04-structure/04-__init__/01-validate_document/design.md](../../../04-structure/04-__init__/01-validate_document/design.md) · 현재 구조 미확정 지적
- [../../../01-types/04-issue/design.md](../../../01-types/04-issue/design.md) · 개별 지적의 대상과 근거
- [../../../01-types/44-snapshot/design.md](../../../01-types/44-snapshot/design.md) · 기록된 지적과 현재 문서

## 사용 조건과 보장

- 사용 전 조건: 저장 묶음의 검증된 현재 값과 아래 입력을 준비한다.
- 정상 완료 시 보장: 요청한 지적 중 현재 판에서 식별한 것만 반환한다.
- 실패 시 보장: 저장·렌더링을 하지 않는다. 계약에 맞지 않는 입력의 오류를 호출자에게 전달한다.
- 호출자 책임: 반환된 정보를 원문과 대조하며 근거 선택만으로 처리 기록을 변경하지 않는다.

## 호출 정의

```python
def current_issues(snapshot: Snapshot, wanted: set[str]) -> dict[str, Issue]:
```

암묵적으로 전달되는 인자는 없다.

## 매개변수

### 필수 매개변수

| 이름 | 타입 | 전달 방식 | 의미·제약 |
| --- | --- | --- | --- |
| `snapshot` | `Snapshot` | 위치 또는 이름 | 수정 전의 한 판 |
| `wanted` | `set[str]` | 위치 또는 이름 | 필요한 개별 지적 ID 집합 |

## 반환값

`dict[str, Issue]` · 요청한 지적 중 현재 판에서 식별한 것만 반환한다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../04-structure/04-__init__/01-validate_document/design.md](../../../04-structure/04-__init__/01-validate_document/design.md) | 현재 구조 미확정 지적 | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |
| [../../../01-types/04-issue/design.md](../../../01-types/04-issue/design.md) | 개별 지적의 대상과 근거 | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |
| [../../../01-types/44-snapshot/design.md](../../../01-types/44-snapshot/design.md) | 기록된 지적과 현재 문서 | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |

## 상세 동작

1. snapshot.issues에서 원하는 지적을 선택한다.
2. 부족한 ID가 있으면 현재 구조 검증에서 생기는 미확정 지적 중 해당 ID를 추가한다. 찾지 못한 키는 만들지 않는다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| current_issues-1 동적 지적 | 저장 목록에 없는 현재 미판독 | 구조 검사로 얻은 지적을 포함한다. | 직접 계산한 지적 ID와 비교한다. |
