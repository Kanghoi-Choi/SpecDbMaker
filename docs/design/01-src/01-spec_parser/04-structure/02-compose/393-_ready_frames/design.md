# spec_parser.structure.compose._ready_frames 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose._ready_frames`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: 응답 준비 흐름과 요청 표의 여백 번호·문구·실제 코드 배경이 모두 맞는 한 줄을 확인한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출. 제너레이터가 아니다.

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md#범위전제실행-환경)의 Python 3.12 가상환경과 도구 버전을 적용한다.

## 참조 계약

- [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md)의 `LayoutPage` 쪽의 배치와 원문 후보
- [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md)의 `Line` 원문 문자와 줄의 배치
- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)의 `Box` 원문 좌표 네 개로 나타낸 영역
- [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md)의 `Edge` 선 조각과 방향
- [../392-_ready_text/design.md](../392-_ready_text/design.md)의 줄의 표기와 실제 글자별 코드 원문 확인
- [../394-_ready_margin/design.md](../394-_ready_margin/design.md)의 여백 번호와 쪽의 원문 순서 확인
- [../391-_consolas_frame/design.md](../391-_consolas_frame/design.md)의 둥근 배경 여덟 획과 고정폭 글자의 위치 확인

## 사용 조건과 보장

- 사용 전 조건: 모든 원문 자료는 한 문서에서 읽은 가시 좌표와 식별자를 유지한다.
- 정상 완료 시 보장: 원래 순서의 각 코드 배경에 해당 원문 획을 연결해 반환한다.
- 실패 시 보장: 맞지 않으면 빈 사전을 반환한다. 예기치 않은 내부 예외는 호출자에게 전달한다.
- 호출자 책임: 여백을 읽는 SPDM에서 제외 문자와의 중복과 표 감지 실패를 확인하고 표제·참조문의 역할과 위치를 보존한다.

## 호출 정의

```python
def _ready_frames(page: LayoutPage, line: Line) -> dict[Box, tuple[Edge, ...]]:
    ...
```

모듈 함수이므로 암묵적인 수신 객체가 없다. 모든 인자는 선언 순서를 따르며 생략할 수 없다.

## 매개변수

### 필수 매개변수

- `page`
  - 타입: `LayoutPage`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 도해를 찾을 현재 쪽의 배치
- `line`
  - 타입: `Line`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 응답 준비 흐름이나 요청 표의 제목 또는 참조문 후보

## 반환값

- 정확한 타입: `dict[Box, tuple[Edge, ...]]`
- 원래 순서의 각 코드 배경에 해당 원문 획을 연결해 반환한다.
- 맞지 않으면 빈 사전을 반환한다.

## 상태·외부 변화

입력과 그 내부 자료를 변경하지 않는다. 파일이나 네트워크에 접근하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md) | `LayoutPage` 쪽의 배치와 원문 후보 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md) | `Line` 원문 문자와 줄의 배치 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md) | `Box` 원문 좌표 네 개로 나타낸 영역 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md) | `Edge` 선 조각과 방향 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../392-_ready_text/design.md](../392-_ready_text/design.md) | 줄의 표기와 실제 글자별 코드 원문 확인 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../392-_ready_text/design.md](../392-_ready_text/design.md) | 줄의 표기와 실제 글자별 코드 원문 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../394-_ready_margin/design.md](../394-_ready_margin/design.md) | 여백 번호와 쪽의 원문 순서 확인 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../394-_ready_margin/design.md](../394-_ready_margin/design.md) | 여백 번호와 쪽의 원문 순서 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../391-_consolas_frame/design.md](../391-_consolas_frame/design.md) | 둥근 배경 여덟 획과 고정폭 글자의 위치 확인 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../391-_consolas_frame/design.md](../391-_consolas_frame/design.md) | 둥근 배경 여덟 획과 고정폭 글자의 위치 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. 정상 쪽에 속한 후보 줄에 RESPOND_IF_READY가 있어야 한다. [../392-_ready_text/design.md](../392-_ready_text/design.md)에 원래 줄을 주어 한두 묶음의 코드 글자를 확인한다.
2. [../394-_ready_margin/design.md](../394-_ready_margin/design.md)에서 같은 줄 앞에 놓인 세 자리 여백 번호나 쪽 본문 뒤에 일괄 인쇄된 번호를 확인한다. 같은 높이에 다른 줄·표·이미지가 있으면 보류한다.
3. 각 코드의 글자와 쪽 선을 [../391-_consolas_frame/design.md](../391-_consolas_frame/design.md)에 보내어 여덟 획의 배경을 확인한다. 각 묶음마다 독립된 하나의 배경이 있어야 한다. 같은 높이에 남는 다른 선이 있으면 보류한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| ready-frames | 여백 번호와 낮은 코드 배경이 함께 있는 표제·참조문 | 표제와 소개 문장의 모든 배경과 원문 선 | 세 판의 그림·표 제목과 소개 문장, 해당 문자 ID와 위치를 확인한다. |
| ready-frames-hold | 겹치는 요소·다른 선·여백 번호 누락·다른 쪽 | 빈 사전 | 다른 단서가 없는 한 배경의 모서리나 번호만 제거해 전체 보류를 확인한다. |
| ready-margin | 모든 여백 번호를 본문 뒤에 기록한 쪽 | 본문과 번호가 이어져 모두 대응할 때만 허용 | 번호 순서·사이 누락·세로 겹침·다른 쪽 글자를 대조한다. |
