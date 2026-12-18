# _port_diagram 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose._port_diagram`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: 포트 구성도에서 위쪽 이름과 도메인의 통신 경계 범례까지 포함한 영역을 구한다.
- 호출 형태: 모듈 내부 일반 함수
- 실행 형태: 동기 일반 호출

## 범위·전제·실행 환경

[../design.md](../design.md)의 Python 3.12 가상환경을 사용한다.

## 참조 계약

- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)의 쪽에서의 좌표와 영역 크기 계약을 따른다.
- [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md)의 원문 문자·위치·회전 계약을 따른다.
- [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md)의 선의 방향과 범위 계약을 따른다.

## 사용 조건과 보장

- 사용 전 조건: 미판독으로 겹친 선과 표의 영역과 위쪽 번호 있는 Figure 제목이 있다.
- 정상 완료 시 보장: 화살촉과 이름, 제목 및 도해의 고유한 근거가 모두 맞을 때만 주변 문자를 포함한 영역을 반환한다.
- 실패 시 보장: 입력을 수정하지 않는다. 계약 위반 등 예기치 않은 예외는 호출자에게 전달한다.
- 호출자 책임: 표제와 다른 영역 간섭을 확인하고 원문 후보로부터 근거를 남긴다.

## 호출 정의

```python
def _port_diagram(box: Box, title: str, chars: tuple[Char, ...], edges: tuple[Edge, ...]) -> Box | None:
    ...
```

## 매개변수

### 필수 매개변수

- `box`
  - 타입: `Box`
  - 전달 방식: 위치 또는 이름
  - 의미: 충돌한 표와 선을 모두 포함하는 영역
  - 제약: 같은 쪽에서 폭과 높이가 양수다.
- `title`
  - 타입: `str`
  - 전달 방식: 위치 또는 이름
  - 의미: 도해의 캡션 본문
  - 제약: 번호가 있는 Figure 표제다.
- `chars`
  - 타입: `tuple[Char, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미: 쪽의 원문 문자
  - 제약: 제외 문자와 제목을 빼되 공백을 유지한다.
- `edges`
  - 타입: `tuple[Edge, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미: 쪽 전체의 원문 선
  - 제약: 영역과 같은 좌표계를 사용한다. 중복은 허용한다.

## 반환값

`Box | None`. 확인된 그림 좌표이며 보류하면 None이다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md) | 쪽에서의 좌표와 영역 크기 | 계약·선언 | 구현 착수 전 |
| [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md) | 원문 문자·위치·회전 | 계약·선언 | 구현 착수 전 |
| [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md) | 선의 방향과 범위 | 계약·선언 | 구현 착수 전 |
| [../14-_source_sequence/design.md](../14-_source_sequence/design.md) | 단일 그림의 연속된 원문 문자 번호 확인 | 계약·선언 | 호출부 작성 전 |
| [../14-_source_sequence/design.md](../14-_source_sequence/design.md) | 단일 그림의 연속된 원문 문자 번호 확인 | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |
| [../143-_port_heads/design.md](../143-_port_heads/design.md) | 포트별 이름과 화살촉 정렬 확인 | 계약·선언 | 호출부 작성 전 |
| [../143-_port_heads/design.md](../143-_port_heads/design.md) | 포트별 이름과 화살촉 정렬 확인 | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |
| [../144-_port_labels/design.md](../144-_port_labels/design.md) | 표제와 컨트롤러·식별자 수의 관계 확인 | 계약·선언 | 호출부 작성 전 |
| [../144-_port_labels/design.md](../144-_port_labels/design.md) | 표제와 컨트롤러·식별자 수의 관계 확인 | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |
| [../140-_component_edges/design.md](../140-_component_edges/design.md) | 구성도 외곽선과 연결선 분포 확인 | 계약·선언 | 호출부 작성 전 |
| [../140-_component_edges/design.md](../140-_component_edges/design.md) | 구성도 외곽선과 연결선 분포 확인 | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |
| [../139-_drawing_extent/design.md](../139-_drawing_extent/design.md) | 여백과 다른 영역 문자 및 경계를 넘는 선 확인 | 계약·선언 | 호출부 작성 전 |
| [../139-_drawing_extent/design.md](../139-_drawing_extent/design.md) | 여백과 다른 영역 문자 및 경계를 넘는 선 확인 | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |

## 상세 동작

1. 쪽 문자를 ID 길이와 ID 문자열 순으로 정렬한다. 원래 범위에서 위쪽으로만 14포인트를 늘린 닫힌 영역 안에 중심이 있는 문자를 모은다.
2. 제목 양끝 공백을 빼고 연속 공백을 한 칸으로 정리한 끝이 Domain Structure이면 원래 영역의 양옆 4포인트까지 공백 외 문자도 포함한다. 아래 22포인트 안에 중심이 있고 원래 폭 안인 글자를 따로 모은다.
3. 도메인 그림에서 본문에 Fabric이 있거나, 아래 문자에 Dashed Line이 있거나, 아래 문자가 Key와 쌍점으로 시작하면 완전한 범례가 필수다. Key와 쌍점에 이어 한 칸, 하이픈과 한 칸이 두 번 이상, `(Dashed Line)`, 공백으로 둘러싼 en dash 또는 하이픈, `Communication Boundary`가 정확히 이어져야 한다. 이 범례를 본문 뒤에 붙인다.
4. 모은 전체는 원문 번호가 이어지고 0°여야 한다. 위쪽 이름과 화살촉 대응 결과를 표제 및 본문과 대조하고 모서리 획도 확인한다. 모두 맞으면 도메인의 굵은 연결선은 4포인트, 그 외에는 1.5포인트 여백을 확인해 반환한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| port-diagram | 포트와 오른쪽·아래의 도메인 표시 | 글자와 굵은 선을 함께 포함한다. | Base 그림 16~19와 75·76·410을 원문 및 잘림 범위와 대조한다. |
| port-obstacle | 다른 문구, 번호 단절, 걸친 선과 불완전한 범례 | None | 본문과 범례의 위치 및 원문 문구를 바꿔 확인한다. |
