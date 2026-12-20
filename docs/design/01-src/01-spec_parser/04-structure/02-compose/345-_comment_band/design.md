# spec_parser.structure.compose._comment_band 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose._comment_band`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: 한 쪽의 설명 문구와 배경 전체를 대조해 실제 본문 행과 표식을 확인한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출. 제너레이터가 아니다.

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md#범위전제실행-환경)의 Python 3.12 가상환경과 도구 버전을 적용한다.

## 참조 계약

- [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md)의 `LayoutPage` 한 페이지의 배치 분석 결과
- [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md)의 `Line` 배치 분석의 줄
- [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md)의 `Fragment` 출력과 연결하는 원문 조각
- [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md)의 `Char` PDF에서 직접 추출한 문자
- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)의 `Box` 가시 페이지 위치의 네 좌표
- [../14-_source_sequence/design.md](../14-_source_sequence/design.md)의 같은 쪽에서 실제 원문자 전체의 순번을 비교한다.
- [../342-_comment_stripes/design.md](../342-_comment_stripes/design.md)의 TCG 설명 시작·종료 줄 사이에 같은 폭의 인쇄 행 배경만 쌓여 있는지 확인한다.
- [../343-_comment_marker/design.md](../343-_comment_marker/design.md)의 설명의 시작과 종료 문구를 같은 계열의 기울임 또는 굵은 인쇄 표식으로 대조한다.
- [../344-_comment_row/design.md](../344-_comment_row/design.md)의 배경 한 행의 실제 설명 글자와 고정폭 코드를 원문 위치로 읽는다.

## 사용 조건과 보장

- 사용 전 조건: 대상 규격과 표 후보 추출 성공 여부는 호출자가 확인한다.
- 정상 완료 시 보장: 전체 설명 배경의 외곽과 표제 표시를 해제한 시작·종료 및 본문 행을 원래 순서로 돌려준다.
- 실패 시 보장: 근거가 불충분하면 None이다. 예상하지 않은 내부 예외는 전달한다.
- 호출자 책임: 입력 계약을 지키고 결과와 입력의 내부 자료를 불변으로 취급한다.

## 호출 정의

```python
def _comment_band(
    page: LayoutPage, first: Line, blocked: set[str],
) -> tuple[Box, tuple[Line, ...]] | None:
    ...
```

암묵적인 수신 객체와 기본값·가변 인자가 없다. 모든 인자는 위치 또는 이름으로 제공한다.

## 매개변수

### 필수 매개변수

- `page`
  - 타입: `LayoutPage`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 원래 배치 쪽
- `first`
  - 타입: `Line`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 설명 시작 후보 줄
- `blocked`
  - 타입: `set[str]`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 제목·여백처럼 앞서 할당한 글자 ID

## 반환값

- 정확한 타입: `tuple[Box, tuple[Line, ...]] | None`
- 전체 설명 배경의 외곽과 표제 표시를 해제한 시작·종료 및 본문 행을 원래 순서로 돌려준다.
- 근거가 불충분하면 None이다. 예상하지 않은 내부 예외는 전달한다.

## 상태·외부 변화

입력의 내부 값까지 보존하고 지역 자료만 만든다. 파일·네트워크와 전역 상태에 영향을 주지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md) | `LayoutPage` 한 페이지의 배치 분석 결과 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md) | `Line` 배치 분석의 줄 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md) | `Fragment` 출력과 연결하는 원문 조각 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md) | `Char` PDF에서 직접 추출한 문자 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md) | `Box` 가시 페이지 위치의 네 좌표 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../14-_source_sequence/design.md](../14-_source_sequence/design.md) | 같은 쪽에서 실제 원문자 전체의 순번을 비교한다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../14-_source_sequence/design.md](../14-_source_sequence/design.md) | 호출 결과와 보류 조건 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../342-_comment_stripes/design.md](../342-_comment_stripes/design.md) | TCG 설명 시작·종료 줄 사이에 같은 폭의 인쇄 행 배경만 쌓여 있는지 확인한다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../342-_comment_stripes/design.md](../342-_comment_stripes/design.md) | 모든 획과 물리 행 위치 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../343-_comment_marker/design.md](../343-_comment_marker/design.md) | 설명의 시작과 종료 문구를 같은 계열의 기울임 또는 굵은 인쇄 표식으로 대조한다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../343-_comment_marker/design.md](../343-_comment_marker/design.md) | 상하단 표식 짝과 서체 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../344-_comment_row/design.md](../344-_comment_row/design.md) | 배경 한 행의 실제 설명 글자와 고정폭 코드를 원문 위치로 읽는다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../344-_comment_row/design.md](../344-_comment_row/design.md) | 행 전체의 원문과 위치 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. 실패하지 않은 612×792pt 쪽의 첫 줄 후보가 배치에 존재하고 양끝 공백을 뺀 문구가 Begin Informative Comment 또는 Start of Informative Comment여야 한다. 이보다 아래에 있는 시작·끝 표식 중 첫 번째가 End Informative Comment 또는 End of Informative Comment여야 한다.
2. _comment_stripes로 확인한 각 행에 _comment_row를 순서대로 적용한다. 맨 앞과 맨 뒤 행에는 _comment_marker로 같은 문구 계열과 실제 서체도 확인한다. 첫 글자의 서체가 두 행에서 같아야 한다. 이 두 줄만 표제 표시를 거짓으로 바꾼다.
3. 전체가 대상 쪽의 실제 문자 번호이며 _source_sequence로 이어져야 한다. 처음과 마지막 줄의 ID는 원래 표식과 같아야 한다. 모든 조건을 확인한 후에만 외곽과 줄들을 함께 돌려준다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| _comment_band-01 body | 여러 행의 설명 표식과 코드 및 목록 | 단일 설명 영역과 모든 본문 행 | 실제 행과 배경제거 전후의 문자 ID 대조 |
| _comment_band-02 hold | 다른 쪽·중복 시작·끝 누락·읽는 순서 불일치·도형 간섭 | None | 표식·순서·다른 인쇄 영역과 한 문자 차이를 확인한다. |
