# spec_parser.structure.base_tables.framed_chars 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.base_tables.framed_chars`
- 구현 위치: [../../../../../../../src/spec_parser/structure/base_tables.py](../../../../../../../src/spec_parser/structure/base_tables.py)
- 동작: 표제와 인쇄 본체의 수평 원문과 쪽 내 문자 ID 순서를 대조한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출

## 범위·전제·실행 환경

[../design.md](../design.md)의 Python 3.12 가상환경을 사용한다. 가시 쪽의 좌표와 거리는 포인트 단위다.

## 참조 계약

- [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md)의 `Char` 계약을 따른다.
- [../../../01-types/08-tablecandidate/design.md](../../../01-types/08-tablecandidate/design.md)의 `TableCandidate` 계약을 따른다.
- [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md)의 `Line` 계약을 따른다.
- [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md)의 `LayoutPage` 계약을 따른다.

## 사용 조건과 보장

- 사용 전 조건: 같은 원문에서 얻은 자료를 원래 순서와 좌표로 전달한다.
- 정상 완료 시 보장: 표제 바로 뒤부터 표의 원문 끝까지 수평 문자를 ID 순서로 반환한다.
- 실패 시 보장: 다른 그림이나 부적격 문자가 끼면 빈 튜플이다. 예기치 않은 내부 예외는 호출자에게 전달한다.
- 호출자 책임: 근거가 부족하면 원래 자료와 지적을 유지한다.

## 호출 정의

```python
def framed_chars(
    page: LayoutPage, title: Line, grid: TableCandidate, excluded: set[str],
) -> tuple[Char, ...]:
    ...
```

암묵적인 수신 객체는 없다. 매개변수는 선언 순서대로 사용하며 생략할 수 없다.

## 매개변수

### 필수 매개변수

- `page`
  - 타입: `LayoutPage`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 가시 쪽이다.
- `title`
  - 타입: `Line`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 그 쪽의 굵은 번호 표제다.
- `grid`
  - 타입: `TableCandidate`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 인쇄선에서 얻은 바깥 표다.
- `excluded`
  - 타입: `set[str]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 다른 소속이나 제외 자료의 문자 ID다.

## 반환값

- 정확한 타입: `tuple[Char, ...]`
- 표제 바로 뒤부터 표의 원문 끝까지 수평 문자를 ID 순서로 반환한다.
- 다른 그림이나 부적격 문자가 끼면 빈 튜플이다.

## 상태·외부 변화

입력과 하위 객체를 변경하지 않는다. 호출별 지역 자료만 사용하고 외부에 저장하지 않는다.

## 상세 동작

1. 번호 표제와 원문, 문자 목록과 ID를 대조한다. 격자 시작까지 간격은 원칙적으로 7 초과 9 미만이어야 한다. Identify Controller 표제에는 원문에서 확인한 구판의 4.64~4.82 또는 6.36~6.48 사이 간격도 허용한다. Endurance Group과 Predictable Latency Per NVM Set의 두 로그 표제는 4.54~4.67 또는 6.27~6.30 사이 간격도 확인한다. ANA Group Descriptor format 표제에는 4.55~4.67 또는 6.27~6.33 사이도 허용한다. 두 범위의 양 끝은 10억분의 1포인트 이내 부동소수점 차이를 포함해 제외한다.
   - Get Log Page – Command and Feature Lockdown Log는 위쪽 선의 중심과 표제 사이가 6.42 초과 6.44 미만인 구판도 대조한다. 10억분의 1포인트 이내의 경계 오차를 고려해 양 끝을 제외한다.
   - Identify – Namespace Identification Descriptor는 구판에서 4.55~4.65 또는 6.27~6.37포인트의 간격도 허용한다. 양 끝에서 10억분의 1포인트 이내인 값은 끝값에 포함해 제외한다.
2. 표제부터 표 하단까지 다른 이미지가 겹치면 채택하지 않는다.
3. 중심이 표 안인 글자들을 원문 ID 순서로 나열한다. 표제와 본체 글자 모두 수평이고 제외하지 않은 한 문자이며 연속 ID인지 확인한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| framed-chars-01 정상 | 표제와 간격 8인 격자 | 표제를 뺀 원문 순서 | 첫 글자가 표제 마지막 글자의 다음 ID인지 확인한다. |
| framed-chars-02 경계·실패 | 중간 문자 하나가 절 제목에 속함 | 빈 결과 | 해당 ID를 제외한다. |
