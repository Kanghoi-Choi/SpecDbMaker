# spec_parser.structure.compose._transcript_grid 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose._transcript_grid`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: 요청 순서 표에서 나란한 두 열과 실제 테두리를 따라 세 조각으로 갈라진 끝 열의 복원안을 만든다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출. 제너레이터가 아니다.

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md#범위전제실행-환경)의 Python 3.12 가상환경과 도구 버전을 적용한다.

## 참조 계약

- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)의 `Box` 원문 좌표 네 개로 나타낸 영역
- [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md)의 `Edge` 선 조각과 방향
- [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md)의 `Char` PDF에서 직접 읽은 문자와 배치
- [../188-_monospace_cells/design.md](../188-_monospace_cells/design.md)의 원문을 자르지 않는 원래 칸의 포함 관계
- [../401-_printed_grid/design.md](../401-_printed_grid/design.md)의 실제 이중 경계의 위치 확인
- [../406-_request_labels/design.md](../406-_request_labels/design.md)의 요청 순서 표와 첫 열의 문구 확인
- [../405-_transcript_partition/design.md](../405-_transcript_partition/design.md)의 세 조각 안 식의 원문과 배경 확인

## 사용 조건과 보장

- 사용 전 조건: 상위 표 안에서 누락된 칸과 겹친 이미지·표제·절 제목이 없고 하위 후보가 서로 겹치지 않는지 확인한다.
- 정상 완료 시 보장: 임시 복원한 격자와 양끝 배경별 여섯 획 사전을 반환한다.
- 실패 시 보장: 변경할 수 없을 때 입력한 격자와 빈 사전을 반환한다. 예기치 않은 내부 예외는 호출자에게 전달한다.
- 호출자 책임: 다른 하위 후보의 원문과 나머지 모든 선까지 대조한 뒤에만 격자와 배경을 사용한다. 원래 후보는 보존한다.

## 호출 정의

```python
def _transcript_grid(
    box: Box, cells: tuple[Box, ...], children: tuple[Box, ...], edges: tuple[Edge, ...], chars: tuple[Char, ...],
) -> tuple[tuple[Box, ...], dict[Box, tuple[Edge, ...]]]:
    ...
```

모듈 함수이므로 암묵적인 수신 객체가 없다. 모든 인자는 선언 순서를 따르며 생략할 수 없다.

## 매개변수

### 필수 매개변수

- `box`
  - 타입: `Box`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 원래 상위 표의 외곽
- `cells`
  - 타입: `tuple[Box, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 글자를 자르지 않는 원래 후보 칸 전체
- `children`
  - 타입: `tuple[Box, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 상위 표 안에 있는 작은 후보 각각의 외곽
- `edges`
  - 타입: `tuple[Edge, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 현재 쪽의 원문 획 전체
- `chars`
  - 타입: `tuple[Char, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 같은 쪽에서 제외 문자를 뺀 원문 전체

## 반환값

- 정확한 타입: `tuple[tuple[Box, ...], dict[Box, tuple[Edge, ...]]]`
- 임시 복원한 격자와 양끝 배경별 여섯 획 사전을 반환한다.
- 변경할 수 없을 때 입력한 격자와 빈 사전을 반환한다.

## 상태·외부 변화

입력과 그 내부 자료를 변경하지 않는다. 파일이나 네트워크에 접근하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md) | `Box` 원문 좌표 네 개로 나타낸 영역 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md) | `Edge` 선 조각과 방향 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md) | `Char` PDF에서 직접 읽은 문자와 배치 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../188-_monospace_cells/design.md](../188-_monospace_cells/design.md) | 원문을 자르지 않는 원래 칸의 포함 관계 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../188-_monospace_cells/design.md](../188-_monospace_cells/design.md) | 원문을 자르지 않는 원래 칸의 포함 관계 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../401-_printed_grid/design.md](../401-_printed_grid/design.md) | 실제 이중 경계의 위치 확인 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../401-_printed_grid/design.md](../401-_printed_grid/design.md) | 실제 이중 경계의 위치 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../406-_request_labels/design.md](../406-_request_labels/design.md) | 요청 순서 표와 첫 열의 문구 확인 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../406-_request_labels/design.md](../406-_request_labels/design.md) | 요청 순서 표와 첫 열의 문구 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../405-_transcript_partition/design.md](../405-_transcript_partition/design.md) | 세 조각 안 식의 원문과 배경 확인 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../405-_transcript_partition/design.md](../405-_transcript_partition/design.md) | 세 조각 안 식의 원문과 배경 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. 열 좌표를 오름차순으로 모은다. 세 열이며 겹친 후보가 있어야 하고 [../188-_monospace_cells/design.md](../188-_monospace_cells/design.md)에서 원래 격자와 글자의 포함 관계가 맞아야 한다.
2. 첫 열의 위쪽 좌표와 마지막 행 아래쪽으로 행 경계를 정한다. 첫 열은 머리행을 포함해 8~12행이고 세 열이 행마다 하나씩 있는 경우보다 원래 칸 수가 2개 또는 4개 많아야 한다. [../401-_printed_grid/design.md](../401-_printed_grid/design.md)에 열과 행 경계, 원래 선을 보내 모든 이중 테두리를 확인한다.
3. 임시 격자의 첫 두 열은 모든 행에서 원래 칸과 정확히 일치해야 하고 끝 열의 머리도 같아야 한다. [../406-_request_labels/design.md](../406-_request_labels/design.md)로 세 열의 머리글과 원문 순서를 검사하고 첫 열 원문을 얻는다.
4. 끝 열이 원래 한 칸에 일치하지 않는 행은 겹친 다른 표 후보와 닿지도 않아야 한다. 해당 영역에 완전히 포함된 같은 너비의 조각을 위에서 아래로 모아 같은 행 첫 열 문구, 선과 문자와 함께 [../405-_transcript_partition/design.md](../405-_transcript_partition/design.md)에 전달한다. 모든 해당 행의 양끝 배경이 확인되어야 한다.
5. 확인한 서로 다른 배경 수가 원래 칸 수와 임시 격자 칸 수의 차이와 같을 때만 왼쪽 열 위에서 아래로 칸을 나열하고 배경과 선을 함께 반환한다. 그렇지 않으면 원래 칸과 빈 사전을 돌려준다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| transcript-grid | 한두 행의 끝 열이 세 부분으로 잡힌 요청 순서 표 | 실제 경계와 원문 모두 맞을 때 임시 칸과 배경 | 머리와 양옆, 중복 후보, 식의 시작과 끝 배경, 격자 원본을 함께 대조한다. |
| transcript-grid-hold | 다른 행과의 병합, 여분의 칸, 별도 후보가 걸친 끝 열이나 테두리 소실 | 원래 칸과 빈 사전 | 잘못된 행과 배경이 하나만 있어도 일부 복원하지 않는지 확인한다. |
