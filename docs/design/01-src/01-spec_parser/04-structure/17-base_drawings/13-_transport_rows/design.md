# spec_parser.structure.base_drawings._transport_rows 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.base_drawings._transport_rows`
- 구현 위치: [../../../../../../../src/spec_parser/structure/base_drawings.py](../../../../../../../src/spec_parser/structure/base_drawings.py)
- 동작: 전송 방식 절 제목과 도입 문장의 원문 문자 차례 및 PDF 책갈피 근거를 대조한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출

## 범위·전제·실행 환경

[../design.md](../design.md)의 Python 3.12 가상환경을 사용한다. 가시 쪽의 좌표와 거리는 포인트 단위다.

## 참조 계약

- [../../../01-types/24-section/design.md](../../../01-types/24-section/design.md)의 `Section` 계약을 따른다.
- [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md)의 `LayoutPage` 계약을 따른다.
- [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md)의 `Line` 계약을 따른다.

## 사용 조건과 보장

- 사용 전 조건: 같은 문서의 원래 전송 방식 제목과 해당 절이 시작하는 쪽을 전달한다.
- 정상 완료 시 보장: 제목 줄과 도입 문장 줄을 이 순서로 돌려준다.
- 실패 시 보장: 후보가 모호하거나 원문이 어긋나면 `None`을 반환한다. 예기치 않은 내부 예외는 호출자에게 전달한다.
- 호출자 책임: 근거가 부족하면 원래 자료와 지적을 유지한다.

## 호출 정의

```python
def _transport_rows(page: LayoutPage, section: Section) -> tuple[Line, Line] | None:
    ...
```

암묵적인 수신 객체는 없다. 매개변수는 선언 순서대로 사용하며 생략할 수 없다.

## 매개변수

### 필수 매개변수

- `page`
  - 타입: `LayoutPage`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 제목과 한 줄 설명의 위치가 담긴 원문 쪽이다.
- `section`
  - 타입: `Section`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 해당 쪽에 있는 PCIe 또는 Fabrics 절이다.

## 반환값

- 정확한 타입: `tuple[Line, Line] | None`
- 제목 줄과 도입 문장 줄을 이 순서로 돌려준다.
- 후보가 모호하거나 원문이 어긋나면 `None`을 반환한다.

## 상태·외부 변화

입력과 하위 객체를 변경하지 않는다. 호출별 지역 자료만 사용하고 외부에 저장하지 않는다.

## 상세 동작

1. 주어진 제목과 같은 줄과 전송 방식에 맞는 Identify 도입 문장을 각각 하나씩 찾는다. 제목은 처음과 끝의 공백까지, 설명은 마지막 공백까지 대조한다.
2. 같은 절 번호 또는 제목 줄과 관련된 쪽에 대응하는 PDF 책갈피 근거를 하나만 허용한다. 절 근거의 출처·쪽·번호·제목·줄 식별자가 모두 같아야 한다.
3. 제목은 굵은 Arial, 본문은 일반 Arial이며 둘 다 회전 없는 내용 줄이어야 한다. 머리 아랫변에서 본문 윗변까지의 거리는 9.4보다 크고 9.54보다 작다.
4. 글자와 조각의 문자와 ID가 같은지 확인한다. 제목의 첫 공백에서 설명 끝까지 쪽별 ID가 하나씩 증가해야 하고 각 줄 안의 가로 위치도 증가해야 한다. 크기와 글자 윗변의 허용차는 0.001이다. 계산 오차 0.000000001을 고려한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| transport-rows-01 정상 | 앞뒤 공백을 포함한 56자 PCIe 머리와 103자 Memory-based 설명 | 두 줄이 원래 순서로 반환된다. | 글자, 조각, PDF 책갈피, 절의 근거와 첫 ID부터 마지막 ID까지 확인한다. |
| transport-rows-02 경계·실패 | Fabrics의 60자 제목과 104자 설명에서 첫 공백 또는 중간 ID 변경, PDF 책갈피 중복 | `None`이다. | 두 줄 중 하나만 변경한 입력과 줄 사이 간격 경계도 확인한다. |
