# _group_headings 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose._group_headings`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: 전체 열에 걸친 분류 행과 실제 열 이름을 구분한다.
- 호출 형태: 모듈 내부 일반 함수
- 실행 형태: 동기 일반 호출
- 분해 검토: 판본마다 다른 머리와 분류를 같은 열·셀·직접 원문 검사 뒤에 판별한다. 분류별로 분리하면 한 행과 두 행을 구별하는 불변 조건과 호출자의 선행 확인을 중복하므로 표제·분류명·첫값의 대조는 한 함수 안에 둔다.

## 범위·전제·실행 환경

[../design.md](../design.md)의 Python 3.12 가상환경을 사용한다.

## 참조 계약

- [../../../01-types/21-cell/design.md](../../../01-types/21-cell/design.md)의 셀 위치·병합·표시 내용 계약을 따른다.
- [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md)의 원문 쪽·위치와 문자 순서 계약을 따른다.

## 사용 조건과 보장

- 사용 전 조건: 표의 격자가 있고 각 행의 글꼴과 본문을 판독했다.
- 정상 완료 시 보장: 첫 행의 열 이름과 그 뒤 구간 제목 및 첫 데이터가 모두 맞을 때만 참이다.
- 실패 시 보장: 입력을 수정하지 않는다. 계약 위반 등 예기치 않은 예외는 호출자에게 전달한다.
- 호출자 책임: 첫 행만 반복 머리글로 삼고 분류 행의 모든 원문을 표 안에 남긴다.

## 호출 정의

```python
def _group_headings(
    cells: list[Cell], columns: int, count: int, *, identify: bool = False, caption: str = "",
) -> bool:
    ...
```

## 매개변수

### 필수 매개변수

- `cells`
  - 타입: `list[Cell]`
  - 전달 방식: 위치 또는 이름
  - 의미: 한 격자의 셀들
  - 제약: 위첨자 판독을 마친 표의 모든 셀이다.
- `columns`
  - 타입: `int`
  - 전달 방식: 위치 또는 이름
  - 의미: 표의 열 수
  - 제약: 양수다.
- `count`
  - 타입: `int`
  - 전달 방식: 위치 또는 이름
  - 의미: 굵기로 추정한 선두 머리행 수
  - 제약: 0부터 이어지는 행의 개수다.

### 선택 매개변수

- `identify`
  - 타입: `bool`
  - 전달 방식: 이름 전용
  - 기본값: `False`
  - 의미·제약: NVMe Base 전체 범위에서 표제와 대응하는 Identify Controller 세 열 또는 CNS Values 여섯 열의 최상위 격자를 확인한 때만 참이다.
- `caption`
  - 타입: `str`
  - 전달 방식: 이름 전용
  - 기본값: `""`
  - 의미·제약: NVMe Base의 전체 범위에서만 알려진 외곽과 단일 표제의 최상위 표에 원문 그대로 전달한다. 그 밖에는 빈 문자열이다.

## 반환값

전체 폭의 중간 제목이 열 이름과 구별된 경우에만 참인 bool이다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/21-cell/design.md](../../../01-types/21-cell/design.md) | 셀 위치·병합·표시 내용 | 계약·선언 | 구현 착수 전 |
| [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md) | 원문 쪽·위치와 문자 순서 | 계약·선언 | 구현 착수 전 |

## 상세 동작

