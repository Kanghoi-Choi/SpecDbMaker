# _plain_table_title 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.layout._plain_table_title`
- 구현 위치: [../../../../../../../src/spec_parser/structure/layout.py](../../../../../../../src/spec_parser/structure/layout.py)
- 동작: 반복된 보통체 번호 제목과 그 위의 표에만 놓인 이름을 구별한다.
- 호출 형태: 모듈 내부 일반 함수
- 실행 형태: 동기 일반 호출

## 범위·전제·실행 환경

[../design.md](../design.md)의 Python 3.12 가상환경을 사용한다.

## 참조 계약

- [../../../01-types/11-sourcedocument/design.md](../../../01-types/11-sourcedocument/design.md)의 문서 전체 북마크 계약을 따른다.
- [../../../01-types/28-hint/design.md](../../../01-types/28-hint/design.md)의 번호와 제목 근거 계약을 따른다.
- [../../../01-types/10-page/design.md](../../../01-types/10-page/design.md)의 원문 표·이미지·선과 물리 페이지 번호 계약을 따른다.
- [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md)의 원문 줄의 순서와 문자 계약을 따른다.
- [../../../01-types/08-tablecandidate/design.md](../../../01-types/08-tablecandidate/design.md)의 원래 표 후보와 칸 배치 계약을 따른다.

## 사용 조건과 보장

- 사용 전 조건: 인쇄된 굵은 제목을 따로 확정하지 못한 북마크 연결 성분이다.
- 정상 완료 시 보장: 모든 동명 줄이 해당 표에 놓이고 보통체 번호 제목 자체가 확실하면 그 제목 줄의 ID만 반환한다.
- 실패 시 보장: 입력을 수정하지 않는다. 계약 위반 등 예기치 않은 예외는 호출자에게 전달한다.
- 호출자 책임: 표 안의 줄이 실제로 셀 내용인지 모두 추가 검사한다. 이 결과로 독립적인 body 단서를 만들지 않는다.

## 호출 정의

```python
def _plain_table_title(
    component: list[tuple[int, str, Hint]], source: SourceDocument, hints: list[Hint],
    page: Page, lines: tuple[Line, ...],
) -> set[str]:
    ...
```

## 매개변수

### 필수 매개변수

- `component`
  - 타입: `list[tuple[int, str, Hint]]`
  - 전달 방식: 위치 또는 이름
  - 의미: 북마크 인덱스와 줄 ID 및 대응 단서의 목록
  - 제약: 한 쪽에서 직접 또는 간접적으로 이어진 완전한 연결 성분이다.
- `source`
  - 타입: `SourceDocument`
  - 전달 방식: 위치 또는 이름
  - 의미: 북마크가 포함된 원문
  - 제약: 현재 쪽을 제공한 문서와 동일하다.
- `hints`
  - 타입: `list[Hint]`
  - 전달 방식: 위치 또는 이름
  - 의미: 현재 쪽 제목 단서
  - 제약: 현재 성분의 단서와 모든 body 단서를 포함한다.
- `page`
  - 타입: `Page`
  - 전달 방식: 위치 또는 이름
  - 의미: 원문 페이지
  - 제약: 후보와 같은 쪽이며 판독한 원문 글자·표·이미지와 선을 보존한다.
- `lines`
  - 타입: `tuple[Line, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미: 현재 쪽 수평 줄
  - 제약: 제목과 표 본문을 모두 포함한 원래 입력이다.

## 반환값

`set[str]`. 확인한 제목 한 개의 줄 ID 집합 또는 판단할 수 없으면 빈 집합이다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/11-sourcedocument/design.md](../../../01-types/11-sourcedocument/design.md) | 문서 전체 북마크 | 계약·선언 | 구현 착수 전 |
| [../../../01-types/28-hint/design.md](../../../01-types/28-hint/design.md) | 번호와 제목 근거 | 계약·선언 | 구현 착수 전 |
| [../../../01-types/10-page/design.md](../../../01-types/10-page/design.md) | 원문 표·이미지·선과 물리 페이지 번호 | 계약·선언 | 구현 착수 전 |
| [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md) | 원문 줄의 순서와 문자 | 계약·선언 | 구현 착수 전 |
| [../../../01-types/08-tablecandidate/design.md](../../../01-types/08-tablecandidate/design.md) | 원래 표 후보와 칸 배치 | 계약·선언 | 구현 착수 전 |
| [../31-_plain_title_family/design.md](../31-_plain_title_family/design.md) | 보통체 제목의 반복 서식 확인 | 계약·선언 | 호출부 작성 전 |
| [../31-_plain_title_family/design.md](../31-_plain_title_family/design.md) | 보통체 제목의 반복 서식 확인 | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |

## 상세 동작

1. 성분에 북마크 인덱스가 하나이고 각 줄이 정확히 한 번씩 나오며 두 줄 이상이어야 한다.
2. 대상 북마크는 현재 쪽을 가리키고 그 번호의 북마크가 문서에 하나뿐이어야 한다. 해당 번호의 body 단서가 이미 있으면 보류한다.
3. 북마크, 원문, 현재 쪽, 수평 줄과 단서 배열로 _plain_title_family를 호출한다. 반환한 줄이 성분의 후보 안에 있어야 한다. 이 줄을 제외한 나머지 후보를 수평 줄 순으로 모은다. 개수는 원래 성분의 줄 수보다 정확히 하나 적어야 한다.
4. 나머지 각 줄은 양끝 공백을 제외한 입력 문자열이 북마크 제목의 양끝 공백을 제거한 값과 일치해야 한다. 아래 끝이 번호 제목 위 좌표보다 높고 쪽에 그 줄 전체를 경계까지 포함해 감싸는 표가 있어야 한다. 모두 통과하면 번호 제목 하나의 줄 ID 집합을 반환한다. 어느 단계에서든 실패하면 빈 집합이다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| plain-table | 한 쪽에 표의 이름과 같은 문자열의 보통체 번호 제목 | 제목 하나의 ID | Core 44~45쪽 Reserved·Kind·Length·Credit의 표 위치와 제목 순서를 확인한다. |
| plain-table-stop | 단일 줄, 제목 아래 표, 표 밖 이름, 추가 본문 또는 중복 번호 | 빈 집합 | 문구 종류와 쪽 내부 표 위치를 바꿔 전체 보류를 확인한다. |
