# _drawing_label 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose._drawing_label`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: 확인된 구성도 안에서 굵은 장치명과 기능 이름을 별도 표제와 구별한다.
- 호출 형태: 모듈 내부 일반 함수
- 실행 형태: 동기 일반 호출

## 범위·전제·실행 환경

[../design.md](../design.md)의 Python 3.12 가상환경을 사용한다.

## 참조 계약

- [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md)의 원문 줄의 순서와 문자 계약을 따른다.

## 사용 조건과 보장

- 사용 전 조건: 그림 종류가 확인됐고 전체 문구가 원래 영역 안에 있으며 번호나 다른 적격 연결 대상이 없다.
- 정상 완료 시 보장: 도해 제목에 대응하는 이름만으로 구성된 내부 문구일 때만 참이다.
- 실패 시 보장: 입력을 수정하지 않는다. 계약 위반 등 예기치 않은 예외는 호출자에게 전달한다.
- 호출자 책임: 표제의 위치·번호·적격 상대와 문자 제외 여부를 먼저 확인한다.

## 호출 정의

```python
def _drawing_label(title: str, lines: tuple[Line, ...]) -> bool:
    ...
```

## 매개변수

### 필수 매개변수

- `title`
  - 타입: `str`
  - 전달 방식: 위치 또는 이름
  - 의미: 도해의 캡션 본문
  - 제약: 번호가 있는 Figure 표제다.
- `lines`
  - 타입: `tuple[Line, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미: 장치명으로 추정되는 내부 줄
  - 제약: 원래 줄 순서로 전달한다.

## 반환값

`bool`. 캡션이 내부 이름에 해당하면 참이며 공백뿐이거나 다른 문구가 있으면 거짓이다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md) | 원문 줄의 순서와 문자 | 계약·선언 | 구현 착수 전 |

## 상세 동작

1. 도해 제목의 양끝과 연속 공백을 정리해 한 칸씩만 남긴다. 모든 줄의 단어를 한 칸씩 띄워 잇는다. 문구가 비면 거짓이다.
2. Expansion Connectors가 있는 제목이면 Carrier, M.2, NVMe, Storage, Device의 단어만 허용한다.
3. Telemetry Log Example이 있으면 Block Number와 Telemetry Host-Initiated Data Areas 중 하나만 허용한다. Queue Pair Example, 1:1 Mapping으로 끝나는 제목이면 Host, Controller, Controller Mgmt, Core와 한 칸 뒤의 십진수 또는 N-1 중 하나만 허용한다. Queue Pair Example, n:1 Mapping으로 끝나면 Host, Controller, Controller Mgmt, Core A, Core B 중 하나만 허용한다. Single Root I/O Virtualization (SR-IOV)이 있으면 Physical Function 뒤의 정수나 Virtual Function 뒤의 괄호로 감싼 정수 쌍을 허용한다. 정수는 ASCII 십진수이며 쌍은 공백 없이 쉼표로 구분한다.
4. Domain Structure가 있으면 PCI Function 뒤의 정수 또는 Fabric을 허용한다. NVM Express Controller 또는 NVM Subsystem with Two Controllers가 있으면 PCI Function 뒤의 정수만 허용한다. Figure 뒤에 0으로 시작하지 않는 한 자리에서 네 자리까지의 ASCII 십진수와 `: NVM Subsystem with One Administrative Controller`가 이어진 제목이면 Administrative controller만 허용한다.
5. 기능 이름은 한 개 이상이며 여러 개면 공백 한 칸으로 구분한다. 나열한 형식 외에는 거짓이다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| drawing-name | 장치명·여러 가상 기능 이름·포트 도해의 PCI 기능 | 참 | MI 그림 6과 Base 그림 16~19·75·76의 줄을 비교한다. |
| drawing-admin | 한 개의 관리 컨트롤러 그림과 내부 이름 | Administrative controller에만 참 | 단어와 대소문자, 번호, 주변 문구를 바꿔 확인한다. |
| drawing-title | 비어 있는 줄, 다른 설명이나 제목, 잘못된 번호 형식 | 거짓 | 문구와 캡션을 바꾸어 확인한다. |
