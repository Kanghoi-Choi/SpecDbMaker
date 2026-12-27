# spec_parser.structure.compose._attribute_title 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose._attribute_title`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: SPDM 구조·속성 표의 실제 머리와 첫 데이터로 인쇄된 표제의 대응을 확인한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출. 제너레이터가 아니다.
- 분해 검토: 같은 머리와 첫 데이터 행을 여러 표제가 공유한다. 표제별 허용 조건과 일치하지 않을 때의 반환을 한 위치에서 비교할 수 있도록 유지한다.

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md#범위전제실행-환경)의 Python 3.12 가상환경과 도구 버전을 적용한다.

## 사용 조건과 보장

- 사용 전 조건: 표제와 같은 차례로 인쇄된 머리와 첫 자료 행을 확인했다.
- 정상 완료 시 보장: 제목별 열 순서와 첫 필드·코드 조합이 원문에 맞으면 참이다.
- 실패 시 보장: 근거가 하나라도 맞지 않으면 거짓이다. 예상하지 않은 내부 예외는 전달한다.
- 호출자 책임: 입력 계약을 지키고 결과와 입력의 내부 자료를 불변으로 취급한다.

## 호출 정의

```python
def _attribute_title(title: str, rows: tuple[tuple[str, ...], ...]) -> bool:
    ...
```

암묵적인 수신 객체와 기본값·가변 인자가 없다. 모든 인자는 위치 또는 이름으로 제공한다.

## 매개변수

### 필수 매개변수

- `title`
  - 타입: `str`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 실제 표제 원문
- `rows`
  - 타입: `tuple[tuple[str, ...], ...]`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 머리와 첫 자료 행의 칸별 원문

## 반환값

- 정확한 타입: `bool`
- 제목별 열 순서와 첫 필드·코드 조합이 원문에 맞으면 참이다.
- 근거가 하나라도 맞지 않으면 거짓이다. 예상하지 않은 내부 예외는 전달한다.

## 상태·외부 변화

입력의 내부 값까지 보존하고 지역 자료만 만든다. 파일·네트워크와 전역 상태에 영향을 주지 않는다.

## 상세 동작

1. 2~5열의 같은 길이 두 행을 요구한다. 첫 행의 비교는 머리글을 합치거나 바꾸지 않고 각 열의 실제 문자로 한다.
   - Generic SPDM message field definitions는 Byte, Bits, Length(bits), Field, Description 다음 0, [7:4], 4, SPDMMajorVersion과 The major version of the SPDM Specification.으로 시작하는 설명을 요구한다.
2. Offset, Field, Size (bytes), Value이면 첫 세 칸이 0, Index, 1인 Measurement block format의 색인 설명을 보거나 0, AlgType, 1을 요구한다. Algorithm request structure는 Type of algorithm.으로 시작하는 DHE·AEAD 설명이며 개별 구조의 DHE, AEAD, ReqBaseAsymAlg, KeySchedule은 0x2~0x5와 이름이 각각 일치한다.
3. Certificate chain format은 Offset, Field, Size, Description과 길이 0·Length·2 및 전체 길이 설명, GET_MEASUREMENTS request attributes는 Bits, Value, Description과 0·1 및 응답자의 서명 설명을 확인한다. End session request attributes는 Offset, Value, Field, Description과 0·0 및 협상 상태 보존 필드를 대조한다.
4. 그 밖에 SPDM 요청·응답 허용과 시간, 판본 필드 정의 및 필수 필드, 기본 상호 인증 기록, BinConcat과 판본 상세, Key schedule의 표제별 전체 머리와 첫 값을 대조한다. 첫 값은 각각 GET_MEASUREMENT, RTT, [15:12], Version, BMAF0, 1, SPDM 1.1, Salt_0이다.
5. `Request ordering and message transcript computation rules for M1/M2`는 세 머리 `Requests`, `Implementation requirements`, `M1/M2=Concatenate (A, B, C)`와 첫 행의 `Reset`, `N/A`, `M1/M2=null` 여섯 칸 원문 전부를 확인한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| _attribute_title-01 정상 | 공통 머리가 있는 개별 구조, 열별 다른 표제 | 참이다. | 셀의 실제 서체 분할과 원문 표기를 구분해 대조한다. |
| _attribute_title-02 보류 | 표제·머리·첫 필드나 알고리즘 코드 불일치 | 거짓이다. | 같은 머리를 가진 다른 표제·숫자·칸 순서를 넣는다. |
| _attribute_title-03 요청 순서 | 요청 순서 표제와 세 열의 머리, 초기화 행 | 표제와 두 행이 모두 일치할 때 참이다. | M1/M2 글자·띄어쓰기·첫 요청과 초기값을 바꿔 확인한다. |
| attribute-major | 공통 필드의 앞부분과 뒷부분 | 큰 버전 필드의 첫 구획만 연결 | 같은 열에서 [3:0]과 Minor를 대조한다. |
