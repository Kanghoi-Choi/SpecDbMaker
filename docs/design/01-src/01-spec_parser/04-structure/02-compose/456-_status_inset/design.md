# spec_parser.structure.compose._status_inset 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose._status_inset`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: 완료 사건의 상태 정보에서 설명 세 칸만 잡힌 표 후보를 같은 위치의 비트 표로 복원한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출. 제너레이터가 아니다.

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md#범위전제실행-환경)의 Python 3.12 가상환경과 도구 버전을 적용한다.

## 참조 계약

- [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md)의 `LayoutPage` 쪽의 배치와 원문 후보
- [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md)의 `Line` 원문 문자와 줄의 배치
- [../../../01-types/08-tablecandidate/design.md](../../../01-types/08-tablecandidate/design.md)의 `TableCandidate` 원문 격자와 표의 칸 후보
- [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md)의 `Char` PDF에서 직접 읽은 문자와 배치
- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)의 `Box` 원문 좌표 네 개로 나타낸 영역
- [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md)의 `Edge` 선 조각과 방향
- [../436-_aligned_title/design.md](../436-_aligned_title/design.md)의 같은 쪽의 한 줄 표제 확인
- [../453-_status_rows/design.md](../453-_status_rows/design.md)의 바깥 행과 겹선 확인
- [../454-_status_bits/design.md](../454-_status_bits/design.md)의 상태 비트와 설명 격자 확인
- [../352-_inset_source/design.md](../352-_inset_source/design.md)의 원래 단일 후보에 든 글자와 순서
- [../14-_source_sequence/design.md](../14-_source_sequence/design.md)의 한 쪽의 연속된 문자 번호
- [../455-_status_fields/design.md](../455-_status_fields/design.md)의 바이트와 비트 및 설명 위치 확인

## 사용 조건과 보장

- 사용 전 조건: 모든 원문 자료는 한 문서에서 읽은 가시 좌표와 식별자를 유지한다.
- 정상 완료 시 보장: 원래 바깥 외곽을 유지한 행 순서의 칸과 안쪽 외곽 및 칸을 돌려준다.
- 실패 시 보장: 표제·양쪽 격자·원문과 경계가 일치하지 않으면 None이다. 예기치 않은 내부 예외는 호출자에게 전달한다.
- 호출자 책임: 두 후보가 주변 영역이나 다른 표제와 겹치지 않을 때만 원본 근거를 바꾸지 않고 두 격자를 함께 갱신한다.

## 호출 정의

```python
def _status_inset(
    page: LayoutPage, title: Line, table: TableCandidate, nested: TableCandidate, chars: dict[str, Char],
    excluded: set[str],
) -> tuple[tuple[Box, ...], Box, tuple[Box, ...]] | None:
    ...
```

모듈 함수이므로 암묵적인 수신 객체가 없다. 모든 인자는 선언 순서를 따르며 생략할 수 없다.

## 매개변수

### 필수 매개변수

- `page`
  - 타입: `LayoutPage`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 현재 쪽의 원본 표와 모든 선 및 글자
- `title`
  - 타입: `Line`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 완료 사건 데이터 형식 표제 한 줄
- `table`
  - 타입: `TableCandidate`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 완료 사건 후반의 바깥쪽 Bytes 표 후보
- `nested`
  - 타입: `TableCandidate`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: Description 세 칸만 검출된 안쪽 상태 표 후보
- `chars`
  - 타입: `dict[str, Char]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 조합에서 사용 가능한 문자 번호별 원문
- `excluded`
  - 타입: `set[str]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 이미 다른 용도로 배정하거나 제외한 문자 번호

## 반환값

- 정확한 타입: `tuple[tuple[Box, ...], Box, tuple[Box, ...]] | None`
- 원래 바깥 외곽을 유지한 행 순서의 칸과 안쪽 외곽 및 칸을 돌려준다.
- 표제·양쪽 격자·원문과 경계가 일치하지 않으면 None이다.

## 상태·외부 변화

