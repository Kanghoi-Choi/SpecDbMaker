# spec_parser.structure.base_tables._legend_first 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.base_tables._legend_first`
- 구현 위치: [../../../../../../../src/spec_parser/structure/base_tables.py](../../../../../../../src/spec_parser/structure/base_tables.py)
- 동작: 로그 식별자 표제와 첫 쪽의 네 열·범례·주석의 순서를 확인한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출

## 범위·전제·실행 환경

[../design.md](../design.md)의 Python 3.12 가상환경을 사용한다. 가시 쪽의 좌표와 거리는 포인트 단위다.

## 참조 계약

- [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md)의 `LayoutPage` 계약을 따른다.
- [../../../01-types/08-tablecandidate/design.md](../../../01-types/08-tablecandidate/design.md)의 `TableCandidate` 계약을 따른다.

## 사용 조건과 보장

- 사용 전 조건: 같은 원문에서 얻은 자료를 원래 순서와 좌표로 전달한다.
- 정상 완료 시 보장: 뒤에 이어질 주석과 대조할 문구다.
- 실패 시 보장: 머리나 문자 순서가 맞지 않으면 빈 문자열이다. 예기치 않은 내부 예외는 호출자에게 전달한다.
- 호출자 책임: 근거가 부족하면 원래 자료와 지적을 유지한다.

## 호출 정의

```python
def _legend_first(page: LayoutPage, grid: TableCandidate, excluded: set[str]) -> str:
    ...
```

암묵적인 수신 객체는 없다. 매개변수는 선언 순서대로 사용하며 생략할 수 없다.

## 매개변수

### 필수 매개변수

- `page`
  - 타입: `LayoutPage`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 표제가 인쇄된 앞쪽이다.
- `grid`
  - 타입: `TableCandidate`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 검출한 표 후보 하나다.
- `excluded`
  - 타입: `set[str]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 본문에 포함할 수 없는 원문 문자 ID다.

## 반환값

- 정확한 타입: `str`
- 뒤에 이어질 주석과 대조할 문구다.
- 머리나 문자 순서가 맞지 않으면 빈 문자열이다.

## 상태·외부 변화

입력과 하위 객체를 변경하지 않는다. 호출별 지역 자료만 사용하고 외부에 저장하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../26-framed_values/design.md](../26-framed_values/design.md) | 직접 문자를 격자의 행과 열 순서로 확인한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../26-framed_values/design.md](../26-framed_values/design.md) | 직접 문자를 격자의 행과 열 순서로 확인한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../50-_legend_text/design.md](../50-_legend_text/design.md) | 범례의 여섯 명칭과 주 1~5의 인용을 보고 다음에 이어질 주를 정한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../50-_legend_text/design.md](../50-_legend_text/design.md) | 범례의 여섯 명칭과 주 1~5의 인용을 보고 다음에 이어질 주를 정한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. 굵은 가로 표제 한 줄, 118칸 또는 120칸을 선별한다. 표제와 표 사이 간격은 6.6 초과 8.2 미만이다. 표제부터 마지막 원문까지 가로 문자이며 제외된 ID나 누락·중복이 없어야 한다.
2. 머리 네 칸과 마지막 전폭 두 칸의 경계를 확인한다. 행과 열 차례로 모은 모든 글자가 원문 차례와 같아야 한다.
3. 열 이름 및 C0h to FFh와 Vendor specific의 주 5를 확인한 다음 끝의 Key와 Notes를 대조한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| legend-first-01 정상 | 마지막 행에서 이어지는 주가 있는 표 | 주 6 또는 주 5·6에 대응한 문자열이다. | 머리와 전폭 두 칸의 원문을 대조한다. |
| legend-first-02 경계·실패 | 격자 중복 또는 빠진 ID | 빈 문자열이다. | 표제와 머리 순서·간격·제외 문자를 바꾼다. |
