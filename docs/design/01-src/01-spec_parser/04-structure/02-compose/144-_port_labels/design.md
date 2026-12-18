# _port_labels 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose._port_labels`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: 포트 구성도의 캡션, 컨트롤러 수와 네임스페이스 식별 정보를 대조한다.
- 호출 형태: 모듈 내부 일반 함수
- 실행 형태: 동기 일반 호출

## 범위·전제·실행 환경

[../design.md](../design.md)의 Python 3.12 가상환경을 사용한다.

## 참조 계약

- [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md)의 원문 문자·위치·회전 계약을 따른다.

## 사용 조건과 보장

- 사용 전 조건: 포트 이름과 화살촉 위치 및 원문 순서를 확인했다.
- 정상 완료 시 보장: 제목에 해당하는 포트와 구성의 구체적인 근거가 있을 때만 참이다.
- 실패 시 보장: 입력을 수정하지 않는다. 계약 위반 등 예기치 않은 예외는 호출자에게 전달한다.
- 호출자 책임: 표제의 연결과 모든 문자의 소속 및 경계 범위를 따로 확인한다.

## 호출 정의

```python
def _port_labels(title: str, ports: tuple[str, ...], chars: tuple[Char, ...]) -> bool:
    ...
```

## 매개변수

### 필수 매개변수

- `title`
  - 타입: `str`
  - 전달 방식: 위치 또는 이름
  - 의미: 도해의 캡션 본문
  - 제약: 번호가 있는 Figure 표제다.
- `ports`
  - 타입: `tuple[str, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미: 가로 순서의 포트 이름
  - 제약: 원문 공백을 유지한다.
- `chars`
  - 타입: `tuple[Char, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미: 도해에 속하는 원문 문자
  - 제약: 문자 번호가 이어지고 도해 안의 원래 순서를 따른다.

## 반환값

`bool`. 제목·내용·포트 중 어떤 근거라도 부족하면 거짓이다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md) | 원문 문자·위치·회전 | 계약·선언 | 구현 착수 전 |

## 상세 동작

1. 공백 정리 후 Figure와 ASCII 십진 번호, 쌍점, 한 칸으로 시작하는 단일 표제다. 포트와 NVMe Controller 또는 NVM Express Controller가 있고 원문을 이으면 NSID 뒤 한 칸과 앞자리 0 없는 숫자 중 1, 2가 모두 있어야 한다. 연이어 나오는 NS A와 NS B 표기 `NSANSB`도 있어야 한다.
2. NVM Express Controller with Two Namespaces이면 PCI Function, 한 컨트롤러, NSID 1·2가 순서대로 각각 한 번이며 단일 PCIe Port다.
3. NVM Subsystem with Two Controllers and One Port 또는 마지막이 Two Ports이면 PCI Function과 컨트롤러가 둘씩이고, ID 네 개가 나타나며 종류는 셋이다. NSC가 있어야 하고, 하나인 경우 PCIe Port, 둘인 경우 PCIe Port x와 PCIe Port y다.
4. PCI Express Device Supporting Single Root I/O Virtualization (SR-IOV) 전체와 일치하는 제목은 단일 PCIe Port, 하나의 Physical Function과 한 개 이상의 Virtual Function이 있어야 한다. 기능 수와 컨트롤러 수가 같고 식별자 수는 그 이상이다.
5. 이후 본문에서는 공백을 뺀다. Example과 앞자리 0 없는 양의 정수, Domain Structure 순인 제목이면 서로 다른 소문자의 Port가 컨트롤러 수와 같고 둘 이상이다. Communication boundary는 두 번 이상이며 서로 다른 양의 Domain 번호가 두 개 이상이다.
6. Multiple Namespace groups이면 NVM Subsystem, Media Access Boundary가 있으며 ANA Group 수가 컨트롤러 수 및 서로 다른 포트 수와 모두 같고 두 개 이상이다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| port-config | 컨트롤러·가상화·도메인·다중 그룹의 실제 캡션과 표시 | 각 구성에 맞는 경우만 참 | 포트 하나와 여러 개, 반복되는 공유 ID를 대조한다. |
| port-mismatch | 캡션의 포트 수·사용자 기능·식별 정보·그룹 수 불일치 | 거짓 | 대상별 반복 이름 하나를 변경한다. |
