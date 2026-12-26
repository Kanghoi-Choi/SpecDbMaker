# spec_parser.structure.compose._transcript_partition 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose._transcript_partition`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: 요청 순서 표의 끝 열이 셋으로 나뉜 경우 첫 식의 배경과 닫는 괄호까지의 획을 대조한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출. 제너레이터가 아니다.

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md#범위전제실행-환경)의 Python 3.12 가상환경과 도구 버전을 적용한다.

## 참조 계약

- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)의 `Box` 원문 좌표 네 개로 나타낸 영역
- [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md)의 `Edge` 선 조각과 방향
- [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md)의 `Char` PDF에서 직접 읽은 문자와 배치
- [../198-_folded_frame/design.md](../198-_folded_frame/design.md)의 첫 줄과 끝 줄의 여섯 획과 배경 확인
- [../404-_transcript_expression/design.md](../404-_transcript_expression/design.md)의 줄 수에 맞는 원문과 배경 일치 확인

## 사용 조건과 보장

- 사용 전 조건: 다른 후보가 이 칸에 닿지 않고 모든 조각이 같은 실제 행에 있어야 한다.
- 정상 완료 시 보장: 첫 배경과 끝 배경에 실제 여섯 획씩을 대응한 사전을 반환한다.
- 실패 시 보장: 불일치 시 빈 사전을 반환한다. 예기치 않은 내부 예외는 호출자에게 전달한다.
- 호출자 책임: 모든 행의 검사가 끝날 때까지 원래 칸과 선을 유지한다.

## 호출 정의

```python
def _transcript_partition(
    parts: tuple[Box, ...], request: str, edges: tuple[Edge, ...], chars: tuple[Char, ...],
) -> dict[Box, tuple[Edge, ...]]:
    ...
```

모듈 함수이므로 암묵적인 수신 객체가 없다. 모든 인자는 선언 순서를 따르며 생략할 수 없다.

## 매개변수

### 필수 매개변수

- `parts`
  - 타입: `tuple[Box, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 한 행의 같은 열을 나눈 직사각형들, 위에서 아래 순서
- `request`
  - 타입: `str`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 같은 행 첫 열에 인쇄된 요청 문구
- `edges`
  - 타입: `tuple[Edge, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 현재 쪽의 원문 획 전체
- `chars`
  - 타입: `tuple[Char, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 같은 쪽에서 제외 문자를 뺀 원문 전체

## 반환값

- 정확한 타입: `dict[Box, tuple[Edge, ...]]`
- 첫 배경과 끝 배경에 실제 여섯 획씩을 대응한 사전을 반환한다.
- 불일치 시 빈 사전을 반환한다.

## 상태·외부 변화

입력과 그 내부 자료를 변경하지 않는다. 파일이나 네트워크에 접근하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md) | `Box` 원문 좌표 네 개로 나타낸 영역 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md) | `Edge` 선 조각과 방향 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md) | `Char` PDF에서 직접 읽은 문자와 배치 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../198-_folded_frame/design.md](../198-_folded_frame/design.md) | 첫 줄과 끝 줄의 여섯 획과 배경 확인 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../198-_folded_frame/design.md](../198-_folded_frame/design.md) | 첫 줄과 끝 줄의 여섯 획과 배경 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../404-_transcript_expression/design.md](../404-_transcript_expression/design.md) | 줄 수에 맞는 원문과 배경 일치 확인 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../404-_transcript_expression/design.md](../404-_transcript_expression/design.md) | 줄 수에 맞는 원문과 배경 일치 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. 세 조각은 같은 폭으로 위에서 아래로 빈틈이나 겹침 없이 이어져야 한다. 가운데 조각 위아래는 칸 양끝의 3포인트 안쪽이고 높이가 양수여야 한다.
2. 가로로 칸과 겹치고 위아래를 1포인트 줄인 범위에 들어오는 선을 모은다. 왼쪽 요청명, 전체 획 수, 기대한 식의 첫 글자들은 아래 세 경우만 인정한다.

```text
GET_VERSION,GET_CAPABILITIES,NEGOTIATE_ALGORITHMSIssued   24   A1=
GET_DIGESTS,GET_CERTIFICATEissued                         16   B1=
GET_DIGESTSskipped,GET_CERTIFICATEissued                  12   B4=
```
3. 이 선의 좌우 끝은 칸의 왼쪽에서 0.5포인트, 오른쪽에서 1.5포인트 이내로 각각 안쪽에 있어야 한다. 위아래 끝도 1포인트보다 더 안쪽이어야 한다. 가로 거리와 다음의 위치 일치 검사에 10억분의 1포인트를 더한다.
4. [../198-_folded_frame/design.md](../198-_folded_frame/design.md)에 선의 좌우 끝과 가운데 조각 위아래, 쪽의 선, 참을 주어 첫 배경을 확인한다. 같은 왼쪽, 가장 아래에 닿는 선의 오른쪽 최댓값과 아래 끝에서 가운데 조각 높이를 적용한 영역, 쪽의 선과 거짓을 주어 끝 배경을 확인한다. 첫 배경의 위와 모든 선의 위가 0.001포인트 이내로 일치해야 한다.
5. [../404-_transcript_expression/design.md](../404-_transcript_expression/design.md)에 세 조각을 모은 칸, 실제 양끝 배경, 첫 열에서 정한 식의 시작 문구와 선·문자를 전달한다. 모두 확인되면 각 배경에 실제 여섯 획을 대응해 반환한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| transcript-partition | 한 행의 세 조각과 첫 줄의 전체 너비 배경 | 인쇄된 첫 줄과 끝 줄의 두 배경에만 대응 | 두세 줄과 다섯 줄의 대입식별 원래 세 조각과 모든 획을 대조한다. |
| transcript-partition-hold | 추가 선, 다른 첫 열, 잘못된 조각 수·높이 | 빈 사전 | 추가 세로선·가로선과 여백 및 조각 경계의 변화를 대조한다. |
