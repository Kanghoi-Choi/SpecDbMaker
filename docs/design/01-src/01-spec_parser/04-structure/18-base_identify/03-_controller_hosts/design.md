# spec_parser.structure.base_identify._controller_hosts 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.base_identify._controller_hosts`
- 구현 위치: [../../../../../../../src/spec_parser/structure/base_identify.py](../../../../../../../src/spec_parser/structure/base_identify.py)
- 동작: 바깥 설명과 그 안의 비트·값 표가 한 칸에만 속하는지 대조한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출

## 범위·전제·실행 환경

[../design.md](../design.md)의 Python 3.12 가상환경을 사용한다. 가시 쪽의 좌표와 거리는 포인트 단위다.

## 참조 계약

- [../../../01-types/08-tablecandidate/design.md](../../../01-types/08-tablecandidate/design.md)의 `TableCandidate` 계약을 따른다.
- [../02-controller_area/design.md](../02-controller_area/design.md)에 따라 바깥 다섯 열을 유지하면서 안표 끝까지 글자를 담는 영역을 구한다.

## 사용 조건과 보장

- 사용 전 조건: 같은 원문에서 얻은 자료를 원래 순서와 좌표로 전달한다.
- 정상 완료 시 보장: 직접 소속과 각 단계의 설명 칸이 유일하면 참이다.
- 실패 시 보장: 다른 칸과 걸치거나 두 표의 관계가 모호하면 거짓이다. 예기치 않은 내부 예외는 호출자에게 전달한다.
- 호출자 책임: 근거가 부족하면 원래 자료와 지적을 유지한다.

## 호출 정의

```python
def _controller_hosts(parts: tuple[TableCandidate, ...]) -> bool:
    ...
```

암묵적인 수신 객체는 없다. 매개변수는 선언 순서대로 사용하며 생략할 수 없다.

## 매개변수

### 필수 매개변수

- `parts`
  - 타입: `tuple[TableCandidate, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 인쇄 격자의 바깥 표와 모든 안표다.

## 반환값

- 정확한 타입: `bool`
- 직접 소속과 각 단계의 설명 칸이 유일하면 참이다.
- 다른 칸과 걸치거나 두 표의 관계가 모호하면 거짓이다.

## 상태·외부 변화

입력과 하위 객체를 변경하지 않는다. 호출별 지역 자료만 사용하고 외부에 저장하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../02-controller_area/design.md](../02-controller_area/design.md) | 바깥 다섯 열을 유지하면서 안표 끝까지 글자를 담는 영역을 구한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../02-controller_area/design.md](../02-controller_area/design.md) | 바깥 다섯 열을 유지하면서 안표 끝까지 글자를 담는 영역을 구한다. | 구현 완료·필수 검증 통과 | 연결 검증 전 |

## 상세 동작

1. 바깥의 할당 범위를 확인하고 각 안표와 나머지 표를 대조한다.
2. 서로 만나는 두 표는 바깥의 한 설명 칸이 안쪽을 포함해야 한다.
3. 바깥 설명 열에서 40포인트 넘게 들여쓴 값 표는 두 격자, 비트 표는 하나에 포함되어야 한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| controller-hosts-01 정상 | CTRATT 설명 속 24:23의 값 표 | 바이트와 비트 설명에 함께 속하면 참 | 바깥 설명과 비트 칸 양쪽을 확인한다. |
| controller-hosts-02 경계·실패 | 값 표가 다음 비트까지 내려감 | 거짓 | 끝 좌표를 한 행 더 내린다. |