1. 두 열 이상, 머리행 후보 2~3개만 검사한다. 첫 행은 모든 열에 걸친 개별 칸, 그 뒤 머리행 후보는 행마다 표 전체 폭의 단일 칸이어야 한다. 바로 다음 행의 첫 칸도 단일 칸이다. 해당 칸은 모두 읽힌 수평의 본문 근거가 있고 중첩 표가 없어야 한다.
2. 열 이름의 공백을 정리한다. Bits와 Description이면 마지막 분류명은 Command Dword와 한두 자리 숫자이고 선택적으로 앞에 비트 수와 Guard Protection Information이 온다. 비트 범위의 양 끝 값은 한두 자리이며 31 이하부터 같거나 작은 값으로 끝나야 한다.
3. 이외에는 하나의 분류 행만 허용한다. Bytes와 Description 사이에는 I/O1·Admin1·Disc1 세 열을 함께 둘 수 있다. 분류명은 대문자로 시작하고 영문 단어 사이에는 공백이 하나씩 있어야 한다. Fields, Header 또는 Capabilities and Features로 끝나고 첫 데이터가 0이나 00 또는 00에서 시작하는 두 자리 바이트 범위여야 한다. `identify`가 참인 O/M 단일 지원 열에서 번호 1이 별도 줄이거나 세 지원 열의 번호 1이 모두 별도 줄이면 읽은 열 이름에 한 칸씩 공백이 있다. 이 형태는 Controller Capabilities and Features와 첫 바이트 01:00을 함께 확인한다.
   - 단독 Header가 전폭 한 칸이면 해당 표제에 맞는 첫 데이터 행의 모든 칸도 본다. Tracked Memory Change의 00과 Power Measurement의 0은 버전 설명의 첫 문장까지 구분한다. Discovery Information Management의 Data는 Bytes·O/M1·Description 다음 03:00·M과 Total Data Length를 대조한다. 표제·너비·번호·본문이 다르면 새로운 판정을 적용하지 않는다.
   - Voltage Measurement Log Page의 첫 구획 Header에서는 0과 Voltage Measurement Generation Number (VMGN)을 대조한다. 뒤의 Overvoltage and Undervoltage 구획에서는 33:32와 Overvoltage (OVOL) 및 안표 하나를 확인한다. 두 구획 모두 반복되는 열 이름 아래에 본문으로 남긴다.
   - Command and Feature Lockdown Log Page – Enhanced의 Header는 버전 0 설명을 확인하면 바이트·설명 아래 전폭 분류로 보존한다.
   - ANA Group Descriptor format의 Header와 Namespace Identifier List는 Bytes와 Description 아래의 본문 구획이다. 첫 바이트 03:00과 ANA Group ID, 35:32와 Namespace Identifier 0의 첫 설명을 각각 대조한다.
4. CNS Value 표의 일곱 열은 O/M1, Definition, NSID2, CNTID3, CSI4와 Reference Section을 확인한다. 열 이름의 공백을 정리한 뒤 네 위첨자 앞에 모두 한 칸씩 있는 경우도 허용하되 원문에는 손대지 않는다. Active Namespace Management 뒤 첫값은 00h다. `identify`가 참인 여섯 열은 CSI가 없고 O/M 1에만 번호 앞 공백이 있는 경우에 같은 분류명과 첫값을 확인한다.
5. Value와 Definition의 온도 전환 분류는 High Temperature Transitions와 1h를 확인한다. STS Value, LBST/ELBST Bit Size, ILBRT/EILBRT Bit Size는 16b Guard Protection Information과 0을 확인한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| group | 전체 폭 분류명과 비트·바이트·식별 값, 다단 제목 또는 일부 열만 합친 반례 | 열 이름만 머리행으로 남길 수 있는 경우를 구분한다. | 열 순서·범위·분류명·첫값과 병합 위치를 바꾸고 실제 쪽 경계에서 반복되는 열 이름을 대조한다. |
| group-header | 2열·3열의 Header 분류명과 그 뒤의 버전 또는 길이 | 실제 열 이름 한 행만 반복한다. | 세 표제와 번호·설명을 엇바꾸고 안표나 미판독 셀이 있는 경우를 대조한다. |
| voltage-header | 전압 측정 로그의 두 구획과 그 아래 세대 번호 또는 상한 측정값 | 각각 분류명을 보존하고 Bytes와 Description만 반복한다. | 앞쪽의 0과 뒤의 33:32 및 안표를 확인하고 표제가 다른 경우도 대조한다. |
| lockdown-header | 확장 잠금 로그에서 본문 분류가 반복 머리 아래에 있음 | 처음에 인쇄된 Header와 뒤의 설명이 남는다. | 기본 형식과 확장 형식의 머리 및 0·버전 문구를 확인한다. |
| group-ana | ANA의 전폭 구획과 식별자 목록 머리 | 구획은 남기고 Bytes와 Description만 반복으로 처리한다. | 두 구획의 번호나 명칭을 바꾼 경우와 별도 표제를 함께 확인한다. |
