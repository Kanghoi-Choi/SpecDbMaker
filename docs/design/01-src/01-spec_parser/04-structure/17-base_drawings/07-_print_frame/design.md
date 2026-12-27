# spec_parser.structure.base_drawings._print_frame 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.base_drawings._print_frame`
- 구현 위치: [../../../../../../../src/spec_parser/structure/base_drawings.py](../../../../../../../src/spec_parser/structure/base_drawings.py)
- 동작: 표제 아래 선 묶음과 내부 격자의 인쇄 양식을 확인한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출

## 범위·전제·실행 환경

[../design.md](../design.md)의 Python 3.12 가상환경을 사용한다. 가시 쪽의 좌표와 거리는 포인트 단위다.

## 참조 계약

- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)의 `Box` 계약을 따른다.
- [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md)의 `Edge` 계약을 따른다.
- [../../../01-types/08-tablecandidate/design.md](../../../01-types/08-tablecandidate/design.md)의 `TableCandidate` 계약을 따른다.
- [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md)의 `Line` 계약을 따른다.
- [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md)의 `LayoutPage` 계약을 따른다.
- [../03-_drawing_keys/design.md](../03-_drawing_keys/design.md)에 따라 도해 인쇄 양식별로 획과 검출 조각의 대조 기준을 제공한다.

## 사용 조건과 보장

- 사용 전 조건: 같은 원문에서 얻은 자료를 원래 순서와 좌표로 전달한다.
- 정상 완료 시 보장: 일치하는 인쇄 범위와 원래 선, 위·왼쪽 순의 후보를 반환한다.
- 실패 시 보장: 해당 양식이 없거나 충돌하면 None이다. 예기치 않은 내부 예외는 호출자에게 전달한다.
- 호출자 책임: 근거가 부족하면 원래 자료와 지적을 유지한다.

## 호출 정의

```python
def _print_frame(
    page: LayoutPage, title: Line, name: str,
) -> tuple[Box, tuple[Edge, ...], tuple[TableCandidate, ...]] | None:
    ...
```

암묵적인 수신 객체는 없다. 매개변수는 선언 순서대로 사용하며 생략할 수 없다.

## 매개변수

### 필수 매개변수

- `page`
  - 타입: `LayoutPage`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 같은 원문 쪽의 전체 배치다.
- `title`
  - 타입: `Line`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 단일 번호 표제다.
- `name`
  - 타입: `str`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 정확한 표제에서 번호와 마지막 공백을 뺀 부분이다.

## 반환값

- 정확한 타입: `tuple[Box, tuple[Edge, ...], tuple[TableCandidate, ...]] | None`
- 일치하는 인쇄 범위와 원래 선, 위·왼쪽 순의 후보를 반환한다.
- 해당 양식이 없거나 충돌하면 None이다.

## 상태·외부 변화

입력과 하위 객체를 변경하지 않는다. 호출별 지역 자료만 사용하고 외부에 저장하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../03-_drawing_keys/design.md](../03-_drawing_keys/design.md) | 도해 인쇄 양식별로 획과 검출 조각의 대조 기준을 제공한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../03-_drawing_keys/design.md](../03-_drawing_keys/design.md) | 도해 인쇄 양식별로 획과 검출 조각의 대조 기준을 제공한다. | 구현 완료·필수 검증 통과 | 연결 검증 전 |

## 상세 동작

1. 등록된 양식에서 표제의 하단과 첫 획의 거리 4 초과 62 미만을 확인한다.
2. 아래쪽 첫 묶음의 선을 세고 그 높이 안에 다른 획이나 이미지가 없어야 한다. 각 크기 차이는 4 이내다.
3. 표제부터 도해가 끝나는 범위의 검출 후보별 칸 수와 외곽선 안쪽 배치를 확인한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| print-frame-01 정상 | Streams 도형의 다섯 칸과 세 칸 | 두 후보와 전체 획 | 위쪽 실제 표와 분리한다. |
| print-frame-02 경계·실패 | 같은 범위의 래스터 그림 또는 추가 선 | None | 독립 양식과 원래 후보를 유지하는지 확인한다. |
