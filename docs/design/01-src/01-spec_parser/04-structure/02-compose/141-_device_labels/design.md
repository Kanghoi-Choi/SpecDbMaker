# _device_labels 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose._device_labels`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: NVMe 관리 장치 그림의 캡션과 계층·장치·슬롯·서비스 관계를 대조한다.
- 호출 형태: 모듈 내부 일반 함수
- 실행 형태: 동기 일반 호출

## 범위·전제·실행 환경

[../design.md](../design.md)의 Python 3.12 가상환경을 사용한다.

## 참조 계약

- [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md)의 원문 문자·위치·회전 계약을 따른다.

## 사용 조건과 보장

- 사용 전 조건: 그림에 속하는 문자를 원문 순서로 모았다.
- 정상 완료 시 보장: 제목이 가리키는 구성에 필요한 이름과 반복 수가 모두 확인된 경우만 참이다.
- 실패 시 보장: 입력을 수정하지 않는다. 계약 위반 등 예기치 않은 예외는 호출자에게 전달한다.
- 호출자 책임: 문자 순서와 구성도의 기하 조건 및 눈에 보이는 여백을 확인한다.

## 호출 정의

```python
def _device_labels(title: str, chars: tuple[Char, ...]) -> bool:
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

`bool`. 지원하는 세 종류의 구성도 외에는 거짓이다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md) | 원문 문자·위치·회전 | 계약·선언 | 구현 착수 전 |

## 상세 동작

1. 문자는 0°여야 한다. 생략에 쓰인 마침표만 180°와 270°도 허용한다. 비교할 때 본문의 공백을 모두 없앤다. 캡션은 공백 정리 후 Figure와 ASCII 십진수, 쌍점으로 시작한다. 단어를 한 칸씩 띄우며 아래 제목 전체를 대소문자까지 대조한다.
2. NVMe-MI Out-of-Band Protocol Layering이면 Physical, Transport, Protocol, Application 뒤에 Layer가 붙은 이름이 각 한 번이어야 한다. Management Applications, MCTP over SMBus/I2C Binding, MCTP over PCIe Binding 및 NVMe Management Interface가 모두 있어야 한다.
3. NVMe Storage Device with Expansion Connectors이면 뒤에 `(i.e., a Carrier)`가 올 수 있다. Expansion Connector가 두 개 이상이고 NVM Subsystem, PCIe Port, M.2 NVMe Storage Device가 각각 같은 수이며 Carrier NVMe Storage Device, SMBus/I2C, FRU Information Device가 있어야 한다.
4. Example NVMe Enclosure의 경우 뒤에 with Multiple Enclosure Services Processes 또는 with Subenclosures가 올 수 있다. NVMe Enclosure, Temperature Sensors, Cooling Objects, Power Supplies, Management Interface가 있어야 한다. Enclosure Services Process가 하나 이상이며 NVM Subsystem 수와 같다. NVMe Storage Device가 둘 이상이며 Slot 수와 같다.
5. 하위 인클로저 제목이면 프로세스가 둘 이상이며 Primary Subenclosure가 한 번, Secondary Subenclosure가 프로세스보다 하나 적다. 다른 두 경우에는 Subenclosure가 없다. 복수 프로세스 제목일 때만 프로세스가 둘 이상이고 기본 제목은 한 개다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| device-classes | 계층도, 확장 커넥터와 세 종류의 인클로저 | 각 제목과 맞는 관계만 참 | MI 그림 1·6·8·10·11의 원문에서 확인한다. |
| device-count | 빠진 슬롯, 표제 교체, 회전 본문, 프로세스 불일치 | 거짓 | 원문과 수정 입력을 대조한다. |
