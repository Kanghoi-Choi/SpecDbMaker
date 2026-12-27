# spec_parser.structure.base_tables._field_candidate 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.base_tables._field_candidate`
- 구현 위치: [../../../../../../../src/spec_parser/structure/base_tables.py](../../../../../../../src/spec_parser/structure/base_tables.py)
- 동작: 다른 요소와 충돌하지 않는 두 열 표와 대체할 후보를 결정한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출

## 범위·전제·실행 환경

[../design.md](../design.md)의 Python 3.12 가상환경을 사용한다. 가시 쪽의 좌표와 거리는 포인트 단위다.

## 참조 계약

- [../../../01-types/08-tablecandidate/design.md](../../../01-types/08-tablecandidate/design.md)의 `TableCandidate` 계약을 따른다.
- [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md)의 `Line` 계약을 따른다.
- [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md)의 `LayoutPage` 계약을 따른다.
- [../02-_field_band/design.md](../02-_field_band/design.md)에 따라 표제 아래에서 이어지는 첫 격자의 사각형을 모은다.
- [../04-_field_cells/design.md](../04-_field_cells/design.md)에 따라 두 열의 머리 배경과 선 접점을 확인하고 열 우선으로 칸을 구성한다.
- [../05-_field_names/design.md](../05-_field_names/design.md)에 따라 표제에 대응하는 머리와 각 행의 범위 및 필드명을 대조한다.
- [../06-_field_letters/design.md](../06-_field_letters/design.md)에 따라 표제 다음의 연속된 원문을 행·열 순서로 확인한다.

## 사용 조건과 보장

- 사용 전 조건: 같은 원문에서 얻은 자료를 원래 순서와 좌표로 전달한다.
- 정상 완료 시 보장: 인쇄 격자와 대체할 오른쪽 한 열 후보를 반환한다. 해당 후보가 없으면 둘째 값은 `None`이다.
- 실패 시 보장: 기존 두 열 표나 충돌·모호성이 있으면 `None`이다. 예기치 않은 내부 예외는 호출자에게 전달한다.
- 호출자 책임: 근거가 부족하면 원래 자료와 지적을 유지한다.

## 호출 정의

```python
def _field_candidate(
    page: LayoutPage, title: Line, excluded: set[str],
) -> tuple[TableCandidate, TableCandidate | None] | None:
    ...
```

암묵적인 수신 객체는 없다. 매개변수는 선언 순서대로 사용하며 생략할 수 없다.

## 매개변수

### 필수 매개변수

- `page`
  - 타입: `LayoutPage`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 원래 검출 후보를 가진 배치 쪽
- `title`
  - 타입: `Line`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 한 줄의 인쇄 표제
- `excluded`
  - 타입: `set[str]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 머리·꼬리말과 절 제목 등 제외 문자 ID

## 반환값

- 정확한 타입: `tuple[TableCandidate, TableCandidate | None] | None`
- 인쇄 격자와 대체할 오른쪽 한 열 후보를 반환한다. 해당 후보가 없으면 둘째 값은 `None`이다.
- 기존 두 열 표나 충돌·모호성이 있으면 `None`이다.

## 상태·외부 변화

입력과 하위 객체를 변경하지 않는다. 호출별 지역 자료만 사용하고 외부에 저장하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../02-_field_band/design.md](../02-_field_band/design.md) | 표제 아래에서 이어지는 첫 격자의 사각형을 모은다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../02-_field_band/design.md](../02-_field_band/design.md) | 표제 아래에서 이어지는 첫 격자의 사각형을 모은다. | 구현 완료·필수 검증 통과 | 연결 검증 전 |
| [../04-_field_cells/design.md](../04-_field_cells/design.md) | 두 열의 머리 배경과 선 접점을 확인하고 열 우선으로 칸을 구성한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../04-_field_cells/design.md](../04-_field_cells/design.md) | 두 열의 머리 배경과 선 접점을 확인하고 열 우선으로 칸을 구성한다. | 구현 완료·필수 검증 통과 | 연결 검증 전 |
| [../05-_field_names/design.md](../05-_field_names/design.md) | 표제에 대응하는 머리와 각 행의 범위 및 필드명을 대조한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../05-_field_names/design.md](../05-_field_names/design.md) | 표제에 대응하는 머리와 각 행의 범위 및 필드명을 대조한다. | 구현 완료·필수 검증 통과 | 연결 검증 전 |
| [../06-_field_letters/design.md](../06-_field_letters/design.md) | 표제 다음의 연속된 원문을 행·열 순서로 확인한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../06-_field_letters/design.md](../06-_field_letters/design.md) | 표제 다음의 연속된 원문을 행·열 순서로 확인한다. | 구현 완료·필수 검증 통과 | 연결 검증 전 |

## 상세 동작

1. 굵은 수평 한 줄에 Figure와 0으로 시작하지 않는 한 자리부터 네 자리 번호, 콜론과 지정된 표제 계열이 있어야 한다. 쪽 안의 동일 번호 표제는 한 번만 허용한다.
2. 표제 직후의 첫 격자를 복원한다. 표제 양끝은 표 너비 안에 있고 가운데 차이가 3 이하여야 한다. 표제 위에서 격자 끝까지 겹치는 이미지와 표제 외의 번호 표제를 거절한다.
3. 원문 문자와 필드명 검사를 통과해야 한다. 겹치는 검출 후보가 없으면 전체를 복구한다.
4. 검출 후보가 하나인 경우 예약 표의 오른쪽 열만 허용한다. 모든 칸은 같은 순서이며 오른쪽 끝은 3 이내, 나머지 변은 0.6 이내로 인쇄 경계와 맞아야 한다. 후보의 외곽은 첫 칸 시작부터 마지막 칸 끝까지다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| field-candidate-01 정상 | 표 후보 없음 또는 예약 설명 열만 검출 | 인쇄한 두 열과 대체할 후보 반환 | 인쇄 경계·후보 순서 대조 |
| field-candidate-02 경계·실패 | 정상 표, 같은 번호 중복, 다른 그림과 겹침 | `None` | 후보와 표제를 바꾸어 확인 |
