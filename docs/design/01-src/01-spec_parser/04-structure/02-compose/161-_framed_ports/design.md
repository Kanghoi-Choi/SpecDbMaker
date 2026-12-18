# _framed_ports 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose._framed_ports`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: 겹친 외곽선 안에 포트와 범례가 있는 도메인 및 네임스페이스 그림을 확인한다.
- 호출 형태: 모듈 내부 일반 함수
- 실행 형태: 동기 일반 호출

## 범위·전제·실행 환경

[../design.md](../design.md)의 Python 3.12 가상환경을 사용한다.

## 참조 계약

- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)의 쪽에서의 좌표와 영역 크기 계약을 따른다.
- [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md)의 선의 방향과 범위 계약을 따른다.
- [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md)의 원문 문자·위치·회전 계약을 따른다.

## 사용 조건과 보장

- 사용 전 조건: 원래 표·선 충돌 후보와 위쪽 번호 그림 표제를 확인했다.
- 정상 완료 시 보장: 내부 화살촉과 이름·범례·문자 순서 및 여백을 대조한 경우에만 확장 영역을 제공한다.
- 실패 시 보장: 입력을 수정하지 않는다. 계약 위반 등 예기치 않은 예외는 호출자에게 전달한다.
- 호출자 책임: 새 영역과 이웃·캡션을 대조한 뒤 기존 원문과 미확정 상태를 보존한다.

## 호출 정의

```python
def _framed_ports(box: Box, title: str, chars: tuple[Char, ...], edges: tuple[Edge, ...]) -> Box | None:
    ...
```

## 매개변수

### 필수 매개변수

- `box`
  - 타입: `Box`
  - 전달 방식: 위치 또는 이름
  - 의미: 두 후보가 겹친 전체 영역
  - 제약: 같은 쪽의 유효한 상자다.
- `title`
  - 타입: `str`
  - 전달 방식: 위치 또는 이름
  - 의미: 위쪽 그림 표제
  - 제약: 번호가 있는 전체 문구다.
- `chars`
  - 타입: `tuple[Char, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미: 쪽의 원문 문자
  - 제약: 후보 밖의 문자도 함께 전달한다.
- `edges`
  - 타입: `tuple[Edge, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미: 쪽 전체의 원문 선
  - 제약: 후보와 같은 좌표계다.

## 반환값

`Box | None`. 글자와 획을 포함하는 그림의 권장 범위 또는 근거 부족 시 `None`이다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md) | 쪽에서의 좌표와 영역 크기 | 계약·선언 | 구현 착수 전 |
| [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md) | 선의 방향과 범위 | 계약·선언 | 구현 착수 전 |
| [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md) | 원문 문자·위치·회전 | 계약·선언 | 구현 착수 전 |
| [../160-_port_frame/design.md](../160-_port_frame/design.md) | 이중 외곽선과 포트 화살촉 시작 높이 확인 | 계약·선언 | 호출부 작성 전 |
| [../160-_port_frame/design.md](../160-_port_frame/design.md) | 이중 외곽선과 포트 화살촉 시작 높이 확인 | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |
| [../140-_component_edges/design.md](../140-_component_edges/design.md) | 모서리와 선의 분포 확인 | 계약·선언 | 호출부 작성 전 |
| [../140-_component_edges/design.md](../140-_component_edges/design.md) | 모서리와 선의 분포 확인 | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |
| [../14-_source_sequence/design.md](../14-_source_sequence/design.md) | 같은 쪽에서 글자 번호가 이어지는지 확인 | 계약·선언 | 호출부 작성 전 |
| [../14-_source_sequence/design.md](../14-_source_sequence/design.md) | 같은 쪽에서 글자 번호가 이어지는지 확인 | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |
| [../143-_port_heads/design.md](../143-_port_heads/design.md) | 각 포트 이름과 양쪽 사선의 일대일 대응 확인 | 계약·선언 | 호출부 작성 전 |
| [../143-_port_heads/design.md](../143-_port_heads/design.md) | 각 포트 이름과 양쪽 사선의 일대일 대응 확인 | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |
| [../144-_port_labels/design.md](../144-_port_labels/design.md) | 설명한 포트·컨트롤러·식별자 대조 | 계약·선언 | 호출부 작성 전 |
| [../144-_port_labels/design.md](../144-_port_labels/design.md) | 설명한 포트·컨트롤러·식별자 대조 | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |
| [../139-_drawing_extent/design.md](../139-_drawing_extent/design.md) | 후보 주변 문자와 걸친 선 확인 | 계약·선언 | 호출부 작성 전 |
| [../139-_drawing_extent/design.md](../139-_drawing_extent/design.md) | 후보 주변 문자와 걸친 선 확인 | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |

## 상세 동작

1. 양끝 공백을 없애고 연속 공백을 한 칸으로 줄인 제목은 Figure, 한 칸, ASCII 십진수, 쌍점과 한 칸 뒤 `Example `과 첫 자리가 0이 아닌 ASCII 십진수 및 ` Domain Structure` 또는 `Multiple Namespace groups`여야 한다.
2. 후보와 모든 획에서 외곽선이 확인된 포트 윗변을 얻고 구성도 모서리 분포도 확인한다. 원래 후보 내부에 중심이 있는 글자를 경계 포함해 ID 길이·문자열순으로 모은다. 번호가 이어지고 회전은 0°여야 한다.
3. 위 경계만 포트 윗변으로 바꾼 상자, 모은 글자와 모든 선으로 포트 머리 이름을 확인한다. 정리한 표제와 이름·모은 글자로 포트와 컨트롤러의 관계를 확인한다.
4. 본문의 뒤 공백을 뺀 값에 Fabric, Key와 쌍점, Dashed Line 중 하나라도 있으면 Key와 쌍점은 한 번만 나온다. 그 뒤 한 칸과 하이픈·공백 쌍 두 번 이상, `(Dashed Line)`, 양쪽 한 칸씩 띄운 en dash 또는 하이픈과 `Communication Boundary`로 끝나야 한다.
5. 원문에 `To Domain `이 있으면 굵은 연결선을 위해 4포인트, 나머지는 1.25포인트 여백을 적용한다. 원래 영역과 모은 글자·전체 글자·선으로 확장을 확인한 결과를 돌려준다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| ports-inside | 상자 안 포트, 내장 범례, 가로 연결선 | 바깥 표제를 뺀 전체 구성도 | Base 2.4 112·113·607쪽에서 마지막 공백의 위치·화살촉·잘림을 대조한다. |
| ports-conflict | 포트 누락·다른 사선·남은 범례 일부·이웃 문자 | None | 원래 선과 문자 또는 설명을 하나씩 변경한다. |
