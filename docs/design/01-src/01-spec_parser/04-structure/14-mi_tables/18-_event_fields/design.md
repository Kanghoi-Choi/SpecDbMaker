# spec_parser.structure.mi_tables._event_fields 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.mi_tables._event_fields`
- 구현 위치: [../../../../../../../src/spec_parser/structure/mi_tables.py](../../../../../../../src/spec_parser/structure/mi_tables.py)
- 동작: 사건 ID와 해당 설명의 작은 공백 및 하위 표가 차례로 대응하는지 확인한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md)의 Python 3.12 가상환경을 사용한다. 길이와 좌표의 단위는 포인트이다.

## 참조 계약

- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)의 `Box` 원문 좌표 네 개로 나타낸 영역
- [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md)의 `Char` PDF에서 읽은 문자와 배치
- [../06-_written_fields/design.md](../06-_written_fields/design.md)의 칸별 문자와 원문 순서 판독
- [../17-_event_values/design.md](../17-_event_values/design.md)의 사건별 정보 범위와 설명 이름 확인

## 사용 조건과 보장

- 사용 전 조건: 모든 원문 자료는 한 문서의 한 쪽에서 읽은 가시 좌표와 식별자를 유지한다.
- 정상 완료 시 보장: 모든 조건이 맞을 때만 참을 돌려준다.
- 실패 시 보장: 근거가 모자라거나 충돌하면 거짓이다. 예기치 않은 내부 예외는 호출자에게 전달한다.
- 호출자 책임: 입력 자료를 보존하고 판독을 보류하면 기존 후보를 사용한다.

## 호출 정의

```python
def _event_fields(grids: tuple[tuple[Box, ...], ...], chars: tuple[Char, ...], subset: bool) -> bool:
    ...
```

암묵적인 수신 객체가 없다. 모든 인자는 선언 순서를 따르며 생략할 수 없다.

## 매개변수

### 필수 매개변수

- `grids`
  - 타입: `tuple[tuple[Box, ...], ...]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 바깥에서 안쪽 순으로 나열한 격자의 행 우선 칸
- `chars`
  - 타입: `tuple[Char, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 작은 공백까지 포함한 원문 문자 전체를 식별자 순으로 나열한 튜플
- `subset`
  - 타입: `bool`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 표제와 본문의 Arial 글꼴이 부분 포함 글꼴인지 표시한다.

## 반환값

- 정확한 타입: `bool`
- 모든 조건이 맞을 때만 참을 돌려준다.
- 근거가 모자라거나 충돌하면 거짓이다.

## 상태·외부 변화

입력과 그 내부 자료를 변경하지 않는다. 파일이나 네트워크에 접근하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md) | `Box` 원문 좌표 네 개로 나타낸 영역 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md) | `Char` PDF에서 읽은 문자와 배치 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../06-_written_fields/design.md](../06-_written_fields/design.md) | 칸별 문자와 원문 순서 판독 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../06-_written_fields/design.md](../06-_written_fields/design.md) | 칸별 문자와 원문 순서 판독 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../17-_event_values/design.md](../17-_event_values/design.md) | 사건별 정보 범위와 설명 이름 확인 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../17-_event_values/design.md](../17-_event_values/design.md) | 사건별 정보 범위와 설명 이름 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. 격자의 칸 수는 4·6 또는 18·6·6·8·8·4·4이다. 같은 글꼴 모드로 바깥 두 열의 원문을 읽는다. 머리는 `Asynchronous Event ID `와 `Description `이다. 바깥 칸을 연결하면 전체 원문과 같아야 한다.
2. 9포인트 이외의 글자는 하위 표 수만큼의 굵은 Arial 공백으로 각각 0.48포인트이며 크기 오차는 0.001에 수치 오차 10억분의 1을 더한다. 부분 포함이면 `BCDFEE+Arial-BoldMT`, 그 외에는 `Arial-BoldMT`이다.
3. ID는 두 자리 대문자 16진수와 `h (이름) ` 형식이다. 00h부터 차례로 Ready, Controller Fatal Status, Shutdown Status, Controller Enable, Namespace Attribute Changed, Firmware Activated, Composite Temperature, Percentage Drive Life Used를 사용한다.
4. 04h와 05h 설명은 `There shall be no AE Occurrence Specific Info field defined for this AE. `와 일치해야 하며 하위 표를 소비하지 않는다.
5. 나머지는 순서대로 약어 RI·CFSI·SSI·CEI·CTI·PUI를 쓴다. 설명은 `이름 Info (약어): This field defines the contents of the AE Occurrence Specific Info field for the 이름 AE.  `에 하위 표의 모든 칸을 이어 붙인 원문과 일치해야 한다. 끝 공백 둘 중 두 번째가 해당 작은 공백이어야 한다.
6. 하위 표의 두 열과 작은 공백은 해당 설명의 경계 안쪽이며 공백 아래에서 하위 표가 시작해야 한다. 사건별 하위 범위와 설명을 대조한다. 하나라도 다르면 거짓이다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| event-fields 형제 표 | 같은 열에 있는 여섯 표와 별도 설명 두 행 | 설명과 하위 표 소속이 모두 일치할 때만 참 | 빈 설명을 만들거나 공백의 위치, 글꼴, 하위 표 이름과 번호를 바꾸어 비교한다. |
