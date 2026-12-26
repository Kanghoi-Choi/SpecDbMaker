# spec_parser.structure.compose._identify_values 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose._identify_values`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: 함께 검출된 별도 비트 표와 값 표의 순서·설명 칸 소속 및 3비트 값을 대조한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출. 제너레이터가 아니다.

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md#범위전제실행-환경)의 Python 3.12 가상환경과 도구 버전을 적용한다.

## 참조 계약

- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)의 `Box` 원문 좌표 네 개로 나타낸 영역
- [../../../01-types/08-tablecandidate/design.md](../../../01-types/08-tablecandidate/design.md)의 `TableCandidate` 원문 격자와 표의 칸 후보
- [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md)의 `Char` PDF에서 직접 읽은 문자와 배치
- [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md)의 `Edge` 선 조각과 방향
- [../87-_plain_rows/design.md](../87-_plain_rows/design.md)의 별도 표의 격자와 단위 칸 확인
- [../89-_byte_cells/design.md](../89-_byte_cells/design.md)의 별도 표의 머리행·문자 순서·셀 경계 대조

## 사용 조건과 보장

- 사용 전 조건: 바깥 표와 안쪽 표가 각각 네 열과 두 열의 완전한 격자이고 대상 필드 및 비트 배치가 확인되어야 한다.
- 정상 완료 시 보장: 지정한 모든 조건을 만족할 때에만 참이다.
- 실패 시 보장: 근거가 모자라거나 충돌하면 거짓이다. 예기치 않은 내부 예외는 호출자에게 전달한다.
- 호출자 책임: 입력 자료를 보존하고 보류 시 기존 후보를 사용한다.

## 호출 정의

```python
def _identify_values(
    outer: tuple[Box, ...], inside: tuple[Box, ...], others: tuple[TableCandidate, ...],
    chars: tuple[Char, ...], edges: tuple[Edge, ...],
) -> bool:
    ...
```

모듈 함수이므로 암묵적인 수신 객체가 없다. 모든 인자는 선언 순서를 따르며 생략할 수 없다.

## 매개변수

### 필수 매개변수

- `outer`
  - 타입: `tuple[Box, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 바깥 표의 행 순서 칸
- `inside`
  - 타입: `tuple[Box, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 분리할 비트 표의 행 순서 칸
- `others`
  - 타입: `tuple[TableCandidate, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 바깥 표와 겹쳐 따로 검출한 모든 표 후보
- `chars`
  - 타입: `tuple[Char, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 바깥 표 전체 문자 번호 순서
- `edges`
  - 타입: `tuple[Edge, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 현재 쪽의 모든 원문 획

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
| [../../../01-types/08-tablecandidate/design.md](../../../01-types/08-tablecandidate/design.md) | `TableCandidate` 원문 격자와 표의 칸 후보 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md) | `Char` PDF에서 직접 읽은 문자와 배치 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md) | `Edge` 선 조각과 방향 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../87-_plain_rows/design.md](../87-_plain_rows/design.md) | 별도 표의 격자와 단위 칸 확인 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../87-_plain_rows/design.md](../87-_plain_rows/design.md) | 별도 표의 격자와 단위 칸 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../89-_byte_cells/design.md](../89-_byte_cells/design.md) | 별도 표의 머리행·문자 순서·셀 경계 대조 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../89-_byte_cells/design.md](../89-_byte_cells/design.md) | 별도 표의 머리행·문자 순서·셀 경계 대조 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. 안쪽 표가 네 행 또는 여덟 행이면 별도 후보가 없어야 한다. 다섯 행이면 값 표 하나, 일곱 행이면 다른 비트 표와 값 표가 순서대로 있어야 한다.
2. 빠진 칸이 있는 표는 보류한다. [../87-_plain_rows/design.md](../87-_plain_rows/design.md)로 각 격자를 확인하고 [../89-_byte_cells/design.md](../89-_byte_cells/design.md)로 그 안의 글자·선·두 열을 대조한다.
3. 형제 비트 표는 바로 다음 바깥 설명 칸에서 Bits와 Description 및 7:4·3·2:0의 순서가 맞아야 한다. 값 표는 해당 비트 표의 마지막 설명 셀 안에 있어야 한다. 각 표의 좌우와 위쪽은 부모 칸 안쪽이고 하단은 부모와 같아야 한다.
4. 값 표의 머리는 Value와 Definition이다. 000b부터 010b까지 한 행씩이고, 형제 비트 표가 있으면 011b 뒤에 100b to 111b로 끝나야 한다. 그 외에는 011b to 111b가 마지막이어야 한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| identify-children | 별도 표가 없거나 한 개 또는 두 개인 원문 | 완전한 값 범위와 부모 위치가 일치하면 참 | 누락·중복과 기존 표의 판독을 비교한다. |
| identify-child-order | 형제와 자식 분류가 틀리거나 값 누락·겹침 | 거짓 | 값 표를 다른 셀로 옮기거나 첫 값·마지막 값과 양 끝을 바꾸어 대조한다. |
