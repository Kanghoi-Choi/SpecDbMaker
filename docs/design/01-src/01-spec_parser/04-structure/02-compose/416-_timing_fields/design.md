# spec_parser.structure.compose._timing_fields 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose._timing_fields`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: 네 쪽의 시간 표에서 반복 머리와 아홉 행의 매개변수·담당·값·단위를 대조한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출. 제너레이터가 아니다.

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md#범위전제실행-환경)의 Python 3.12 가상환경과 도구 버전을 적용한다.

## 참조 계약

- [../../../01-types/22-tablecontent/design.md](../../../01-types/22-tablecontent/design.md)의 `TableContent` 표의 열·행·머리글·셀
- [../252-_error_rows/design.md](../252-_error_rows/design.md)의 채워진 표의 행렬과 표시 문구 확인
- [../184-_repeated_headers/design.md](../184-_repeated_headers/design.md)의 세 쪽 경계의 반복 머리글 검사

## 사용 조건과 보장

- 사용 전 조건: 모든 원문 자료는 한 문서에서 읽은 가시 좌표와 식별자를 유지한다.
- 정상 완료 시 보장: 지정한 모든 조건을 만족할 때에만 참이다.
- 실패 시 보장: 근거가 모자라거나 충돌하면 거짓이다. 예기치 않은 내부 예외는 호출자에게 전달한다.
- 호출자 책임: 모든 칸의 인용과 쪽 연결·표제 및 앞뒤 쪽 번호를 별도로 확인한다.

## 호출 정의

```python
def _timing_fields(tables: tuple[TableContent, ...]) -> bool:
    ...
```

모듈 함수이므로 암묵적인 수신 객체가 없다. 모든 인자는 선언 순서를 따르며 생략할 수 없다.

## 매개변수

### 필수 매개변수

- `tables`
  - 타입: `tuple[TableContent, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 앞쪽부터 나열한 네 쪽의 표로 각각 한 번의 머리행을 포함한다.

## 반환값

- 정확한 타입: `bool`
- 지정한 모든 조건을 만족할 때에만 참이다.
- 근거가 모자라거나 충돌하면 거짓이다.

## 상태·외부 변화

입력과 그 내부 자료를 변경하지 않는다. 파일이나 네트워크에 접근하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/22-tablecontent/design.md](../../../01-types/22-tablecontent/design.md) | `TableContent` 표의 열·행·머리글·셀 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../252-_error_rows/design.md](../252-_error_rows/design.md) | 채워진 표의 행렬과 표시 문구 확인 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../252-_error_rows/design.md](../252-_error_rows/design.md) | 채워진 표의 행렬과 표시 문구 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../184-_repeated_headers/design.md](../184-_repeated_headers/design.md) | 세 쪽 경계의 반복 머리글 검사 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../184-_repeated_headers/design.md](../184-_repeated_headers/design.md) | 세 쪽 경계의 반복 머리글 검사 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. 각 부분은 머리를 포함해 차례로 5·3·2·3행이다. [../252-_error_rows/design.md](../252-_error_rows/design.md)로 완전한 행렬을 얻고 머리가 Timing parameter, Ownership, Value, Units, Description인지 확인한다.
2. 머리글 다음부터 네 열이 아래 행 순서와 일치해야 한다. 설명은 비어 있지 않아야 하며 그 인용은 호출자가 검사한다.

```text
RTT             Requester                  See the description.  µs
ST1             Responder                  100,000               µs
T1              Requester                  RTT+ST1               µs
CT              Requester and Responder    2 CTExponent          µs
T2              Requester                  RTT+CT                µs
RDT             Responder                  2 RDTExponent         µs
WT              Requester                  RDT                   µs
WTMax           Requester                  (RDT*RDTM)-RTT        µs
HeartbeatPeriod Requester and Responder    Variable              s
```
3. [../184-_repeated_headers/design.md](../184-_repeated_headers/design.md)에 바로 이웃한 표 두 개를 순서대로 보내 세 곳 모두에서 반복 머리가 정확히 한 행인지 확인한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| timing-fields | 머리와 매개변수 아홉 개가 네 부분에 나뉜 경우 | 모든 매개변수와 머리 일치 시 참 | 원문에서 단위 및 위첨자·아래첨자 표시를 대조한다. |
| timing-fields-hold | 빠진 부분과 중복 매개변수, 변경한 숫자·담당·단위, 다른 머리행 | 거짓 | 같은 모양의 행을 바꾸고 네 부분 중 일부만 들어온 경우를 비교한다. |
