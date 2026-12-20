# spec_parser.review.triage._case 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.review.triage._case`
- 구현 위치: [../../../../../../../src/spec_parser/review/triage.py](../../../../../../../src/spec_parser/review/triage.py)
- 동작: 한 묶음의 지적과 원문 위치에 결정적인 식별자를 붙인다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출. 제너레이터가 아니다.

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md#범위전제실행-환경)의 Python 3.12 가상환경과 도구 버전을 적용한다.

## 참조 계약

- [../../../01-types/design.md](../../../01-types/design.md)의 정규 JSON과 SHA-256 계산 규칙
- [../../../01-types/04-issue/design.md](../../../01-types/04-issue/design.md)의 `Issue` 확인이 필요한 항목
- [../01-reviewcase/design.md](../01-reviewcase/design.md)의 `ReviewCase` 같은 대상에서 함께 읽을 지적과 원문 위치
- [../02-_evidenceindex/design.md](../02-_evidenceindex/design.md)의 `_EvidenceIndex` 원문 위치와 글자별 소유 대상 및 표 셀의 조회 자료
- [../05-_topic/design.md](../05-_topic/design.md)의 `_topic` 지적 코드와 미확정 필드를 검토 주제로 분류한다.

## 사용 조건과 보장

- 사용 전 조건: 현재 문서와 같은 색인으로 구한 한 묶음을 사용한다.
- 정상 완료 시 보장: 쪽·소유자·지적·코드·주제를 유일한 정렬 튜플로 갖는 새 ReviewCase를 반환한다.
- 실패 시 보장: 입력 계약 밖의 자료를 보정하지 않으며 내부 예외는 그대로 전달한다.
- 호출자 책임: 입력 계약을 지키고 결과와 입력의 내부 자료를 불변으로 취급한다.

## 호출 정의

```python
def _case(doc_id: str, owners: tuple[str, ...], issues: list[Issue], index: _EvidenceIndex) -> ReviewCase:
    ...
```

암묵적인 수신 객체와 기본값·가변 인자가 없다. 모든 인자는 위치 또는 이름으로 제공한다.

## 매개변수

### 필수 매개변수

- `doc_id`
  - 타입: `str`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 문서 식별자다.
- `owners`
  - 타입: `tuple[str, ...]`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 한 묶음에서 확정된 고유 소유 ID를 정렬한 결과다.
- `issues`
  - 타입: `list[Issue]`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 같은 묶음의 서로 다른 지적 한 개 이상이다. 소유자가 불확실하면 하나만 넣는다.
- `index`
  - 타입: `_EvidenceIndex`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 같은 문서와 지적들로 구성한 조회용 자료다.

## 반환값

- 정확한 타입: `ReviewCase`
- 쪽·소유자·지적·코드·주제를 유일한 정렬 튜플로 갖는 새 ReviewCase를 반환한다.
- 입력 계약 밖의 자료를 보정하지 않으며 내부 예외는 그대로 전달한다.

## 상태·외부 변화

입력의 내부 값까지 보존하고 지역 자료만 만든다. 파일·네트워크와 전역 상태에 영향을 주지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/design.md](../../../01-types/design.md) | 정규 JSON과 SHA-256 계산 규칙 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/04-issue/design.md](../../../01-types/04-issue/design.md) | `Issue` 확인이 필요한 항목 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../01-reviewcase/design.md](../01-reviewcase/design.md) | `ReviewCase` 같은 대상에서 함께 읽을 지적과 원문 위치 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../02-_evidenceindex/design.md](../02-_evidenceindex/design.md) | `_EvidenceIndex` 원문 위치와 글자별 소유 대상 및 표 셀의 조회 자료 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../05-_topic/design.md](../05-_topic/design.md) | `_topic` 지적 코드와 미확정 필드를 검토 주제로 분류한다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../05-_topic/design.md](../05-_topic/design.md) | 반환 및 실패 처리 대조 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. 모든 targets의 page와 ID에 대응하는 색인의 모든 쪽을 합친다. 확정된 owners의 모든 원문 쪽도 합친다. 삭제된 ID에서 위치를 추측하지 않는다.
2. 지적 ID를 정렬한다. 코드는 집합을 만들어 정렬한다. 각 지적에 _topic을 적용한 고유 주제도 정렬한다.
3. `[1, doc_id, owners, issue_ids]`를 공백 없는 정규 JSON의 UTF-8로 직렬화한다. SHA-256의 소문자 16진 문자열 앞에 `case:`를 붙인다. 이 키는 현재 문서 내용이나 사용자의 결정을 인증하지 않는다.
4. 묶음 ID, 정렬한 쪽, owners, 정렬한 지적 ID·코드·주제를 필드 순서로 반환한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| _case-01 1단계 부분 위치 | 남은 ID와 사라진 ID와 쪽 대상이 섞인 지적 | 소유자 비움, 확인 가능한 쪽 보존 | 쪽 합집합과 비교 |
| _case-02 2~3단계 결정성 | 같은 지적 두 개 순서를 교환, 별도 문서도 준비 | 같은 문서의 키 동일, 다른 doc_id의 키 구분 | 정규 JSON 해시를 별도로 계산해 대조 |
