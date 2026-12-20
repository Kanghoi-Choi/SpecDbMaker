# spec_parser.structure.compose._version_border 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose._version_border`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: 버전 한 행만 남은 요청 표의 설명 열 첫 글자 세 개가 잘린 경우를 확인한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출. 제너레이터가 아니다.

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md#범위전제실행-환경)의 Python 3.12 가상환경과 도구 버전을 적용한다.

## 참조 계약

- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)의 `Box` 가시 페이지 위치의 네 좌표
- [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md)의 `Edge` 선·도형의 선 조각
- [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md)의 `Char` PDF에서 직접 추출한 문자
- [../87-_plain_rows/design.md](../87-_plain_rows/design.md)의 복원한 셀의 격자 및 순서 확인
- [../188-_monospace_cells/design.md](../188-_monospace_cells/design.md)의 복원한 셀마다 글자가 온전한지 확인
- [../14-_source_sequence/design.md](../14-_source_sequence/design.md)의 머리글부터 끝 셀까지 원문 번호 연속성 확인
- [../272-_compact_code/design.md](../272-_compact_code/design.md)의 버전 이름과 둥근 고정폭 배경 확인

## 사용 조건과 보장

- 사용 전 조건: 원래 격자와 이중 테두리의 방향·간격 및 가로선과 교차점을 확인했다.
- 정상 완료 시 보장: 버전 머리와 본문의 시작 위치 및 실제 글자 배경이 모두 같은 열을 가리키면 참이다.
- 실패 시 보장: 근거가 하나라도 맞지 않으면 거짓이다. 예상하지 않은 내부 예외는 전달한다.
- 호출자 책임: 입력 계약을 지키고 결과와 입력의 내부 자료를 불변으로 취급한다.

## 호출 정의

```python
def _version_border(
    box: Box, cells: tuple[Box, ...], centers: dict[float, float], edges: tuple[Edge, ...], chars: tuple[Char, ...],
) -> bool:
    ...
```

암묵적인 수신 객체와 기본값·가변 인자가 없다. 모든 인자는 위치 또는 이름으로 제공한다.

## 매개변수

### 필수 매개변수

- `box`
  - 타입: `Box`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 원래 외곽
- `cells`
  - 타입: `tuple[Box, ...]`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 이중선 중심으로 맞춘 셀 후보
- `centers`
  - 타입: `dict[float, float]`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 원래 열 경계와 보정한 좌표의 대응
- `edges`
  - 타입: `tuple[Edge, ...]`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 해당 쪽 모든 선
- `chars`
  - 타입: `tuple[Char, ...]`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 제외 뒤 쪽의 원문 문자

## 반환값

- 정확한 타입: `bool`
- 버전 머리와 본문의 시작 위치 및 실제 글자 배경이 모두 같은 열을 가리키면 참이다.
- 근거가 하나라도 맞지 않으면 거짓이다. 예상하지 않은 내부 예외는 전달한다.

## 상태·외부 변화

입력의 내부 값까지 보존하고 지역 자료만 만든다. 파일·네트워크와 전역 상태에 영향을 주지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md) | `Box` 가시 페이지 위치의 네 좌표 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md) | `Edge` 선·도형의 선 조각 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md) | `Char` PDF에서 직접 추출한 문자 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../87-_plain_rows/design.md](../87-_plain_rows/design.md) | 복원한 셀의 격자 및 순서 확인 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../87-_plain_rows/design.md](../87-_plain_rows/design.md) | 호출 결과와 보류 조건 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../188-_monospace_cells/design.md](../188-_monospace_cells/design.md) | 복원한 셀마다 글자가 온전한지 확인 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../188-_monospace_cells/design.md](../188-_monospace_cells/design.md) | 호출 결과와 보류 조건 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../14-_source_sequence/design.md](../14-_source_sequence/design.md) | 머리글부터 끝 셀까지 원문 번호 연속성 확인 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../14-_source_sequence/design.md](../14-_source_sequence/design.md) | 호출 결과와 보류 조건 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../272-_compact_code/design.md](../272-_compact_code/design.md) | 버전 이름과 둥근 고정폭 배경 확인 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../272-_compact_code/design.md](../272-_compact_code/design.md) | 호출 결과와 보류 조건 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. 외곽과 셀을 _plain_rows로 확인한다. 세 번째 내부 경계가 왼쪽으로 5pt 초과 6pt 이하만큼 이동하고 나머지 내부 경계의 차이는 1.5pt 이하여야 한다. _monospace_cells로 글자의 온전한 귀속을 요구한다. 두 행 네 열의 시작 좌표를 경계 사전과 대조한다.
2. 셀을 행과 열 순서로 읽는다. 머리는 Byte offset, Field, Size (bytes), Description이고 본문은 0, SPDMVersion, 1 및 버전 설명 원문이다. 각 문자는 수평 한 글자이고 _source_sequence로 102자의 연속성을 확인한다.
3. 네 번째 열의 Description, Shall, version 시작 문자는 실측선에서 1.875pt 오른쪽이고 중심은 추정 경계의 왼쪽이다. 추정 경계가 앞의 두 글자 안을 지나고 마지막 글자 끝에서 오른쪽 0.2pt 안에 있다. 첫 글자의 세로 간격은 21pt와 11.459pt다. 머리와 본문은 7.5pt Arial-BoldMT 및 ArialMT다. 크기와 정렬 오차는 0.001pt에 계산 오차 10⁻⁹pt를 더한다.
4. 설명 칸 테두리에서 1pt 넘게 떨어진 여덟 획의 외곽과 실제 획, 설명 안의 SPDMVersion 11자를 _compact_code에 보낸다. 고정폭 이름과 배경까지 확인한 경우만 참이다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| _version_border-01 version | 2행 4열의 버전 표와 셋째 경계 이동 | 글자 세 곳과 필드·위치가 맞아야 참 | SPDM 1.4.1 202쪽에서 경계와 글자·서체·행 위치·필드 배경·원문 번호를 하나씩 바꿔 확인한다. |
