# spec_parser.structure.compose._nvm_fraction_lines 설계

상위 문서는 [../design.md](../design.md)이다.

## 요약

- 종류는 일반 함수이다.
- 이름은 `spec_parser.structure.compose._nvm_fraction_lines`이고 구현 위치는 [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)이다.
- 한 쪽에서 원문 번호와 글꼴을 대조해 두 분수가 있는 수식의 여섯 줄을 원문 순서로 찾는다.
- 수신 객체 없이 동기적으로 호출한다. 중간 값을 산출하지 않는다.

## 범위·전제·실행 환경

Python 3.12 가상환경에서 [../design.md](../design.md)의 경계를 따른다.

## 참조 계약

- [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md)에서 한 줄의 원문과 표시 및 위치 계약을 따른다.
- [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md)에서 쪽 크기·번호와 실패 상태 계약을 따른다.
- [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md)에서 문자별 글꼴·좌표·방향과 원문 ID 계약을 따른다.
- [../14-_source_sequence/design.md](../14-_source_sequence/design.md)에서 같은 쪽의 끊김 없는 원문 순번 계약을 따른다.
- [../../05-text/01-build_lines/design.md](../../05-text/01-build_lines/design.md)에서 원문에서 다시 만든 줄의 표시·식별자·위치와 근거 계약을 따른다.
- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)에서 분수선의 네 좌표 계약을 따른다.
- [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md)에서 쪽·위치와 원문 대응 계약을 따른다.
- [../527-_nvm_fraction_layout/design.md](../527-_nvm_fraction_layout/design.md)에서 분수 양쪽의 상대 위치와 기호 계약을 따른다.

## 사용 조건과 보장

호출자는 같은 절 안에서 두 분수선을 확인하고 이미 사용 중인 원문 ID를 합쳐 넘긴다. 계약을 지킨 입력의 판정 근거가 부족하면 보류한다. 입력 계약 위반 등에 따른 예기치 않은 오류는 전파한다.

## 호출 정의

```python
def _nvm_fraction_lines(page: LayoutPage, first: Box, second: Box, blocked: set[str]) -> tuple[Line, ...]:
    ...
```

암묵적으로 전달하는 인자와 가변 인자는 없다.

## 매개변수

### 필수 매개변수

| 이름 | 타입 | 전달 방식 | 의미·제약 |
| --- | --- | --- | --- |
| `page` | `LayoutPage` | 위치 또는 이름 | 분수선과 원문이 있는 쪽 |
| `first` | `Box` | 위치 또는 이름 | 왼쪽 분수선 상자 |
| `second` | `Box` | 위치 또는 이름 | 오른쪽 분수선 상자 |
| `blocked` | `set[str]` | 위치 또는 이름 | 제외 또는 이미 배정한 문자 ID |

## 반환값

반환 타입은 `tuple[Line, ...]`이다. 한 식의 근거가 모두 확인되면 원문 순서의 여섯 줄이다. 모호하거나 근거가 부족하면 빈 튜플이다.

## 상태·외부 변화

입력과 문자·표시·위치·근거를 수정하지 않는다. 외부 자료를 열지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md) | 한 줄의 원문과 표시 및 위치 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md) | 쪽 크기·번호와 실패 상태 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md) | 문자별 글꼴·좌표·방향과 원문 ID | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../14-_source_sequence/design.md](../14-_source_sequence/design.md) | 같은 쪽의 끊김 없는 원문 순번 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../05-text/01-build_lines/design.md](../../05-text/01-build_lines/design.md) | 원문에서 다시 만든 줄의 표시·식별자·위치와 근거 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md) | 분수선의 네 좌표 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md) | 쪽·위치와 원문 대응 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../527-_nvm_fraction_layout/design.md](../527-_nvm_fraction_layout/design.md) | 분수 양쪽의 상대 위치와 기호 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |

## 상세 동작

1. 분수선 윗변의 위 16포인트에서 아래 15포인트까지의 열린 구간에 걸친 줄은 정확히 여섯 개여야 한다. 같은 쪽에 직접 인쇄한 가로 방향의 굵지 않은 일반 줄로 각각 문자가 있어야 한다.
2. 각 첫 문자의 ID 길이와 사전 순서로 정렬한 뒤, 이어 붙인 모든 원문 ID가 현재 쪽에서 연속하는지 대조한다. 제외·배정 문자, 0도 이외 방향, 단위행렬과 다른 선형 성분, 한 글자가 아니거나 면적이 없는 문자를 거부한다. 한 줄씩 다시 만든 결과가 원래와 같아야 한다. 두 선의 위치와 여섯 부분의 기호 및 인쇄 형태를 확인한다.
3. 마지막은 ArialMT 공백 하나이고 나머지는 ABCDEE+CambriaMath다. 숫자 6·4는 7.02포인트 위첨자로 윗변보다 14.3±0.1포인트 위에서 시작한다. 괄호는 10.02 또는 10.98포인트, 그 밖은 10.02포인트다. 크기 오차는 0.01포인트다. 모든 오차 한도에 10⁻⁹포인트를 더한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| 01 원문 순서 | 좌표 순서와 원문 순서가 다른 여섯 부분 | 분자·분모·가운데·분자·분모·공백 | 원문 ID와 위첨자·프라임을 확인한다. |
| 02 근거 손실 | 제외·중복·누락·글꼴·방향·가짜 매핑·이웃 글자 | 빈 튜플 | 한 조건씩 변형해 보류를 확인한다. |
