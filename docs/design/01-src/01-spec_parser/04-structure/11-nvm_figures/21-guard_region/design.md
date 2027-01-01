# spec_parser.structure.nvm_figures.guard_region 설계

상위 문서는 [../design.md](../design.md)이다.

## 요약

- 종류는 일반 함수이다.
- 이름은 `spec_parser.structure.nvm_figures.guard_region`이고 구현 위치는 [../../../../../../../src/spec_parser/structure/nvm_figures.py](../../../../../../../src/spec_parser/structure/nvm_figures.py)이다.
- 보호 정보 배치도의 표제와 세 구간 및 바깥 눈금을 한 원문 영역으로 묶는다.
- 수신 객체 없이 동기적으로 호출한다. 중간 값을 산출하지 않는다.

## 범위·전제·실행 환경

Python 3.12 가상환경에서 [../design.md](../design.md)의 경계를 따른다.

## 참조 계약

- [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md)에서 한 줄의 원문과 표시 및 위치 계약을 따른다.
- [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md)에서 쪽 크기·번호와 실패 상태 계약을 따른다.
- [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md)에서 문자별 글꼴·좌표·방향과 원문 ID 계약을 따른다.
- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)에서 가로와 세로의 양끝 좌표 계약을 따른다.
- [../../../01-types/08-tablecandidate/design.md](../../../01-types/08-tablecandidate/design.md)에서 격자의 외곽과 셀 경계 계약을 따른다.
- [../01-_printed_block/design.md](../01-_printed_block/design.md)에서 그림 표제와 연속한 원문 번호 계약을 따른다.
- [../19-_guard_frame/design.md](../19-_guard_frame/design.md)에서 실제 격자와 획의 일치 계약을 따른다.
- [../20-_guard_words/design.md](../20-_guard_words/design.md)에서 영역 이름과 두 축의 원문 계약을 따른다.

## 사용 조건과 보장

호출자는 NVM Command 1.0 전체 범위에서 표 검출 실패가 없는 쪽의 독립 후보를 주고, 반환 후 다른 표제·그림·표·절 제목과의 간섭 및 유일한 소속을 확인한다. 계약을 지킨 입력의 판정 근거가 부족하면 보류한다. 입력 계약 위반 등에 따른 예기치 않은 오류는 전파한다.

## 호출 정의

```python
def guard_region(page: LayoutPage, titles: tuple[Line, ...], table: TableCandidate, excluded: set[str]) -> Box | None:
    ...
```

암묵적으로 전달하는 인자와 가변 인자는 없다.

## 매개변수

### 필수 매개변수

| 이름 | 타입 | 전달 방식 | 의미·제약 |
| --- | --- | --- | --- |
| `page` | `LayoutPage` | 위치 또는 이름 | 한 쪽의 원문 글자와 인쇄선 |
| `titles` | `tuple[Line, ...]` | 위치 또는 이름 | 번호 있는 그림 표제 한 줄 또는 두 줄 |
| `table` | `TableCandidate` | 위치 또는 이름 | 그림 안쪽의 세 칸으로 보인 단독 격자 |
| `excluded` | `set[str]` | 위치 또는 이름 | 본문에서 제외한 원문 문자 ID |

## 반환값

반환 타입은 `Box | None`이다. 원본 선과 공백까지 포함한 모든 글자의 전체 외곽이다. 일부 표시만 맞거나 판단이 모호하면 None이다.

## 상태·외부 변화

입력과 문자·표시·위치·근거를 수정하지 않는다. 외부 자료를 열지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md) | 한 줄의 원문과 표시 및 위치 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md) | 쪽 크기·번호와 실패 상태 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md) | 문자별 글꼴·좌표·방향과 원문 ID | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md) | 가로와 세로의 양끝 좌표 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/08-tablecandidate/design.md](../../../01-types/08-tablecandidate/design.md) | 격자의 외곽과 셀 경계 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../01-_printed_block/design.md](../01-_printed_block/design.md) | 그림 표제와 연속한 원문 번호 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../19-_guard_frame/design.md](../19-_guard_frame/design.md) | 실제 격자와 획의 일치 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../20-_guard_words/design.md](../20-_guard_words/design.md) | 영역 이름과 두 축의 원문 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |

## 상세 동작

1. 정상 612×792포인트이고 여백 번호가 없는 쪽에서 실제 줄로 주어진 굵은 그림 표제와 조각·매핑·번호를 확인한다. 첫 줄은 캡션이다. 표제는 `Figure `와 0으로 시작하지 않는 ASCII 십진 1~4자리 번호 및 콜론 다음 한 칸, `16b`, `32b`, `64b` 중 하나와 ` Guard Protection Information Format`이다. 16비트는 ` when STS field is cleared to 0h` 또는 ` when STS field is non-zero`가 붙는다. 마지막 공백 하나까지 일치한다. `non-` 뒤에서만 다음 줄 `zero `를 허용한다.
2. 표제 끝에서 격자 시작까지 32~34포인트이며 표제 끝부터 격자 아래 1.5포인트까지 다른 이미지나 표 후보가 없어야 한다. 이 높이의 실제 획으로 구한 외곽과 격자를 대조한다. 길이 비교의 경계에 10⁻⁹포인트를 더 허용한다.
3. 해당 높이에 걸친 줄의 문자를 표제 바로 뒤부터 원문 번호순으로 확인한다. ID는 끊김·중복·제외 없이 같은 쪽이어야 한다. 회전 0도, 단위 선형 성분, 9±0.01포인트 ArialMT 한 글자씩이며 ASCII 공백만 허용한다. STS를 비운 16비트는 125자, 나머지 16비트는 129자, 32·64비트는 167자다.
4. 글자 상자는 표제 아래부터 그림 하단의 허용 구간 안에 있고 가로로는 테두리 왼쪽 64, 오른쪽 40포인트 이내다. 눈금·용어·번호 대조가 모두 통과해야 한다. 사각형 대조에서 반올림한 좌표는 범위 계산에 쓰지 않는다. 원래 획과 글자 상자를 모두 포함하는 최소 외곽을 돌려준다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| 01 한 줄·두 줄 표제 | 네 형식과 양옆의 공백 | 도해 전체의 외곽 | 위치·눈금과 문자 수, 원문 ID와 겹침을 대조한다. |
| 02 보류 | 다른 표·그림·범위·글자·선과 모호한 대상 | None | 독립된 반례와 인접 표·본문으로 확인한다. |
