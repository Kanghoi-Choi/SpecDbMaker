# spec_parser.structure.base_drawings.scale_number 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.base_drawings.scale_number`
- 구현 위치: [../../../../../../../src/spec_parser/structure/base_drawings.py](../../../../../../../src/spec_parser/structure/base_drawings.py)
- 동작: 비트 눈금 절의 번호 자리 이미지를 같은 쪽의 다른 절과 대조한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출

## 범위·전제·실행 환경

[../design.md](../design.md)의 Python 3.12 가상환경을 사용한다. 가시 쪽의 좌표와 거리는 포인트 단위다.

## 참조 계약

- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)의 `Box` 계약을 따른다.
- [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md)의 `LayoutPage` 계약을 따른다.
- [../../../01-types/07-imagebox/design.md](../../../01-types/07-imagebox/design.md)의 `ImageBox` 계약을 따른다.
- [../../../01-types/24-section/design.md](../../../01-types/24-section/design.md)의 `Section` 계약을 따른다.
- [../10-printed_drawings/design.md](../10-printed_drawings/design.md)에 따라 표제와 원문, 격자와 선이 일치하는 그림의 조합 근거를 쪽 안에서 모은다.

## 사용 조건과 보장

- 사용 전 조건: NVMe Base 전체 범위의 표 후보 추출에 성공한 쪽을 전달한다.
- 정상 완료 시 보장: 비트 눈금 절 번호 자리에 대응하는 원문 이미지 한 개를 반환한다.
- 실패 시 보장: 형식이 다르거나 겹치면 None이다. 예기치 않은 내부 예외는 호출자에게 전달한다.
- 호출자 책임: 근거가 부족하면 원래 자료와 지적을 유지한다.

## 호출 정의

```python
def scale_number(page: LayoutPage, section: Section) -> ImageBox | None:
    ...
```

암묵적인 수신 객체는 없다. 매개변수는 선언 순서대로 사용하며 생략할 수 없다.

## 매개변수

### 필수 매개변수

- `page`
  - 타입: `LayoutPage`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 같은 쪽의 원문 이미지와 절 제목 배치다.
- `section`
  - 타입: `Section`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 위치가 확정된 해당 절이다.

## 반환값

- 정확한 타입: `ImageBox | None`
- 비트 눈금 절 번호 자리에 대응하는 원문 이미지 한 개를 반환한다.
- 형식이 다르거나 겹치면 None이다.

## 상태·외부 변화

입력과 하위 객체를 변경하지 않는다. 호출별 지역 자료만 사용하고 외부에 저장하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../10-printed_drawings/design.md](../10-printed_drawings/design.md) | 표제와 원문, 격자와 선이 일치하는 그림의 조합 근거를 쪽 안에서 모은다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../10-printed_drawings/design.md](../10-printed_drawings/design.md) | 표제와 원문, 격자와 선이 일치하는 그림의 조합 근거를 쪽 안에서 모은다. | 구현 완료·필수 검증 통과 | 연결 검증 전 |

## 상세 동작

1. 비트 눈금 절과 Admin Queue 절에 각각 유일한 목차 힌트가 있고 같은 쪽에서 두 번호 이미지를 확인한다.
2. 두 이미지가 제목보다 1 초과 1.3 미만 위에 붙어 있는 인쇄 형식에서 너비와 높이·굵기·다른 본문과의 충돌을 확인한다.
3. 비트 눈금 도해가 두 절 사이에 있으며 위쪽 첫 절의 위치가 같을 때만 첫 이미지를 절의 근거로 쓴다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| scale-number-01 정상 | 두 제목의 비슷한 공백과 위로 이동한 이미지 | 첫 번호 이미지 | 원문의 목차 위치와 절 근거를 대조한다. |
| scale-number-02 경계·실패 | 제목 자리의 추가 이미지·선 또는 단독 이미지 | None | 원래 그림의 처리 경로가 유지되는지 확인한다. |
