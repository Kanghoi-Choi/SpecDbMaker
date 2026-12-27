# spec_parser.structure.base_drawings._print_crop 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.base_drawings._print_crop`
- 구현 위치: [../../../../../../../src/spec_parser/structure/base_drawings.py](../../../../../../../src/spec_parser/structure/base_drawings.py)
- 동작: 표식과 획을 빠짐없이 포함하며 외부와 겹치지 않는 그림 범위를 정한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출

## 범위·전제·실행 환경

[../design.md](../design.md)의 Python 3.12 가상환경을 사용한다. 가시 쪽의 좌표와 거리는 포인트 단위다.

## 참조 계약

- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)의 `Box` 계약을 따른다.
- [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md)의 `Line` 계약을 따른다.
- [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md)의 `LayoutPage` 계약을 따른다.

## 사용 조건과 보장

- 사용 전 조건: 같은 원문에서 얻은 자료를 원래 순서와 좌표로 전달한다.
- 정상 완료 시 보장: 표식과 벡터 도형을 감싼 그림의 좌표를 반환한다.
- 실패 시 보장: 충돌하거나 쪽 밖이면 None이다. 예기치 않은 내부 예외는 호출자에게 전달한다.
- 호출자 책임: 근거가 부족하면 원래 자료와 지적을 유지한다.

## 호출 정의

```python
def _print_crop(
    page: LayoutPage, title: Line, rows: tuple[Line, ...], frame: Box, excluded: set[str],
) -> Box | None:
    ...
```

암묵적인 수신 객체는 없다. 매개변수는 선언 순서대로 사용하며 생략할 수 없다.

## 매개변수

### 필수 매개변수

- `page`
  - 타입: `LayoutPage`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 원문 배치다.
- `title`
  - 타입: `Line`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 독립된 번호 표제다.
- `rows`
  - 타입: `tuple[Line, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 누락 없이 모은 원문 줄이다.
- `frame`
  - 타입: `Box`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 실제 선의 전체 범위다.
- `excluded`
  - 타입: `set[str]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 원문에서 제외할 문자 ID다.

## 반환값

- 정확한 타입: `Box | None`
- 표식과 벡터 도형을 감싼 그림의 좌표를 반환한다.
- 충돌하거나 쪽 밖이면 None이다.

## 상태·외부 변화

입력과 하위 객체를 변경하지 않는다. 호출별 지역 자료만 사용하고 외부에 저장하지 않는다.

## 상세 동작

1. 모든 글자 상자와 선의 합집합을 감싸고 각 방향으로 1.5를 더한다.
2. 제목 하단을 침범하지 않고 제목 중심과 대응하는지 확인한다.
3. 다른 줄의 비공백·제외 문자 또는 이미지가 겹치면 거절한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| print-crop-01 정상 | 위쪽 NSID 범례와 아래쪽 분기 | 두 부분이 모두 든 한 범위 | 우측 끝 표식까지 포함하는지 확인한다. |
| print-crop-02 경계·실패 | 인접 절 제목과 중첩 | None | 경계 좌표를 이동해 본다. |
