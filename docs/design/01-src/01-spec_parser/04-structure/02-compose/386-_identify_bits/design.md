# spec_parser.structure.compose._identify_bits 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose._identify_bits`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: 이름공간 식별 표의 한 바이트에 맞는 안쪽 비트 표의 실제 경계와 비트 순서를 대조한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출. 제너레이터가 아니다.

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md#범위전제실행-환경)의 Python 3.12 가상환경과 도구 버전을 적용한다.

## 참조 계약

- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)의 `Box` 원문 좌표 네 개로 나타낸 영역
- [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md)의 `Char` PDF에서 직접 읽은 문자와 배치
- [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md)의 `Edge` 선 조각과 방향
- [../384-_identify_fields/design.md](../384-_identify_fields/design.md)의 바깥 표의 행별 원문을 확인
- [../385-_identify_separator/design.md](../385-_identify_separator/design.md)의 바깥 설명 열의 실제 겹선 위치 확인
- [../389-_identify_edges/design.md](../389-_identify_edges/design.md)의 안쪽 비트 표에 해당하는 실제 획만 대조
- [../131-_framed_end/design.md](../131-_framed_end/design.md)의 안쪽의 행 전체를 닫는 오른쪽 겹선 확인
- [../89-_byte_cells/design.md](../89-_byte_cells/design.md)의 안쪽 표의 칸 경계·글자·머리글 순서 확인

## 사용 조건과 보장

- 사용 전 조건: 두 표는 같은 검출 후보의 겹침 없는 행·열별 단위 칸이고 안쪽 표는 바깥의 한 설명 칸에 들어간다.
- 정상 완료 시 보장: 지정한 모든 조건을 만족할 때에만 참이다.
- 실패 시 보장: 근거가 모자라거나 충돌하면 거짓이다. 예기치 않은 내부 예외는 호출자에게 전달한다.
- 호출자 책임: 실제 확인한 격자의 원래 좌표와 앞뒤 문자를 모두 보존한다.

## 호출 정의

```python
def _identify_bits(
    outer: tuple[Box, ...], inside: tuple[Box, ...], chars: tuple[Char, ...], edges: tuple[Edge, ...],
) -> bool:
    ...
```

모듈 함수이므로 암묵적인 수신 객체가 없다. 모든 인자는 선언 순서를 따르며 생략할 수 없다.

## 매개변수

### 필수 매개변수

- `outer`
  - 타입: `tuple[Box, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 바깥 네 열 격자의 행 순서 칸
- `inside`
  - 타입: `tuple[Box, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 안쪽 두 열 격자의 행 순서 칸
- `chars`
  - 타입: `tuple[Char, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 원래 바깥 표에 속한 원문 문자 번호 순서의 문자
- `edges`
  - 타입: `tuple[Edge, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 현재 쪽의 원문 획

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
| [../384-_identify_fields/design.md](../384-_identify_fields/design.md) | 바깥 표의 행별 원문을 확인 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../384-_identify_fields/design.md](../384-_identify_fields/design.md) | 바깥 표의 행별 원문을 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../385-_identify_separator/design.md](../385-_identify_separator/design.md) | 바깥 설명 열의 실제 겹선 위치 확인 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../385-_identify_separator/design.md](../385-_identify_separator/design.md) | 바깥 설명 열의 실제 겹선 위치 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../389-_identify_edges/design.md](../389-_identify_edges/design.md) | 안쪽 비트 표에 해당하는 실제 획만 대조 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../389-_identify_edges/design.md](../389-_identify_edges/design.md) | 안쪽 비트 표에 해당하는 실제 획만 대조 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../131-_framed_end/design.md](../131-_framed_end/design.md) | 안쪽의 행 전체를 닫는 오른쪽 겹선 확인 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../131-_framed_end/design.md](../131-_framed_end/design.md) | 안쪽의 행 전체를 닫는 오른쪽 겹선 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../89-_byte_cells/design.md](../89-_byte_cells/design.md) | 안쪽 표의 칸 경계·글자·머리글 순서 확인 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../89-_byte_cells/design.md](../89-_byte_cells/design.md) | 안쪽 표의 칸 경계·글자·머리글 순서 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. [../384-_identify_fields/design.md](../384-_identify_fields/design.md)와 [../385-_identify_separator/design.md](../385-_identify_separator/design.md)에서 바깥 행의 원문과 설명 열 끝의 선을 확인한다. 안쪽 표와 오른쪽 아래 모서리가 맞는 바깥 설명 칸이 하나뿐이어야 한다.
2. [../389-_identify_edges/design.md](../389-_identify_edges/design.md)에 바깥 설명 칸, 안쪽 머리행 설명 칸, 확인한 바깥 겹선 중심과 원문 획을 준다. 안쪽 표를 대조할 때만 확인한 바깥 겹선과 안쪽 머리행의 음영 끝을 제외한다.
3. [../131-_framed_end/design.md](../131-_framed_end/design.md)로 검출한 열 끝에서 좌우 3포인트 범위 안에 있는 안쪽 표의 실제 오른쪽 겹선을 확인한다. 두 표의 실제 끝 차이는 1포인트 초과 4포인트 미만이다. 두 실제 끝과 검출 경계 사이에 안쪽 표 높이에 맞는 문자 중심이 있으면 보류한다.
4. 대조할 때만 안쪽 격자 오른쪽을 실제 선의 중심에 맞추어 [../89-_byte_cells/design.md](../89-_byte_cells/design.md)에서 칸별 네 변과 원문을 확인한다. 머리는 Bits와 Description이어야 한다.
5. 바깥 설명 첫 문구와 안의 7~0번 비트 범위를 맞춘다. 바이트 24는 NSFEAT의 07·06·05:04·03·02·01·00, 28은 DPC의 7:5·4·3·2·1·0, 33은 DLFEAT의 7:5·4·3·2:0, 81은 KPIOS의 7:2·1·0이다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| identify-range | 네 바이트의 격자 및 안쪽의 비트 범위 | 선·머리·이름·비트가 각각 맞으면 참 | 각 판본의 위치, 원래 칸의 문자와 내부 값 표를 대조한다. |
| identify-crossing | 필드 이름과 범위 불일치, 이동한 문자, 실제 선 누락 | 거짓 | 바이트와 범위를 서로 바꾸고 격자와 실제 선 사이에 놓인 글자를 대조한다. |
