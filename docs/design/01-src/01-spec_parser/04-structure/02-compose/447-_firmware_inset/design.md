# spec_parser.structure.compose._firmware_inset 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose._firmware_inset`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: 갱신 능력의 격자 한 곳을 바깥 2행 5열과 아래 겹선이 다른 비트 표 6행 2열로 나눈다.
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
- [../445-_inset_bottom/design.md](../445-_inset_bottom/design.md)의 안쪽 밑변 겹선의 위치
- [../352-_inset_source/design.md](../352-_inset_source/design.md)의 원래 단일 후보에 든 글자와 순서
- [../14-_source_sequence/design.md](../14-_source_sequence/design.md)의 한 쪽의 연속된 문자 번호
- [../446-_firmware_fields/design.md](../446-_firmware_fields/design.md)의 바깥 설명과 안쪽 비트 표 및 마지막 공백

## 사용 조건과 보장

- 사용 전 조건: 모든 원문 자료는 한 문서에서 읽은 가시 좌표와 식별자를 유지한다.
- 정상 완료 시 보장: 바깥 외곽과 기존 10칸, 안쪽 외곽 및 확인한 12칸을 돌려준다.
- 실패 시 보장: 표제·양쪽 격자·원문과 경계가 일치하지 않으면 None이다. 예기치 않은 내부 예외는 호출자에게 전달한다.
- 호출자 책임: NVMe Base 전체에서 다른 후보·표제·절과 겹침이 없는 단일 원본 후보에만 적용한다. 안쪽 표를 바깥 설명 아래에 연결하고 기존 원문 배정을 유지한다.

## 호출 정의

```python
def _firmware_inset(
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
  - 의미·제약: 단일한 한 줄 컨트롤러 식별 표제
- `table`
  - 타입: `TableCandidate`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 설명 칸과 비트 표를 한 후보로 읽은 단일 표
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
- 바깥 외곽과 기존 10칸, 안쪽 외곽 및 확인한 12칸을 돌려준다.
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
| [../445-_inset_bottom/design.md](../445-_inset_bottom/design.md) | 안쪽 밑변 겹선의 위치 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../445-_inset_bottom/design.md](../445-_inset_bottom/design.md) | 안쪽 밑변 겹선의 위치 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../352-_inset_source/design.md](../352-_inset_source/design.md) | 원래 단일 후보에 든 글자와 순서 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../352-_inset_source/design.md](../352-_inset_source/design.md) | 원래 단일 후보에 든 글자와 순서 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../14-_source_sequence/design.md](../14-_source_sequence/design.md) | 한 쪽의 연속된 문자 번호 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../14-_source_sequence/design.md](../14-_source_sequence/design.md) | 한 쪽의 연속된 문자 번호 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../446-_firmware_fields/design.md](../446-_firmware_fields/design.md) | 바깥 설명과 안쪽 비트 표 및 마지막 공백 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../446-_firmware_fields/design.md](../446-_firmware_fields/design.md) | 바깥 설명과 안쪽 비트 표 및 마지막 공백 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. 기존 표 후보 한 개에서 22칸이 모두 검출됐고 번호를 포함한 컨트롤러 식별 표제가 한 줄인지 본다. 표 좌우 범위 안에 있고 인쇄 간격이 7포인트 초과 9포인트 미만이며 [../436-_aligned_title/design.md](../436-_aligned_title/design.md)에서 쪽과 원문이 같아야 한다.
2. 앞의 10칸과 나머지 12칸을 [../87-_plain_rows/design.md](../87-_plain_rows/design.md)에 따로 전달해 외부·내부 격자를 확인한다. 안쪽 표의 오른쪽과 밑변은 처음에는 바깥과 같다. 내부의 왼쪽은 마지막 설명 칸에서 5포인트 초과 6포인트 미만, 위는 40포인트 초과 41포인트 미만 들어가 있다.
3. [../445-_inset_bottom/design.md](../445-_inset_bottom/design.md)에 안쪽 마지막 두 칸과 바깥 마지막 행, 원본 획을 주어 내부의 실제 밑변을 찾고 [../352-_inset_source/design.md](../352-_inset_source/design.md)의 글자가 표제와 연속인지 확인한다. 표제와 전체 원문의 번호·내용이 현재 조합에 남아 있어야 한다.
4. 안쪽 두 열의 마지막 칸과 안쪽 외곽 밑변만 겹선 가운데에 둔다. [../446-_firmware_fields/design.md](../446-_firmware_fields/design.md)에 바깥 행, 조정한 안쪽 외곽, 원문과 선 및 안쪽 칸을 보내 일치할 때만 두 표의 영역과 칸을 순서대로 돌려준다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| firmware-inset | 5개 열과 260의 비트 표가 같은 후보에 있는 경우 | 설명 안에 들어가는 6행과 실제 밑변, 바깥 2행을 반환 | 다른 바이트·표제·다른 쪽에서 이어진 행, 별도 이미지, 제외 글자와 밑변의 변화로 비교한다. |
