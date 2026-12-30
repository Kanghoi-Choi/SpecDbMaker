# spec_parser.review.feedback._differences 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.review.feedback._differences`
- 구현 위치: [../../../../../../../src/spec_parser/review/feedback.py](../../../../../../../src/spec_parser/review/feedback.py)
- 동작: 한 항목에서 실제로 확인된 차이를 판정표 순서대로 남긴다.
- 호출 형태: 모듈의 일반 함수
- 실행 형태: 동기 호출

## 참조 계약

- [../design.md](../design.md)의 ‘현재 근거 판정표’의 확인 순서·상태·사유를 따른다.
- [../14-_entry/design.md](../14-_entry/design.md)의 전체 파일 대조를 통과한 행과 범위를 사용한다.
- [../04-currentevidence/design.md](../04-currentevidence/design.md)의 부분 조회와 전체 조회의 근거를 구분한다.

## 사용 조건과 보장

- 사용 전 조건: 현재 상태 계산과 행별 조회가 끝나 두 문서 지문과 지적 상태를 확인할 수 있다.
- 정상 완료 시 보장: 주 판정을 내리기 전에 모든 차이를 순서대로 수집한다.
- 실패 시 보장: 계약에 없는 예외는 그대로 전달한다. 입력과 외부 자료를 변경하지 않는다.
- 호출자 책임: 같은 버전의 모순이나 닫힌 지적 등 주 판정 사유는 별도로 앞에 붙인다.

## 호출 정의

```python
def _differences(entry: _Entry, current: CurrentEvidence) -> tuple[str, ...]:
```

암묵적인 수신 객체가 없다. 모든 인자는 위치 또는 이름으로 한 번씩 전달한다. 기본값과 가변 인자는 없다.

## 매개변수

### 필수 매개변수

| 이름 | 타입 | 전달 방식 | 의미 | 제약 |
| --- | --- | --- | --- | --- |
| `entry` | `_Entry` | 위치 또는 이름 | 한 파일의 유효 행 | 발행 자료를 대조한 행이다. |
| `current` | `CurrentEvidence` | 위치 또는 이름 | 같은 판의 현재 근거 | 같은 규격과 원본이 확인되고 상태 계산을 마쳤다. |

## 반환값

`tuple[str, ...]`을 반환한다. 확인한 차이가 없으면 빈 튜플이다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../design.md](../design.md) | ‘현재 근거 판정표’의 확인 순서·상태·사유를 따른다. | 공통 계약과 필요한 상수 확정 | 함수 구현 전 |
| [../14-_entry/design.md](../14-_entry/design.md) | 전체 파일 대조를 통과한 행과 범위를 사용한다. | 값 계약과 선언 준비 | 함수 구현 전 |
| [../04-currentevidence/design.md](../04-currentevidence/design.md) | 부분 조회와 전체 조회의 근거를 구분한다. | 값 계약과 선언 준비 | 함수 구현 전 |

## 상세 동작

1. 발행 `snapshot_id`와 현재 버전, `ref.parsed, ref.doc`와 같은 이름의 현재 지문을 순서대로 비교해 다른 항목마다 `VERSION_CHANGED, PARSED_CHANGED, DOCUMENT_CHANGED`를 해당 순서로 추가한다.
2. `missing`이면 `ISSUE_MISSING`을 붙인다. 그 외에 현재 지문이 있으면 질문은 `related_binding`, 나머지는 `ref.binding`과 비교해 다를 경우 `BINDING_CHANGED`를 붙인다.
3. 자동 해소된 지적이면 `AUTOMATIC_RECHECK`를 붙인다. 그 외 질문의 관련 지적이 `closed`이면 `RELATED_CLOSED`를 추가한다. 지적 자체에 대한 답의 기처리 여부는 여기서 정하지 않는다.
4. `cells`이면 칸 상태 `None`에 `CELL_MISSING`, `unread` 외 값에 `CELL_CHANGED`를 붙인다. 수집 순서의 튜플을 반환한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| F29-1 여러 차이 | 버전·두 지문·지적 근거가 변하고 칸이 사라짐 | 총 다섯 사유가 표 순서대로다. | 예상 튜플과 비교한다. |
| F29-2 질문 | 관련 지적의 근거가 바뀌며 닫힘 | `BINDING_CHANGED` 다음 `RELATED_CLOSED`다. | 질문 지문은 다른 고정 값으로 둔다. |
| F29-3 일치 | 변경 없음 | 빈 튜플이다. | 세 범위를 대조한다. |
