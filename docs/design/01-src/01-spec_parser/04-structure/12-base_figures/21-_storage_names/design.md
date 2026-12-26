# spec_parser.structure.base_figures._storage_names 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.base_figures._storage_names`
- 구현 위치: [../../../../../../../src/spec_parser/structure/base_figures.py](../../../../../../../src/spec_parser/structure/base_figures.py)
- 동작: 계층과 이름공간의 표기를 확인하고 두 행으로 검출된 네 회수 그룹의 이름을 실제 위치와 연결한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출. 제너레이터가 아니다.

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md#범위전제실행-환경)의 Python 3.12 가상환경과 도구 버전을 적용한다.

## 참조 계약

- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)의 `Box` 원문 좌표 네 개로 나타낸 영역
- [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md)의 `Char` PDF에서 직접 읽은 문자와 배치
- [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md)의 `Fragment` 원문 조각과 문자 ID
- [../20-_printed_label/design.md](../20-_printed_label/design.md)의 한 줄의 실제 문자와 원문 근거 대조

## 사용 조건과 보장

- 사용 전 조건: 모든 원문 자료는 한 문서에서 읽은 가시 좌표와 식별자를 유지한다.
- 정상 완료 시 보장: 지정한 모든 조건을 만족할 때에만 참이다.
- 실패 시 보장: 근거가 모자라거나 충돌하면 거짓이다. 예기치 않은 내부 예외는 호출자에게 전달한다.
- 호출자 책임: 입력 자료를 보존하고 보류 시 기존 후보를 사용한다.

## 호출 정의

```python
def _storage_names(frames: tuple[Box, ...], chars: tuple[Char, ...], labels: tuple[Fragment, ...]) -> bool:
    ...
```

모듈 함수이므로 암묵적인 수신 객체가 없다. 모든 인자는 선언 순서를 따르며 생략할 수 없다.

## 매개변수

### 필수 매개변수

- `frames`
  - 타입: `tuple[Box, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 저장 계층과 회수 그룹·이름공간의 상자 여덟 개
- `chars`
  - 타입: `tuple[Char, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 그림의 원문 문자 전체를 번호 순서로 정렬한 결과
- `labels`
  - 타입: `tuple[Fragment, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 텍스트 표의 두 행을 왼쪽부터 읽은 원문 줄 여덟 개

## 반환값

- 정확한 타입: `bool`
- 지정한 모든 조건을 만족할 때에만 참이다.
- 근거가 모자라거나 충돌하면 거짓이다.

## 상태·외부 변화

입력과 그 내부 자료를 변경하지 않는다. 파일이나 네트워크에 접근하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md) | `Box` 원문 좌표 네 개로 나타낸 영역 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md) | `Char` PDF에서 직접 읽은 문자와 배치 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md) | `Fragment` 원문 조각과 문자 ID | 계약 확정·선언 준비 | 구현 착수 전 |
| [../20-_printed_label/design.md](../20-_printed_label/design.md) | 한 줄의 실제 문자와 원문 근거 대조 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../20-_printed_label/design.md](../20-_printed_label/design.md) | 한 줄의 실제 문자와 원문 근거 대조 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. 상자 여덟 개와 문자 105개, 줄 근거 여덟 개를 요구한다. 여섯 영문 대문자와 더하기 기호로 시작하는 같은 Calibri 부분 글꼴이다.
2. 원문 순서로 NVM Subsystem, Domain 0, Endurance Group 1과 네 그룹의 Reclaim 및 Group 0부터 Group 3까지, Namespace 1을 확인한다. 각각 아래에서 4.242, 4.173, 4.223, 15.121 및 4.273, 13.473포인트 위에 놓이며 오차는 0.01포인트이다.
3. 문자 크기는 첫 줄 12.076, 나머지 9.045포인트이며 크기 오차와 문자 높이 차이는 0.001포인트까지이다. 회전 없는 한 글자씩 상자 안에 있어야 한다. 줄의 가로 중심은 상자 중심에서 0.3포인트 이내이고 연속 두 문자 간격의 절댓값은 0.75포인트 이하여야 한다. 비교식에 계산 오차 10억분의 1포인트를 더한다.
4. 네 그룹에 대해서 위의 네 줄과 아래 네 줄을 열 위치에 맞게 [../20-_printed_label/design.md](../20-_printed_label/design.md)에 원문 문자와 함께 전달한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| storage-names | 같은 열에 반복되는 Reclaim과 아래의 그룹 번호 | 같은 위치·문구·근거를 모두 확인할 때 참 | 그룹 위치와 숫자 맞바꿈, 실제 글자·크기·근거·잘못된 이름공간을 대조한다. |
