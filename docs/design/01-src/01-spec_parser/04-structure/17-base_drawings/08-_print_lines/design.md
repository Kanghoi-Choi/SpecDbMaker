# spec_parser.structure.base_drawings._print_lines 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.base_drawings._print_lines`
- 구현 위치: [../../../../../../../src/spec_parser/structure/base_drawings.py](../../../../../../../src/spec_parser/structure/base_drawings.py)
- 동작: 도해의 원문 줄과 비교용 비공백 문자를 분리한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출

## 범위·전제·실행 환경

[../design.md](../design.md)의 Python 3.12 가상환경을 사용한다. 가시 쪽의 좌표와 거리는 포인트 단위다.

## 참조 계약

- [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md)의 `Char` 계약을 따른다.
- [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md)의 `Line` 계약을 따른다.
- [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md)의 `LayoutPage` 계약을 따른다.

## 사용 조건과 보장

- 사용 전 조건: 같은 원문에서 얻은 자료를 원래 순서와 좌표로 전달한다.
- 정상 완료 시 보장: 그림 줄과 ID 순서의 비공백 비교 문자를 분리한다.
- 실패 시 보장: 줄이 걸치거나 ID가 끊기면 빈 튜플 두 개다. 예기치 않은 내부 예외는 호출자에게 전달한다.
- 호출자 책임: 근거가 부족하면 원래 자료와 지적을 유지한다.

## 호출 정의

```python
def _print_lines(
    page: LayoutPage, title: Line, end: float, excluded: set[str],
) -> tuple[tuple[Line, ...], tuple[Char, ...]]:
    ...
```

암묵적인 수신 객체는 없다. 매개변수는 선언 순서대로 사용하며 생략할 수 없다.

## 매개변수

### 필수 매개변수

- `page`
  - 타입: `LayoutPage`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 원문 쪽 배치다.
- `title`
  - 타입: `Line`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 표제 줄이다.
- `end`
  - 타입: `float`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 획 묶음의 아래쪽 끝이다.
- `excluded`
  - 타입: `set[str]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 원문 머리·꼬리말과 절 제목 등 제외 문자 ID다.

## 반환값

- 정확한 타입: `tuple[tuple[Line, ...], tuple[Char, ...]]`
- 그림 줄과 ID 순서의 비공백 비교 문자를 분리한다.
- 줄이 걸치거나 ID가 끊기면 빈 튜플 두 개다.

## 상태·외부 변화

입력과 하위 객체를 변경하지 않는다. 호출별 지역 자료만 사용하고 외부에 저장하지 않는다.

## 상세 동작

1. 수평 표제의 근거가 같은 쪽·방향·위치이고 문자 ID가 한 글자씩 연속인지 확인한다. 표제 직후부터 아래쪽 끝까지의 글자가 있는 줄을 모은다. 비트 눈금 도해는 빈칸 정렬용 공백 줄도 함께 모은다. 이 양식의 전체 835자는 표제 다음 ID부터 연속이어야 한다. 큐처럼 나중에 인쇄된 도형의 문자와 표제 사이에는 이 조건을 적용하지 않는다.
2. 원문 쪽 번호와 연속 문자 ID를 확인하고 제외된 글자와의 중복을 거절한다.
3. 회전이 없는 비공백만 비교용으로 모은다. Tahoma로 쓴 기울어진 큐 첨자 N·X·Y·Z·W·M의 미확정 각도는 허용한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| print-lines-01 정상 | 공백이 섞인 눈금 | 공백을 가진 줄 및 비교할 글자 | 원문 ID와 문자 수를 대조한다. |
| print-lines-02 경계·실패 | ID 누락 또는 다음 문단의 일부 | 빈 결과 | 경계에서 줄과 각도를 바꿔 확인한다. |
