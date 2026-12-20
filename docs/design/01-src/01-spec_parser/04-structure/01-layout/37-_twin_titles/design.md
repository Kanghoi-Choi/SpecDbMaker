# _twin_titles 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.layout._twin_titles`
- 구현 위치: [../../../../../../../src/spec_parser/structure/layout.py](../../../../../../../src/spec_parser/structure/layout.py)
- 동작: 직속 상위 제목을 사이에 둔 같은 이름의 두 하위 절과 각 북마크를 일대일로 대응시킨다.
- 호출 형태: 모듈 내부 일반 함수
- 실행 형태: 동기 일반 호출

## 범위·전제·실행 환경

[../design.md](../design.md)의 Python 3.12 가상환경을 사용한다.

## 참조 계약

- [../../../01-types/09-headinghint/design.md](../../../01-types/09-headinghint/design.md)의 북마크의 번호·표제·순서와 대상 쪽 계약을 따른다.
- [../../../01-types/10-page/design.md](../../../01-types/10-page/design.md)의 원문 쪽과 이미지·표 위치 계약을 따른다.
- [../../../01-types/11-sourcedocument/design.md](../../../01-types/11-sourcedocument/design.md)의 전체 북마크 목록 계약을 따른다.
- [../../../01-types/28-hint/design.md](../../../01-types/28-hint/design.md)의 제목 단서의 줄과 출처 계약을 따른다.
- [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md)의 번호와 원문 제목 줄의 인쇄 범위 계약을 따른다.
- [../79-_twin_alignment/design.md](../79-_twin_alignment/design.md)에 원래 상위 제목과 번호 위치 대조를 맡긴다.

## 사용 조건과 보장

- 사용 전 조건: 현재 쪽의 후보 중 하나의 연결 성분을 전달한다. 성분은 북마크 인덱스·줄 ID·outline 단서를 순서대로 갖는다.
- 정상 완료 시 보장: 양쪽 제목과 번호 위치에 들어갈 수 있는 이미지 및 중간 번호 제목이 일치할 때만 두 쌍을 반환한다.
- 실패 시 보장: 입력을 수정하지 않는다. 계약 위반 등 예기치 않은 예외는 호출자에게 전달한다.
- 호출자 책임: 빈 결과이면 기존 불확실 판정을 유지한다. 두 쌍이 있으면 다른 교차 연결만 거둔다.

## 호출 정의

```python
def _twin_titles(
    component: list[tuple[int, str, Hint]], page: Page, source: SourceDocument, hints: list[Hint],
    lines: tuple[Line, ...],
) -> set[tuple[int, str]]:
    ...
```

## 매개변수

### 필수 매개변수

- `component`
  - 타입: `list[tuple[int, str, Hint]]`
  - 전달 방식: 위치 또는 이름
  - 의미: 같은 제목으로 연결된 북마크와 본문 단서
  - 제약: 원본 문서와 줄, 단서에 실제 존재하는 대응이다.
- `page`
  - 타입: `Page`
  - 전달 방식: 위치 또는 이름
  - 의미: 판정 중인 본문 쪽
  - 제약: 표 판독이 실패하지 않은 원문 쪽이다.
- `source`
  - 타입: `SourceDocument`
  - 전달 방식: 위치 또는 이름
  - 의미: 원본 문서
  - 제약: 배치에 사용하는 전체 북마크 배열이 있다.
- `hints`
  - 타입: `list[Hint]`
  - 전달 방식: 위치 또는 이름
  - 의미: 현재 쪽의 제목 단서
  - 제약: 목차의 사후 대조 전 단계의 단서다.
