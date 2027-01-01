# spec_parser.structure.nvm_figures.format_region 설계

상위 문서는 [../design.md](../design.md)이다.

## 요약

- 종류는 일반 함수이다.
- 이름은 `spec_parser.structure.nvm_figures.format_region`이고 구현 위치는 [../../../../../../../src/spec_parser/structure/nvm_figures.py](../../../../../../../src/spec_parser/structure/nvm_figures.py)이다.
- 형식 목록 한 장의 제목과 양쪽 괄호·설명까지 들어간 인쇄 영역을 대조한다.
- 수신 객체 없이 동기적으로 호출한다. 중간 값을 산출하지 않는다.

## 범위·전제·실행 환경

Python 3.12 가상환경에서 [../design.md](../design.md)의 경계를 따른다.

## 참조 계약

- [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md)에서 한 줄의 원문과 표시 및 위치 계약을 따른다.
- [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md)에서 쪽 크기·번호와 실패 상태 계약을 따른다.
- [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md)에서 문자별 글꼴·좌표·방향과 원문 ID 계약을 따른다.
- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)에서 원래 도형 외곽 계약을 따른다.
- [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md)에서 원문 획·방향 계약을 따른다.
- [../../../01-types/08-tablecandidate/design.md](../../../01-types/08-tablecandidate/design.md)에서 가운데의 원래 격자 계약을 따른다.
- [../../../01-types/07-imagebox/design.md](../../../01-types/07-imagebox/design.md)에서 표제 아래쪽의 이미지 간섭 계약을 따른다.
- [../66-_format_parts/design.md](../66-_format_parts/design.md)에서 좌우 괄호와 가운데 후보의 대조 계약을 따른다.
- [../69-_example_print/design.md](../69-_example_print/design.md)에서 제목과 부속 글자·끝 공백 및 인쇄 지문 계약을 따른다.

## 사용 조건과 보장

호출자가 NVM Command 1.1~1.3의 전체 범위에서 중복 없는 한 줄 번호 표제와 세 원래 후보를 확인했다. 계약을 지킨 입력의 판정 근거가 부족하면 보류한다. 입력 계약 위반 등에 따른 예기치 않은 오류는 전파한다.

## 호출 정의

```python
def format_region(version: str, page: LayoutPage, title: Line, boxes: tuple[Box, ...], strokes: tuple[tuple[Edge, ...], ...], excluded: set[str]) -> Box | None:
    ...
```

암묵적으로 전달하는 인자와 가변 인자는 없다.

## 매개변수

### 필수 매개변수

| 이름 | 타입 | 전달 방식 | 의미·제약 |
| --- | --- | --- | --- |
| `version` | `str` | 위치 또는 이름 | 실제 NVM 명령 집합 판 |
| `page` | `LayoutPage` | 위치 또는 이름 | 도해가 있는 쪽 |
| `title` | `Line` | 위치 또는 이름 | 번호가 있는 한 줄의 형식 목록 표제 |
| `boxes` | `tuple[Box, ...]` | 위치 또는 이름 | 괄호·본체·괄호의 세 외곽 |
| `strokes` | `tuple[tuple[Edge, ...], ...]` | 위치 또는 이름 | 왼쪽부터 모은 각 선 후보. 격자 자리는 빈 튜플 |
| `excluded` | `set[str]` | 위치 또는 이름 | 원문에서 이미 제외한 문자 ID |

## 반환값

반환 타입은 `Box | None`이다. 모든 근거가 같은 그림에 속할 때만 양쪽 설명과 아래의 한 칸을 포함한 영역이다. 그 외에는 None이다.

## 상태·외부 변화

입력과 문자·표시·위치·근거를 수정하지 않는다. 외부 자료를 열지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md) | 한 줄의 원문과 표시 및 위치 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md) | 쪽 크기·번호와 실패 상태 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md) | 문자별 글꼴·좌표·방향과 원문 ID | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md) | 원래 도형 외곽 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md) | 원문 획·방향 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/08-tablecandidate/design.md](../../../01-types/08-tablecandidate/design.md) | 가운데의 원래 격자 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/07-imagebox/design.md](../../../01-types/07-imagebox/design.md) | 표제 아래쪽의 이미지 간섭 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../66-_format_parts/design.md](../66-_format_parts/design.md) | 좌우 괄호와 가운데 후보의 대조 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../69-_example_print/design.md](../69-_example_print/design.md) | 제목과 부속 글자·끝 공백 및 인쇄 지문 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |

## 상세 동작

1. 1.1의 실제·인쇄 150쪽 및 1.2의 151쪽은 Figure 175, 1.3의 161쪽은 Figure 192인 형식 목록이다. 612×792포인트의 정상 쪽이며 여백 번호가 없어야 한다. 번호 제목 하단과 아래쪽 240포인트 사이에 걸친 18줄과 95획을 본다. 이미지가 없어야 하며 1.2에만 원래 가운데 격자 하나가 있다.
2. 제목 38자와 내부 320자는 각각 원래 표시와 부호·글꼴·배치 및 원문 번호를 보존한다. 원래 마지막 한 칸만 별도로 대조한다. 판과 쪽별 문자·획의 인쇄 지문으로 겹친 칸, 왼쪽 다섯 줄과 오른쪽 네 줄, 가운데 여덟 줄, 공백을 대조한다. 양옆의 중괄호와 가운데 도형 또는 격자 후보까지 일치해야 한다.
3. 제목은 별도 보존하고 세 후보 위치와 문자 상자를 합친다. 왼쪽과 위는 실제 선의 두께를 위해 한 포인트 넓히고 뒤쪽은 마지막 공백까지 포함한다. 이웃이나 제목과의 간섭은 호출자가 확인한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| 01 형식 도해 | 1.1~1.3 해당 쪽의 세 후보 | 한 인쇄 영역 | 좌우 괄호와 설명, 가운데 및 마지막 공백으로 범위를 대조한다. |
| 02 간섭 | 다른 번호·판, 이미지·획·칸·글자 변경, 제외 글자 또는 한쪽 누락 | None | 3판의 선과 문자를 따로 바꿔 확인한다. |
