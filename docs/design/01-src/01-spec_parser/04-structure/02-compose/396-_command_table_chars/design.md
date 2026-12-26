# spec_parser.structure.compose._command_table_chars 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose._command_table_chars`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: 비트 표의 단독 표제와 머리·본문 줄을 원문에 대조해 표 안의 실제 문자만 인쇄 순서로 돌려준다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출. 제너레이터가 아니다.

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md#범위전제실행-환경)의 Python 3.12 가상환경과 도구 버전을 적용한다.

## 참조 계약

- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)의 `Box` 원문 좌표 네 개로 나타낸 영역
- [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md)의 `LayoutPage` 쪽의 배치와 원문 후보
- [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md)의 `Char` PDF에서 직접 읽은 문자와 배치
- [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md)의 `Line` 원문 문자와 줄의 배치
- [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md)의 `Fragment` 원문 조각과 문자 ID
- [../../../01-types/18-textmap/design.md](../../../01-types/18-textmap/design.md)의 `TextMap` 출력 문자와 원문의 대응
- [../../../01-types/07-imagebox/design.md](../../../01-types/07-imagebox/design.md)의 `ImageBox` 쪽에 있는 이미지의 범위
- [../14-_source_sequence/design.md](../14-_source_sequence/design.md)의 표제와 표 내용의 원문 순번 확인

## 사용 조건과 보장

- 사용 전 조건: 모든 원문 자료는 한 문서에서 읽은 가시 좌표와 식별자를 유지한다.
- 정상 완료 시 보장: 굵은 머리부터 본문 끝까지의 낱글자를 원문 번호 순으로 돌려준다.
- 실패 시 보장: 근거 부족이나 충돌, 실패한 쪽이면 빈 튜플이다. 예기치 않은 내부 예외는 호출자에게 전달한다.
- 호출자 책임: 표의 격자와 비트 범위, 표제 이름에 맞는 셀별 내용 및 후속 영역과의 충돌을 따로 확인한다.

## 호출 정의

```python
def _command_table_chars(
    page: LayoutPage, box: Box, name: str, excluded: set[str],
) -> tuple[Char, ...]:
    ...
```

모듈 함수이므로 암묵적인 수신 객체가 없다. 모든 인자는 선언 순서를 따르며 생략할 수 없다.

## 매개변수

### 필수 매개변수

- `page`
  - 타입: `LayoutPage`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 원래 줄과 이미지가 있는 해당 쪽
- `box`
  - 타입: `Box`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 표의 실제 바깥 경계
- `name`
  - 타입: `str`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: Figure 번호와 구분 기호·끝 공백을 제외한 비트 표의 전체 이름
- `excluded`
  - 타입: `set[str]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 다른 용도로 이미 배정된 글자 번호

## 반환값

- 정확한 타입: `tuple[Char, ...]`
- 굵은 머리부터 본문 끝까지의 낱글자를 원문 번호 순으로 돌려준다.
- 근거 부족이나 충돌, 실패한 쪽이면 빈 튜플이다.

## 상태·외부 변화

입력과 그 내부 자료를 변경하지 않는다. 파일이나 네트워크에 접근하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md) | `Box` 원문 좌표 네 개로 나타낸 영역 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md) | `LayoutPage` 쪽의 배치와 원문 후보 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md) | `Char` PDF에서 직접 읽은 문자와 배치 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md) | `Line` 원문 문자와 줄의 배치 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md) | `Fragment` 원문 조각과 문자 ID | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/18-textmap/design.md](../../../01-types/18-textmap/design.md) | `TextMap` 출력 문자와 원문의 대응 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/07-imagebox/design.md](../../../01-types/07-imagebox/design.md) | `ImageBox` 쪽에 있는 이미지의 범위 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../14-_source_sequence/design.md](../14-_source_sequence/design.md) | 표제와 표 내용의 원문 순번 확인 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../14-_source_sequence/design.md](../14-_source_sequence/design.md) | 표제와 표 내용의 원문 순번 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. 표 위 6~9포인트에 한 줄짜리 굵은 표제가 하나만 있어야 한다. 번호는 0으로 시작하지 않는 1~4자리이며 이름과 끝 공백까지 대조한다. 표제 높이부터 표 끝까지 다른 줄·그림이나 이미지가 없어야 한다. 표의 첫 줄은 굵은 Bits와 Description이며 한 줄 이상의 본문이 따른다.
2. 영역의 모든 줄은 수평이고 같은 쪽과 영역·문자 번호·내용을 가진 원문 조각 및 한 글자씩의 대응이 있어야 한다. 제외되지 않은 한 글자씩이 표 폭 안에서 왼쪽부터 순서대로 놓이는지 확인한다.
3. 표 안의 낱글자를 원문 번호의 길이와 사전순으로 정렬한다. [../14-_source_sequence/design.md](../14-_source_sequence/design.md)로 표제와 같은 쪽에서 번호가 바로 이어지는지 확인하고 표제 문자는 제외해 돌려준다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| command-table-native | 표제에 이어 머리·본문 두 열이 인쇄되고 화면의 줄 순서가 일부 교차 | 표제 다음의 원래 순서와 공백을 유지한다. | 행과 열의 위치, 원본 조각과 대응 번호를 대조한다. |
| command-table-stop | 추가 문구·그림·표제나 끊긴 번호·회전·겹친 문자·다른 쪽 조각 | 빈 튜플 | 표제와 본문에 서로 다른 충돌을 넣고 원문 불변도 확인한다. |
