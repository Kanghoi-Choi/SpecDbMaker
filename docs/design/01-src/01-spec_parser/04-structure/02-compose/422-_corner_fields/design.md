# spec_parser.structure.compose._corner_fields 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose._corner_fields`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: NVMe Base의 장치 상태·이벤트 코드·컨트롤러 목록 및 기록·조닝 명령 표제와 실제 머리·첫 열·필드 순서를 대조한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출. 제너레이터가 아니다.

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md#범위전제실행-환경)의 Python 3.12 가상환경과 도구 버전을 적용한다.

## 사용 조건과 보장

- 사용 전 조건: 읽을 값은 한 표의 칸별 원문이며 공백을 보존한다.
- 정상 완료 시 보장: 지정한 모든 조건을 만족할 때에만 참이다.
- 실패 시 보장: 근거가 모자라거나 충돌하면 거짓이다. 예기치 않은 내부 예외는 호출자에게 전달한다.
- 호출자 책임: 인쇄한 행·열과 문자의 실제 순서가 맞는지 확인하고 원문에 없는 문자를 보충하지 않는다.

## 호출 정의

```python
def _corner_fields(title: str, rows: tuple[tuple[str, ...], ...]) -> bool:
    ...
```

모듈 함수이므로 암묵적인 수신 객체가 없다. 모든 인자는 선언 순서를 따르며 생략할 수 없다.

## 매개변수

### 필수 매개변수

- `title`
  - 타입: `str`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 번호를 포함한 단독 표제의 원문 전체
- `rows`
  - 타입: `tuple[tuple[str, ...], ...]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 칸의 원문을 행·열 순서대로 묶은 값. 각 칸의 공백을 그대로 유지한다.

## 반환값

- 정확한 타입: `bool`
- 지정한 모든 조건을 만족할 때에만 참이다.
- 근거가 모자라거나 충돌하면 거짓이다.

## 상태·외부 변화

입력과 그 내부 자료를 변경하지 않는다. 파일이나 네트워크에 접근하지 않는다.

## 상세 동작

1. 표제는 Figure와 0으로 시작하지 않는 네 자리 이내의 양수, 콜론과 공백, 표 이름 및 끝 공백 순이어야 한다. 빈 행과 빈 칸은 허용하지 않는다.
2. Offset 06h의 STS 장치 상태는 Bits·Type·Reset·Description 네 열과 15, 14, 13, 12, 11, 10:09, 08 순의 일곱 행이다. Type은 RWC, RWC/RO, RWC, RWC, RO, RO, RWC이며 Reset은 10:09의 Impl Spec 외에는 0b다. 설명의 괄호 안 약어는 DPE·SSE·RMA·RTA·STA·DEVT·DPD 순이다.
3. 두 열은 둘째 머리가 Description이어야 한다. Log User Data Changes의 Management Operation Specific Field는 Bits와 15:04, 03:00 순이며 Reserved 다음의 설명이 Logging Action으로 시작해 값·정의의 머리 및 0h·1h의 정지·시작 표기, 끝의 2h to Fh와 Reserved 및 공백 두 개를 갖는다.
4. Fabric Zoning Send 또는 Receive의 Command Dword 10은 Bits와 31:00 두 행이며 Zoning Data Key 설명에서 각각의 명령 약어 FZS 또는 FZR과 DDC·CDC를 대조한다. 끝의 current Zoning operation 다음에는 마침표가 있거나 없고 끝 공백도 확인한다.
5. Vendor Specific Event Data Type Codes는 Code·Description 머리 아래 00h부터 04h와 05h to FFh가 순서대로 나온다. 양끝은 Reserved이며 중간에는 Event Name·ASCII String·Binary·Signed Integer 설명이 와야 한다.
6. Controller List Format은 Bytes·Description 머리 아래 (N*2+3):(N*2+2)와 Identifier N 설명 한 행이다. 설명이 원래 안내 문구로 끝나고 모든 칸의 끝 공백이 맞아야 한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| corner-fields | 장치 상태·이벤트 코드·목록의 세 표제, 인쇄 순서대로 얻은 각 칸의 값 | 대응한 값이 맞는 경우만 참 | 다른 표와의 교환, 순서 변경, 우측 열 누락, 행 추가, 인용된 표 제목과 불완전한 머리를 대조한다. |
| corner-command | 기록 동작과 패브릭 조닝의 전송·수신 명령 | 해당 머리글과 비트 번호 및 설명이 모두 맞을 때만 참 | FZR과 FZS의 교환, 숫자·끝 공백과 필드 이름의 차이를 비교한다. |
