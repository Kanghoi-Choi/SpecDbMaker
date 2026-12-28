# spec_parser.structure.base_titles._word_field 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.base_titles._word_field`
- 구현 위치: [../../../../../../../src/spec_parser/structure/base_titles.py](../../../../../../../src/spec_parser/structure/base_titles.py)
- 동작: 비트 폭과 표제에서 명령과 포인터 종류 또는 명령어 번호를 구한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출

## 범위·전제·실행 환경

[../design.md](../design.md)의 Python 3.12 가상환경을 사용한다. 가시 쪽의 좌표와 거리는 포인트 단위다.

## 참조 계약

- [../../../01-types/22-tablecontent/design.md](../../../01-types/22-tablecontent/design.md)의 `TableContent` 계약을 따른다.

## 사용 조건과 보장

- 사용 전 조건: 같은 원문에서 얻은 자료를 원래 순서와 좌표로 전달한다.
- 정상 완료 시 보장: 명령 이름, 역할, 시작 번호 순서의 튜플이다. 포인터의 번호 자리는 0이다.
- 실패 시 보장: 폭 또는 명칭이 맞지 않으면 `None`이다. 예기치 않은 내부 예외는 호출자에게 전달한다.
- 호출자 책임: 근거가 부족하면 원래 자료와 지적을 유지한다.

## 호출 정의

```python
def _word_field(title: str, content: TableContent) -> tuple[str, str, int] | None:
    ...
```

암묵적인 수신 객체는 없다. 매개변수는 선언 순서대로 사용하며 생략할 수 없다.

## 매개변수

### 필수 매개변수

- `title`
  - 타입: `str`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: Figure 번호를 뺀 명칭이다.
- `content`
  - 타입: `TableContent`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 명령 또는 포인터에 해당하는 표다.

## 반환값

- 정확한 타입: `tuple[str, str, int] | None`
- 명령 이름, 역할, 시작 번호 순서의 튜플이다. 포인터의 번호 자리는 0이다.
- 폭 또는 명칭이 맞지 않으면 `None`이다.

## 상태·외부 변화

입력과 하위 객체를 변경하지 않는다. 호출별 지역 자료만 사용하고 외부에 저장하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../04-_bits_width/design.md](../04-_bits_width/design.md) | 두 열의 비트 범위를 확인해 0까지 연속하는 전체 폭을 구한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../04-_bits_width/design.md](../04-_bits_width/design.md) | 두 열의 비트 범위를 확인해 0까지 연속하는 전체 폭을 구한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. 비트 폭을 구하고 전폭 각주는 Get Log Page 명령어 11에서만 허용한다.
2. 완료 큐 DW 2·3은 폭 32와 SQ Identifier 또는 Status, 포인터는 2행과 MPTR·PRP1·PRP2의 64비트 또는 DPTR의 128비트를 요구한다.
3. 완료 큐 항목의 0·1과 명령의 10~15는 32비트다. Get LBA Status의 10과 11을 함께 담은 64비트 표만 10에서 시작한 것으로 처리한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| word-field-01 정상 | 128비트 한 행의 Data Pointer (DPTR) | 해당 명령, Data Pointer, 0이다. | 명령명과 약호 및 범위를 대조한다. |
| word-field-02 경계·실패 | PRP Entry 2에 PRP1이 있거나 DW 2에 다른 이름이 있음 | `None`이다. | 폭과 명칭을 각각 바꾼다. |
