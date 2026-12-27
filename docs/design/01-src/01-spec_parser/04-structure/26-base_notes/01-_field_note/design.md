# spec_parser.structure.base_notes._field_note 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.base_notes._field_note`
- 구현 위치: [../../../../../../../src/spec_parser/structure/base_notes.py](../../../../../../../src/spec_parser/structure/base_notes.py)
- 동작: 열과 표시 이름에 대응하는 원문 주 번호를 확인한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출

## 범위·전제·실행 환경

[../design.md](../design.md)의 Python 3.12 가상환경을 사용한다. 가시 쪽의 좌표와 거리는 포인트 단위다.

## 참조 계약

- [../../../01-types/21-cell/design.md](../../../01-types/21-cell/design.md)의 `Cell` 계약을 따른다.

## 사용 조건과 보장

- 사용 전 조건: 같은 원문에서 얻은 자료를 원래 순서와 좌표로 전달한다.
- 정상 완료 시 보장: 해당 표의 실제 열과 명칭·번호가 일치하면 참이다.
- 실패 시 보장: 다른 표나 다른 열은 거짓이다. 예기치 않은 내부 예외는 호출자에게 전달한다.
- 호출자 책임: 근거가 부족하면 원래 자료와 지적을 유지한다.

## 호출 정의

```python
def _field_note(title: str, cell: Cell, columns: int, nested: bool, raw: str) -> bool:
    ...
```

암묵적인 수신 객체는 없다. 매개변수는 선언 순서대로 사용하며 생략할 수 없다.

## 매개변수

### 필수 매개변수

- `title`
  - 타입: `str`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 번호와 문구를 포함한 본표의 표제.
- `cell`
  - 타입: `Cell`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 판독할 원래 셀.
- `columns`
  - 타입: `int`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 해당 격자의 열 수.
- `nested`
  - 타입: `bool`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 해당 칸이 본표의 설명 안에 있는 격자이면 참이다.
- `raw`
  - 타입: `str`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 원래 문자 ID 순서의 셀 내용.

## 반환값

- 정확한 타입: `bool`
- 해당 표의 실제 열과 명칭·번호가 일치하면 참이다.
- 다른 표나 다른 열은 거짓이다.

## 상태·외부 변화

입력과 하위 객체를 변경하지 않는다. 호출별 지역 자료만 사용하고 외부에 저장하지 않는다.

## 상세 동작

1. 안표에서는 내보낸 NVM 서브시스템의 송수신 명령 Dword 10과 각 작업의 이름·주 번호를 대조한다.
2. 머리에서는 Doorbell Buffer Config의 두 오프셋 이름과 1, 2 및 Set Features의 마지막 열 머리 Scope와 6을 대조한다.
3. 6열 명령 코드의 3행 머리에서는 세 행에 걸친 Combined Opcode와 Command, 마지막 행의 Data Transfer 및 각각의 주 1·2·3을 확인한다.
4. 본문은 속성의 M·O·Variable 및 Set Features의 적용 범위·유지 여부 등 실제 항목과 끝 공백을 비교한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| field-note-01 정상 | Property Definition 지원의 M2 및 O3 | 참 | 메모리 기반 속성의 Variable2와 다른 표의 M을 구분한다. |
| field-note-02 경계·실패 | 다른 열 또는 같은 문구의 별도 안표 | 거짓 | 명칭 또는 표제를 바꿔 판별한다. |
