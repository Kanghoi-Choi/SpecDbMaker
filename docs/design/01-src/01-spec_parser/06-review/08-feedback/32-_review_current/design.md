# spec_parser.review.feedback._review_current 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.review.feedback._review_current`
- 구현 위치: [../../../../../../../src/spec_parser/review/feedback.py](../../../../../../../src/spec_parser/review/feedback.py)
- 동작: 저장 버전 하나의 규격·원본을 먼저 비교하고 동일할 때만 검수 상태와 두 문서 지문을 계산한다.
- 호출 형태: 모듈의 일반 함수
- 실행 형태: 동기 호출

## 참조 계약

- [../design.md](../design.md)의 ‘현재 근거 판정표’의 확인 순서·상태·사유를 따른다.
- [../../../01-types/45-storedsnapshot/design.md](../../../01-types/45-storedsnapshot/design.md)의 저장 버전 식별자와 세대의 의미를 따른다.
- [../../../01-types/27-documentdata/design.md](../../../01-types/27-documentdata/design.md)의 규격·원본·표 요소와 지적을 포함한 문서 값을 읽는다.
- [../../../01-types/39-assessment/design.md](../../../01-types/39-assessment/design.md)의 열린 지적 ID와 근거 지문·문서 지문을 사용한다.
- [../04-currentevidence/design.md](../04-currentevidence/design.md)의 부분 조회와 전체 조회의 근거를 구분한다.
- [../01-publisheditem/design.md](../01-publisheditem/design.md)의 같은 판의 발행 규격과 원본 지문을 읽는다.
- [../../01-state/01-evaluate/design.md](../../01-state/01-evaluate/design.md)의 같은 스냅숏을 한 번 평가하고 실패 시 검수 오류 코드를 읽는다.
- [../17-_canonical/design.md](../17-_canonical/design.md)의 지적 포함 판독 문서의 정규 바이트를 얻는다.

## 사용 조건과 보장

- 사용 전 조건: 저장 계층이 원본 일치와 저장 버전 읽기를 마쳤다. 같은 판의 발행 정보가 일치한다.
- 정상 완료 시 보장: 조회한 버전을 유지하며 상태를 계산할 수 없으면 사유를 보존한다.
- 실패 시 보장: `ReviewError`만 조회 차단 코드로 변환한다. 다른 예외는 그대로 전달한다.
- 호출자 책임: 큰 검수 결과를 다음 판에 남기지 않는다. 실패 시 문서나 개별 항목의 차이를 추정하지 않는다.

## 호출 정의

```python
def _review_current(
    stored: StoredSnapshot,
    item: PublishedItem,
) -> tuple[CurrentEvidence, Assessment | None, tuple[str, ...]]:
```

암묵적인 수신 객체가 없다. 모든 인자는 위치 또는 이름으로 한 번씩 전달한다. 기본값과 가변 인자는 없다.

## 매개변수

### 필수 매개변수

| 이름 | 타입 | 전달 방식 | 의미 | 제약 |
| --- | --- | --- | --- | --- |
| `stored` | `StoredSnapshot` | 위치 또는 이름 | 조회한 단일 저장 버전 | 한 번의 `read_bundle`에서 얻은 반환값이다. |
| `item` | `PublishedItem` | 위치 또는 이름 | 같은 판의 대표 항목 | 해당 판에서 처음 조회할 행의 항목이다. |

## 반환값

`tuple[CurrentEvidence, Assessment | None, tuple[str, ...]]`을 반환한다. 판본 공통 근거, 검수 상태 또는 `None`, 차단 코드 튜플이다. 성공 시 사유는 비어 있다.

## 상태·외부 변화

조회한 `stored.snapshot`을 읽는다. 재개봉이나 승인·검수 기록 변경은 하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../design.md](../design.md) | ‘현재 근거 판정표’의 확인 순서·상태·사유를 따른다. | 공통 계약과 필요한 상수 확정 | 함수 구현 전 |
| [../../../01-types/45-storedsnapshot/design.md](../../../01-types/45-storedsnapshot/design.md) | 저장 버전 식별자와 세대의 의미를 따른다. | 값 계약과 선언 준비 | 함수 구현 전 |
| [../../../01-types/27-documentdata/design.md](../../../01-types/27-documentdata/design.md) | 규격·원본·표 요소와 지적을 포함한 문서 값을 읽는다. | 값 계약과 선언 준비 | 함수 구현 전 |
| [../../../01-types/39-assessment/design.md](../../../01-types/39-assessment/design.md) | 열린 지적 ID와 근거 지문·문서 지문을 사용한다. | 값 계약과 선언 준비 | 함수 구현 전 |
| [../04-currentevidence/design.md](../04-currentevidence/design.md) | 부분 조회와 전체 조회의 근거를 구분한다. | 값 계약과 선언 준비 | 함수 구현 전 |
| [../01-publisheditem/design.md](../01-publisheditem/design.md) | 같은 판의 발행 규격과 원본 지문을 읽는다. | 값 계약과 선언 준비 | 함수 구현 전 |
| [../../01-state/01-evaluate/design.md](../../01-state/01-evaluate/design.md) | 같은 스냅숏을 한 번 평가하고 실패 시 검수 오류 코드를 읽는다. | 호출 계약 확정, 연결할 때 해당 구현 검증 통과 | 호출부 구현 전, 연결 검증 전 |
| [../17-_canonical/design.md](../17-_canonical/design.md) | 지적 포함 판독 문서의 정규 바이트를 얻는다. | 호출 계약 확정, 연결할 때 해당 구현 검증 통과 | 호출부 구현 전, 연결 검증 전 |

## 상세 동작

1. 버전·세대와 읽은 문서의 규격·원본을 넣어 기초 근거를 만든다. 지적은 `unknown`, 두 문서 지문·개별 지문·칸은 `None`이다.
2. 규격 `kind, version` 쌍과 원본 `doc_id`를 각각 대조한다. 다른 값에 따라 `SPEC_MISMATCH, SOURCE_MISMATCH`를 순서대로 모은다. 하나라도 있으면 기초 근거와 상태 `None`, 사유들을 즉시 반환한다.
3. `evaluate(stored.snapshot)`을 한 번 호출한다. `ReviewError`면 기초 근거, 상태 `None`과 예외의 `code` 하나를 반환한다.
4. 성공하면 지적을 포함한 문서의 정규 바이트에서 SHA-256을 계산해 `parsed`로, 상태의 `document_hash`를 `doc`으로 한 사본을 만든다. 이 사본은 항목 대조 직전이므로 지적 상태는 아직 `unknown`이다. 사본과 상태, 빈 튜플을 반환한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| F32-1 불일치 | 서로 다른 규격과 PDF, 이름만 다른 규격 | 전자는 두 사유로 차단, 후자는 상태 계산을 호출한다. | 호출 횟수와 근거를 대조한다. |
| F32-2 계산 실패 | 고정 검수 예외 | 읽은 세대와 해당 오류만 남는다. | 한 번의 호출과 원본 불변을 확인한다. |
| F32-3 두 문서 지문 | 지적이 있는 소형 문서 | 전체·지적 제외 지문은 각각 독립 계산과 같다. | 독립 정규 직렬화와 비교한다. |
