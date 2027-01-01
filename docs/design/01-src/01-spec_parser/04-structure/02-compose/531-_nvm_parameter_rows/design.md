# spec_parser.structure.compose._nvm_parameter_rows 설계

상위 문서는 [../design.md](../design.md)이다.

## 요약

- 종류는 일반 함수이다.
- 이름은 `spec_parser.structure.compose._nvm_parameter_rows`이고 구현 위치는 [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)이다.
- 쪽 아래 두 매개변수와 쪽 위 여섯 매개변수를 각각 행 간격과 원문 번호로 확인한다.
- 수신 객체 없이 동기적으로 호출한다. 중간 값을 산출하지 않는다.

## 범위·전제·실행 환경

Python 3.12 가상환경에서 [../design.md](../design.md)의 경계를 따른다.

## 참조 계약

- [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md)에서 한 줄의 원문과 표시 및 위치 계약을 따른다.
- [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md)에서 쪽 크기·번호와 실패 상태 계약을 따른다.
- [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md)에서 문자별 글꼴·좌표·방향과 원문 ID 계약을 따른다.
- [../14-_source_sequence/design.md](../14-_source_sequence/design.md)에서 같은 쪽의 끊김 없는 원문 순번 계약을 따른다.
- [../530-_nvm_parameter_row/design.md](../530-_nvm_parameter_row/design.md)에서 한 행의 기준점과 원문 판독 계약을 따른다.
- [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md)에서 다른 획 계약을 따른다.
- [../../../01-types/07-imagebox/design.md](../../../01-types/07-imagebox/design.md)에서 겹친 이미지 계약을 따른다.
- [../../../01-types/08-tablecandidate/design.md](../../../01-types/08-tablecandidate/design.md)에서 겹친 표 계약을 따른다.

## 사용 조건과 보장

호출자는 NVM Command 1.0 전체 범위에서 표 추출이 실패하지 않은 쪽을 제공한다. 계약을 지킨 입력의 판정 근거가 부족하면 보류한다. 입력 계약 위반 등에 따른 예기치 않은 오류는 전파한다.

## 호출 정의

```python
def _nvm_parameter_rows(page: LayoutPage, first: bool) -> tuple[tuple[Line, ...], ...]:
    ...
```

암묵적으로 전달하는 인자와 가변 인자는 없다.

## 매개변수

### 필수 매개변수

| 이름 | 타입 | 전달 방식 | 의미·제약 |
| --- | --- | --- | --- |
| `page` | `LayoutPage` | 위치 또는 이름 | 원문 배치 |
| `first` | `bool` | 위치 또는 이름 | 참이면 앞쪽의 하단 두 행, 거짓이면 다음 쪽의 상단 여섯 행 |

## 반환값

반환 타입은 `tuple[tuple[Line, ...], ...]`이다. 확인된 원본 줄을 행마다 왼쪽부터, 행은 위에서 아래로 반환한다. 한 조건이라도 맞지 않으면 빈 튜플이다.

## 상태·외부 변화

입력과 문자·표시·위치·근거를 수정하지 않는다. 외부 자료를 열지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md) | 한 줄의 원문과 표시 및 위치 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md) | 쪽 크기·번호와 실패 상태 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md) | 문자별 글꼴·좌표·방향과 원문 ID | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../14-_source_sequence/design.md](../14-_source_sequence/design.md) | 같은 쪽의 끊김 없는 원문 순번 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../530-_nvm_parameter_row/design.md](../530-_nvm_parameter_row/design.md) | 한 행의 기준점과 원문 판독 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md) | 다른 획 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/07-imagebox/design.md](../../../01-types/07-imagebox/design.md) | 겹친 이미지 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/08-tablecandidate/design.md](../../../01-types/08-tablecandidate/design.md) | 겹친 표 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |

## 상세 동작

1. 앞부분은 세로 좌표 660~700포인트에 Name과 Width, 뒷부분은 70~184포인트에 Poly, Init, RefIn, RefOut, XorOut, Check가 순서대로 있어야 한다. 열린 범위에 걸친 모든 줄의 위아래 위치가 닫힌 범위 안이고 그림·별도 표·다른 획이 겹치지 않아야 한다.
2. 윗높이가 같은 원문 줄을 묶는다. 각 행의 윗높이 차이는 19.24±0.04포인트다. 이 허용 한도에 10⁻⁹포인트를 더한다. 실제 조각과 위치를 이름별로 대조하고, 같은 쪽의 행을 순서대로 이은 전체 글자의 원문 번호도 연속해야 한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| 01 배치 | 서로 다른 두 쪽의 실제 행·분할 조각 | 두 행 또는 여섯 행 | 세 기준점과 원문 순서, 쪽의 경계를 확인한다. |
| 02 보류 | 다른 문단이나 획, 행 순서·간격·문자 번호 불일치 | 빈 튜플 | 한 행의 손상으로 해당 쪽 전체 행의 보류를 확인한다. |
