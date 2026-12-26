# spec_parser.structure.compose._prp_header 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose._prp_header`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: PRP 표제부터 본문 마지막 칸까지의 원문과 머리행 눈금이 한 표에 모두 대응하는지 확인한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출. 제너레이터가 아니다.
- 분해 검토: 표제·격자·눈금·머리글·원문 순서를 각각 전용 함수에서 확인한다. 이 함수는 원문을 앞에서부터 소비하고 누락과 중복이 없는지 한 흐름에서 대조한다.

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md#범위전제실행-환경)의 Python 3.12 가상환경과 도구 버전을 적용한다.

## 참조 계약

- [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md)의 `LayoutPage` 쪽의 배치와 원문 후보
- [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md)의 `Line` 원문 문자와 줄의 배치
- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)의 `Box` 원문 좌표 네 개로 나타낸 영역
- [../375-_prp_fields/design.md](../375-_prp_fields/design.md)의 표제에 따른 본문 칸 대조 기준
- [../377-_prp_rows/design.md](../377-_prp_rows/design.md)의 병합과 행 순서 확인
- [../376-_prp_ticks/design.md](../376-_prp_ticks/design.md)의 두 열과 실제 세 눈금 대조
- [../14-_source_sequence/design.md](../14-_source_sequence/design.md)의 원문 문자 순번 확인
- [../378-_prp_labels/design.md](../378-_prp_labels/design.md)의 머리행 값과 글꼴 확인

## 사용 조건과 보장

- 사용 전 조건: 모든 원문 자료는 한 문서에서 읽은 가시 좌표와 식별자를 유지한다.
- 정상 완료 시 보장: 모든 문자가 하나의 표에 대응할 때 세 눈금의 원래 외곽을 순서대로 반환한다.
- 실패 시 보장: 대조에 실패하면 빈 튜플을 반환한다. 예기치 않은 내부 예외는 호출자에게 전달한다.
- 호출자 책임: 다른 도형·표·제목·이미지 및 절과 충돌하지 않는지 확인하고 표제 연결과 머리행 확인 지적을 유지한다.

## 호출 정의

```python
def _prp_header(
    page: LayoutPage, title: Line, box: Box, cells: tuple[Box | None, ...], excluded: set[str],
) -> tuple[Box, ...]:
    ...
```

모듈 함수이므로 암묵적인 수신 객체가 없다. 모든 인자는 선언 순서를 따르며 생략할 수 없다.

## 매개변수

### 필수 매개변수

- `page`
  - 타입: `LayoutPage`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 현재 쪽의 원문과 배치
- `title`
  - 타입: `Line`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 한 줄의 원문 표제 후보
- `box`
  - 타입: `Box`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 기존 표 본체의 외곽
- `cells`
  - 타입: `tuple[Box | None, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 원래 셀 후보의 위치
- `excluded`
  - 타입: `set[str]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 제목·여백 등으로 이미 분리한 문자 번호

## 반환값

- 정확한 타입: `tuple[Box, ...]`
- 모든 문자가 하나의 표에 대응할 때 세 눈금의 원래 외곽을 순서대로 반환한다.
- 대조에 실패하면 빈 튜플을 반환한다.

## 상태·외부 변화

입력과 그 내부 자료를 변경하지 않는다. 파일이나 네트워크에 접근하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md) | `LayoutPage` 쪽의 배치와 원문 후보 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md) | `Line` 원문 문자와 줄의 배치 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md) | `Box` 원문 좌표 네 개로 나타낸 영역 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../375-_prp_fields/design.md](../375-_prp_fields/design.md) | 표제에 따른 본문 칸 대조 기준 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../375-_prp_fields/design.md](../375-_prp_fields/design.md) | 표제에 따른 본문 칸 대조 기준 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../377-_prp_rows/design.md](../377-_prp_rows/design.md) | 병합과 행 순서 확인 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../377-_prp_rows/design.md](../377-_prp_rows/design.md) | 병합과 행 순서 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../376-_prp_ticks/design.md](../376-_prp_ticks/design.md) | 두 열과 실제 세 눈금 대조 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../376-_prp_ticks/design.md](../376-_prp_ticks/design.md) | 두 열과 실제 세 눈금 대조 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../14-_source_sequence/design.md](../14-_source_sequence/design.md) | 원문 문자 순번 확인 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../14-_source_sequence/design.md](../14-_source_sequence/design.md) | 원문 문자 순번 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../378-_prp_labels/design.md](../378-_prp_labels/design.md) | 머리행 값과 글꼴 확인 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../378-_prp_labels/design.md](../378-_prp_labels/design.md) | 머리행 값과 글꼴 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. [../375-_prp_fields/design.md](../375-_prp_fields/design.md)와 [../377-_prp_rows/design.md](../377-_prp_rows/design.md)로 표제에 해당하는 원래 칸 수와 배치를 확인한다. 실패한 쪽은 제외한다. 원문과 같은 번호 표제는 실제 쪽에서 원문 조각과 외곽·방향이 일치하는 굵은 수평 한 줄이고 본체보다 위에 있어야 한다. 표제와 본체의 중심은 가로 2포인트 이내이고 쪽 안쪽에 있어야 한다.
2. [../376-_prp_ticks/design.md](../376-_prp_ticks/design.md)가 확인한 첫 눈금의 위에서 본체 윗변까지 중심이 있는 글자를 머리행 후보로 둔다. 표제 아래부터 본체 끝까지 쪽 전체 너비의 글자를 원문 번호 순서로 모은다.
3. 표제부터 [../14-_source_sequence/design.md](../14-_source_sequence/design.md)에서 쪽과 연속성을 확인한다. 표제 글자가 원래 조각의 문자 번호와 문구에 일치하고 전체 문자가 제외되지 않은 수평 한 글자 단위여야 한다.
4. [../378-_prp_labels/design.md](../378-_prp_labels/design.md)에서 확인한 머리행이 원문 처음에 있어야 한다. 각 글자는 양 끝 안쪽에 있고 눈금 위쪽보다 낮아야 한다. 문자 외곽이 본체 위쪽을 지나는 경우는 1.11포인트까지 허용한다. 첫 63의 시작이 본체 왼쪽에서 4~17포인트 안이어야 한다.
5. 각 행의 기준 칸 값 길이대로 원래 문자를 잘라 값이 그대로인지 비교하고 모든 문자 중심이 해당 칸 안에만 있는지 확인한다. 남은 문자가 없어야 한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| prp-source | 원본 순서가 이어지는 네 표제와 머리글·본문 | 대응한 눈금 세 개 | 여러 판본의 글꼴과 목록의 각 수식·말줄임표·머리글 끝 공백을 대조한다. |
| prp-source-block | 문자 누락·삽입·회전·위치 변경·다른 쪽·다른 표제와 표 | 빈 튜플 | 제외 문자와 마지막 본문, 각 열을 바꾸거나 다른 줄을 끼워 대조한다. |
