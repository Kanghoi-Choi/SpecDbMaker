# spec_parser.review.feedback._index_publications 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.review.feedback._index_publications`
- 구현 위치: [../../../../../../../src/spec_parser/review/feedback.py](../../../../../../../src/spec_parser/review/feedback.py)
- 동작: 출발 목록을 검증하고 조회 가능한 목록별로 항목과 모든 화면 지문을 색인한다.
- 호출 형태: 모듈의 일반 함수
- 실행 형태: 동기 호출

## 참조 계약

- [../design.md](../design.md)의 ‘목록 식별과 포함 관계’와 출발 목록 판정을 따른다.
- [../02-publishedlist/design.md](../02-publishedlist/design.md)의 입력 순서와 목록별 출처를 읽는다.
- [../13-_origin/design.md](../13-_origin/design.md)의 조회용 사전을 구성한다.
- [../30-_publication_conflicts/design.md](../30-_publication_conflicts/design.md)의 서로 다른 판본·항목 값에 연루된 키를 얻는다.
- [../18-_is_digest/design.md](../18-_is_digest/design.md)의 화면 지문 형식을 확인한다.
- [../19-_valid_item/design.md](../19-_valid_item/design.md)의 개별 항목의 값과 제약을 확인한다.
- [../21-_valid_bundle/design.md](../21-_valid_bundle/design.md)의 목록 식별자를 대조한다.

## 사용 조건과 보장

- 사용 전 조건: 공통 발행 기준과 원본·화면을 확인한 제공자가 정해진 자료형으로 목록을 전달한다.
- 정상 완료 시 보장: 신뢰할 수 있는 키만 조회할 수 있다. 같은 빈 목록의 여러 화면은 지문을 합친다.
- 실패 시 보장: 계약에 없는 예외는 그대로 전달한다. 입력과 외부 자료를 변경하지 않는다.
- 호출자 책임: 조회할 수 없는 키의 파일은 `PUBLICATION`으로 제외한다.

## 호출 정의

```python
def _index_publications(publications: tuple[PublishedList, ...]) -> dict[tuple[str, str], _Origin]:
```

암묵적인 수신 객체가 없다. 모든 인자는 위치 또는 이름으로 한 번씩 전달한다. 기본값과 가변 인자는 없다.

## 매개변수

### 필수 매개변수

| 이름 | 타입 | 전달 방식 | 의미 | 제약 |
| --- | --- | --- | --- | --- |
| `publications` | `tuple[PublishedList, ...]` | 위치 또는 이름 | 호출자가 제공한 발행 목록 전체 | 한 발행 기준만 포함한다. 순서와 중복·빈 튜플을 허용한다. |

## 반환값

`dict[tuple[str, str], _Origin]`을 반환한다. 목록 키마다 순서 있는 항목과 중복을 제거한 지문 튜플이 하나씩 있다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../design.md](../design.md) | ‘목록 식별과 포함 관계’와 출발 목록 판정을 따른다. | 공통 계약과 필요한 상수 확정 | 함수 구현 전 |
| [../02-publishedlist/design.md](../02-publishedlist/design.md) | 입력 순서와 목록별 출처를 읽는다. | 값 계약과 선언 준비 | 함수 구현 전 |
| [../13-_origin/design.md](../13-_origin/design.md) | 조회용 사전을 구성한다. | 값 계약과 선언 준비 | 함수 구현 전 |
| [../30-_publication_conflicts/design.md](../30-_publication_conflicts/design.md) | 서로 다른 판본·항목 값에 연루된 키를 얻는다. | 호출 계약 확정, 연결할 때 해당 구현 검증 통과 | 호출부 구현 전, 연결 검증 전 |
| [../18-_is_digest/design.md](../18-_is_digest/design.md) | 화면 지문 형식을 확인한다. | 호출 계약 확정, 연결할 때 해당 구현 검증 통과 | 호출부 구현 전, 연결 검증 전 |
| [../19-_valid_item/design.md](../19-_valid_item/design.md) | 개별 항목의 값과 제약을 확인한다. | 호출 계약 확정, 연결할 때 해당 구현 검증 통과 | 호출부 구현 전, 연결 검증 전 |
| [../21-_valid_bundle/design.md](../21-_valid_bundle/design.md) | 목록 식별자를 대조한다. | 호출 계약 확정, 연결할 때 해당 구현 검증 통과 | 호출부 구현 전, 연결 검증 전 |

## 상세 동작

1. 모순을 찾는 함수로 전체 입력을 전달하고 최초 제외 키 집합을 얻는다. 키별 항목 사전과 화면 지문 집합을 준비한다.
2. 각 목록을 입력 순서대로 읽는다. 이미 제외된 키는 건너뛴다. 범위·화면 지문·모든 항목의 형태·목록 계산식을 순서대로 확인하고 하나라도 실패하면 해당 키를 제외한다.
3. `(slug, id)`를 키로 발행 순서의 항목 사전을 만든다. 원본보다 사전이 짧거나 같은 목록 키의 첫 화면과 항목 키 순서가 다르면 키를 제외한다. 같은 키의 항목 값 일치 여부는 첫 단계에서 확인했다.
4. 통과한 목록은 첫 사전을 유지하고 화면 지문을 집합에 추가한다. 순회가 끝나면 최종 제외 키를 뺀 각 사전과 오름차순 화면 지문 튜플로 `_Origin`을 만들어 반환한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| F08-1 중복 | 한 화면에서 같은 행이 두 번 나타남 | 해당 키를 넣지 않는다. | 화면 지문과 목록 식을 올바르게 두고 검사한다. |
| F08-2 빈 화면 | 같은 빈 목록으로 확인된 지문 4개 | 한 키에 지문 네 개가 오름차순으로 있다. | 역순·중복 목록을 함께 전달한다. |
| F08-3 후속 모순 | 첫 화면 정상, 같은 목록의 마지막 화면만 문제 | 처음에 포함한 키도 반환하지 않는다. | 해당 파일의 `PUBLICATION`까지 대조한다. |
