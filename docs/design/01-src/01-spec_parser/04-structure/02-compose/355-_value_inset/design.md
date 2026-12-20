# spec_parser.structure.compose._value_inset 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose._value_inset`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: 네 비트의 전체 값 범위와 비트 표 안에 들어간 두 열 값 표를 대조한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출. 제너레이터가 아니다.

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md#범위전제실행-환경)의 Python 3.12 가상환경과 도구 버전을 적용한다.

## 참조 계약

- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)의 `Box` 가시 페이지 위치의 네 좌표
- [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md)의 `Char` PDF에서 직접 추출한 문자
- [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md)의 `Edge` 선·도형의 선 조각
- [../14-_source_sequence/design.md](../14-_source_sequence/design.md)의 한 페이지 안에서 실제 원문 문자 번호의 연속성을 검사한다.
- [../87-_plain_rows/design.md](../87-_plain_rows/design.md)의 경계와 셀로 병합이나 누락이 없는 행렬을 확인한다.
- [../89-_byte_cells/design.md](../89-_byte_cells/design.md)의 두 열의 단위 셀마다 원문 순서·서체·문자 위치와 네 변을 확인한다.
- [../354-_action_frame/design.md](../354-_action_frame/design.md)의 값 표를 포함한 두 열 세 행의 실제 테두리로 빠진 머리 칸과 양쪽 경계를 찾는다.

## 사용 조건과 보장

- 사용 전 조건: 글자 누락이 없는 하나의 표 후보이며 제외 글자와 메모를 분리했다.
- 정상 완료 시 보장: 바깥 표의 외곽과 셀, 안쪽 표의 외곽과 셀을 순서대로 돌려준다.
- 실패 시 보장: 불확실하면 None이다. 예상하지 않은 내부 예외는 전달한다.
- 호출자 책임: 입력 계약을 지키고 결과와 입력의 내부 자료를 불변으로 취급한다.

## 호출 정의

```python
def _value_inset(
    box: Box, cells: tuple[Box, ...], chars: tuple[Char, ...], edges: tuple[Edge, ...],
) -> tuple[Box, tuple[Box, ...], Box, tuple[Box, ...]] | None:
    ...
```

암묵적인 수신 객체와 기본값·가변 인자가 없다. 모든 인자는 위치 또는 이름으로 제공한다.

## 매개변수

### 필수 매개변수

- `box`
  - 타입: `Box`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 표 후보 외곽
- `cells`
  - 타입: `tuple[Box, ...]`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 후보의 원래 셀 외곽들
- `chars`
  - 타입: `tuple[Char, ...]`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 안팎 표 전체의 원문 순서 문자
- `edges`
  - 타입: `tuple[Edge, ...]`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 여백 메모를 분리한 실제 인쇄 획

## 반환값

- 정확한 타입: `tuple[Box, tuple[Box, ...], Box, tuple[Box, ...]] | None`
- 바깥 표의 외곽과 셀, 안쪽 표의 외곽과 셀을 순서대로 돌려준다.
- 불확실하면 None이다. 예상하지 않은 내부 예외는 전달한다.

## 상태·외부 변화

입력의 내부 값까지 보존하고 지역 자료만 만든다. 파일·네트워크와 전역 상태에 영향을 주지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md) | `Box` 가시 페이지 위치의 네 좌표 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md) | `Char` PDF에서 직접 추출한 문자 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md) | `Edge` 선·도형의 선 조각 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../14-_source_sequence/design.md](../14-_source_sequence/design.md) | 한 페이지 안에서 실제 원문 문자 번호의 연속성을 검사한다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../14-_source_sequence/design.md](../14-_source_sequence/design.md) | 호출 결과와 보류 조건 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../87-_plain_rows/design.md](../87-_plain_rows/design.md) | 경계와 셀로 병합이나 누락이 없는 행렬을 확인한다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../87-_plain_rows/design.md](../87-_plain_rows/design.md) | 호출 결과와 보류 조건 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../89-_byte_cells/design.md](../89-_byte_cells/design.md) | 두 열의 단위 셀마다 원문 순서·서체·문자 위치와 네 변을 확인한다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../89-_byte_cells/design.md](../89-_byte_cells/design.md) | 호출 결과와 보류 조건 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../354-_action_frame/design.md](../354-_action_frame/design.md) | 값 표를 포함한 두 열 세 행의 실제 테두리로 빠진 머리 칸과 양쪽 경계를 찾는다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../354-_action_frame/design.md](../354-_action_frame/design.md) | 두 열과 세 행의 모든 경계 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. 14칸 중 앞 다섯 칸의 테두리를 확인한다. 복원한 머리 칸은 굵은 Bits와 Description이고 다음 행의 15:04와 Reserved, 마지막 행의 03:00까지 원문 순서와 공백을 확인한다.
2. 마지막 여덟 칸 중 원래 표 하단에 닿는 칸을 1.74pt 위의 인쇄 경계로 옮겨 네 행을 복원한다. 안쪽 표는 위 간격 12pt 초과(끝 1e-9pt 보류), 좌우 5.88·6.12pt 여백에 0.01pt의 오차만 허용한다. 바깥 가로 범위에서 글자가 빠지면 보류한다.
3. 안쪽 각 칸의 테두리와 원문을 비교해 머리 칸 Value 및 Definition과 0h, 1h, 2h to Fh의 값 범위, 마지막 Reserved를 확인한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| _value_inset-01 values | 4비트 범위를 설명하는 네 행의 표 | 바깥 6칸과 안쪽 8칸 | 값·원문 순번·인쇄 외곽을 대조한다. |
| _value_inset-02 hold | 다른 값·머리·비트 수, 문자 이탈 및 끊어진 경계 | None | 문자나 위치를 바꿔 확인한다. |
