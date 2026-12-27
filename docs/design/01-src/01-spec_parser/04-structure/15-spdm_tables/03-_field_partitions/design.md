# spec_parser.structure.spdm_tables._field_partitions 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.spdm_tables._field_partitions`
- 구현 위치: [../../../../../../../src/spec_parser/structure/spdm_tables.py](../../../../../../../src/spec_parser/structure/spdm_tables.py)
- 동작: 검출 칸과 인쇄 칸의 대응을 확인하고 세 줄 코드의 양끝 배경이 만든 분할만 허용한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md)의 Python 3.12 가상환경을 사용한다. 가시 쪽의 길이와 좌표 단위는 포인트다.

## 참조 계약

- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)의 `Box`의 원문 위치와 자료 구조를 참조한다.
- [../../../01-types/08-tablecandidate/design.md](../../../01-types/08-tablecandidate/design.md)의 `TableCandidate`의 원문 위치와 자료 구조를 참조한다.
- [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md)의 `LayoutPage`의 원문 위치와 자료 구조를 참조한다.

## 사용 조건과 보장

- 사용 전 조건: 누락 칸이 없는 후보와 인쇄 행을 제공한다.
- 정상 완료 시 보장: 후보 칸이 인쇄 경계에 한 번씩 대응할 때 참이다.
- 실패 시 보장: 추가 구획을 설명할 근거가 없으면 거짓이다. 예기치 않은 내부 예외는 호출자에게 전달한다.
- 호출자 책임: 판정 범위 밖의 원래 후보와 검수 근거를 유지한다.

## 호출 정의

```python
def _field_partitions(candidate: TableCandidate, rows: tuple[tuple[Box, ...], ...], page: LayoutPage) -> bool:
    ...
```

암묵적인 수신 객체가 없다. 인자는 선언한 순서에 따르며 생략할 수 없다.

## 매개변수

### 필수 매개변수

- `candidate`
  - 타입: `TableCandidate`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 한 쪽의 원래 검출 후보. 칸 순서와 외곽을 보존한다.
- `rows`
  - 타입: `tuple[tuple[Box, ...], ...]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 위에서 아래, 왼쪽에서 오른쪽 순인 비어 있지 않은 인쇄 격자
- `page`
  - 타입: `LayoutPage`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 대상의 인쇄선·원문 문자·여백 번호를 보존한 한 쪽

## 반환값

- 정확한 타입: `bool`
- 후보 칸이 인쇄 경계에 한 번씩 대응할 때 참이다.
- 추가 구획을 설명할 근거가 없으면 거짓이다.

## 상태·외부 변화

입력과 그 내부 객체를 변경하지 않는다. 호출별 지역 자료만 만들며 파일·네트워크에 접근하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md) | `Box`의 원문 위치와 자료 구조 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/08-tablecandidate/design.md](../../../01-types/08-tablecandidate/design.md) | `TableCandidate`의 원문 위치와 자료 구조 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md) | `LayoutPage`의 원문 위치와 자료 구조 | 계약 확정·선언 준비 | 구현 착수 전 |

## 상세 동작

1. 후보 열과 인쇄 열의 경계 수가 같고 좌우가 후보의 양끝과 맞으며 각 차이가 3.5 이하여야 한다.
2. 모든 행의 각 열에서 위아래 0.001 이내까지 그 안을 채우는 검출 칸을 모은다. 칸의 양끝이 인쇄 행과 맞고 중간에는 틈이나 겹침이 없어야 한다.
3. 단일 칸 이외에는 6행 5열 공통 메시지의 둘째·셋째 행 네 번째 열에서만 세 조각을 허용한다. 가운데 높이는 9 초과 12 미만, 그 위아래 1 미만 거리에 각기 해당 인쇄 열 안의 수평선이 있어야 한다.
4. 센 조각의 수가 원래 후보 수와 같을 때 참을 반환한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| _field_partitions-01 정상 | 세 줄 코드 배경을 각각 세 조각으로 본 34칸 | 참 | 여섯 가로 띠와 네 번째 열의 배경 변을 대조한다. |
| _field_partitions-02 보류 | 다른 열 분할 또는 양끝 수평선 누락 | 거짓 | 분할 위치와 순서를 바꾼다. |
