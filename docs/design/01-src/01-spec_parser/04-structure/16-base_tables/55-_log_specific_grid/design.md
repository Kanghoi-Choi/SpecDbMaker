# spec_parser.structure.base_tables._log_specific_grid 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.base_tables._log_specific_grid`
- 구현 위치: [../../../../../../../src/spec_parser/structure/base_tables.py](../../../../../../../src/spec_parser/structure/base_tables.py)
- 동작: NVM 명령 집합별 로그 표의 머리와 원문을 확인해 마지막 열 머리의 범위를 구한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출

## 범위·전제·실행 환경

[../design.md](../design.md)의 Python 3.12 가상환경을 사용한다. 가시 쪽의 좌표와 거리는 포인트 단위다.

## 참조 계약

- [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md)의 `Char` 계약을 따른다.
- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)의 `Box` 계약을 따른다.
- [../../../01-types/08-tablecandidate/design.md](../../../01-types/08-tablecandidate/design.md)의 `TableCandidate` 계약을 따른다.

## 사용 조건과 보장

- 사용 전 조건: 같은 원문에서 얻은 자료를 원래 순서와 좌표로 전달한다.
- 정상 완료 시 보장: 열과 원문이 일치하면 Reference Section 머리 칸의 범위다.
- 실패 시 보장: 열·행 또는 문자 소속이 다르면 `None`이다. 예기치 않은 내부 예외는 호출자에게 전달한다.
- 호출자 책임: 근거가 부족하면 원래 자료와 지적을 유지한다.

## 호출 정의

```python
def _log_specific_grid(grid: TableCandidate, chars: tuple[Char, ...]) -> Box | None:
    ...
```

암묵적인 수신 객체는 없다. 매개변수는 선언 순서대로 사용하며 생략할 수 없다.

## 매개변수

### 필수 매개변수

- `grid`
  - 타입: `TableCandidate`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 검출한 외곽과 원래 칸이다.
- `chars`
  - 타입: `tuple[Char, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 해당 영역의 직접 문자 전부를 ID 차례로 전달한다.

## 반환값

- 정확한 타입: `Box | None`
- 열과 원문이 일치하면 Reference Section 머리 칸의 범위다.
- 열·행 또는 문자 소속이 다르면 `None`이다.

## 상태·외부 변화

입력과 하위 객체를 변경하지 않는다. 호출별 지역 자료만 사용하고 외부에 저장하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../26-framed_values/design.md](../26-framed_values/design.md) | 직접 문자를 격자의 행과 열 순서로 확인한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../26-framed_values/design.md](../26-framed_values/design.md) | 직접 문자를 격자의 행과 열 순서로 확인한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. 빠진 칸이 없는 열다섯 칸에서 다섯 가로 좌표와 여섯 세로 좌표를 확인한다. 첫 세 행은 네 열, 그다음은 첫 열과 나머지 세 열, 마지막은 네 열을 합친 한 칸이다.
2. 머리 네 칸과 80h·81h·예약 범위의 값, 두 소속을 설명하는 KEY의 인쇄 순서를 읽는다. 80h 뒤 공백 두 자와 각 칸의 끝 공백을 그대로 대조한다. 전체 원문이 중복이나 누락 없이 순서대로 들어가야 한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| log-specific-grid-01 정상 | 네 열과 두 범례가 들어 있는 한 칸 | 마지막 열 머리의 원래 좌표다. | 원문 ID와 행 우선 15칸을 순서대로 대조한다. |
| log-specific-grid-02 경계·실패 | 다른 명령 집합, 열 겹침이나 마지막 공백 누락 | `None`이다. | 열 경계·명칭·공백·글자 소속을 바꾼다. |
