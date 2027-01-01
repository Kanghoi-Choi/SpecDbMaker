# spec_parser.structure.nvm_boundaries._controller_fields 설계

상위 문서는 [../design.md](../design.md)이다.

## 요약

- 종류는 일반 함수이다.
- 이름은 `spec_parser.structure.nvm_boundaries._controller_fields`이고 구현 위치는 [../../../../../../../src/spec_parser/structure/nvm_boundaries.py](../../../../../../../src/spec_parser/structure/nvm_boundaries.py)이다.
- 판본별로 첫째 바이트부터 4095까지의 필드 이름·O/M과 안표 유무를 정한다.
- 수신 객체 없이 동기적으로 호출한다. 중간 값을 산출하지 않는다.

## 범위·전제·실행 환경

Python 3.12 가상환경에서 [../design.md](../design.md)의 경계를 따른다.

## 참조 계약

판본 문자열과 내장 자료형만 사용한다.

## 사용 조건과 보장

호출자는 확인한 NVM Command의 아홉 판본 중 하나를 넘긴다. 계약을 지킨 입력의 판정 근거가 부족하면 보류한다. 입력 계약 위반 등에 따른 예기치 않은 오류는 전파한다.

## 호출 정의

```python
def _controller_fields(version: str) -> tuple[tuple[str, str, str, bool], ...]:
    ...
```

암묵적으로 전달하는 인자와 가변 인자는 없다.

## 매개변수

### 필수 매개변수

| 이름 | 타입 | 전달 방식 | 의미·제약 |
| --- | --- | --- | --- |
| `version` | `str` | 위치 또는 이름 | 판본 식별자 |

## 반환값

반환 타입은 `tuple[tuple[str, str, str, bool], ...]`이다. 각 행의 바이트 표시, O/M, 설명 접두부 및 안표 필요 여부를 순서대로 반환한다. 첫 두 값은 끝 공백을 빼고 반환한다.

## 상태·외부 변화

입력과 문자·표시·위치·근거를 수정하지 않는다. 외부 자료를 열지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| 없음 | 내장 자료형과 인쇄 정의만 사용한다. | 별도 준비 없음 | 해당 없음 |

## 상세 동작

1. 공통 여섯 행의 바이트와 이름은 `00 Verify Size Limit (VSL)`, `01 Write Zeroes Size Limit (WZSL)`, `02 Write Uncorrectable Size Limit (WUSL)`, `03 Dataset Management Ranges Limit (DMRL)`, `07:04 Dataset Management Range Size Limit (DMRSL)`, `15:08 Dataset Management Size Limit (DMSL)`이다. 모두 O다.
2. 1.1~1.3은 `16 Key Per I/O Capabilities (KPIOCAP)`, `17 Write Zeroes With Deallocate Size Limit (WZDSL)`, `19:18 Admin Optional Command Support (AOCS)`, `23:20 Version (VER)`, `24 LBA Migration Queue Format (LBAMQF)` 순이다. 19:18·23:20만 M이고 나머지는 O다. 16·19:18·24는 설명 안에 표가 하나씩 있다.
3. 1.3은 `25 Rate Limiting Attributes (RLA)`, `27:26 Soft Limit Maximum Controllers (SLMC)`가 이어진다. 두 행 모두 O이고 25에만 안표가 있다. 모든 이름 뒤에는 콜론과 공백 한 칸을 붙인다. 마지막 예약 행은 1.0 계열 4095:16, 1.1과 1.2는 4095:25, 1.3은 4095:28이다. 표시 `Reserved `, 구분 M이며 안표는 없다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| 01 공통·확장 필드 | 1.0부터 1.3까지의 판본 | 각각 7·12·14개 본문 행 | 구형·중간·최신 인쇄에서 빠짐없는 바이트와 선택 여부, 안표 개수를 대조한다. |
| 02 변경 지점 | 1.0e, 1.1, 1.2, 1.3 | 예약 시작 바이트가 16·25·25·28 | 위치 25와 27:26의 두 행이 마지막 판에서만 생기는지 확인한다. |
