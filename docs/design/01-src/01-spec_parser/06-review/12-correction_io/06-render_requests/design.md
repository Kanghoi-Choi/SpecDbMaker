# spec_parser.review.correction_io.render_requests 설계

상위 [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.review.correction_io.render_requests`
- 구현 위치: [../../../../../../../src/spec_parser/review/correction_io.py](../../../../../../../src/spec_parser/review/correction_io.py)
- 동작: 재생성할 영역을 후보 순서로 고른다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출

## 범위·전제·실행 환경

[../design.md](../design.md)의 실행 환경을 따른다. 호출할 때 필요한 값은 아래 매개변수로 받는다.

## 참조 계약

- [../design.md](../design.md) · 수정안 JSON 복원과 재생성할 영역 선택
- [../../../01-types/42-correctionset/design.md](../../../01-types/42-correctionset/design.md) · 수정 파일과 중첩 값의 제약
- [../../../01-types/design.md](../../../01-types/design.md) · 변경·요소·영역·스냅숏과 오류의 선언

## 사용 조건과 보장

- 사용 전 조건: 동일 요청의 기준 스냅숏, 검증한 후보와 수정안을 준비한다.
- 정상 완료 시 보장: 명시적 put 또는 새로 생기거나 바뀐 자료 요청만 후보의 원래 순서로 반환한다.
- 실패 시 보장: 유효한 후보를 전제한다. 입력과 외부 상태를 바꾸지 않고 오류를 전달한다.
- 호출자 책임: 문서 버전과 변경 의미를 검사한 뒤에만 재생성 요청을 선택한다.

## 호출 정의

```python
def render_requests(base: Snapshot, candidate: Snapshot, corrections: CorrectionSet) -> tuple[RegionRequest, ...]:
```

암묵적으로 전달되는 인자는 없다.

## 매개변수

### 필수 매개변수

| 이름 | 타입 | 전달 방식 | 의미·제약 |
| --- | --- | --- | --- |
| `base` | `Snapshot` | 위치 또는 이름 | 현재 저장본의 검증된 스냅숏 |
| `candidate` | `Snapshot` | 위치 또는 이름 | 동일한 요청을 전체 검증한 후보 |
| `corrections` | `CorrectionSet` | 위치 또는 이름 | 후보를 만든 수정 내용 |

## 반환값

`tuple[RegionRequest, ...]` · 명시적 put 또는 새로 생기거나 바뀐 자료 요청만 후보의 원래 순서로 반환한다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/42-correctionset/design.md](../../../01-types/42-correctionset/design.md) | 수정 파일과 중첩 값의 제약 | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |
| [../../../01-types/design.md](../../../01-types/design.md) | 변경·요소·영역·스냅숏과 오류의 선언 | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |

## 상세 동작

1. 수정안 중 asset_requests의 put 키를 집합으로 만든다. 기존 요청은 asset_id로 색인한다.
2. 후보 요청 순서로 순회하며 명시된 키이거나 이전 값과 다르면 한 번 포함한다. 삭제된 요청은 제외한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| render_requests-1 선택 | 기존 값과 같은 put, 바뀐 요청, 미변경 요청 | 앞의 두 대상만 후보 순서로 반환한다. | 실제 호출 인자와 기준 배열을 대조한다. |
| render_requests-2 빈 결과 | 재생성 요청이 없는 동일 후보 | 빈 튜플 | 렌더러 호출이 없는지 본다. |