입력과 그 내부 자료를 변경하지 않는다. 파일이나 네트워크에 접근하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md) | `LayoutPage` 쪽의 배치와 원문 후보 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md) | `Line` 원문 문자와 줄의 배치 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/08-tablecandidate/design.md](../../../01-types/08-tablecandidate/design.md) | `TableCandidate` 원문 격자와 표의 칸 후보 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md) | `Char` PDF에서 직접 읽은 문자와 배치 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md) | `Box` 원문 좌표 네 개로 나타낸 영역 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md) | `Edge` 선 조각과 방향 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../436-_aligned_title/design.md](../436-_aligned_title/design.md) | 같은 쪽의 한 줄 표제 확인 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../436-_aligned_title/design.md](../436-_aligned_title/design.md) | 같은 쪽의 한 줄 표제 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../453-_status_rows/design.md](../453-_status_rows/design.md) | 바깥 행과 겹선 확인 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../453-_status_rows/design.md](../453-_status_rows/design.md) | 바깥 행과 겹선 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../454-_status_bits/design.md](../454-_status_bits/design.md) | 상태 비트와 설명 격자 확인 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../454-_status_bits/design.md](../454-_status_bits/design.md) | 상태 비트와 설명 격자 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../352-_inset_source/design.md](../352-_inset_source/design.md) | 원래 단일 후보에 든 글자와 순서 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../352-_inset_source/design.md](../352-_inset_source/design.md) | 원래 단일 후보에 든 글자와 순서 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../14-_source_sequence/design.md](../14-_source_sequence/design.md) | 한 쪽의 연속된 문자 번호 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../14-_source_sequence/design.md](../14-_source_sequence/design.md) | 한 쪽의 연속된 문자 번호 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../455-_status_fields/design.md](../455-_status_fields/design.md) | 바이트와 비트 및 설명 위치 확인 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../455-_status_fields/design.md](../455-_status_fields/design.md) | 바이트와 비트 및 설명 위치 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. 바깥 표와 별도 후보인 안쪽의 설명 열은 각각 현재 쪽에 단 하나씩 있다. `Figure ` 뒤 양의 ASCII 십진수 1~4자리와 `: Format NVM Completion Event Data Format (Event Type 08h) `가 있어야 한다. 수평 범위가 바깥 표 안에 있고 7포인트 초과 9포인트 미만 위에 오는 표제를 [../436-_aligned_title/design.md](../436-_aligned_title/design.md)로 대조한다.
2. 수평선의 양 끝 높이 차이가 10억분의 1포인트 이내인 검사 사본은 첫 높이에 맞춘다. [../453-_status_rows/design.md](../453-_status_rows/design.md)에서 바깥 표와 이 선으로 실제 두 열을 얻고 [../454-_status_bits/design.md](../454-_status_bits/design.md)에 바깥 표의 행과 안쪽 후보, 선을 전달한다.
3. 전체 글자를 대조할 때는 확인한 별도 설명 열만 원문 표 후보에서 뺀 사본으로 [../352-_inset_source/design.md](../352-_inset_source/design.md)를 호출한다. 다른 표나 이미지가 간섭하거나 원문이 배정에서 빠져 있으면 보류한다. [../14-_source_sequence/design.md](../14-_source_sequence/design.md)로 표제와 본문의 연속성을 확인하고 문자 번호와 원문을 각각 대조한다.
4. 실제 두 격자와 전체 글자, 선이 [../455-_status_fields/design.md](../455-_status_fields/design.md)에서 일치할 때만 두 후보에 적용할 바깥 전체 칸, 안쪽 외곽 및 여섯 칸을 반환한다. 이전 쪽과의 연결은 기존 병합 조건을 따른다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| status-inset | 완료 사건의 뒷부분에 09:08 상태 정보와 11:10 예약 영역이 있는 경우 | 안쪽의 Bits 열을 15:1과 0으로 돌려주며 바깥 표와 원래 설명을 보존 | 이미 두 열이 있는 판본과 네 가지 인쇄 형태, 다른 그림·절 경계·원문 번호·겹선·제외 문자의 변화를 대조한다. |
