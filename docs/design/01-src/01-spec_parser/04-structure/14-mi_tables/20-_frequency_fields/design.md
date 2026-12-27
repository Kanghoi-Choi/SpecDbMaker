# spec_parser.structure.mi_tables._frequency_fields 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.mi_tables._frequency_fields`
- 구현 위치: [../../../../../../../src/spec_parser/structure/mi_tables.py](../../../../../../../src/spec_parser/structure/mi_tables.py)
- 동작: 2-Wire 주파수 응답의 비트 설명과 형식별 값, 끝 공백의 소속을 확인한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md)의 Python 3.12 가상환경을 사용한다. 길이와 좌표의 단위는 포인트이다.

## 참조 계약

- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)의 `Box` 원문 좌표 네 개로 나타낸 영역
- [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md)의 `Char` PDF에서 읽은 문자와 배치
- [../06-_written_fields/design.md](../06-_written_fields/design.md)의 칸별 문자와 원문 순서 판독

## 사용 조건과 보장

- 사용 전 조건: 모든 원문 자료는 한 문서의 한 쪽에서 읽은 가시 좌표와 식별자를 유지한다.
- 정상 완료 시 보장: 모든 조건이 맞을 때만 참을 돌려준다.
- 실패 시 보장: 근거가 모자라거나 충돌하면 거짓이다. 예기치 않은 내부 예외는 호출자에게 전달한다.
- 호출자 책임: 입력 자료를 보존하고 판독을 보류하면 기존 후보를 사용한다.

## 호출 정의

```python
def _frequency_fields(
    outer: tuple[Box, ...], values: tuple[Box, ...], chars: tuple[Char, ...], subset: bool,
) -> bool:
    ...
```

암묵적인 수신 객체가 없다. 모든 인자는 선언 순서를 따르며 생략할 수 없다.

## 매개변수

### 필수 매개변수

- `outer`
  - 타입: `tuple[Box, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 바깥 비트 표의 머리를 포함한 여섯 칸을 행 우선으로 둔다.
- `values`
  - 타입: `tuple[Box, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 주파수 값 표의 머리를 포함한 열두 칸을 행 우선으로 둔다.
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

## 상세 동작

1. 바깥 여섯 칸과 안쪽 열두 칸이 있고 원문이 비지 않아야 한다. 두 격자를 각각 두 열과 같은 글꼴 모드로 읽는다. 칸 표기는 모두 끝에 공백 한 자가 붙는다.
2. 바깥 칸은 Bits, Description, 23:04, Reserved, 03:00과 주파수 설명 순서이고 모든 칸을 이으면 전체 원문과 같아야 한다. 설명은 `SMBus/I2C Frequency (SFREQ): This field shall indicate the frequency `로 시작한다. `shall set this field to 1h. ` 다음에 값 표 원문 전체와 공백 하나가 이어져 끝나야 한다.
3. 안쪽 칸은 Value, Description, 0h와 폐기 설명으로 시작한다. 설명은 `Obsolete. This value is obsolete `로 시작하고 `previous definition. `으로 끝난다. 나머지 네 행은 1h와 100 kHz, 2h와 400 kHz, 3h와 1 MHz, 4h to Fh와 Reserved가 순서대로 대응한다.
4. 마지막 문자만 0.48포인트 공백이며 부분 포함일 때 `BCDEEE+ArialMT`, 나머지는 `ArialMT`이다. 다른 문자는 모두 9포인트이다. 크기 허용치는 0.001이며 수치 오차 10억분의 1까지 더 허용한다.
5. 값 표는 03:00 설명 안에 있어야 한다. 마지막 공백은 좌우 끝이 모두 설명 안쪽이고 값 표 왼쪽에 있으며 그 중심은 값 표 밑변보다 아래이고 아래 끝은 설명 밑변보다 위여야 한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| frequency-fields 원문 소속 | 03:00 설명, 값 다섯 행과 끝 공백 | 두 표의 원문이 일치할 때만 참 | 다른 판의 분리된 격자와 열별 원문, 0h 설명, 마지막 공백을 비교한다. |
| frequency-fields 보류 | 주파수 단위가 바뀌거나 마지막 공백이 값 표 안으로 이동 | 거짓 | 끝 행과 공백의 위치·크기·글꼴을 한 조건씩 바꾸어 확인한다. |
