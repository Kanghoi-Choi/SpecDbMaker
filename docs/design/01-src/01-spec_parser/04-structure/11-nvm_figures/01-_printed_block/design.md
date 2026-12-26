# spec_parser.structure.nvm_figures._printed_block 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.nvm_figures._printed_block`
- 구현 위치: [../../../../../../../src/spec_parser/structure/nvm_figures.py](../../../../../../../src/spec_parser/structure/nvm_figures.py)
- 동작: 그림의 인쇄 묶음에서 각 줄과 원래 문자의 대응, 쪽과 연속된 번호를 대조한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출. 제너레이터가 아니다.

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md#범위전제실행-환경)의 Python 3.12 가상환경과 도구 버전을 적용한다.

## 참조 계약

- [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md)의 `LayoutPage` 쪽의 배치와 원문 후보
- [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md)의 `Line` 원문 문자와 줄의 배치
- [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md)의 `Char` PDF에서 직접 읽은 문자와 배치
- [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md)의 `Fragment` 원문 조각과 문자 ID
- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)의 `Box` 원문 좌표 네 개로 나타낸 영역
- [../../../01-types/18-textmap/design.md](../../../01-types/18-textmap/design.md)의 `TextMap` 출력 문자와 원문의 대응

## 사용 조건과 보장

- 사용 전 조건: 모든 원문 자료는 한 문서에서 읽은 가시 좌표와 식별자를 유지한다.
- 정상 완료 시 보장: 지정한 모든 조건을 만족할 때에만 참이다.
- 실패 시 보장: 근거가 모자라거나 충돌하면 거짓이다. 예기치 않은 내부 예외는 호출자에게 전달한다.
- 호출자 책임: 입력 자료를 보존하고 보류 시 기존 후보를 사용한다.

## 호출 정의

```python
def _printed_block(page: LayoutPage, lines: tuple[Line, ...], excluded: set[str]) -> bool:
    ...
```

모듈 함수이므로 암묵적인 수신 객체가 없다. 모든 인자는 선언 순서를 따르며 생략할 수 없다.

## 매개변수

### 필수 매개변수

- `page`
  - 타입: `LayoutPage`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 도해를 찾을 현재 쪽의 배치
- `lines`
  - 타입: `tuple[Line, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 외곽 안 원문 줄. 각 줄의 문자와 위치를 유지한다.
- `excluded`
  - 타입: `set[str]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 절 제목 등 다른 용도로 배정된 문자 번호

## 반환값

- 정확한 타입: `bool`
- 지정한 모든 조건을 만족할 때에만 참이다.
- 근거가 모자라거나 충돌하면 거짓이다.

## 상태·외부 변화

입력과 그 내부 자료를 변경하지 않는다. 파일이나 네트워크에 접근하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md) | `LayoutPage` 쪽의 배치와 원문 후보 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md) | `Line` 원문 문자와 줄의 배치 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md) | `Char` PDF에서 직접 읽은 문자와 배치 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md) | `Fragment` 원문 조각과 문자 ID | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md) | `Box` 원문 좌표 네 개로 나타낸 영역 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/18-textmap/design.md](../../../01-types/18-textmap/design.md) | `TextMap` 출력 문자와 원문의 대응 | 계약 확정·선언 준비 | 구현 착수 전 |

## 상세 동작

1. 모든 원문 줄과 조각은 수평이며 같은 쪽과 표시 영역, 낱글자 번호 및 공백만으로 이루어지지 않은 텍스트를 가져야 한다. 출력은 각 위치에 원문 한 글자씩으로 대응하고 제외된 문자가 없어야 한다.
2. 각 문자의 폭과 높이 및 글자 크기는 양수여야 한다. 줄의 낱글자는 왼쪽부터 시작 좌표가 증가하고 바깥 범위가 줄과 같아야 한다. 번호 접두부는 해당 쪽의 p와 쪽 번호, :c이며 그 뒤의 숫자는 1~19자리다. 줄마다 첫 번호부터 원문 형식으로 다시 만들어 대조한다.
3. 글자 번호가 하나 이상 있어야 하며 모든 줄에서 중복 없이 최솟값부터 최댓값까지 이어져야 한다. 줄의 인쇄 순서와 화면의 배치 순서는 다를 수 있다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| printed-coordinates | 표제 한 줄 또는 인쇄 순서가 화면과 다른 묶음 | 글자 순번과 원문 좌표가 온전할 때 참 | 실제 인쇄 순서와 화면상 위치 및 줄별 원문 번호를 직접 대조한다. |
| printed-conflict | 줄·문자·조각의 방향이나 글자가 다름, 번호 누락·중복, 빈 집합 | 거짓 | 회전과 원문 대응·영역·중복을 각각 바꾸어 확인한다. |
