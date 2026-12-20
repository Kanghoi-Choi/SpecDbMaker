# spec_parser.review.triage._index 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.review.triage._index`
- 구현 위치: [../../../../../../../src/spec_parser/review/triage.py](../../../../../../../src/spec_parser/review/triage.py)
- 동작: 섹션·요소·표 셀에서 원문 근거를 색인한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출. 제너레이터가 아니다.

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md#범위전제실행-환경)의 Python 3.12 가상환경과 도구 버전을 적용한다.

## 참조 계약

- [../../../01-types/27-documentdata/design.md](../../../01-types/27-documentdata/design.md)의 `DocumentData` 원문 대응을 가진 파싱 문서
- [../../../01-types/24-section/design.md](../../../01-types/24-section/design.md)의 `Section` 문서 섹션과 전체 경로
- [../../../01-types/25-element/design.md](../../../01-types/25-element/design.md)의 `Element` 파싱한 문단·그림·표 등 요소
- [../../../01-types/22-tablecontent/design.md](../../../01-types/22-tablecontent/design.md)의 `TableContent` 표의 의미 구조
- [../../../01-types/21-cell/design.md](../../../01-types/21-cell/design.md)의 `Cell` 병합·중첩을 표현하는 표 셀
- [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md)의 `Fragment` 출력과 연결하는 원문 조각
- [../../../01-types/04-issue/design.md](../../../01-types/04-issue/design.md)의 `Issue` 확인이 필요한 항목
- [../02-_evidenceindex/design.md](../02-_evidenceindex/design.md)의 `_EvidenceIndex` 원문 위치와 글자별 소유 대상 및 표 셀의 조회 자료

## 사용 조건과 보장

- 사용 전 조건: 한 문서의 구조와 지적 계약이 유효해야 한다.
- 정상 완료 시 보장: 섹션·요소의 원문 위치와 필요한 글자의 모든 소유자를 담은 새 색인을 반환한다.
- 실패 시 보장: 계약 밖의 입력을 복원하지 않는다. 생성 중 발생한 예외는 그대로 전달한다.
- 호출자 책임: 입력 계약을 지키고 결과와 입력의 내부 자료를 불변으로 취급한다.

## 호출 정의

```python
def _index(document: DocumentData, issues: tuple[Issue, ...]) -> _EvidenceIndex:
    ...
```

암묵적인 수신 객체와 기본값·가변 인자가 없다. 모든 인자는 위치 또는 이름으로 제공한다.

## 매개변수

### 필수 매개변수

- `document`
  - 타입: `DocumentData`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 검증된 문서와 그 원문 근거다.
- `issues`
  - 타입: `tuple[Issue, ...]`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 같은 문서에서 함께 조회할 지적이다.

## 반환값

- 정확한 타입: `_EvidenceIndex`
- 섹션·요소의 원문 위치와 필요한 글자의 모든 소유자를 담은 새 색인을 반환한다.
- 계약 밖의 입력을 복원하지 않는다. 생성 중 발생한 예외는 그대로 전달한다.

## 상태·외부 변화

입력의 내부 값까지 보존하고 지역 자료만 만든다. 파일·네트워크와 전역 상태에 영향을 주지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/27-documentdata/design.md](../../../01-types/27-documentdata/design.md) | `DocumentData` 원문 대응을 가진 파싱 문서 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/24-section/design.md](../../../01-types/24-section/design.md) | `Section` 문서 섹션과 전체 경로 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/25-element/design.md](../../../01-types/25-element/design.md) | `Element` 파싱한 문단·그림·표 등 요소 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/22-tablecontent/design.md](../../../01-types/22-tablecontent/design.md) | `TableContent` 표의 의미 구조 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/21-cell/design.md](../../../01-types/21-cell/design.md) | `Cell` 병합·중첩을 표현하는 표 셀 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md) | `Fragment` 출력과 연결하는 원문 조각 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/04-issue/design.md](../../../01-types/04-issue/design.md) | `Issue` 확인이 필요한 항목 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../02-_evidenceindex/design.md](../02-_evidenceindex/design.md) | `_EvidenceIndex` 원문 위치와 글자별 소유 대상 및 표 셀의 조회 자료 | 계약 확정·선언 준비 | 구현 착수 전 |

## 상세 동작

1. TEXT_ORIENTATION, CHAR_CLIPPED 지적에서 문자열인 evidence.char_id의 집합을 구한다. 그 밖의 JSON 값은 무시한다.
2. 섹션은 anchor 하나로 시작하고 요소는 fragments 전체로 시작한다. 문서 순서로 각 표의 셀 시작 좌표를 기록하고 셀의 모든 fragments를 해당 요소에 추가한다.
3. 대상별 빈 페이지 집합을 만든 뒤 각 조각의 페이지를 추가하고 (페이지, bbox)별 소유자 집합에 현재 ID를 넣는다. 1단계 집합이 비지 않은 경우에만 조각 글자와 교집합을 구해 (페이지, 글자 ID)별 소유자 집합에 넣는다.
4. 페이지·좌표·글자·셀 색인을 _EvidenceIndex로 반환한다. 빈 입력에서도 모든 필드를 만든다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| _index-01 1~3단계 표 | 캡션과 반복 셀 조각, 다른 표와 공유하는 글자 | 페이지는 합집합, 중복은 제거하며 공유 글자는 두 소유자 유지 | 필드와 원문 조각의 직접 대조 |
| _index-02 1단계 경계 | 배열인 char_id, 관심 밖의 글자 | 글자 색인에 수록하지 않음 | 키와 입력 불변 검사 |
| _index-03 2단계 셀 | 두 열에 걸친 셀 | 시작 좌표만 기록 | 셀 집합 대조 |
