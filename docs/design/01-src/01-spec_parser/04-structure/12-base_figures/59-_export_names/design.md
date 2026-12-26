# spec_parser.structure.base_figures._export_names 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.base_figures._export_names`
- 구현 위치: [../../../../../../../src/spec_parser/structure/base_figures.py](../../../../../../../src/spec_parser/structure/base_figures.py)
- 동작: 하위 시스템의 모든 표기 위치와 문자를 대조하고 표에서 온 여섯 줄을 세 이름공간에 연결한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출. 제너레이터가 아니다.

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md#범위전제실행-환경)의 Python 3.12 가상환경과 도구 버전을 적용한다.

## 참조 계약

- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)의 `Box` 원문 좌표 네 개로 나타낸 영역
- [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md)의 `Char` PDF에서 직접 읽은 문자와 배치
- [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md)의 `Fragment` 원문 조각과 문자 ID
- [../58-_export_line/design.md](../58-_export_line/design.md)의 인쇄된 한 줄과 방향 대조
- [../20-_printed_label/design.md](../20-_printed_label/design.md)의 텍스트 표 원문 조각 대조

## 사용 조건과 보장

- 사용 전 조건: 모든 원문 자료는 한 문서에서 읽은 가시 좌표와 식별자를 유지한다.
- 정상 완료 시 보장: 지정한 모든 조건을 만족할 때에만 참이다.
- 실패 시 보장: 근거가 모자라거나 충돌하면 거짓이다. 예기치 않은 내부 예외는 호출자에게 전달한다.
- 호출자 책임: 입력 자료를 보존하고 보류 시 기존 후보를 사용한다.

## 호출 정의

```python
def _export_names(
    box: Box, frames: tuple[Box, ...], chars: tuple[Char, ...], labels: tuple[Fragment, ...], message: bool,
) -> bool:
    ...
```

모듈 함수이므로 암묵적인 수신 객체가 없다. 모든 인자는 선언 순서를 따르며 생략할 수 없다.

## 매개변수

### 필수 매개변수

- `box`
  - 타입: `Box`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 현재 쪽의 닫힌 도해 외곽
- `frames`
  - 타입: `tuple[Box, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 그림 왼쪽 위를 원점으로 한 하위 시스템과 구성 부분의 인쇄 순서별 외곽
- `chars`
  - 타입: `tuple[Char, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 하위 시스템 표기부터 그림 끝까지 원래 순서의 글자
- `labels`
  - 타입: `tuple[Fragment, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 텍스트 표에 들어간 세 이름공간의 여섯 줄
- `message`
  - 타입: `bool`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 메시지 기반일 때 참이고 메모리 기반일 때 거짓

## 반환값

- 정확한 타입: `bool`
- 지정한 모든 조건을 만족할 때에만 참이다.
- 근거가 모자라거나 충돌하면 거짓이다.

## 상태·외부 변화

입력과 그 내부 자료를 변경하지 않는다. 파일이나 네트워크에 접근하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md) | `Box` 원문 좌표 네 개로 나타낸 영역 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md) | `Char` PDF에서 직접 읽은 문자와 배치 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md) | `Fragment` 원문 조각과 문자 ID | 계약 확정·선언 준비 | 구현 착수 전 |
| [../58-_export_line/design.md](../58-_export_line/design.md) | 인쇄된 한 줄과 방향 대조 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../58-_export_line/design.md](../58-_export_line/design.md) | 인쇄된 한 줄과 방향 대조 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../20-_printed_label/design.md](../20-_printed_label/design.md) | 텍스트 표 원문 조각 대조 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../20-_printed_label/design.md](../20-_printed_label/design.md) | 텍스트 표 원문 조각 대조 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. 상자 수가 메모리 14개 또는 메시지 16개이며 원문 근거 여섯 조각이 있어야 한다. 상자 외부에 보이는 영역 네 개는 아래 상대 좌표로 놓는다. 인쇄 순서에서 한 줄씩 글자를 모아 각 영역에 그림 왼쪽 위의 위치를 더한다.
2. [../58-_export_line/design.md](../58-_export_line/design.md)에 해당 글자와 아래 지정한 문자열·외곽·중심 이동량을 전달한다. 13번 설정 이름만 세로다. 두 줄을 담은 칸은 첫 줄 -5, 다음 줄 +5포인트, 세 줄은 -10, 0, +10포인트, 한 줄은 0이다.
3. 9~11번의 두 줄씩은 각각 [../20-_printed_label/design.md](../20-_printed_label/design.md)로 표 후보의 여섯 근거 안에 같은 원문과 위치가 있어야 한다. 여섯 줄의 읽는 순서가 바뀌어도 서로 다른 문자 번호로 소속을 대조한다. 마지막 글자까지 한 번씩 소비해야 한다.

### 별도 영역과 표기 순서

| 표시 | 메모리 | 메시지 |
| --- | --- | --- |
| 아래 이름 | 1, 225, 106.7, 238.2 | 1, 219, 108.6, 231.5 |
| 위 생략 | 280, 61, 301.4, 85.6 | 307, 62, 329.9, 86.2 |
| 아래 생략 | 280, 180, 301.4, 204 | 307, 182, 329.9, 206.4 |
| 안쪽 제목 | 163, 60, 205.6, 92.4 | 184, 68, 227.4, 100.2 |

표기에서 슬래시는 줄바꿈이고 ␠는 끝의 한 칸 공백이다. 장치는 메모리 방식에서 Controller, 메시지 방식에서 Port다.

| 범위 | 원문 순서 |
| --- | --- |
| 아래 이름 | Underlying NVM Subsystem |
| 2, 3, 4 | Administrating/Host, Host, Controller |
| 5, 6, 7 | Exported/장치, Underlying/장치, Underlying/장치 |
| 8 | Exported␠/Namespace |
| 9, 10, 11 | 각각 Underlying/Namespace |
| 12 | Underlying/장치 |
| 위 생략과 아래 생략 | 각각 마침표 세 개 |
| 안쪽 제목 | Export/NVM/Subsystem |
| 13 | Configuration |
| 14, 15 | 메시지 방식에서만 Controller, Port |

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| export-names | 세 개의 이름공간에서 아래쪽 두 줄이 표로 검출된 그림 | 표의 여섯 근거가 각각 한 줄에 맞아야 한다. | 간격과 원문 번호, 겉보기 같은 이름공간의 위치 또는 방향을 바꿔 확인한다. |
