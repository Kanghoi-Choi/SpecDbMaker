# spec_parser.structure.compose._compact_code 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose._compact_code`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: 코드 이름과 ID 및 비트 범위를 고정폭 글자와 둥근 배경에서 대조한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출. 제너레이터가 아니다.

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md#범위전제실행-환경)의 Python 3.12 가상환경과 도구 버전을 적용한다.

## 참조 계약

- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)의 `Box` 가시 페이지 위치의 네 좌표
- [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md)의 `Edge` 선·도형의 선 조각
- [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md)의 `Char` PDF에서 직접 추출한 문자
- [../14-_source_sequence/design.md](../14-_source_sequence/design.md)의 한 페이지 안에서 실제 원문 문자 번호의 연속성을 검사한다.
- [../187-_monospace_frame/design.md](../187-_monospace_frame/design.md)의 Menlo와 DejaVu의 높은 코드 배경을 글자 폭·실제 여백 및 네 변과 대조한다.
- [../73-_rounded_frame/design.md](../73-_rounded_frame/design.md)의 네 변과 둥근 모서리가 하나의 사각형을 이루는지 확인한다.

## 사용 조건과 보장

- 사용 전 조건: 각 조각과 글자 위치가 유효하며 배경 내부 문자만 넘긴다.
- 정상 완료 시 보장: 실제 인쇄한 코드와 배경 및 글꼴별 여백이 모두 맞으면 참이다.
- 실패 시 보장: 근거가 하나라도 맞지 않으면 거짓이다. 예상하지 않은 내부 예외는 전달한다.
- 호출자 책임: 입력 계약을 지키고 결과와 입력의 내부 자료를 불변으로 취급한다.

## 호출 정의

```python
def _compact_code(frame: Box, edges: tuple[Edge, ...], group: tuple[Char, ...]) -> bool:
    ...
```

암묵적인 수신 객체와 기본값·가변 인자가 없다. 모든 인자는 위치 또는 이름으로 제공한다.

## 매개변수

### 필수 매개변수

- `frame`
  - 타입: `Box`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 코드 배경의 외곽
- `edges`
  - 타입: `tuple[Edge, ...]`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 같은 배경에 해당하는 여덟 획
- `group`
  - 타입: `tuple[Char, ...]`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 왼쪽부터 모은 실제 코드 문자

## 반환값

- 정확한 타입: `bool`
- 실제 인쇄한 코드와 배경 및 글꼴별 여백이 모두 맞으면 참이다.
- 근거가 하나라도 맞지 않으면 거짓이다. 예상하지 않은 내부 예외는 전달한다.

## 상태·외부 변화

입력의 내부 값까지 보존하고 지역 자료만 만든다. 파일·네트워크와 전역 상태에 영향을 주지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md) | `Box` 가시 페이지 위치의 네 좌표 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md) | `Edge` 선·도형의 선 조각 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md) | `Char` PDF에서 직접 추출한 문자 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../14-_source_sequence/design.md](../14-_source_sequence/design.md) | 한 페이지 안에서 실제 원문 문자 번호의 연속성을 검사한다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../14-_source_sequence/design.md](../14-_source_sequence/design.md) | 호출 결과와 보류 조건 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../187-_monospace_frame/design.md](../187-_monospace_frame/design.md) | Menlo와 DejaVu의 높은 코드 배경을 글자 폭·실제 여백 및 네 변과 대조한다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../187-_monospace_frame/design.md](../187-_monospace_frame/design.md) | 호출 결과와 보류 조건 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../73-_rounded_frame/design.md](../73-_rounded_frame/design.md) | 네 변과 둥근 모서리가 하나의 사각형을 이루는지 확인한다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../73-_rounded_frame/design.md](../73-_rounded_frame/design.md) | 호출 결과와 보류 조건 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. 0x로 시작하는 대문자 16진수 1~4자리, 대문자로 시작하는 영숫자와 밑줄의 3~64자 이름, 한두 자리 숫자 두 개를 콜론으로 이은 대괄호 범위만 허용한다. 원문은 수평 한 글자씩 연속한다.
2. 크기는 6.375pt다. Menlo-Regular는 기존 높은 배경의 폭과 원문, 둥근 모서리, 위아래 간격을 대조한다.
3. Consolas는 여덟 획의 둥근 사각형에 들어간다. 글자 크기 대비 왼쪽 빈 곳은 0.4배, 오른쪽은 0.4~0.42배, 위아래는 각각 0.2배다. 각 문자의 너비와 시작 위치 간격은 0.549배이며 위아래 위치가 모두 같다. 허용차는 0.001pt, 위아래 여백은 0.003pt이고 모두 1e-9pt의 연산 오차를 더한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| _compact_code-01 원문 | 코드·ID·대괄호 영역과 고정폭 글자 | 실제 글자 근거와 배경이 맞으면 참이다. | 두 글꼴과 길이가 다른 코드를 대조한다. |
| _compact_code-02 손상 | 번호 공백·폭·배경·문자 순서나 획 수 변경 | 거짓이다. | 실제 ID와 머리글 글자 또는 설명을 바꾼다. |
