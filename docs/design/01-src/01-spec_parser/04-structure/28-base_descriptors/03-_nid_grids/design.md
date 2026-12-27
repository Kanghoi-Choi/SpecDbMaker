# spec_parser.structure.base_descriptors._nid_grids 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.base_descriptors._nid_grids`
- 구현 위치: [../../../../../../../src/spec_parser/structure/base_descriptors.py](../../../../../../../src/spec_parser/structure/base_descriptors.py)
- 동작: 인쇄한 격자와 표제를 대조하여 같은 00 설명에 속한 두 표를 구한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출

## 범위·전제·실행 환경

[../design.md](../design.md)의 Python 3.12 가상환경을 사용한다. 가시 쪽의 좌표와 거리는 포인트 단위다.

## 참조 계약

- [../../../01-types/08-tablecandidate/design.md](../../../01-types/08-tablecandidate/design.md)의 `TableCandidate` 계약을 따른다.
- [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md)의 `LayoutPage` 계약을 따른다.
- [../02-_nid_rows/design.md](../02-_nid_rows/design.md)에 따라 종류별 값 표와 직접 바이트 설명의 문자 순서와 공백을 대조한다.
- [../../16-base_tables/24-framed_tables/design.md](../../16-base_tables/24-framed_tables/design.md)에 따라 같은 외곽선에서 이어지는 행을 모아 안쪽 격자와 바깥 격자를 분리한다.
- [../../16-base_tables/25-framed_chars/design.md](../../16-base_tables/25-framed_chars/design.md)에 따라 표제와 인쇄 본체의 수평 원문과 쪽 내 문자 ID 순서를 대조한다.

## 사용 조건과 보장

- 사용 전 조건: 같은 원문에서 얻은 자료를 원래 순서와 좌표로 전달한다.
- 정상 완료 시 보장: 한 후보 안의 바이트와 값 표가 모두 확인되면 두 격자를 그 순서로 반환한다.
- 실패 시 보장: 후보가 겹치거나 한쪽만 확인되면 빈 튜플이다. 예기치 않은 내부 예외는 호출자에게 전달한다.
- 호출자 책임: 근거가 부족하면 원래 자료와 지적을 유지한다.

## 호출 정의

```python
def _nid_grids(
    page: LayoutPage, excluded: set[str], kind: str,
) -> tuple[TableCandidate, ...]:
    ...
```

암묵적인 수신 객체는 없다. 매개변수는 선언 순서대로 사용하며 생략할 수 없다.

## 매개변수

### 필수 매개변수

- `page`
  - 타입: `LayoutPage`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 격자와 표제, 인쇄선·문자가 있는 물리 쪽.
- `excluded`
  - 타입: `set[str]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 제외할 문자 ID.
- `kind`
  - 타입: `str`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 한 쪽 전체 `whole`, 앞쪽 `first` 또는 뒤쪽 `last`를 전달한다.

## 반환값

- 정확한 타입: `tuple[TableCandidate, ...]`
- 한 후보 안의 바이트와 값 표가 모두 확인되면 두 격자를 그 순서로 반환한다.
- 후보가 겹치거나 한쪽만 확인되면 빈 튜플이다.

## 상태·외부 변화

입력과 하위 객체를 변경하지 않는다. 호출별 지역 자료만 사용하고 외부에 저장하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../02-_nid_rows/design.md](../02-_nid_rows/design.md) | 종류별 값 표와 직접 바이트 설명의 문자 순서와 공백을 대조한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../02-_nid_rows/design.md](../02-_nid_rows/design.md) | 종류별 값 표와 직접 바이트 설명의 문자 순서와 공백을 대조한다. | 구현 완료·필수 검증 통과 | 연결 검증 전 |
| [../../16-base_tables/24-framed_tables/design.md](../../16-base_tables/24-framed_tables/design.md) | 같은 외곽선에서 이어지는 행을 모아 안쪽 격자와 바깥 격자를 분리한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../../16-base_tables/24-framed_tables/design.md](../../16-base_tables/24-framed_tables/design.md) | 같은 외곽선에서 이어지는 행을 모아 안쪽 격자와 바깥 격자를 분리한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../../16-base_tables/25-framed_chars/design.md](../../16-base_tables/25-framed_chars/design.md) | 표제와 인쇄 본체의 수평 원문과 쪽 내 문자 ID 순서를 대조한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../../16-base_tables/25-framed_chars/design.md](../../16-base_tables/25-framed_chars/design.md) | 표제와 인쇄 본체의 수평 원문과 쪽 내 문자 ID 순서를 대조한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. 28·31칸 단일 표, 두 쪽의 앞 19칸과 뒤 15칸 중 해당 구분의 유일한 표와 직전 표제를 고른다.
2. 형식에 맞는 바이트·값 표의 크기와 00 설명 안의 위치를 대조한다. 인쇄선과 거리의 10억분의 1 이내는 끝값으로 보고 양 끝을 포함하지 않는다. 검출선과 바깥 표의 1.5포인트 차이는 포함한다.
3. 인쇄선의 2·3열 분할과 표제 이후 연속 문자, 칸별 실제 번호와 소속을 확인한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| nid-grids-01 정상 | 겹쳐 검출된 28칸의 단일 후보 | 10칸과 18칸 | 두 열과 세 열이 실제 선 및 번호 위치에 맞는지 대조한다. |
| nid-grids-02 경계·실패 | 임의 표제나 다른 위치와 겹친 격자 | 빈 튜플 | 문자 제외·표제 변형·중복 칸이 선택되지 않는지 확인한다. |