- `lines`
  - 타입: `tuple[Line, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미: 같은 쪽에 남은 줄
  - 제약: 모든 방향의 줄이 원래 배치 순서로 있다.

## 반환값

`set[tuple[int, str]]`. 보존할 북마크 인덱스와 줄 ID의 두 쌍이다. 전체 근거가 없으면 빈 집합이다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/09-headinghint/design.md](../../../01-types/09-headinghint/design.md) | 북마크의 번호·표제·순서와 대상 쪽 | 계약·선언 | 구현 착수 전 |
| [../../../01-types/10-page/design.md](../../../01-types/10-page/design.md) | 원문 쪽과 이미지·표 위치 | 계약·선언 | 구현 착수 전 |
| [../../../01-types/11-sourcedocument/design.md](../../../01-types/11-sourcedocument/design.md) | 전체 북마크 목록 | 계약·선언 | 구현 착수 전 |
| [../../../01-types/28-hint/design.md](../../../01-types/28-hint/design.md) | 제목 단서의 줄과 출처 | 계약·선언 | 구현 착수 전 |
| [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md) | 번호와 원문 제목 줄의 인쇄 범위 | 계약·선언 | 구현 착수 전 |
| [../36-_chapter_boundary/design.md](../36-_chapter_boundary/design.md) | 두 제목의 직속 상위 번호와 인쇄된 경계 대조 | 계약·선언 | 호출부 작성 전 |
| [../36-_chapter_boundary/design.md](../36-_chapter_boundary/design.md) | 두 제목의 직속 상위 번호와 인쇄된 경계 대조 | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |
| [../../08-headings/01-number_image/design.md](../../08-headings/01-number_image/design.md) | 제목 직전의 이미지와 번호·정렬의 일치 여부 확인 | 계약·선언 | 호출부 작성 전 |
| [../../08-headings/01-number_image/design.md](../../08-headings/01-number_image/design.md) | 제목 직전의 이미지와 번호·정렬의 일치 여부 확인 | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |
| [../79-_twin_alignment/design.md](../79-_twin_alignment/design.md) | 동명 절 두 개와 사이에 놓인 상위 절의 번호 위치가 같은 여백을 따르는지 확인한다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../79-_twin_alignment/design.md](../79-_twin_alignment/design.md) | 두 하위 절의 번호 왼쪽 정렬과 상위 번호의 관계 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. 실패하지 않은 쪽이며 두 북마크와 두 줄이 각각 서로 연결되어 네 쌍이 있다. 서로 다른 줄 ID 두 개에 해당하는 실제 두 줄을 전체 줄에서 배치 순서대로 얻는다. 원문 북마크는 인덱스 오름차순으로 취한다.
2. 두 북마크, 쪽, 원문, 단서 및 줄로 _chapter_boundary를 호출한다. 가운데 제목과 양쪽 북마크 번호가 있어야 한다.
3. 두 인쇄 줄이 표시 문자열 전체로 같고 양끝 공백을 뺀 값이 첫 북마크 제목과 같아야 한다. 앞 제목, 가운데 제목, 뒤 제목 순으로 세로 범위가 닿지 않고 배치되어야 한다. 성분의 단서 이외에 가운데 제목이 아닌 다른 단서 줄의 위쪽이 앞뒤 제목의 위쪽 범위 양끝 포함 안에 있으면 보류한다. 두 하위 절 번호 중 하나가 성분 밖의 다른 단서에 있어도 보류한다.
4. 인쇄 줄과 같은 순서의 북마크 번호, 해당 쪽의 이미지·표·선 및 전체 줄로 number_image를 각각 호출한다. 두 이미지 모두 있고 ID가 달라야 한다. 인쇄 줄의 첫 글꼴이 같고 크기 차이가 0.1포인트 이내여야 한다. 크기 차이 및 다음 단계의 위치 차이에는 1e-9포인트의 실수 오차를 허용한다.
5. 두 하위 절 이미지의 왼쪽은 [../79-_twin_alignment/design.md](../79-_twin_alignment/design.md)에 중간 제목, 뒤 책갈피, 쪽과 전체 줄, 하위 절의 두 이미지를 주어 확인한다. 두 하위 제목의 오른쪽 차이는 0.5포인트 이내여야 한다. 모두 맞으면 앞 북마크와 앞 줄, 뒤 북마크와 뒤 줄을 각각 연결한다. 하나라도 부족하면 빈 집합이다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| twin-order | 같은 쪽에 같은 이름·다른 번호의 두 하위 절과 네 교차 연결 | 앞뒤 하나씩만 유지 | Base 171·289쪽의 제목·번호 이미지·부모·앞뒤 문단 ID를 확인한다. |
| twin-stop | 세 번째 줄·이미지, 첫 이미지 재사용, 무관한 중간 단서, 위치·글꼴·이름 불일치 | 빈 집합 | 입력 순서와 간섭 영역을 바꿔 모호한 경우가 유지되는지 본다. |
| twin-deep | 네 단계 명령 완료 절과 여섯 단계 개요 절 | 각 번호와 원래 줄 두 쌍만 허용 | 상위 번호가 이미지이거나 앞 상위 절이 현재 쪽에 있는 원본과 조건을 하나씩 뺀 반례를 대조한다. |
