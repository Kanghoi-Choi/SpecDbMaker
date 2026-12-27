# spec_parser.structure.base_tables.speed_columns 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.base_tables.speed_columns`
- 구현 위치: [../../../../../../../src/spec_parser/structure/base_tables.py](../../../../../../../src/spec_parser/structure/base_tables.py)
- 동작: 회전식 매체 정보 로그의 안쪽 왼쪽 열과 바깥 설명의 줄 끝 공백을 대조한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출

## 범위·전제·실행 환경

[../design.md](../design.md)의 Python 3.12 가상환경을 사용한다. 가시 쪽의 좌표와 거리는 포인트 단위다.

## 참조 계약

- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)의 `Box` 계약을 따른다.
- [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md)의 `Char` 계약을 따른다.
- [../../../01-types/08-tablecandidate/design.md](../../../01-types/08-tablecandidate/design.md)의 `TableCandidate` 계약을 따른다.
- [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md)의 `LayoutPage` 계약을 따른다.
- [../12-_speed_start/design.md](../12-_speed_start/design.md)에 따라 회전 속도 값 표의 왼쪽 겹선과 각 행의 가로 접점을 대조한다.
- [../13-_speed_space/design.md](../13-_speed_space/design.md)에 따라 Spinup Count의 쉼표 뒤 공백이 다음 줄의 첫 단어에 이어지는지 확인한다.

## 사용 조건과 보장

- 사용 전 조건: 같은 원문에서 얻은 자료를 원래 순서와 좌표로 전달한다.
- 정상 완료 시 보장: 왼쪽 경계만 보정한 칸과 여백 대조에서 별도로 확인한 공백 하나 또는 공백이 없으면 둘째 값 `None`을 반환한다.
- 실패 시 보장: 표제·축·행·여백 조건이 다르면 전체가 `None`이다. 예기치 않은 내부 예외는 호출자에게 전달한다.
- 호출자 책임: 근거가 부족하면 원래 자료와 지적을 유지한다.

## 호출 정의

```python
def speed_columns(
    page: LayoutPage, table: TableCandidate, excluded: set[str],
) -> tuple[tuple[Box, ...], Char | None] | None:
    ...
```

암묵적인 수신 객체는 없다. 매개변수는 선언 순서대로 사용하며 생략할 수 없다.

## 매개변수

### 필수 매개변수

- `page`
  - 타입: `LayoutPage`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 표제가 있는 한 쪽
- `table`
  - 타입: `TableCandidate`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 두 격자가 합쳐진 원래 후보
- `excluded`
  - 타입: `set[str]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 본문에서 제외할 원문 ID

## 반환값

- 정확한 타입: `tuple[tuple[Box, ...], Char | None] | None`
- 왼쪽 경계만 보정한 칸과 여백 대조에서 별도로 확인한 공백 하나 또는 공백이 없으면 둘째 값 `None`을 반환한다.
- 표제·축·행·여백 조건이 다르면 전체가 `None`이다.

## 상태·외부 변화

입력과 하위 객체를 변경하지 않는다. 호출별 지역 자료만 사용하고 외부에 저장하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../12-_speed_start/design.md](../12-_speed_start/design.md) | 회전 속도 값 표의 왼쪽 겹선과 각 행의 가로 접점을 대조한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../12-_speed_start/design.md](../12-_speed_start/design.md) | 회전 속도 값 표의 왼쪽 겹선과 각 행의 가로 접점을 대조한다. | 구현 완료·필수 검증 통과 | 연결 검증 전 |
| [../13-_speed_space/design.md](../13-_speed_space/design.md) | Spinup Count의 쉼표 뒤 공백이 다음 줄의 첫 단어에 이어지는지 확인한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../13-_speed_space/design.md](../13-_speed_space/design.md) | Spinup Count의 쉼표 뒤 공백이 다음 줄의 첫 단어에 이어지는지 확인한다. | 구현 완료·필수 검증 통과 | 연결 검증 전 |

## 상세 동작

1. 실패하지 않은 쪽의 22칸 후보, 7 초과 9 미만 위의 한 줄짜리 굵은 Figure 번호 표제 Rotational Media Information Log Page를 확인한다. 1~4자리 양의 번호, 마지막 공백과 너비 안의 원문 표제가 유일해야 하며 회전 없이 원문·문자 ID와 일치해야 한다.
2. 표 내부와 오른쪽으로 5 미만에 중심이 있는 문자는 제외 집합에 속하면 안 된다. 첫 12칸은 바깥 두 열로 두고 그 다음 10칸에서 왼쪽 중심을 구한다. 마지막 설명은 바깥 설명 시작과 우변·밑변에 일치해야 한다.
3. 바깥 첫 열의 여섯 칸에 중심으로 들어오는 문자가 순서대로 Bytes, 1:0, 3:2, 5:4, 7:6, 11:8인지 확인한다. 내부에서만 왼쪽 다섯 칸의 시작을 겹선 중심으로 바꾼다. 거리 한계에서는 10의 음의 9승 이내의 차이를 같은 값으로 본다.
4. 원래 오른쪽 끝부터 5 미만 바깥에 중심이 있는 문자가 있으면 하나여야 한다. 제외되지 않은 앞뒤 문맥이 분명한 줄 끝 공백인지 오른쪽 끝에서 3만큼 더한 상한으로 확인한다.
5. 호출자가 원본의 우변, 보정 결과와 별도 공백을 함께 사용해 안팎 오른쪽 겹선·여백·표와 칸 소속을 다시 확인한다. 원문 공백은 출력에서 제거하지 않는다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| speed-columns-01 정상 | 두 열 6행 안의 두 열 5행과 마지막 행의 줄바꿈 | 다섯 칸의 왼쪽만 복구하고 공백을 식별 | 검출 칸과 인쇄선 대조 |
| speed-columns-02 경계·실패 | 다른 표제, 24칸, 여백의 비공백·두 번째 문자 | `None` | 머리와 여백을 바꿔 확인 |
