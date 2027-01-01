# spec_parser.structure.nvm_figures._revised_tags 설계

상위 문서는 [../design.md](../design.md)이다.

## 요약

- 종류는 일반 함수이다.
- 이름은 `spec_parser.structure.nvm_figures._revised_tags`이고 구현 위치는 [../../../../../../../src/spec_parser/structure/nvm_figures.py](../../../../../../../src/spec_parser/structure/nvm_figures.py)이다.
- 개정판 저장 태그 그림의 여섯 명칭과 바깥 공백·다섯 이미지 및 원래 획을 대조한다.
- 수신 객체 없이 동기적으로 호출한다. 중간 값을 산출하지 않는다.

## 범위·전제·실행 환경

Python 3.12 가상환경에서 [../design.md](../design.md)의 경계를 따른다.

## 참조 계약

- [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md)에서 한 줄의 원문과 표시 및 위치 계약을 따른다.
- [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md)에서 쪽 크기·번호와 실패 상태 계약을 따른다.
- [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md)에서 문자별 글꼴·좌표·방향과 원문 ID 계약을 따른다.
- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)에서 그림의 범위 계약을 따른다.
- [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md)에서 선분의 좌표와 방향 계약을 따른다.
- [../../../01-types/07-imagebox/design.md](../../../01-types/07-imagebox/design.md)에서 이미지의 ID와 좌표 계약을 따른다.
- [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md)에서 끝 공백 원문과 범위 계약을 따른다.
- [../../../01-types/18-textmap/design.md](../../../01-types/18-textmap/design.md)에서 글자와 원문 대응 계약을 따른다.
- [../01-_printed_block/design.md](../01-_printed_block/design.md)에서 여섯 명칭의 인쇄와 원문 순서 계약을 따른다.
- [../56-_pi_digest/design.md](../56-_pi_digest/design.md)에서 표제·그림의 글자와 선 지문 계약을 따른다.

## 사용 조건과 보장

호출자가 1.0a~1.3의 두 줄 그림 표제와 원본에 대응하는 후보를 확인했다. 원본 순서의 이미지와 전체 획을 전달한다. 계약을 지킨 입력의 판정 근거가 부족하면 보류한다. 입력 계약 위반 등에 따른 예기치 않은 오류는 전파한다.

## 호출 정의

```python
def _revised_tags(version: str, page: LayoutPage, titles: tuple[Line, ...], frame: Box, edges: tuple[Edge, ...], images: tuple[ImageBox, ...], excluded: set[str]) -> bool:
    ...
```

암묵적으로 전달하는 인자와 가변 인자는 없다.

## 매개변수

### 필수 매개변수

| 이름 | 타입 | 전달 방식 | 의미·제약 |
| --- | --- | --- | --- |
| `version` | `str` | 위치 또는 이름 | NVM 명령 집합의 판 |
| `page` | `LayoutPage` | 위치 또는 이름 | 해당 원문 쪽 |
| `titles` | `tuple[Line, ...]` | 위치 또는 이름 | 두 줄의 그림 제목 |
| `frame` | `Box` | 위치 또는 이름 | 후보의 원래 외곽 |
| `edges` | `tuple[Edge, ...]` | 위치 또는 이름 | 해당 높이에 속한 원문 획 |
| `images` | `tuple[ImageBox, ...]` | 위치 또는 이름 | 원본 순서대로 모은 배경과 괄호 |
| `excluded` | `set[str]` | 위치 또는 이름 | 제외 문자 ID |

## 반환값

반환 타입은 `bool`이다. 제목과 내용·선·이미지가 모두 대응해야 참이다. 다른 판과 쪽 또는 간섭이 있으면 거짓이다.

## 상태·외부 변화

입력과 문자·표시·위치·근거를 수정하지 않는다. 외부 자료를 열지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md) | 한 줄의 원문과 표시 및 위치 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md) | 쪽 크기·번호와 실패 상태 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md) | 문자별 글꼴·좌표·방향과 원문 ID | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md) | 그림의 범위 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md) | 선분의 좌표와 방향 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/07-imagebox/design.md](../../../01-types/07-imagebox/design.md) | 이미지의 ID와 좌표 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md) | 끝 공백 원문과 범위 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/18-textmap/design.md](../../../01-types/18-textmap/design.md) | 글자와 원문 대응 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../01-_printed_block/design.md](../01-_printed_block/design.md) | 여섯 명칭의 인쇄와 원문 순서 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../56-_pi_digest/design.md](../56-_pi_digest/design.md) | 표제·그림의 글자와 선 지문 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |

## 상세 동작

1. 1.0a~1.0c의 82쪽, 1.0d·e의 84쪽, 1.1·1.2·1.3의 134·135·137쪽에서 각각의 대조 지문을 찾는다. 인쇄 쪽 번호와 물리 쪽이 일치해야 한다. 이미지가 다섯 개이며 모두 다른 ID이고 1.0a만 30획, 나머지는 42획이다.
2. 두 번째 제목 끝에서 원래 그림 아래 4.5포인트까지 겹치는 읽기 순서의 7개 줄을 확인한다. 위의 크기 표시, 가운데 띠, 좌우 중요 비트 이름과 아래의 두 태그 이름 및 맨 오른쪽 공백 한 칸이다. 이름 6개의 110자와 끝 공백의 원문 조각과 연결 및 수평 인쇄를 대조한다.
3. 표제 두 줄과 내부 일곱 줄 및 전체 선의 지문을 첫 줄에 두고 원래 순서의 이미지 ID 및 좌표 네 개를 한 줄씩 공백으로 나눈다. 좌표는 소수점 아래 여섯 자리다. 줄 사이는 LF 하나로 하고 마지막에 줄바꿈 없이 UTF-8의 SHA-256 지문이 일치해야 한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| 01 개정판 | 그림 122·123·156·164의 여덟 원문 | 모두 참 | 원래 이미지 다섯 개와 양쪽 바탕·세 괄호·인쇄선·공백과 명칭을 대조한다. |
| 02 근거 손상 | 잘못된 판·제목·보조 획·공백·이미지 ID 또는 위치 | 거짓 | 바탕과 괄호의 차이와 명칭 중복 및 위치 변경을 각각 대조한다. |
