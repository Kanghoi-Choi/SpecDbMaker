# spec_parser.structure.spdm_tables._timing_sequence 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.spdm_tables._timing_sequence`
- 구현 위치: [../../../../../../../src/spec_parser/structure/spdm_tables.py](../../../../../../../src/spec_parser/structure/spdm_tables.py)
- 동작: 시간 매개변수의 담당 주체·식·단위와 두 설명이 끊기는 위치를 확인한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md)의 Python 3.12 가상환경을 사용한다. 가시 쪽의 길이와 좌표 단위는 포인트다.

## 참조 계약

- [../design.md](../design.md)의 모듈 범위와 입력 불변 조건을 따른다.

## 사용 조건과 보장

- 사용 전 조건: 머리를 뺀 5열 본문에서 공백을 제거한 칸을 전달한다.
- 정상 완료 시 보장: 시간표의 매개변수와 설명 분할이 원문 양식에 맞으면 참이다.
- 실패 시 보장: 열 값이나 끊긴 위치가 다르면 거짓이다. 예기치 않은 내부 예외는 호출자에게 전달한다.
- 호출자 책임: 판정 범위 밖의 원래 후보와 검수 근거를 유지한다.

## 호출 정의

```python
def _timing_sequence(fields: tuple[tuple[str, ...], ...]) -> bool:
    ...
```

암묵적인 수신 객체가 없다. 인자는 선언한 순서에 따르며 생략할 수 없다.

## 매개변수

### 필수 매개변수

- `fields`
  - 타입: `tuple[tuple[str, ...], ...]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 공백 제거 후의 본문 행. 이어지는 설명의 빈 칸도 보존한다.

## 반환값

- 정확한 타입: `bool`
- 시간표의 매개변수와 설명 분할이 원문 양식에 맞으면 참이다.
- 열 값이나 끊긴 위치가 다르면 거짓이다.

## 상태·외부 변화

입력과 그 내부 객체를 변경하지 않는다. 호출별 지역 자료만 만들며 파일·네트워크에 접근하지 않는다.

## 상세 동작

1. RTT·ST1·T1·CT·T2·RDT·WT·WTMax·HeartbeatPeriod의 순서, 각 담당 주체, 식·단위를 모두 확인한다. CT와 WTMax 바로 뒤에만 앞 네 칸이 비어 있다.
2. CT 설명은 CTExponent 보고로 시작하고 CHALLENGE나 GET_MEASUREMENTS 뒤에서 요청 형식 문구로 이어지거나, 요청 형식과 and 뒤에서 번호 있는 CHALLENGE 참조로 이어진다.
3. WTMax 설명의 less than WT in 뒤에는 determination of RDTM.이 이어져야 한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| _timing_sequence-01 정상 | 두 가지 CT 설명 경계 및 WTMax 뒷부분 | 참 | 3개 판의 요청 문구와 밑·지수·단위를 비교한다. |
| _timing_sequence-02 보류 | CT와 RDT 식이 섞이거나 설명이 하나 빠짐 | 거짓 | 한 칸씩 교환 또는 삭제한다. |
