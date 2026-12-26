# spec_parser.structure.compose._continued_columns 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose._continued_columns`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: 다음 쪽에 같은 표제와 머리가 반복되며 꼬리선과 분리할 수 있는 마지막 표의 칸을 돌려준다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출. 제너레이터가 아니다.

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md#범위전제실행-환경)의 Python 3.12 가상환경과 도구 버전을 적용한다.

## 참조 계약

- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)의 `Box` 원문 좌표 네 개로 나타낸 영역
- [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md)의 `Line` 원문 문자와 줄의 배치
- [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md)의 `LayoutPage` 쪽의 배치와 원문 후보
- [../../../01-types/08-tablecandidate/design.md](../../../01-types/08-tablecandidate/design.md)의 `TableCandidate` 원문 격자와 표의 칸 후보
- [../462-_continued_cells/design.md](../462-_continued_cells/design.md)의 앞쪽 칸과 열의 인쇄 위치 확인
- [../461-_continued_words/design.md](../461-_continued_words/design.md)의 두 쪽의 셀별 인쇄 위치와 원문 확인

## 사용 조건과 보장

- 사용 전 조건: 판독한 앞뒤 쪽의 원래 표, 한 줄 표제와 앞쪽에서 반복이 확인된 실제 꼬리선을 전달한다.
- 정상 완료 시 보장: 앞뒤 표 및 각 쪽의 문자와 경계가 모두 맞을 때 앞쪽 표의 칸을 반환한다.
- 실패 시 보장: 대조할 수 없으면 빈 튜플이다. 예기치 않은 내부 예외는 호출자에게 전달한다.
- 호출자 책임: 입력 자료를 보존하고 보류 시 기존 후보를 사용한다.

## 호출 정의

```python
def _continued_columns(
    page: LayoutPage, following: LayoutPage, title: Line, table: TableCandidate, footer: Box, config: bool,
) -> tuple[Box, ...]:
    ...
```

모듈 함수이므로 암묵적인 수신 객체가 없다. 모든 인자는 선언 순서를 따르며 생략할 수 없다.

## 매개변수

### 필수 매개변수

- `page`
  - 타입: `LayoutPage`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 도해를 찾을 현재 쪽의 배치
- `following`
  - 타입: `LayoutPage`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 바로 다음 물리 쪽의 원래 배치
- `title`
  - 타입: `Line`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 앞쪽의 한 줄 표제
- `table`
  - 타입: `TableCandidate`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 마지막 표나 다음 쪽 첫 표로 검출한 후보
- `footer`
  - 타입: `Box`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 쪽 번호 위 반복된 선으로 따로 확인한 구분선 외곽
- `config`
  - 타입: `bool`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 첫 머리에서 두 열을 합친 설정 표인 경우 참이고 두 열의 응답 설명이면 거짓

## 반환값

- 정확한 타입: `tuple[Box, ...]`
- 앞뒤 표 및 각 쪽의 문자와 경계가 모두 맞을 때 앞쪽 표의 칸을 반환한다.
- 대조할 수 없으면 빈 튜플이다.

## 상태·외부 변화

입력과 그 내부 자료를 변경하지 않는다. 파일이나 네트워크에 접근하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md) | `Box` 원문 좌표 네 개로 나타낸 영역 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md) | `Line` 원문 문자와 줄의 배치 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md) | `LayoutPage` 쪽의 배치와 원문 후보 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/08-tablecandidate/design.md](../../../01-types/08-tablecandidate/design.md) | `TableCandidate` 원문 격자와 표의 칸 후보 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../462-_continued_cells/design.md](../462-_continued_cells/design.md) | 앞쪽 칸과 열의 인쇄 위치 확인 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../462-_continued_cells/design.md](../462-_continued_cells/design.md) | 앞쪽 칸과 열의 인쇄 위치 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../461-_continued_words/design.md](../461-_continued_words/design.md) | 두 쪽의 셀별 인쇄 위치와 원문 확인 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../461-_continued_words/design.md](../461-_continued_words/design.md) | 두 쪽의 셀별 인쇄 위치와 원문 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. 전후 정상 쪽이 612×792포인트이고 연속이어야 한다. 앞뒤에 공백까지 똑같은 한 줄 표제가 각각 한 번이며 제목 양 끝의 가로 위치가 0.001포인트 이내에서 같다. Figure와 0으로 시작하지 않는 1~4자리 번호에 이어 콜론과 공백, 설정 표는 NVM Subsystem AUTHREQ Settings for DH-HMAC-CHAP with TLS Concatenation, 응답 표는 NVMe Admin Command Response Description, 끝 공백 한 자를 대조한다.
2. 앞쪽은 표제 아래 6.3포인트 초과 8.1포인트 미만에 표가 있고 검출한 표 아래에서 반복된 구분선까지 4.4포인트 초과 5.7포인트 미만이다. 거리 양 끝에서 10억분의 1포인트보다 더 안쪽이고 가로 오차에는 같은 양을 더 허용한다.
3. 앞쪽은 제목 윗부분부터 구분선의 끝까지, 다음은 쪽의 윗끝부터 첫 표 아래까지 표가 하나뿐이고 이미지가 없다. 제목 윗끝이나 다음 쪽 윗끝을 가로지르는 비공백 글자가 없어야 한다. 앞쪽 표 아래 및 다음 쪽 표제 위에 추가로 들어간 비공백 문자가 없어야 한다.
4. 표제 아래에서 반복 구분선 전까지 모든 획과 다음 쪽 표제 아래부터 그 표 아래 1포인트까지 모든 획을 [../462-_continued_cells/design.md](../462-_continued_cells/design.md)에 보내 열을 확인하고 [../461-_continued_words/design.md](../461-_continued_words/design.md)로 두 쪽의 실제 칸별 글자를 대조한다. 다음 표의 값이나 열은 바꾸지 않는다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| continued-columns | 표제·머리글·쪽 번호 구분선과 표 테두리가 같은 조건인 끝 표 | 앞쪽에서만 원문과 맞춘 칸 | 같은 제목이 두 번 나오는 경우, 회전·밀린 표제, 누락·간섭·다른 쪽·오류 및 마지막 행과 구분선의 간격을 확인한다. |
| continued-next | 다음 쪽 머리에 경계선이 없거나 표와 꼬리선 사이에 글자가 나타남 | 빈 튜플 | 반복된 머리선 제거, 칸 안의 겹글자, 여백의 추가 문장을 대조한다. |
