# spec_parser.structure.compose._touching_inset 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose._touching_inset`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: 완료 사건과 상태 설정 표에서 안팎의 열과 밑변이 한 좌표에 잡힌 16칸을 실제 겹선으로 분리한다.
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
- [../87-_plain_rows/design.md](../87-_plain_rows/design.md)의 외곽과 직사각형 격자의 일치
- [../450-_touching_rows/design.md](../450-_touching_rows/design.md)의 안팎 각 격자의 모든 변과 두 열의 일치
- [../352-_inset_source/design.md](../352-_inset_source/design.md)의 원래 단일 후보에 든 글자와 순서
- [../14-_source_sequence/design.md](../14-_source_sequence/design.md)의 한 쪽의 연속된 문자 번호
- [../451-_touching_labels/design.md](../451-_touching_labels/design.md)의 바깥과 안쪽 글자의 소속 및 설명 칸 공백

## 사용 조건과 보장

- 사용 전 조건: 모든 원문 자료는 한 문서에서 읽은 가시 좌표와 식별자를 유지한다.
- 정상 완료 시 보장: 바깥 표와 안쪽 표 순서로 수정한 외곽과 칸을 반환한다.
- 실패 시 보장: 표제·양쪽 격자·원문과 경계가 일치하지 않으면 None이다. 예기치 않은 내부 예외는 호출자에게 전달한다.
- 호출자 책임: NVMe Base 전체에서 다른 후보·표제·절과 겹침이 없는 단일 원본 후보에만 적용한다. 안쪽 표를 바깥 설명 아래에 연결하고 기존 원문 배정을 유지한다.

## 호출 정의

```python
def _touching_inset(
    page: LayoutPage, title: Line, table: TableCandidate, chars: dict[str, Char], excluded: set[str],
) -> tuple[Box, tuple[Box, ...], Box, tuple[Box, ...]] | None:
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
  - 의미·제약: 완료 사건 또는 상태 설정의 한 줄 번호 표제
- `table`
  - 타입: `TableCandidate`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 안팎의 두 열을 한 격자로 읽은 표
- `chars`
  - 타입: `dict[str, Char]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 조합에서 사용 가능한 문자 번호별 원문
- `excluded`
  - 타입: `set[str]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 이미 다른 용도로 배정하거나 제외한 문자 번호

## 반환값

- 정확한 타입: `tuple[Box, tuple[Box, ...], Box, tuple[Box, ...]] | None`
- 바깥 표와 안쪽 표 순서로 수정한 외곽과 칸을 반환한다.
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
| [../87-_plain_rows/design.md](../87-_plain_rows/design.md) | 외곽과 직사각형 격자의 일치 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../87-_plain_rows/design.md](../87-_plain_rows/design.md) | 외곽과 직사각형 격자의 일치 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../450-_touching_rows/design.md](../450-_touching_rows/design.md) | 안팎 각 격자의 모든 변과 두 열의 일치 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../450-_touching_rows/design.md](../450-_touching_rows/design.md) | 안팎 각 격자의 모든 변과 두 열의 일치 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../352-_inset_source/design.md](../352-_inset_source/design.md) | 원래 단일 후보에 든 글자와 순서 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../352-_inset_source/design.md](../352-_inset_source/design.md) | 원래 단일 후보에 든 글자와 순서 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../14-_source_sequence/design.md](../14-_source_sequence/design.md) | 한 쪽의 연속된 문자 번호 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../14-_source_sequence/design.md](../14-_source_sequence/design.md) | 한 쪽의 연속된 문자 번호 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../451-_touching_labels/design.md](../451-_touching_labels/design.md) | 바깥과 안쪽 글자의 소속 및 설명 칸 공백 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../451-_touching_labels/design.md](../451-_touching_labels/design.md) | 바깥과 안쪽 글자의 소속 및 설명 칸 공백 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. 원문 후보가 16칸 모두 있으며 표제에 0으로 시작하지 않는 1~4자리 그림 번호와 뒤 공백까지 포함한 `Format NVM Completion Event Data Format (Event Type 08h)` 또는 `Set Controller State – Management Operation Specific Field`가 있어야 한다. 표제는 표보다 좁고 좌우 안쪽이며 7포인트 초과 9포인트 미만 위에 있어야 한다. [../436-_aligned_title/design.md](../436-_aligned_title/design.md)에서 쪽과 원문을 확인한다.
2. 완료 사건은 앞 8칸, 상태 설정은 앞 6칸을 [../87-_plain_rows/design.md](../87-_plain_rows/design.md)에 외곽과 함께 전달해 차례로 4행과 3행 두 열인지 확인한다. 나머지 칸의 위와 오른쪽 끝, 바깥 표 열 경계와 밑변으로 안쪽의 임시 외곽을 만들고 같은 방법으로 격자를 찾는다.
3. 원래 방향이 수평이고 두 끝 높이가 10억분의 1포인트 이내로만 다르면 격자와 머리행을 대조하는 사본에서 두 끝을 첫 높이에 맞춘다. 원문 쪽의 선과 좌표는 그대로 둔다. [../450-_touching_rows/design.md](../450-_touching_rows/design.md)에서 실제 바깥과 안쪽 행을 확인한다. 완료 사건은 바깥 겹선의 반폭이 0.36포인트, 상태 설정은 0.48포인트다. 마지막 설명 칸의 좌우에서 각각 5.64포인트 또는 6포인트씩 들어간 안쪽 표의 윗변은 설명 칸 위에서 16포인트 초과 28포인트 미만 떨어져야 한다. 좌우 간격에는 0.012포인트와 계산 오차 10억분의 1을 허용한다.
4. 원래 외곽을 [../352-_inset_source/design.md](../352-_inset_source/design.md)에 주어 얻은 모든 글자가 [../14-_source_sequence/design.md](../14-_source_sequence/design.md)에서 표제와 이어지고 제외·교체된 글자가 없어야 한다. [../451-_touching_labels/design.md](../451-_touching_labels/design.md)에 실제 두 격자와 원문, 획을 전달해 맞는 경우만 두 표를 행 순으로 반환한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| touching-inset | 16칸이 열 위치와 밑변을 공유한 완료 사건 또는 상태 설정 | 실제 두 경계가 남고 안쪽 표는 마지막 설명 칸에만 놓인다. | 표제·행수·열 위치·여백·원문 순서·접점 획을 바꾼 사례와 좌우에 다른 표나 이미지가 닿는 경우를 대조한다. |
