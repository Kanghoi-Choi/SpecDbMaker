# spec_parser.structure.base_descriptors.descriptor_pair 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.base_descriptors.descriptor_pair`
- 구현 위치: [../../../../../../../src/spec_parser/structure/base_descriptors.py](../../../../../../../src/spec_parser/structure/base_descriptors.py)
- 동작: 두 쪽의 3h와 4h가 실제로 이어지는 식별 기술자 격자 쌍을 구한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출

## 범위·전제·실행 환경

[../design.md](../design.md)의 Python 3.12 가상환경을 사용한다. 가시 쪽의 좌표와 거리는 포인트 단위다.

## 참조 계약

- [../../../01-types/08-tablecandidate/design.md](../../../01-types/08-tablecandidate/design.md)의 `TableCandidate` 계약을 따른다.
- [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md)의 `LayoutPage` 계약을 따른다.
- [../03-_nid_grids/design.md](../03-_nid_grids/design.md)에 따라 인쇄한 격자와 표제를 대조하여 같은 00 설명에 속한 두 표를 구한다.

## 사용 조건과 보장

- 사용 전 조건: 같은 원문에서 얻은 자료를 원래 순서와 좌표로 전달한다.
- 정상 완료 시 보장: 실제 표제와 열이 이어지면 앞·뒤 쪽의 격자 묶음을 순서대로 반환한다.
- 실패 시 보장: 쪽이 이웃하지 않거나 형식과 값이 다르면 빈 튜플이다. 예기치 않은 내부 예외는 호출자에게 전달한다.
- 호출자 책임: 근거가 부족하면 원래 자료와 지적을 유지한다.

## 호출 정의

```python
def descriptor_pair(
    left: LayoutPage, right: LayoutPage, excluded: set[str],
) -> tuple[tuple[TableCandidate, ...], ...]:
    ...
```

암묵적인 수신 객체는 없다. 매개변수는 선언 순서대로 사용하며 생략할 수 없다.

## 매개변수

### 필수 매개변수

- `left`
  - 타입: `LayoutPage`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 3h 설명까지 담은 앞 쪽.
- `right`
  - 타입: `LayoutPage`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 4h·1h에서 재개되는 뒤 쪽.
- `excluded`
  - 타입: `set[str]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 두 쪽의 제외 문자 ID.

## 반환값

- 정확한 타입: `tuple[tuple[TableCandidate, ...], ...]`
- 실제 표제와 열이 이어지면 앞·뒤 쪽의 격자 묶음을 순서대로 반환한다.
- 쪽이 이웃하지 않거나 형식과 값이 다르면 빈 튜플이다.

## 상태·외부 변화

입력과 하위 객체를 변경하지 않는다. 호출별 지역 자료만 사용하고 외부에 저장하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../03-_nid_grids/design.md](../03-_nid_grids/design.md) | 인쇄한 격자와 표제를 대조하여 같은 00 설명에 속한 두 표를 구한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../03-_nid_grids/design.md](../03-_nid_grids/design.md) | 인쇄한 격자와 표제를 대조하여 같은 00 설명에 속한 두 표를 구한다. | 구현 완료·필수 검증 통과 | 연결 검증 전 |

## 상세 동작

1. 같은 크기와 방향의 인접 쪽으로 한정하고 19칸과 15칸 후보 및 페이지 아래쪽과 위쪽의 인쇄 위치를 확인한다.
2. 앞 쪽 맨 끝과 뒤 쪽 맨 앞의 번호 표제가 같아야 한다. 양쪽의 필드·값·길이·정의를 각각 확인한다.
3. 두 격자에 대해 좌우 경계가 0.01포인트 이내에서 맞는지 확인한다. 계산 오차는 10억분의 1 이내를 인정한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| descriptor-pair-01 정상 | 같은 표제 아래 3h 뒤에 바로 4h가 오는 두 쪽 | 앞과 뒤의 두 격자씩 | 머리 반복과 안표에서 한 번만 나온 열 이름·바깥 설명을 구분한다. |
| descriptor-pair-02 경계·실패 | 인접하지 않거나 열 위치가 다른 두 표 | 빈 튜플 | 판본 안의 다른 쪽과 잘못 짝지어 비교한다. |
