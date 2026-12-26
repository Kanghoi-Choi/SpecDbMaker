# spec_parser.structure.compose._base_corner 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose._base_corner`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: 원문 전체가 맞는 NVMe Base 단위 격자 표에서 이중 음영으로 빠진 왼쪽 위 머리 하나를 확인한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출. 제너레이터가 아니다.

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md#범위전제실행-환경)의 Python 3.12 가상환경과 도구 버전을 적용한다.

## 참조 계약

- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)의 `Box` 원문 좌표 네 개로 나타낸 영역
- [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md)의 `Char` PDF에서 직접 읽은 문자와 배치
- [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md)의 `LayoutPage` 쪽의 배치와 원문 후보
- [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md)의 `Line` 원문 문자와 줄의 배치
- [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md)의 `Fragment` 원문 조각과 문자 ID
- [../../../01-types/08-tablecandidate/design.md](../../../01-types/08-tablecandidate/design.md)의 `TableCandidate` 원문 격자와 표의 칸 후보
- [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md)의 `Edge` 선 조각과 방향
- [../../../01-types/07-imagebox/design.md](../../../01-types/07-imagebox/design.md)의 `ImageBox` 이미지 위치
- [../87-_plain_rows/design.md](../87-_plain_rows/design.md)의 칸 하나를 더한 직사각형 확인
- [../14-_source_sequence/design.md](../14-_source_sequence/design.md)의 표제와 모든 원문 문자의 순서 대조
- [../422-_corner_fields/design.md](../422-_corner_fields/design.md)의 표제 및 행·열별 필드 확인
- [../421-_shaded_corner/design.md](../421-_shaded_corner/design.md)의 빠진 머리의 실제 음영과 글자 위치 확인

## 사용 조건과 보장

- 사용 전 조건: 모든 원문 자료는 한 문서에서 읽은 가시 좌표와 식별자를 유지한다.
- 정상 완료 시 보장: 지정한 모든 조건을 만족할 때에만 참이다.
- 실패 시 보장: 근거가 모자라거나 충돌하면 거짓이다. 예기치 않은 내부 예외는 호출자에게 전달한다.
- 호출자 책임: 기존 후보가 확정된 표이고 첫 칸 이외의 모든 단위 칸이 있어야 한다. 5개일 때에는 마지막 설명 안의 기록 동작 값 표 한 개를 먼저 확인한다. 나머지는 독립 표에만 적용한다. 판독할 때에도 원문과 기존 격자를 사용한다.

## 호출 정의

```python
def _base_corner(
    page: LayoutPage, box: Box, cells: tuple[Box | None, ...], gap: Box, excluded: set[str],
) -> bool:
    ...
```

모듈 함수이므로 암묵적인 수신 객체가 없다. 모든 인자는 선언 순서를 따르며 생략할 수 없다.

## 매개변수

### 필수 매개변수

- `page`
  - 타입: `LayoutPage`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 표 후보와 원래 선, 캡션 줄 및 문자를 가진 해당 쪽
- `box`
  - 타입: `Box`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 한 개의 표로 확정한 원래 외곽
- `cells`
  - 타입: `tuple[Box | None, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 표에서 검출한 3개, 5개, 13개 또는 31개의 단위 칸 좌표
- `gap`
  - 타입: `Box`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 빠진 첫 행의 첫째 열에서 기존 축이 만드는 칸
- `excluded`
  - 타입: `set[str]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 절 제목과 이미 제외된 글자 번호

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
| [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md) | `LayoutPage` 쪽의 배치와 원문 후보 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md) | `Line` 원문 문자와 줄의 배치 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md) | `Fragment` 원문 조각과 문자 ID | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/08-tablecandidate/design.md](../../../01-types/08-tablecandidate/design.md) | `TableCandidate` 원문 격자와 표의 칸 후보 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md) | `Edge` 선 조각과 방향 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/07-imagebox/design.md](../../../01-types/07-imagebox/design.md) | `ImageBox` 이미지 위치 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../87-_plain_rows/design.md](../87-_plain_rows/design.md) | 칸 하나를 더한 직사각형 확인 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../87-_plain_rows/design.md](../87-_plain_rows/design.md) | 칸 하나를 더한 직사각형 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../14-_source_sequence/design.md](../14-_source_sequence/design.md) | 표제와 모든 원문 문자의 순서 대조 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../14-_source_sequence/design.md](../14-_source_sequence/design.md) | 표제와 모든 원문 문자의 순서 대조 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../422-_corner_fields/design.md](../422-_corner_fields/design.md) | 표제 및 행·열별 필드 확인 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../422-_corner_fields/design.md](../422-_corner_fields/design.md) | 표제 및 행·열별 필드 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../421-_shaded_corner/design.md](../421-_shaded_corner/design.md) | 빠진 머리의 실제 음영과 글자 위치 확인 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../421-_shaded_corner/design.md](../421-_shaded_corner/design.md) | 빠진 머리의 실제 음영과 글자 위치 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. 판독 실패가 없는 쪽에서 외곽이 같은 원문 후보는 하나뿐이고 전달받은 단위 칸 전부와 일치해야 한다. [../87-_plain_rows/design.md](../87-_plain_rows/design.md)에 기존 격자와 빠진 왼쪽 위 한 칸을 전달해 직사각형인지 확인한다.
2. 위로 4포인트 초과 9포인트 미만에 단독으로 인쇄한 굵은 가로 표제의 범위와 원문·글자를 확인한다. 표제의 원문 조각은 같은 쪽의 수평 content이고 영역과 원문 문자 번호가 표제와 같아야 한다. 표제 아래부터 표 끝까지 다른 캡션이나 겹치는 그림이 없어야 한다. 표제와 해당 범위에 줄의 세로 중심이 들어온 모든 문자는 제외되지 않은 수평 낱글자다.
3. 칸 내부에 중심이 있는 원문을 ID 길이·사전 순으로 배열한 뒤 행과 열 순서로 이으면 표제 직후부터 모든 글자가 [../14-_source_sequence/design.md](../14-_source_sequence/design.md)에서 연속이어야 한다. 머리의 글꼴은 모두 Arial-BoldMT이다.
4. [../422-_corner_fields/design.md](../422-_corner_fields/design.md)에 표제와 각 칸의 공백 포함 문구를, [../421-_shaded_corner/design.md](../421-_shaded_corner/design.md)에 빠진 좌표·첫 칸 문자·쪽 전체의 선과 머리가 Bits·Description 두 칸인지 여부를 보낸다. 둘 다 일치하면 원래 축으로 그 칸을 판독할 수 있다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| base-corner | 장치 상태 8행, 이벤트 코드 7행 또는 목록·조닝 명령 2행, 기록 동작 3행의 왼쪽 머리만 빠진 격자 | 안팎 음영과 표제, 모든 칸이 맞아야 참 | 각 판본의 원래 순서, 이웃 판정과 칸별 문자열·번호·공백을 비교한다. |
| base-corner-hold | 다른 표, 별도 후보, 제목·행·본문 누락 또는 이미지·절 간섭 | 거짓 | 표제의 쪽 번호, 원문 조각 역할과 기울기, 번호 및 본문과 행을 하나씩 바꿔 보류되는지 비교한다. |
