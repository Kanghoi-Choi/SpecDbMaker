# spec_parser.structure.compose._touching_labels 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose._touching_labels`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: 바깥의 설명 뒤에서 안쪽의 두 열이 원문 순서로 이어지고 각 필드와 마지막 공백 위치가 맞는지 확인한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출. 제너레이터가 아니다.

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md#범위전제실행-환경)의 Python 3.12 가상환경과 도구 버전을 적용한다.

## 참조 계약

- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)의 `Box` 원문 좌표 네 개로 나타낸 영역
- [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md)의 `Char` PDF에서 직접 읽은 문자와 배치
- [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md)의 `Edge` 선 조각과 방향
- [../89-_byte_cells/design.md](../89-_byte_cells/design.md)의 행별 두 열의 구분과 원문 순서

## 사용 조건과 보장

- 사용 전 조건: 모든 원문 자료는 한 문서에서 읽은 가시 좌표와 식별자를 유지한다.
- 정상 완료 시 보장: 지정한 모든 조건을 만족할 때에만 참이다.
- 실패 시 보장: 근거가 모자라거나 충돌하면 거짓이다. 예기치 않은 내부 예외는 호출자에게 전달한다.
- 호출자 책임: 검사한 안쪽 글자만 별도 표로 옮기고 끝 공백은 바깥에 둔다.

## 호출 정의

```python
def _touching_labels(
    rows: tuple[tuple[Box, ...], ...], inner: tuple[tuple[Box, ...], ...], chars: tuple[Char, ...],
    edges: tuple[Edge, ...],
) -> bool:
    ...
```

모듈 함수이므로 암묵적인 수신 객체가 없다. 모든 인자는 선언 순서를 따르며 생략할 수 없다.

## 매개변수

### 필수 매개변수

- `rows`
  - 타입: `tuple[tuple[Box, ...], ...]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 경계를 확인한 바깥 표의 행과 두 열
- `inner`
  - 타입: `tuple[tuple[Box, ...], ...]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 바깥 마지막 설명 안에서 경계를 확인한 안쪽 표의 행과 두 열
- `chars`
  - 타입: `tuple[Char, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 표제 다음부터 두 표 전체의 연속된 원문 글자
- `edges`
  - 타입: `tuple[Edge, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 다른 획을 빼지 않은 원문 쪽의 전체 선 조각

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
| [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md) | `Edge` 선 조각과 방향 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../89-_byte_cells/design.md](../89-_byte_cells/design.md) | 행별 두 열의 구분과 원문 순서 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../89-_byte_cells/design.md](../89-_byte_cells/design.md) | 행별 두 열의 구분과 원문 순서 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. 바깥과 안쪽이 차례로 4행과 4행 또는 3행과 5행이며 두 열인지 확인한다. 중심이 안쪽 표의 네 변 안에 든 글자만 모은다. 안쪽 글자들이 한 덩어리로 이어지며 그 뒤에는 ArialMT 한 칸 공백만 남아야 한다. 바깥 글자의 시작이 마지막 설명의 왼쪽 경계 이상이면 중심 높이가 안쪽 표 위에 있어야 한다.
2. 공백은 안쪽 격자 왼편과 바깥 열 경계 사이, 안쪽 윗변과 바깥 밑변 사이에 온전히 놓여야 한다. 크기는 0.48포인트에서 0.001 이내, 중심은 안쪽 밑변 아래 0.1포인트에서 0.002 이내이며 계산 오차 10억분의 1을 더한다.
3. [../89-_byte_cells/design.md](../89-_byte_cells/design.md)에 각각 바깥과 안쪽의 격자·해당 원문·선을 보내 순서와 머리행, 비어 있는 칸과 네 변을 확인한다.
4. 완료 사건의 바깥 머리는 Bytes와 Description이다. 03:00의 Namespace Identifier (NSID), 04의 Smallest Format Progress Indicator (SFPI)로 시작하며 05는 `Format NVM Status (FNVMS): Contains the status of the format operation.`이다. 안쪽의 Bits와 Description 뒤에 7:2 Reserved, 1 Incomplete Format (INCPLTF), 0 Format NVM Error (FNVME)가 순서대로 와야 한다. 필드명과 괄호 다음에는 콜론과 공백이 있다.
5. 상태 설정은 Bits와 Description, 15:02 Reserved, 01:00 Sequence Indicator (SEQIND) 순으로 마지막 이름에 콜론과 공백이 붙는다. 안쪽은 Value와 Definition 뒤에 00b, 01b, 10b, 11b 순이다. 각 설명은 `This command is not the first or last`, `This command is the first`, `This Migration Send command is the last`, `This Migration Send command is the only`와 공백으로 시작하고 `to the controller.`로 끝난다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| touching-labels | 두 표가 붙고 끝에 작은 공백 하나가 남는 두 양식 | 바깥 행과 내부 값·필드 순서가 일치할 때만 참 | 비트와 값의 순서·설명 첫 부분·끝 공백과 셀의 소속을 바꿔 대조한다. |
