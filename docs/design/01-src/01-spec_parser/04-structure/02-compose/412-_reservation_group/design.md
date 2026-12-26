# spec_parser.structure.compose._reservation_group 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose._reservation_group`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: 분할한 예약 표의 표제·격자·머리와 분류 행이 명령 내용까지 일치할 때 시작 분류를 구한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출. 제너레이터가 아니다.

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md#범위전제실행-환경)의 Python 3.12 가상환경과 도구 버전을 적용한다.

## 참조 계약

- [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md)의 `Char` PDF에서 직접 읽은 문자와 배치
- [../14-_source_sequence/design.md](../14-_source_sequence/design.md)의 한 표의 원문 번호 연속성 검사
- [../411-_reservation_titles/design.md](../411-_reservation_titles/design.md)의 첫 행의 예약 명칭 확인

## 사용 조건과 보장

- 사용 전 조건: 같은 표에 연결된 그림 표제이며 원래 칸에 문자를 배정했다. 내부 표, 누락된 칸과 모호한 귀속이 없어야 한다.
- 정상 완료 시 보장: 명령 구성에 대응하는 Read 또는 Write를 반환한다.
- 실패 시 보장: 불확실하거나 조건과 다른 경우 None을 반환한다. 예기치 않은 내부 예외는 호출자에게 전달한다.
- 호출자 책임: 세로 제목과 끝 공백은 원래 방향, 위치, 문자 순서까지 검사한 뒤에만 재배정한다.

## 호출 정의

```python
def _reservation_group(
    title: str, slots: tuple[tuple[int, int, int, int], ...], groups: tuple[tuple[Char, ...], ...],
) -> str | None:
    ...
```

모듈 함수이므로 암묵적인 수신 객체가 없다. 모든 인자는 선언 순서를 따르며 생략할 수 없다.

## 매개변수

### 필수 매개변수

- `title`
  - 타입: `str`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 같은 표에 연결한 원래 그림 표제
- `slots`
  - 타입: `tuple[tuple[int, int, int, int], ...]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 행·열 순서로 놓인 칸의 시작 행, 시작 열, 행 수, 열 수
- `groups`
  - 타입: `tuple[tuple[Char, ...], ...]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 같은 순서로 칸에 배정한 원래 글자 묶음

## 반환값

- 정확한 타입: `str | None`
- 명령 구성에 대응하는 Read 또는 Write를 반환한다.
- 불확실하거나 조건과 다른 경우 None을 반환한다.

## 상태·외부 변화

입력과 그 내부 자료를 변경하지 않는다. 파일이나 네트워크에 접근하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md) | `Char` PDF에서 직접 읽은 문자와 배치 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../14-_source_sequence/design.md](../14-_source_sequence/design.md) | 한 표의 원문 번호 연속성 검사 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../14-_source_sequence/design.md](../14-_source_sequence/design.md) | 한 표의 원문 번호 연속성 검사 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../411-_reservation_titles/design.md](../411-_reservation_titles/design.md) | 첫 행의 예약 명칭 확인 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../411-_reservation_titles/design.md](../411-_reservation_titles/design.md) | 첫 행의 예약 명칭 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. 연속 공백을 정돈한 표제가 Figure, 양의 정수, `: Command Behavior in the Presence of a Reservation` 순이어야 한다. 칸 수와 글자 묶음 수가 같고 전체 23칸 또는 53칸에 모두 글자가 있어야 한다.
2. 첫 행은 두 행 높이의 첫 칸과 두 열씩 차지하는 네 칸이다. 둘째 행에 첫 열을 제외한 여덟 칸이 있어야 한다. 0부터 센 2행은 폭이 아홉 열이며 3행은 각 열 한 칸이다. 읽기는 이 네 행으로 끝난다. 쓰기는 4·7·9행이 전체 폭이고 나머지 행은 단일 칸 아홉 개다.
3. 받은 모든 칸의 문자를 ID 길이와 사전 순으로 정렬해 [../14-_source_sequence/design.md](../14-_source_sequence/design.md)에 전달한다. 순번이 연속이며 첫 행의 문자는 모두 수평 굵은 글자여야 한다. 원문 ID 순서로 읽은 칸별 문구는 공백을 정리해 비교한다. 첫 행은 [../411-_reservation_titles/design.md](../411-_reservation_titles/design.md)로 검사한다.
4. 읽기는 Read Command Group 뒤에 Security Receive (Admin), 쓰기는 Write Command Group 뒤에 Capacity Management, Flush, Format NVM, Namespace Attachment, Namespace Management, Sanitize, Security Send 순서여야 한다. 쓰기의 Flush 외에 모두 (Admin)이 붙는다. 각 목록에는 선택적 각주 4 바로 뒤에 I/O Command Set specific으로 시작하는 Copy Commands와 Read 또는 Write Commands가 차례로 온다. Copy 대상과 각주 표시는 읽기 (source)2,3과 쓰기 (destination)2,3이며 마지막 Commands에는 2가 붙는다. 명령의 일부나 표시만 맞는 경우는 허용하지 않는다. 쓰기 표의 4·7행은 각각 Reservation Command Groups와 All Other Commands Group, 9행 시작은 `Key:`다.
5. 두 표에서 3행부터 첫 열 외의 판정은 A 또는 C여야 한다. 모두 확인했을 때만 시작 분류를 Read 또는 Write로 반환한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| reservation-group | 표제와 4행 23칸 또는 10행 53칸 표 | 각각 Read와 Write | NVMe Base 네 판의 두 쪽을 나란히 놓고 모든 높이·너비와 열별 문구를 대조한다. |
| reservation-group-hold | 겹친 칸·누락된 행·다른 명령·바뀐 분류나 빈 판정 | None | 첫 칸과 각 분류, 명령의 순서·앞뒤 글자·각주 표시, 판정·주석 및 순번을 바꿔 비교한다. |
