# spec_parser.structure.base_tables._inset_shape 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.base_tables._inset_shape`
- 구현 위치: [../../../../../../../src/spec_parser/structure/base_tables.py](../../../../../../../src/spec_parser/structure/base_tables.py)
- 동작: 검출 격자와 인쇄 격자 사이의 개수·위치 및 설명 칸의 포함 관계를 대조한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출

## 범위·전제·실행 환경

[../design.md](../design.md)의 Python 3.12 가상환경을 사용한다. 가시 쪽의 좌표와 거리는 포인트 단위다.

## 참조 계약

- [../../../01-types/08-tablecandidate/design.md](../../../01-types/08-tablecandidate/design.md)의 `TableCandidate` 계약을 따른다.
- [../27-_inset_positions/design.md](../27-_inset_positions/design.md)에 따라 검출 조각과 원문에서 대응하는 행·열의 양끝을 대조한다.

## 사용 조건과 보장

- 사용 전 조건: 같은 원문에서 얻은 자료를 원래 순서와 좌표로 전달한다.
- 정상 완료 시 보장: 명칭별 격자 수와 설명 열의 안쪽 포함 관계가 맞으면 참이다.
- 실패 시 보장: 칸 개수나 위치, 소속 중 하나라도 맞지 않으면 거짓이다. 예기치 않은 내부 예외는 호출자에게 전달한다.
- 호출자 책임: 근거가 부족하면 원래 자료와 지적을 유지한다.

## 호출 정의

```python
def _inset_shape(
    name: str, originals: tuple[TableCandidate, ...], grids: tuple[TableCandidate, ...],
) -> bool:
    ...
```

암묵적인 수신 객체는 없다. 매개변수는 선언 순서대로 사용하며 생략할 수 없다.

## 매개변수

### 필수 매개변수

- `name`
  - 타입: `str`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: Figure 번호와 콜론 뒤의 실제 명칭이다.
- `originals`
  - 타입: `tuple[TableCandidate, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 모든 검출 격자를 왼쪽부터 정렬한다.
- `grids`
  - 타입: `tuple[TableCandidate, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 인쇄선으로 분리한 격자를 왼쪽부터 정렬한다.

## 반환값

- 정확한 타입: `bool`
- 명칭별 격자 수와 설명 열의 안쪽 포함 관계가 맞으면 참이다.
- 칸 개수나 위치, 소속 중 하나라도 맞지 않으면 거짓이다.

## 상태·외부 변화

입력과 하위 객체를 변경하지 않는다. 호출별 지역 자료만 사용하고 외부에 저장하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../27-_inset_positions/design.md](../27-_inset_positions/design.md) | 검출 조각과 원문에서 대응하는 행·열의 양끝을 대조한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../27-_inset_positions/design.md](../27-_inset_positions/design.md) | 검출 조각과 원문에서 대응하는 행·열의 양끝을 대조한다. | 구현 완료·필수 검증 통과 | 연결 검증 전 |

## 상세 동작

1. CDP·UUID·SGLS·Connect의 검출 칸 수 조합이 실제 인쇄 격자 칸 수와 대응하는지 확인한다. 중복되거나 좌표가 빠진 칸은 허용하지 않는다.
2. 바깥 표의 위치, 비트 설명과 값 표 사이 여백을 확인한다. 구판 UUID가 넓은 오른쪽 여백을 가진 경우를 구별한다.
3. 각 안표가 한 개의 마지막 설명 칸에만 들어가고 아래 간격이 0.4 초과 5 미만인지 본다.
4. 원래 조각의 위치와 포함 범위를 비교한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| inset-shape-01 정상 | CDP 19칸, 18칸 검출 | 19칸·4칸·14칸으로 분리되면 참 | 누락된 좌우 열과 포함 범위를 확인한다. |
| inset-shape-02 경계·실패 | 설명 열 경계를 넘은 안표 | 거짓 | 중첩된 표의 위치를 옮긴다. |
