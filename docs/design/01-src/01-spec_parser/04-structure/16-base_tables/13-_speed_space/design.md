# spec_parser.structure.base_tables._speed_space 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.base_tables._speed_space`
- 구현 위치: [../../../../../../../src/spec_parser/structure/base_tables.py](../../../../../../../src/spec_parser/structure/base_tables.py)
- 동작: Spinup Count의 쉼표 뒤 공백이 다음 줄의 첫 단어에 이어지는지 확인한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출

## 범위·전제·실행 환경

[../design.md](../design.md)의 Python 3.12 가상환경을 사용한다. 가시 쪽의 좌표와 거리는 포인트 단위다.

## 참조 계약

- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)의 `Box` 계약을 따른다.
- [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md)의 `Char` 계약을 따른다.
- [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md)의 `LayoutPage` 계약을 따른다.

## 사용 조건과 보장

- 사용 전 조건: 같은 원문에서 얻은 자료를 원래 순서와 좌표로 전달한다.
- 정상 완료 시 보장: 바깥 설명의 한 줄 끝에 온 수평 공백만 `True`다.
- 실패 시 보장: 실제 칸이나 원문 번호·문구·위치가 다르면 `False`다. 예기치 않은 내부 예외는 호출자에게 전달한다.
- 호출자 책임: 근거가 부족하면 원래 자료와 지적을 유지한다.

## 호출 정의

```python
def _speed_space(page: LayoutPage, cell: Box, limit: float, char: Char) -> bool:
    ...
```

암묵적인 수신 객체는 없다. 매개변수는 선언 순서대로 사용하며 생략할 수 없다.

## 매개변수

### 필수 매개변수

- `page`
  - 타입: `LayoutPage`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 회전식 매체 정보 로그 쪽
- `cell`
  - 타입: `Box`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 바깥 11:8 설명의 원래 칸
- `limit`
  - 타입: `float`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 바깥 오른쪽 겹선 판정 구간의 하한
- `char`
  - 타입: `Char`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 검출 경계를 가로지르는 원문 문자

## 반환값

- 정확한 타입: `bool`
- 바깥 설명의 한 줄 끝에 온 수평 공백만 `True`다.
- 실제 칸이나 원문 번호·문구·위치가 다르면 `False`다.

## 상태·외부 변화

입력과 하위 객체를 변경하지 않는다. 호출별 지역 자료만 사용하고 외부에 저장하지 않는다.

## 상세 동작

1. 수평 공백의 왼쪽과 오른쪽이 검출 우변을 사이에 두고 우측 탐색 상한보다 안에 있어야 한다. 중심은 검출 우변부터 오른쪽으로 0.05 미만, 위·아래는 설명 칸 안이다.
2. 설명 칸 안에서 탐색 상한까지의 문자를 중심으로 골라 ID 길이와 문자열 순으로 정렬한다. Spinup Count와 콜론·공백으로 시작하며 `If the Spinup Count is less than FFFFFFFFh, then the controller shall increment this count`를 한 번만 포함하고 한 문자씩이어야 한다.
3. 쉼표 뒤의 해당 공백과 앞·뒤 글자를 고른다. 전체가 같은 쪽의 연속된 수평 문자이며 공백은 쉼표와 세로 위치가 같고 바로 뒤 0.2 미만에 있어야 한다. 다음 글자는 왼쪽에서 5.4와 0.2 미만 차이이며 아래로 0 초과 2 미만 간격의 새 줄이다. 거리 한계에서는 10의 음의 9승 이내의 차이를 같은 값으로 본다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| speed-space-01 정상 | 줄 끝 쉼표와 바로 다음 줄 then | 실제 우변 안의 공백은 참 | 두 줄의 좌표와 연속 ID 대조 |
| speed-space-02 경계·실패 | 경계 밖 글자나 다른 줄·공백, 비연속 번호 | 거짓 | 해당 공백의 문자와 위치를 개별 변경 |
