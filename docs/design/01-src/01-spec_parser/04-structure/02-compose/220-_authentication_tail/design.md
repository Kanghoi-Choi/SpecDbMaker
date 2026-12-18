# _authentication_tail 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose._authentication_tail`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: 상호 인증 설명의 뒷부분이 다음 쪽 처음 두 행인지 확인한다.
- 호출 형태: 모듈 내부 일반 함수
- 실행 형태: 동기 일반 호출

## 범위·전제·실행 환경

[../design.md](../design.md)의 Python 3.12 가상환경을 사용한다.

## 참조 계약

- [../../../01-types/25-element/design.md](../../../01-types/25-element/design.md)의 두 요소의 종류와 표시 계약을 따른다.
- [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md)의 쪽 경계와 여백 번호 계약을 따른다.
- [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md)의 행의 위치와 글자 계약을 따른다.
- [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md)의 표시 문자와 원문 대응 계약을 따른다.

## 사용 조건과 보장

- 사용 전 조건: 같은 절에 속한 목록의 마지막 두 행과 다음 쪽 첫 문단을 받는다. 단 분리와 표 인식 실패가 없다.
- 정상 완료 시 보장: 응답자 인증 표를 가리키는 문구와 뒤쪽 요청자 인증 설명이 동일한 목록일 때만 참이다.
- 실패 시 보장: 입력을 수정하지 않는다. 계약 위반 등 예기치 않은 예외는 호출자에게 전달한다.
- 호출자 책임: 같은 확정 절, 쪽 경계와 두 행의 상대 위치를 대조해 합치고 표식과 원문의 대응을 유지한다.

## 호출 정의

```python
def _authentication_tail(
    item: Element, end: Element, left: LayoutPage, right: LayoutPage, head: tuple[Line, ...], tail: tuple[Line, ...],
) -> bool:
    ...
```

## 매개변수

### 필수 매개변수

- `item`
  - 타입: `Element`
  - 전달 방식: 위치 또는 이름
  - 의미: 앞쪽의 번호 목록
  - 제약: 마지막 목록 후보
- `end`
  - 타입: `Element`
  - 전달 방식: 위치 또는 이름
  - 의미: 뒷부분 일반 문단
  - 제약: 다음 쪽 첫 문단
- `left`
  - 타입: `LayoutPage`
  - 전달 방식: 위치 또는 이름
  - 의미: 목록이 시작되는 쪽
  - 제약: 행 배치 완료
- `right`
  - 타입: `LayoutPage`
  - 전달 방식: 위치 또는 이름
  - 의미: 나머지가 있는 쪽
  - 제약: 행 배치 완료
- `head`
  - 타입: `tuple[Line, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미: 목록 행
  - 제약: 원문 순서
- `tail`
  - 타입: `tuple[Line, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미: 후속 문단 행
  - 제약: 원문 순서

## 반환값

같은 항목이 두 쪽에 걸쳐 이어지면 True이며 그 밖에는 False다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/25-element/design.md](../../../01-types/25-element/design.md) | 두 요소의 종류와 표시 | 계약·선언 | 구현 착수 전 |
| [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md) | 쪽 경계와 여백 번호 | 계약·선언 | 구현 착수 전 |
| [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md) | 행의 위치와 글자 | 계약·선언 | 구현 착수 전 |
| [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md) | 표시 문자와 원문 대응 | 계약·선언 | 구현 착수 전 |
| [../14-_source_sequence/design.md](../14-_source_sequence/design.md) | 각 쪽의 원문 글자 순번 대조 | 계약·선언 | 호출부 작성 전 |
| [../14-_source_sequence/design.md](../14-_source_sequence/design.md) | 각 쪽의 원문 글자 순번 대조 | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |

## 상세 동작

1. 같은 크기의 연속 두 쪽이고 여백 번호가 둘 다 있다. 앞 표식은 1.이며 각 쪽에서 두 행을 검사한다.
2. 앞쪽의 마지막 여백 번호가 세 자리이고 뒤쪽 첫 번호로 1 증가한다. 왼쪽 차이는 0.01포인트까지다. 앞 번호는 첫 행 위에서 0.5포인트 이내이고 다음 번호는 끝 행 뒤에 온다. 다음 쪽은 문자 0부터 시작한다. 본문은 표식 왼쪽에서 15.5±0.01포인트 들여 쓰고 뒤 세 행은 첫 본문 가로 위치에서 0.002포인트 이내다.
3. 각 쪽에서 회전하지 않은 ArialMT 9±0.01포인트 문자가 같은 쪽에서 끊김 없이 이어지고 두 행의 간격은 4.5±0.01포인트다. 굵은 행, 캡션, 빈 행, 원문 순번 차이와 공백을 뺀 문자 차이를 거른다. 수치의 경계에는 실수 표현 오차 10⁻⁹포인트를 더한다.
4. 앞 항목에서 응답자의 M1과 요청자의 M2, 응답자 인증에 쓰는 Request ordering and message transcript computation rules for M1/M2 표까지 대조한다. 표 참조의 끝은 표시 공백 차이를 제외한다. 표 다음의 For가 뒤 문단에서 요청자 인증과 상호 인증 절 참조로 끝나야 한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| authentication-edge | 두 쪽 목록과 where: 앞의 문단 및 어긋난 위치·번호·본문 | 같은 인증 절차만 병합 | SPDM 1.1.5의 79~80쪽, 동일 쪽의 다른 판, 잘린 원문과 바뀐 들여쓰기를 대조한다. |
