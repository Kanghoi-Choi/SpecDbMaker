# _layer_text 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose._layer_text`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: 양방향 화살표마다 두 줄인 층 이름과 전송 경로 세 열의 실제 위치를 대조한다.
- 호출 형태: 모듈 내부 일반 함수
- 실행 형태: 동기 일반 호출

## 범위·전제·실행 환경

[../design.md](../design.md)의 Python 3.12 가상환경을 사용한다.

## 참조 계약

- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)의 쪽에서의 좌표와 영역 크기 계약을 따른다.
- [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md)의 원문 문자·위치·회전 계약을 따른다.

## 사용 조건과 보장

- 사용 전 조건: 계층 본체와 별도 세로축의 영역 및 확인한 눈금 높이를 전달받았다.
- 정상 완료 시 보장: 원문 순서와 장치 본체의 열 순서, 오른쪽 네 층의 높이가 모두 일치할 때만 참이다.
- 실패 시 보장: 입력을 수정하지 않는다. 계약 위반 등 예기치 않은 예외는 호출자에게 전달한다.
- 호출자 책임: 쪽에서 별도 본문이나 다른 도해가 침범하지 않는지 확인한다.

## 호출 정의

```python
def _layer_text(body: Box, axis: Box, rows: tuple[float, ...], chars: tuple[Char, ...]) -> bool:
    ...
```

## 매개변수

### 필수 매개변수

- `body`
  - 타입: `Box`
  - 전달 방식: 위치 또는 이름
  - 의미: 계층 본체 후보의 테두리
  - 제약: 왼쪽 후보의 유효한 영역이다.
- `axis`
  - 타입: `Box`
  - 전달 방식: 위치 또는 이름
  - 의미: 별도 화살표 후보의 테두리
  - 제약: 오른쪽 후보의 유효한 영역이다.
- `rows`
  - 타입: `tuple[float, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미: 위에서 아래로 읽은 실제 눈금의 높이
  - 제약: 같은 쪽 좌표계다.
- `chars`
  - 타입: `tuple[Char, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미: 도해를 이루는 원문 글자
  - 제약: 원문 번호 순서다.

## 반환값

`bool`. 원문이나 배치가 불완전하면 거짓이다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md) | 쪽에서의 좌표와 영역 크기 | 계약·선언 | 구현 착수 전 |
| [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md) | 원문 문자·위치·회전 | 계약·선언 | 구현 착수 전 |
| [../14-_source_sequence/design.md](../14-_source_sequence/design.md) | 페이지 내 원문 번호의 연속성 확인 | 계약·선언 | 호출부 작성 전 |
| [../14-_source_sequence/design.md](../14-_source_sequence/design.md) | 페이지 내 원문 번호의 연속성 확인 | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |

## 상세 동작

1. 눈금은 다섯 개다. 문자는 한 글자씩 수평이며 원문 번호가 이어져야 한다. 모든 글자가 본체의 오른쪽 이내에서 끝나거나 화살표 영역 오른쪽 바깥에서 시작해야 한다. 두 영역별로 원문 순서를 유지해 읽는다.
2. 왼쪽의 원문은 다음 전체와 일치해야 한다. `Management Applications (i.e., Remote Console)Management Controller(BMC or Host Processor)NVMe Management InterfaceManagement Component Transport Protocol (MCTP)MCTP overSMBus/I2C BindingMCTP overPCIe BindingSMBus/I2CPCIe VDMMCTP overI3C BindingI3C`. `i.e.` 자리에 `e.g.`도 허용한다. 앞의 다섯 줄은 관리 애플리케이션과 괄호, 관리 컨트롤러, BMC 괄호, 관리 인터페이스, 전송 프로토콜 명칭과 괄호 순이다. 앞 세 줄은 첫 구간, 다음은 둘째, 마지막은 셋째에 위치한다. 글자 위아래가 모두 구간 안에 있고 줄이 위에서 아래로 겹치지 않아야 한다. 각 줄의 글자는 왼쪽이 증가하고 이웃 글자 윗변 차가 0.5포인트 이하다.
3. 오른쪽은 Application, Protocol, Transport, Physical 뒤에 각각 Layer가 붙은 순서이며 단어 사이에 공백은 없다. 대응한 두 눈금 사이에 모든 글자가 있어야 한다. 이름의 맨 아래보다 Layer의 맨 위가 아래에 있어야 한다. 각 단어 내 왼쪽 좌표가 증가하고 바로 다음 글자 윗변 차는 0.5포인트 이하다.
4. 본체를 가로로 삼등분한다. 왼쪽부터 SMBus/I2C·I3C·PCIe 순으로 각 열에 `MCTP over`부터 ` Binding`까지와 그 아래 이름 전체(PCIe는 뒤의 VDM 포함)의 각 글자 중심이 있어야 한다. 전송 경로 각 글자의 위아래는 프로토콜 명칭 아래와 네 번째 눈금 사이, 아래 이름은 네 번째와 다섯째 눈금 사이여야 한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| layer-names | 세 열과 오른쪽 네 층 | 참 | 원문 순서상 I3C가 오른쪽 명칭보다 늦게 나오는 경우를 확인한다. |
| layer-swapped | 이름 중 한 글자 오배치·전송 열 교환·다른 글자 침범 | 거짓 | 문자 위치·회전·원문 번호·내용을 각각 변경한다. |
