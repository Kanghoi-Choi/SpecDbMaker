# spec_parser.review.triage.group_issues 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.review.triage.group_issues`
- 구현 위치: [../../../../../../../src/spec_parser/review/triage.py](../../../../../../../src/spec_parser/review/triage.py)
- 동작: 검증된 문서에서 선택한 지적을 빠짐없이 한 번씩 묶는다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출. 제너레이터가 아니다.

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md#범위전제실행-환경)의 Python 3.12 가상환경과 도구 버전을 적용한다.

## 참조 계약

- [../../../01-types/27-documentdata/design.md](../../../01-types/27-documentdata/design.md)의 `DocumentData` 원문 대응을 가진 파싱 문서
- [../../../01-types/04-issue/design.md](../../../01-types/04-issue/design.md)의 `Issue` 확인이 필요한 항목
- [../../../01-types/53-reviewerror/design.md](../../../01-types/53-reviewerror/design.md)의 `ReviewError` code·details로 전달하는 ReviewError 예외
- [../01-reviewcase/design.md](../01-reviewcase/design.md)의 `ReviewCase` 같은 대상에서 함께 읽을 지적과 원문 위치
- [../03-_index/design.md](../03-_index/design.md)의 `_index` 섹션·요소·표 셀에서 원문 근거를 색인한다.
- [../04-_owners/design.md](../04-_owners/design.md)의 `_owners` 한 지적의 모든 대상이 확정된 경우에만 소유 ID 집합을 구한다.
- [../06-_case/design.md](../06-_case/design.md)의 `_case` 한 묶음의 지적과 원문 위치에 결정적인 식별자를 붙인다.

## 사용 조건과 보장

- 사용 전 조건: 검증한 문서와 지적을 넘긴다. 닫힌 지적 제외 여부는 선택한 호출자에게 달려 있다.
- 정상 완료 시 보장: 선택한 지적의 ID를 정확히 한 번씩 담은 묶음을 반환한다. 입력 순서가 달라도 동일한 결과다.
- 실패 시 보장: ID 중복은 ReviewError의 INTEGRITY와 `{"path":"issues"}`로 거부한다. 내부 오류를 삼키지 않는다.
- 호출자 책임: 입력 계약을 지키고 결과와 입력의 내부 자료를 불변으로 취급한다.

## 호출 정의

```python
def group_issues(document: DocumentData, issues: tuple[Issue, ...]) -> tuple[ReviewCase, ...]:
    ...
```

암묵적인 수신 객체와 기본값·가변 인자가 없다. 모든 인자는 위치 또는 이름으로 제공한다.

## 매개변수

### 필수 매개변수

- `document`
  - 타입: `DocumentData`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 검증된 한 문서다.
- `issues`
  - 타입: `tuple[Issue, ...]`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 같은 문서의 지적 중 이번에 읽을 고유 ID의 부분집합이다.

## 반환값

- 정확한 타입: `tuple[ReviewCase, ...]`
- 선택한 지적의 ID를 정확히 한 번씩 담은 묶음을 반환한다. 입력 순서가 달라도 동일한 결과다.
- ID 중복은 ReviewError의 INTEGRITY와 `{"path":"issues"}`로 거부한다. 내부 오류를 삼키지 않는다.

## 상태·외부 변화

입력의 내부 값까지 보존하고 지역 자료만 만든다. 파일·네트워크와 전역 상태에 영향을 주지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/27-documentdata/design.md](../../../01-types/27-documentdata/design.md) | `DocumentData` 원문 대응을 가진 파싱 문서 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/04-issue/design.md](../../../01-types/04-issue/design.md) | `Issue` 확인이 필요한 항목 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/53-reviewerror/design.md](../../../01-types/53-reviewerror/design.md) | `ReviewError` code·details로 전달하는 ReviewError 예외 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../01-reviewcase/design.md](../01-reviewcase/design.md) | `ReviewCase` 같은 대상에서 함께 읽을 지적과 원문 위치 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../03-_index/design.md](../03-_index/design.md) | `_index` 섹션·요소·표 셀에서 원문 근거를 색인한다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../03-_index/design.md](../03-_index/design.md) | 반환 및 실패 처리 대조 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../04-_owners/design.md](../04-_owners/design.md) | `_owners` 한 지적의 모든 대상이 확정된 경우에만 소유 ID 집합을 구한다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../04-_owners/design.md](../04-_owners/design.md) | 반환 및 실패 처리 대조 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../06-_case/design.md](../06-_case/design.md) | `_case` 한 묶음의 지적과 원문 위치에 결정적인 식별자를 붙인다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../06-_case/design.md](../06-_case/design.md) | 반환 및 실패 처리 대조 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. 지적이 없으면 빈 튜플을 즉시 반환한다. 같은 ID가 두 번 이상이면 내용에 관계없이 무결성 오류로 중단한다.
2. _index에 문서와 지적을 전달한다. 지적마다 _owners로 구한 소유자 튜플이 비어 있지 않을 때는 (소유자 튜플, 빈 문자열)을, 비었을 때는 (빈 튜플, 지적 ID)를 키로 목록에 추가한다.
3. 키별로 _case에 문서 ID, 소유자 튜플, 수집한 목록과 색인을 전달한다. 페이지가 있는 묶음부터 pages의 사전순, 동률이면 묶음 ID순으로 정렬하여 튜플로 반환한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| group_issues-01 1단계 빈 입력·오류 | 지적 없음, 동일 ID 반복 | 각각 빈 튜플, INTEGRITY | 호출과 예외의 details 확인 |
| group_issues-02 2단계 전이 방지 | A 단독 둘, A+B 하나, B 하나, 같은 쪽의 모호한 지적 둘 | 묶음 5개에 모든 지적이 한 번씩 들어감 | 지적 순열별 같은 결과와 입력 불변 확인 |
| group_issues-03 3단계 순서 | 3쪽, 2·4쪽, 알 수 없음 | 2·4쪽, 3쪽, 알 수 없음 순서 | 필드와 정렬 키 대조 |
