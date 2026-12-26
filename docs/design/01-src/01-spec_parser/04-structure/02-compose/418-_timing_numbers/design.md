# spec_parser.structure.compose._timing_numbers 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose._timing_numbers`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: 시간 표의 표제 앞과 다음 절의 첫 여백 번호가 끊김 없이 이어지는지 확인한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출. 제너레이터가 아니다.

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md#범위전제실행-환경)의 Python 3.12 가상환경과 도구 버전을 적용한다.

## 참조 계약

- [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md)의 `Fragment` 원문 조각과 문자 ID
- [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md)의 `Line` 원문 문자와 줄의 배치
- [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md)의 `Char` PDF에서 직접 읽은 문자와 배치
- [../14-_source_sequence/design.md](../14-_source_sequence/design.md)의 뒤따르는 절 제목의 원문 순번 연속성 검사

## 사용 조건과 보장

- 사용 전 조건: 모든 원문 자료는 한 문서에서 읽은 가시 좌표와 식별자를 유지한다.
- 정상 완료 시 보장: 지정한 모든 조건을 만족할 때에만 참이다.
- 실패 시 보장: 근거가 모자라거나 충돌하면 거짓이다. 예기치 않은 내부 예외는 호출자에게 전달한다.
- 호출자 책임: 중간 네 쪽이 같은 표의 온전한 내용인지 별도로 확인한다.

## 호출 정의

```python
def _timing_numbers(title: Fragment, before: Fragment, after: Fragment, head: Line) -> bool:
    ...
```

모듈 함수이므로 암묵적인 수신 객체가 없다. 모든 인자는 선언 순서를 따르며 생략할 수 없다.

## 매개변수

### 필수 매개변수

- `title`
  - 타입: `Fragment`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 시간 표제 문단의 한 줄 원문
- `before`
  - 타입: `Fragment`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 표제 쪽 마지막 여백 번호
- `after`
  - 타입: `Fragment`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 네 쪽 뒤 다음 절 처음의 여백 번호
- `head`
  - 타입: `Line`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 다음 절 쪽 첫 원문 줄

## 반환값

- 정확한 타입: `bool`
- 지정한 모든 조건을 만족할 때에만 참이다.
- 근거가 모자라거나 충돌하면 거짓이다.

## 상태·외부 변화

입력과 그 내부 자료를 변경하지 않는다. 파일이나 네트워크에 접근하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md) | `Fragment` 원문 조각과 문자 ID | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md) | `Line` 원문 문자와 줄의 배치 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md) | `Char` PDF에서 직접 읽은 문자와 배치 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../14-_source_sequence/design.md](../14-_source_sequence/design.md) | 뒤따르는 절 제목의 원문 순번 연속성 검사 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../14-_source_sequence/design.md](../14-_source_sequence/design.md) | 뒤따르는 절 제목의 원문 순번 연속성 검사 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. 표제와 같은 쪽의 끝 번호와 다섯 쪽 뒤 다음 절의 첫 번호가 연속된 세 자리 양의 정수인지 대조한다. 표제와 번호가 모두 원문 번호를 가진 수평 본문 조각이어야 한다. 여백 번호는 왼쪽 35.25포인트에서 오른쪽 51.513포인트까지이며 높이는 9.75포인트이고 밑변은 각각 표제와 첫 절 제목 줄의 위아래 사이에 있어야 한다. 좌우 위치·높이와 글자 크기는 0.01포인트와 10억분의 1포인트 이내를 허용한다.
2. 표제 글자 바로 앞 순번 세 개가 앞쪽 번호이며 다음 절의 첫 세 글자가 그 쪽 번호여야 한다. 다음 절 제목은 `10 SPDM messages`이고 실제 원문은 `10SPDM messages`다. 주소가 첫 번호 세 글자 뒤부터 [../14-_source_sequence/design.md](../14-_source_sequence/design.md)에서 연속이고 줄 조각의 인용 번호와 같아야 한다. 모든 제목 글자는 18포인트 수평 SegoeUI-Bold다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| timing-numbers | 같은 위치에서 연속한 두 번호와 다음 절의 실제 글자 순번 | 참 | 인쇄된 여백 번호와 다음 절 머리의 첫 글자까지 원문 번호를 비교한다. |
| timing-numbers-hold | 증가하지 않거나 다른 순번인 번호·바뀐 절 번호·인쇄되지 않은 공백 | 거짓 | 여백 위치와 각 순번의 경계·머리글 문구를 바꿔 확인한다. |
