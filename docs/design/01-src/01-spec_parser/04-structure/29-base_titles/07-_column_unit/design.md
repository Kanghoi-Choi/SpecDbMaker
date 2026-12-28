# spec_parser.structure.base_titles._column_unit 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.base_titles._column_unit`
- 구현 위치: [../../../../../../../src/spec_parser/structure/base_titles.py](../../../../../../../src/spec_parser/structure/base_titles.py)
- 동작: 첫 행의 실제 너비와 이름으로 위치·값·상태 열의 단위를 판정한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출

## 범위·전제·실행 환경

[../design.md](../design.md)의 Python 3.12 가상환경을 사용한다. 가시 쪽의 좌표와 거리는 포인트 단위다.

## 참조 계약

- [../../../01-types/22-tablecontent/design.md](../../../01-types/22-tablecontent/design.md)의 `TableContent` 계약을 따른다.

## 사용 조건과 보장

- 사용 전 조건: 같은 원문에서 얻은 자료를 원래 순서와 좌표로 전달한다.
- 정상 완료 시 보장: 확인한 첫 열의 분류 Bytes, Bits, Value, Status, Start, Offset 중 하나다.
- 실패 시 보장: 머리나 열 대응이 어긋나면 빈 문자열이다. 예기치 않은 내부 예외는 호출자에게 전달한다.
- 호출자 책임: 근거가 부족하면 원래 자료와 지적을 유지한다.

## 호출 정의

```python
def _column_unit(table: TableContent) -> str:
    ...
```

암묵적인 수신 객체는 없다. 매개변수는 선언 순서대로 사용하며 생략할 수 없다.

## 매개변수

### 필수 매개변수

- `table`
  - 타입: `TableContent`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 열 이름과 아래 행이 있는 표다.

## 반환값

- 정확한 타입: `str`
- 확인한 첫 열의 분류 Bytes, Bits, Value, Status, Start, Offset 중 하나다.
- 머리나 열 대응이 어긋나면 빈 문자열이다.

## 상태·외부 변화

입력과 하위 객체를 변경하지 않는다. 호출별 지역 자료만 사용하고 외부에 저장하지 않는다.

## 상세 동작

1. 첫 행 또는 첫 두 행이 머리인 표에서 첫 행의 원문과 열 시작, 한 행 높이 및 하위 표 유무를 확인한다.
2. Status Code와 Definition of Dword 0은 첫 열 하나와 나머지가 합쳐진 2열 또는 5열이다. 다른 종류는 각 열 너비가 한 칸이어야 한다.
3. 값·바이트·비트의 설명과 정의, 바이트의 가운데 O/M 열 및 주 1을 구분한다. 버퍼 시작·끝의 주 번호, 오프셋·크기·세 제어기와 이름 6열도 별도로 대조한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| column-unit-01 정상 | 오프셋과 크기, 제어기 3개, Name의 직접 머리 | Offset이다. | 약호가 있는 관리 제어기와 주 1을 대조한다. |
| column-unit-02 경계·실패 | 열 이름이 뒤바뀌거나 다른 병합 폭임 | 빈 문자열이다. | 실제 열 이름과 합친 열 수를 바꾼다. |
