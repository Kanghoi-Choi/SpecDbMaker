# _image_table_title 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.layout._image_table_title`
- 구현 위치: [../../../../../../../src/spec_parser/structure/layout.py](../../../../../../../src/spec_parser/structure/layout.py)
- 동작: 이미지 형태의 절 번호 옆 제목과 표의 첫 행에 반복된 같은 문구를 구분한다.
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
- [../../../01-types/08-tablecandidate/design.md](../../../01-types/08-tablecandidate/design.md)의 격자 칸의 윗변과 범위 계약을 따른다.

## 사용 조건과 보장

- 사용 전 조건: 현재 쪽의 후보 중 하나의 연결 성분을 전달한다. 성분은 북마크 인덱스·줄 ID·outline 단서를 순서대로 갖는다.
- 정상 완료 시 보장: 앞 제목의 번호 이미지 위치와 그 아래 하나의 표 머리글에 이름이 들어간 위치를 확인하면 첫 제목 ID만 남긴다.
- 실패 시 보장: 입력을 수정하지 않는다. 계약 위반 등 예기치 않은 예외는 호출자에게 전달한다.
- 호출자 책임: 실제 표 칸 내 포함 여부를 _embedded_title로 재확인한 경우에만 해당 표 머리글의 북마크 연결을 거둔다.

## 호출 정의

```python
def _image_table_title(
    component: list[tuple[int, str, Hint]], page: Page, source: SourceDocument, hints: list[Hint],
    lines: tuple[Line, ...], *, fused: bool = False,
) -> set[str]:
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

### 선택 매개변수

| 이름 | 타입 | 전달 방식 | 기본값 | 의미·제약 |
| --- | --- | --- | --- | --- |
| `fused` | `bool` | 이름만 | `False` | NVM Command 1.0a의 11쪽에서 원래 2.1.3 번호와 표 머리글의 다른 정렬도 대조한다. |

## 반환값

`set[str]`. 본문 제목 ID 하나이며 조건이 부족하면 빈 집합이다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/09-headinghint/design.md](../../../01-types/09-headinghint/design.md) | 북마크의 번호·표제·순서와 대상 쪽 | 계약·선언 | 구현 착수 전 |
| [../../../01-types/10-page/design.md](../../../01-types/10-page/design.md) | 원문 쪽과 이미지·표 위치 | 계약·선언 | 구현 착수 전 |
| [../../../01-types/11-sourcedocument/design.md](../../../01-types/11-sourcedocument/design.md) | 전체 북마크 목록 | 계약·선언 | 구현 착수 전 |
| [../../../01-types/28-hint/design.md](../../../01-types/28-hint/design.md) | 제목 단서의 줄과 출처 | 계약·선언 | 구현 착수 전 |
| [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md) | 번호와 원문 제목 줄의 인쇄 범위 | 계약·선언 | 구현 착수 전 |
| [../../../01-types/08-tablecandidate/design.md](../../../01-types/08-tablecandidate/design.md) | 격자 칸의 윗변과 범위 | 계약·선언 | 구현 착수 전 |
| [../../08-headings/01-number_image/design.md](../../08-headings/01-number_image/design.md) | 제목 직전의 이미지와 번호·정렬의 일치 여부 확인 | 계약·선언 | 호출부 작성 전 |
| [../../08-headings/01-number_image/design.md](../../08-headings/01-number_image/design.md) | 제목 직전의 이미지와 번호·정렬의 일치 여부 확인 | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |
| [../86-_fused_header/design.md](../86-_fused_header/design.md) | 원래 2.1.3절 제목과 같은 문구의 머리칸 | 계약·선언 | 호출부 작성 전 |
| [../86-_fused_header/design.md](../86-_fused_header/design.md) | 원래 2.1.3절 제목과 같은 문구의 머리칸 | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |

## 상세 동작

1. 실패하지 않은 쪽에서 연결 성분이 북마크 하나와 원문 줄 두 개의 두 쌍이어야 한다. 배치 순서에 따라 앞뒤 줄을 정한다. 해당 북마크는 이 쪽에 있고 번호와 양끝 공백을 뺀 제목이 있어야 한다. 문서에서 해당 번호는 한 번뿐이고 이 쪽에서 outline 이외 출처의 같은 번호 단서가 없어야 한다.
2. 두 줄과 제목이 양끝 공백을 제외하고 같아야 한다. 앞 줄의 아래쪽이 뒤 줄의 위쪽보다 위이고 뒤 줄은 굵으며 크기가 양수이고 앞 줄보다 작아야 한다.
3. 첫 줄과 북마크 번호, 이 쪽의 이미지·표·선과 남은 전체 줄로 number_image를 호출해 이미지 하나를 찾는다. 일치하지 않으면 fused가 참이고 북마크 번호가 2.1.3인 경우에 한해 [../86-_fused_header/design.md](../86-_fused_header/design.md)에서 실제 번호 그림과 두 제목의 인쇄가 같은지 확인한다. 두 방법 모두 확인되지 않으면 빈 집합이다.
4. 뒤 줄이 위·아래·왼쪽·오른쪽 모두 안쪽에 놓인 표가 정확히 하나여야 한다. 표 위쪽은 첫 줄 아래보다 아래에 있고 모든 칸이 있어야 한다. 칸의 양 끝 가로·세로 좌표를 따로 모은다. 두 열·두 행 이상인 직사각형 격자로, 표 전체의 네 변과 최외곽이 같아야 한다. 모든 이웃 좌표 구간의 조합마다 정확히 한 칸이 있어야 한다. 누락·중복·겹침·병합은 허용하지 않는다.
5. 뒤 줄의 아랫변이 둘째 행의 윗변보다 위에 있고 양쪽 끝이 같은 열 경계 안쪽에 있어야 한다. 모두 맞으면 앞 줄의 ID 집합, 아니면 빈 집합이다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| image-header | 번호 이미지가 붙은 제목이 표의 한 칸에 반복 | 앞 제목 ID 하나 | NVM Command 11쪽에서 Fused Operation이 첫 행 한 칸에 놓였는지 확인한다. |
| image-header-stop | 표 밖·다중 표·아래 행·누락·중복·겹침·빈 행·같은 크기의 글자, 번호 이미지 없음 | 빈 집합 | 표와 이미지의 위치·간격·크기 및 6칸의 좌표와 개수를 바꿔 대조한다. |
| image-fused | 1.0a의 번호 이미지와 그림 3의 머리행 | 첫 제목만 선택 | 첫 줄 앞의 공백과 표 안 문구의 다른 위치, 같은 글자의 다른 판 및 기본 호출을 확인한다. |
