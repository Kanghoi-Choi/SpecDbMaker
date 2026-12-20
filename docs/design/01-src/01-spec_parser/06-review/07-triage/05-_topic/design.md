# spec_parser.review.triage._topic 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.review.triage._topic`
- 구현 위치: [../../../../../../../src/spec_parser/review/triage.py](../../../../../../../src/spec_parser/review/triage.py)
- 동작: 지적 코드와 미확정 필드를 검토 주제로 분류한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출. 제너레이터가 아니다.
- 분해 검토: 지적 코드와 미확정 필드가 한 주제를 정하는 단일 대응표다. 40줄을 넘지만, 같은 판정에서 누락·중복을 대조할 수 있도록 한 곳에서 모든 분기와 기본값을 유지한다.

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md#범위전제실행-환경)의 Python 3.12 가상환경과 도구 버전을 적용한다.

## 참조 계약

- [../../../01-types/04-issue/design.md](../../../01-types/04-issue/design.md)의 `Issue` 확인이 필요한 항목

## 사용 조건과 보장

- 사용 전 조건: 지적에 코드와 JSON 근거가 있다.
- 정상 완료 시 보장: 검토 화면의 필터에 사용할 주제 하나를 반환한다. 현재 구조가 여전히 미확정인지 판정하지 않는다.
- 실패 시 보장: 입력 계약 밖의 자료를 보정하지 않으며 내부 예외는 그대로 전달한다.
- 호출자 책임: 입력 계약을 지키고 결과와 입력의 내부 자료를 불변으로 취급한다.

## 호출 정의

```python
def _topic(issue: Issue) -> str:
    ...
```

암묵적인 수신 객체와 기본값·가변 인자가 없다. 모든 인자는 위치 또는 이름으로 제공한다.

## 매개변수

### 필수 매개변수

- `issue`
  - 타입: `Issue`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 검토할 지적 하나다.

## 반환값

- 정확한 타입: `str`
- 검토 화면의 필터에 사용할 주제 하나를 반환한다. 현재 구조가 여전히 미확정인지 판정하지 않는다.
- 입력 계약 밖의 자료를 보정하지 않으며 내부 예외는 그대로 전달한다.

## 상태·외부 변화

입력의 내부 값까지 보존하고 지역 자료만 만든다. 파일·네트워크와 전역 상태에 영향을 주지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/04-issue/design.md](../../../01-types/04-issue/design.md) | `Issue` 확인이 필요한 항목 | 계약 확정·선언 준비 | 구현 착수 전 |

## 상세 동작

1. 코드가 UNRESOLVED_STRUCTURE이면 evidence.field를 다음 대응과 순서대로 비교한다. `page.failed`는 쪽 추출 실패, `section.uncertain`는 섹션 미확정, `element.uncertain`는 요소 미확정, `element.ownership`는 소속 미확정, `cell.value_state`는 셀 미판독. 나머지는 `구조 미확정`을 반환한다.
2. 다른 코드는 아래 표의 첫 일치 주제를 반환한다. 일치하지 않으면 `기타`를 반환한다.

| 주제 | 코드 |
| --- | --- |
| 표 머리글 | TABLE_HEADER_CONFIRM |
| 표 구조 | TABLE_GRID, TABLE_OVERLAP, NESTED_TABLE, TABLE_LAYOUT_CONFIRM, CELL_TEXT_ORIENTATION, TABLE_CANDIDATE_FAILED |
| 표·문단 연결 | PARAGRAPH_CONTINUATION, CONTINUATION_CONFIRM, TABLE_CONTINUATION, TABLE_ROW_CONTINUATION |
| 캡션 | CAPTION_AMBIGUOUS, CAPTION_MISSING, CAPTION_UNBOUND, CAPTION_VARIANT |
| 종류·영역 | ELEMENT_KIND_CONFIRM, FIGURE_REGION, TYPE_CONFIRM |
| 섹션 | HEADING_AMBIGUOUS, HEADING_UNLOCATED, SECTION_OWNERSHIP, SECTION_PARENT, HEADING_CONFLICT, OUTLINE_TARGET, OUTLINE_READ |
| 문자·배치 | CHAR_CLIPPED, TEXT_ORIENTATION, COLUMN_LAYOUT, MARGIN_NUMBER_AMBIGUOUS, ZERO_AREA_CHAR, CONTENT_OVERLAP, PAGE_LABEL_AMBIGUOUS |
| 각주 | FOOTNOTE_LINK |
| 그림 저장 | ASSET_FAILED |
| 검수 지적 | AI_FINDING |
| 쪽 추출 실패 | SOURCE_PAGE |
| 원문 참조 | REFERENCE_EXPANDED |

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| _topic-01 1단계 필드 | cell.value_state 및 page.failed | 셀 미판독 및 쪽 추출 실패 | 지적별 반환 대조 |
| _topic-02 1단계 미상 | field에 배열 | 구조 미확정 | 기본값 확인 |
| _topic-03 2단계 코드 | 표의 모든 코드와 미상 코드 | 지정한 주제와 기타 | 전수 대응표 비교 |
