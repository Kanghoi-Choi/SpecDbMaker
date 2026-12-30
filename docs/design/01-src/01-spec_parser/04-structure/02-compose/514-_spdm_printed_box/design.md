# spec_parser.structure.compose._spdm_printed_box 설계

상위 문서는 [../design.md](../design.md)이다.

## 요약

- 종류는 일반 함수이다.
- 이름은 `spec_parser.structure.compose._spdm_printed_box`이고 구현 위치는 [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)이다.
- SPDM의 고정폭 독립 수식 한두 줄이 든 넓은 둥근 배경을 확인한다.
- 수신 객체 없이 동기적으로 호출한다. 중간 값을 산출하지 않는다.

## 범위·전제·실행 환경

Python 3.12 가상환경에서 [../design.md](../design.md)의 경계를 따른다.

## 참조 계약

- [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md)에서 쪽의 용지와 여백 번호 계약을 따른다.
- [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md)에서 표시와 대응하는 원문 줄 계약을 따른다.
- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)에서 배경의 물리 좌표 계약을 따른다.
- [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md)에서 자형·폭·방향·서체와 순서 계약을 따른다.
- [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md)에서 배경 획의 방향과 위치 계약을 따른다.
- [../73-_rounded_frame/design.md](../73-_rounded_frame/design.md)에서 모서리와 변 여덟 획 계약을 따른다.
- [../14-_source_sequence/design.md](../14-_source_sequence/design.md)에서 원문 전체 순서 계약을 따른다.
- [../512-_spdm_printed_line/design.md](../512-_spdm_printed_line/design.md)에서 자형·공백과 매핑 계약을 따른다.
- [../513-_spdm_call_syntax/design.md](../513-_spdm_call_syntax/design.md)에서 독립된 호출 표기 계약을 따른다.
- [../515-_spdm_printed_area/design.md](../515-_spdm_printed_area/design.md)에서 여백과 상자 경계 문자 확인 계약을 따른다.

## 사용 조건과 보장

- 사용 전 여백 번호가 있는 SPDM 쪽에서 외부 도형·캡션·표·절 제목·이미지와 겹치지 않는 넓은 배경과 원래 줄을 모은다.
- 지면·배경·줄·인쇄 구문을 전부 확인한 경우에만 참이다.
- 근거가 하나라도 부족하면 거짓으로 보류한다. 입력의 계약 위반에 따른 예기치 않은 오류는 전파한다.
- 호출자는 종전 수식 판정을 우선하고 본문 경계, 배경 위치와 모든 원문 글자 및 수식 유형 확인을 보존한다.

## 호출 정의

```python
def _spdm_printed_box(
    page: LayoutPage, box: Box, lines: tuple[Line, ...], edges: tuple[Edge, ...], excluded: set[str],
) -> bool:
    ...
```

암묵적으로 전달하는 인자와 가변 인자는 없다.

## 매개변수

### 필수 매개변수

| 이름 | 타입 | 전달 방식 | 의미·제약 |
| --- | --- | --- | --- |
| `page` | `LayoutPage` | 위치 또는 이름 | 배경을 수집한 원래 단일 쪽 |
| `box` | `Box` | 위치 또는 이름 | 다른 그림·표·절 제목과 분리된 배경의 바깥 위치 |
| `lines` | `tuple[Line, ...]` | 위치 또는 이름 | 배경 안에서 위에서 아래 순서로 인쇄된 줄 전체 |
| `edges` | `tuple[Edge, ...]` | 위치 또는 이름 | 다른 선과 연결되지 않은 배경 획 전체 |
| `excluded` | `set[str]` | 위치 또는 이름 | 다른 역할로 이미 사용된 문자 ID |

## 반환값

반환 타입은 `bool`이다. 지면·배경·줄·인쇄 구문을 전부 확인한 경우에만 참이다.

## 상태·외부 변화

원래 선, 글자, 문구, 영역, 목록의 순서와 소속을 변경하지 않는다. 외부 입력·실행이나 식의 해석과 계산은 하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md) | 쪽의 용지와 여백 번호 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md) | 표시와 대응하는 원문 줄 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md) | 배경의 물리 좌표 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md) | 자형·폭·방향·서체와 순서 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md) | 배경 획의 방향과 위치 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../73-_rounded_frame/design.md](../73-_rounded_frame/design.md) | 모서리와 변 여덟 획 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../14-_source_sequence/design.md](../14-_source_sequence/design.md) | 원문 전체 순서 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../512-_spdm_printed_line/design.md](../512-_spdm_printed_line/design.md) | 자형·공백과 매핑 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../513-_spdm_call_syntax/design.md](../513-_spdm_call_syntax/design.md) | 독립된 호출 표기 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../515-_spdm_printed_area/design.md](../515-_spdm_printed_area/design.md) | 여백과 상자 경계 문자 확인 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |

## 상세 동작

1. 612×792포인트이며 여백 번호가 검출되고 상자의 높이 안에 여백 번호가 없는 쪽에 한정한다. 배경은 쪽 안에 있고 왼쪽과 오른쪽은 각각 72.75, 539.25포인트다. 둥근 모서리와 직선 여덟 획을 대조한다. 아래 별도 언급이 없는 위치 허용차는 0.01포인트에 10⁻⁹포인트를 더한 값이다. 같은 상자에 겹치는 원래 지면 문자와 인쇄된 여백 번호를 함께 대조한다.
2. 비어 있지 않은 한두 줄의 문자가 원문 쪽의 연속된 순번인지 대조한다. 첫 줄 왼쪽 여백은 12 또는 50.25포인트, 다음 줄은 같은 위치다. 위쪽 간격 차이는 7.65의 1.45배다. 글꼴은 선택적인 대문자 여섯 자와 더하기 접두사에 Consolas, Menlo-Regular 또는 DejaVuSansMono다.
3. Consolas의 위아래 여백은 13.719, 13.724포인트다. 두 다른 서체는 각각 7.65의 1.875배와 1.7125배다. 모든 줄의 자형·공백 및 전체 구문을 검사한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| 01 바탕 | 두 종류의 여백과 들여쓰기, 단일·이중 식 | 표시와 모든 원문 근거를 갖춘 경우만 참 | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
| 02 반례 | 다른 쪽 순번·모서리·내부 여백 번호·크기·접두사·순서·들여쓰기 오류 | 거짓 | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
