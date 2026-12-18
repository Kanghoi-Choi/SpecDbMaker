# _telemetry_ranges 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose._telemetry_ranges`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: 텔레메트리 예시에서 데이터 영역과 블록 번호 및 주석의 범위를 대조한다.
- 호출 형태: 모듈 내부 일반 함수
- 실행 형태: 동기 일반 호출

## 범위·전제·실행 환경

[../design.md](../design.md)의 Python 3.12 가상환경을 사용한다.

## 참조 계약

- [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md)의 원문 문자·위치·회전 계약을 따른다.

## 사용 조건과 보장

- 사용 전 조건: 테두리 안쪽의 표제를 분리하고 본체와 주석 문자를 원문 순서로 모았다.
- 정상 완료 시 보장: 해당 표제에 맞는 데이터 영역과 표시된 모든 블록 구간이 주석 내용과 일치해야 참이다.
- 실패 시 보장: 입력을 수정하지 않는다. 계약 위반 등 예기치 않은 예외는 호출자에게 전달한다.
- 호출자 책임: 머리 칸과 세로 화살표 위치, 영역·캡션 관계를 확인한다.

## 호출 정의

```python
def _telemetry_ranges(title: str, chars: tuple[Char, ...]) -> bool:
    ...
```

## 매개변수

### 필수 매개변수

- `title`
  - 타입: `str`
  - 전달 방식: 위치 또는 이름
  - 의미: 도해의 캡션 본문
  - 제약: 번호가 있는 Figure 표제다.
- `chars`
  - 타입: `tuple[Char, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미: 도해에 속하는 원문 문자
  - 제약: 문자 번호가 이어지고 도해 안의 원래 순서를 따른다.

## 반환값

`bool`. 지원하는 두 텔레메트리 로그 도해 이외에는 거짓이다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md) | 원문 문자·위치·회전 | 계약·선언 | 구현 착수 전 |
| [../14-_source_sequence/design.md](../14-_source_sequence/design.md) | 누락 없이 한 페이지에서 이어지는 원문 확인 | 계약·선언 | 호출부 작성 전 |
| [../14-_source_sequence/design.md](../14-_source_sequence/design.md) | 누락 없이 한 페이지에서 이어지는 원문 확인 | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |
| [../153-_telemetry_rows/design.md](../153-_telemetry_rows/design.md) | 본문 열과 주석의 좌표 대조 | 계약·선언 | 호출부 작성 전 |
| [../153-_telemetry_rows/design.md](../153-_telemetry_rows/design.md) | 본문 열과 주석의 좌표 대조 | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |

## 상세 동작

1. 캡션과 본문은 비교할 때 양끝 공백을 없애고 내부 공백을 한 칸으로 바꾼다. 캡션은 Figure와 ASCII 십진수 뒤 쌍점, Telemetry Log Example, en dash 또는 하이픈, All Data Areas 또는 Data Area 2, Populated 순서다. 쌍점 앞을 제외하고 단어 사이에는 한 칸씩 둔다.
2. 본문과 주석은 0°이고 원문 문자가 이어져야 한다. [../153-_telemetry_rows/design.md](../153-_telemetry_rows/design.md)에 전체 문자를 전달해 위치가 확인되어야 하며 Block Number와 Telemetry Host-Initiated Data Areas 머리 칸으로 시작한다. 블록 경계 번호는 맨 앞이 0이 아닌 ASCII 숫자 1~3자리 뒤에 쉼표와 숫자 세 자리가 최대 세 차례 반복되는 표기다.
3. Data Area 2 제목이면 1과 1보다 큰 끝 번호, 1번 영역의 (empty), 별표가 붙은 2·3번 영역 순서다. 별표 주석에서 Data Area 2 다음의 쉼표는 선택이다. and Data Area 3과 함께 블록 1부터 끝 번호까지의 동일 데이터를 설명한다.
4. All Data Areas 제목이면 1과 첫 경계 뒤에 1·2·3번 영역이 별표를 갖는다. 둘째 경계 뒤의 2·3번은 더하기와 continued, 셋째 경계 뒤의 3번은 continued다. 모든 영역 이름은 Data Area와 번호를 띄워 쓴다.
5. 별표 주석은 Data Area 1, Data Area 2, and Data Area 3의 블록 1부터 첫 경계까지, 더하기 주석은 Data Area 2 and Data Area 3의 첫 경계 다음부터 둘째 경계까지이다. 1과 세 경계는 오름차순이다. 각 주석에서 영역 나열 뒤에 contain the same telemetry data in blocks, 시작, through, 끝 번호와 마침표가 온다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| telemetry-data | 모든 영역 채움 또는 일부 비어 있는 경우와 일치하는 주석 | 참 | Base 그림 475·476의 영역 번호 및 본문과 주석 숫자를 대조한다. |
| telemetry-broken | 순번 누락, 블록 경계 중복, 주석 기호·내용 불일치 | 거짓 | 블록 번호와 실제 주석 문자를 바꿔 확인한다. |
