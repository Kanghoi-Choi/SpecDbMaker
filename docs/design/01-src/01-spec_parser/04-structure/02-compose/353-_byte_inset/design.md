# spec_parser.structure.compose._byte_inset 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose._byte_inset`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: 다섯 열 바이트 표에 포함된 별도 비트 표와 설명 칸의 관계를 확인한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출. 제너레이터가 아니다.

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md#범위전제실행-환경)의 Python 3.12 가상환경과 도구 버전을 적용한다.

## 참조 계약

- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)의 `Box` 가시 페이지 위치의 네 좌표
- [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md)의 `Char` PDF에서 직접 추출한 문자
- [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md)의 `Edge` 선·도형의 선 조각
- [../87-_plain_rows/design.md](../87-_plain_rows/design.md)의 경계와 셀로 병합이나 누락이 없는 행렬을 확인한다.
- [../91-_byte_offset/design.md](../91-_byte_offset/design.md)의 해당 설명 칸의 행에서 단일 바이트 위치를 확인한다.
- [../14-_source_sequence/design.md](../14-_source_sequence/design.md)의 한 페이지 안에서 실제 원문 문자 번호의 연속성을 검사한다.
- [../90-_bit_labels/design.md](../90-_bit_labels/design.md)의 비트별 설명에서 7부터 0까지 배정이 이어지는지 확인한다.

## 사용 조건과 보장

- 사용 전 조건: 글자 누락이 없는 하나의 표 후보이며 제외 글자와 메모를 분리했다.
- 정상 완료 시 보장: 바깥 표의 외곽과 셀, 안쪽 표의 외곽과 셀을 순서대로 돌려준다.
- 실패 시 보장: 불확실하면 None이다. 예상하지 않은 내부 예외는 전달한다.
- 호출자 책임: 입력 계약을 지키고 결과와 입력의 내부 자료를 불변으로 취급한다.

## 호출 정의

```python
def _byte_inset(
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
| [../87-_plain_rows/design.md](../87-_plain_rows/design.md) | 경계와 셀로 병합이나 누락이 없는 행렬을 확인한다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../87-_plain_rows/design.md](../87-_plain_rows/design.md) | 호출 결과와 보류 조건 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../91-_byte_offset/design.md](../91-_byte_offset/design.md) | 해당 설명 칸의 행에서 단일 바이트 위치를 확인한다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../91-_byte_offset/design.md](../91-_byte_offset/design.md) | 호출 결과와 보류 조건 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../14-_source_sequence/design.md](../14-_source_sequence/design.md) | 한 페이지 안에서 실제 원문 문자 번호의 연속성을 검사한다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../14-_source_sequence/design.md](../14-_source_sequence/design.md) | 호출 결과와 보류 조건 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../90-_bit_labels/design.md](../90-_bit_labels/design.md) | 비트별 설명에서 7부터 0까지 배정이 이어지는지 확인한다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../90-_bit_labels/design.md](../90-_bit_labels/design.md) | 호출 결과와 보류 조건 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. 56칸 중 처음 45칸이 완전한 9행 5열 표, 마지막 10칸은 첫 본문 행의 설명 안에 든 다섯 행이어야 한다. 빈 후보의 왼쪽을 안쪽 표의 오른쪽으로 본다.
2. 양옆에 9.72pt씩 0.01pt 오차의 여백과 위쪽 20pt 초과(끝 1e-9pt 보류)의 간격이 있고 같은 행 첫 칸은 단일 바이트 위치여야 한다. 다섯 머리 칸을 Bytes, I/O1, Admin1, Disc1, Description 순서와 끝 공백까지 대조한다.
3. 안쪽 표가 실제 네 변과 두 열 머리, 7부터 0까지 빈 곳 없는 비트 배정과 원문 순서를 모두 만족해야 한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| _byte_inset-01 nested | 한 바이트의 비트 설명과 여백 | 45칸과 10칸 | 두 표의 모든 칸과 원문을 대조한다. |
| _byte_inset-02 hold | 구간·순서·머리글·테두리·여백 불일치 | None | 조건별 부분 일치 사례를 확인한다. |
