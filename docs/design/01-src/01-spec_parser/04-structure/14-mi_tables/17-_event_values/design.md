# spec_parser.structure.mi_tables._event_values 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.mi_tables._event_values`
- 구현 위치: [../../../../../../../src/spec_parser/structure/mi_tables.py](../../../../../../../src/spec_parser/structure/mi_tables.py)
- 동작: 사건별 비트·바이트 범위와 값 설명의 이름을 대조한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md)의 Python 3.12 가상환경을 사용한다. 길이와 좌표의 단위는 포인트이다.

## 사용 조건과 보장

- 사용 전 조건: 모든 원문 자료는 한 문서의 한 쪽에서 읽은 가시 좌표와 식별자를 유지한다.
- 정상 완료 시 보장: 모든 조건이 맞을 때만 참을 돌려준다.
- 실패 시 보장: 근거가 모자라거나 충돌하면 거짓이다. 예기치 않은 내부 예외는 호출자에게 전달한다.
- 호출자 책임: 입력 자료를 보존하고 판독을 보류하면 기존 후보를 사용한다.

## 호출 정의

```python
def _event_values(event: int, fields: tuple[str, ...]) -> bool:
    ...
```

암묵적인 수신 객체가 없다. 모든 인자는 선언 순서를 따르며 생략할 수 없다.

## 매개변수

### 필수 매개변수

- `event`
  - 타입: `int`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 0부터 센 사건 ID의 정숫값. 4·5는 하위 표를 허용하지 않는다.
- `fields`
  - 타입: `tuple[str, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 하위 두 열 표의 머리부터 원문 끝 공백까지 행 우선 순서로 둔다.

## 반환값

- 정확한 타입: `bool`
- 모든 조건이 맞을 때만 참을 돌려준다.
- 근거가 모자라거나 충돌하면 거짓이다.

## 상태·외부 변화

입력과 그 내부 자료를 변경하지 않는다. 파일이나 네트워크에 접근하지 않는다.

## 상세 동작

1. 0~3의 머리는 Bits와 Description이고 6·7은 Bytes와 Description이다. 다른 사건은 거부한다. 칸별 이름과 범위는 끝에 공백 하나가 따른다.
2. 00h는 7:1과 0에 Reserved, Ready Value (RV)를 요구한다. 01h는 같은 범위에 Reserved, Controller Fatal Status Value (CFSV)를 요구한다.
3. 02h는 7:3·2·1:0에 Reserved, Shutdown Type Value (STV), Shutdown Status Value (SSV) 순이다. 03h는 7:2·1·0에 Reserved, Controller Ready Independent of Media Enable (CRIME), Controller Enable Value (CEV) 순이다.
4. 06h와 07h는 각각 바이트 0에 Composite Temperature Value (CTV)와 Percentage Drive Life Used Value (PUV) 한 행만 허용한다.
5. 꼭 두 열씩 범위와 순서가 맞아야 한다. `Reserved `는 전체 일치, 그 외 설명은 해당 이름 다음에 `: This `로 이어지고 마침표와 공백으로 끝나야 한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| event-values 사건 혼동 | 같은 범위의 서로 다른 설명, 비트와 바이트 표 | 정해진 사건과 범위·이름만 허용 | 00h와 01h 또는 06h와 07h를 맞바꾸고 04h·05h에 표를 붙여 대조한다. |
