# spec_parser.structure.base_figures.round_robin 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.base_figures.round_robin`
- 구현 위치: [../../../../../../../src/spec_parser/structure/base_figures.py](../../../../../../../src/spec_parser/structure/base_figures.py)
- 동작: 라운드 로빈 중재의 네 큐와 화살표, 왼쪽 이름을 모두 담는 문자 집합을 얻는다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출. 제너레이터가 아니다.

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md#범위전제실행-환경)의 Python 3.12 가상환경과 도구 버전을 적용한다.

## 참조 계약

- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)의 `Box` 원문 좌표 네 개로 나타낸 영역
- [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md)의 `Char` PDF에서 직접 읽은 문자와 배치
- [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md)의 `Edge` 선 조각과 방향
- [../08-_arbitration_labels/design.md](../08-_arbitration_labels/design.md)의 왼쪽 큐와 타원의 이름
- [../06-_arbitration_rows/design.md](../06-_arbitration_rows/design.md)의 규칙적인 큐 네 줄의 획
- [../07-_arbitration_arrows/design.md](../07-_arbitration_arrows/design.md)의 중재 타원과 화살표의 획

## 사용 조건과 보장

- 사용 전 조건: 모든 원문 자료는 한 문서에서 읽은 가시 좌표와 식별자를 유지한다.
- 정상 완료 시 보장: 표제와 큐, 화살표, 안팎 글자가 모두 일치하면 전체 원문 문자를 반환한다.
- 실패 시 보장: 일치하지 않으면 빈 튜플을 반환한다. 예기치 않은 내부 예외는 호출자에게 전달한다.
- 호출자 책임: 문자 ID의 연속성과 다른 후보의 간섭, 최종 그림 범위와 표제의 연결을 점검한다.

## 호출 정의

```python
def round_robin(
    box: Box, title: str, chars: tuple[Char, ...], edges: tuple[Edge, ...],
) -> tuple[Char, ...]:
    ...
```

모듈 함수이므로 암묵적인 수신 객체가 없다. 모든 인자는 선언 순서를 따르며 생략할 수 없다.

## 매개변수

### 필수 매개변수

- `box`
  - 타입: `Box`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 현재 쪽의 닫힌 도해 외곽
- `title`
  - 타입: `str`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 도해 위에 인쇄한 그림 번호와 제목 전체
- `chars`
  - 타입: `tuple[Char, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 제외한 머리말·꼬리말 등을 뺀 쪽의 원문 문자
- `edges`
  - 타입: `tuple[Edge, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 현재 쪽의 모든 원문 선

## 반환값

- 정확한 타입: `tuple[Char, ...]`
- 표제와 큐, 화살표, 안팎 글자가 모두 일치하면 전체 원문 문자를 반환한다.
- 일치하지 않으면 빈 튜플을 반환한다.

## 상태·외부 변화

입력과 그 내부 자료를 변경하지 않는다. 파일이나 네트워크에 접근하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md) | `Box` 원문 좌표 네 개로 나타낸 영역 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md) | `Char` PDF에서 직접 읽은 문자와 배치 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md) | `Edge` 선 조각과 방향 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../08-_arbitration_labels/design.md](../08-_arbitration_labels/design.md) | 왼쪽 큐와 타원의 이름 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../08-_arbitration_labels/design.md](../08-_arbitration_labels/design.md) | 왼쪽 큐와 타원의 이름 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../06-_arbitration_rows/design.md](../06-_arbitration_rows/design.md) | 규칙적인 큐 네 줄의 획 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../06-_arbitration_rows/design.md](../06-_arbitration_rows/design.md) | 규칙적인 큐 네 줄의 획 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../07-_arbitration_arrows/design.md](../07-_arbitration_arrows/design.md) | 중재 타원과 화살표의 획 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../07-_arbitration_arrows/design.md](../07-_arbitration_arrows/design.md) | 중재 타원과 화살표의 획 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. 공백을 정리한 표제가 Figure와 양의 정수 뒤 Round Robin Arbitration이고 폭 223.846, 높이 116.148포인트여야 한다. 오차는 0.01포인트와 계산 오차 10억분의 1포인트까지 허용한다.
2. 도해 왼쪽을 36포인트 늘려 이 범위 안에 중심이 있는 문자를 ID 길이·사전 순으로 정렬한다. [../08-_arbitration_labels/design.md](../08-_arbitration_labels/design.md)에서 도해 외곽과 이 문자의 대응을 확인한다.
3. 확장한 범위에 완전히 포함된 121획 중 기타 방향이 25획이고 서체명에 +가 없으면 오른쪽 끝이 원래 왼쪽에서 86포인트 미만인 것은 [../06-_arbitration_rows/design.md](../06-_arbitration_rows/design.md)에서 확인한다. 나머지는 [../07-_arbitration_arrows/design.md](../07-_arbitration_arrows/design.md)에서 확인한다. 133획 중 기타 방향이 117획 또는 133획이고 서체명에 +가 있으면 높이 또는 폭 0.01포인트 이하(계산 오차 10억분의 1포인트 추가)인 선은 큐로, 나머지는 화살표로 위 두 함수에 나누어 준다. 두 함수에는 원래 외곽을 함께 전달한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| rr-full | 네 큐와 화살표가 일치하는 원문과 인접한 표제 | 실제 이름과 RR 11자를 같은 순서로 반환 | 중심선과 윤곽선 두 종류에서 해당 원문과 표제, 선 개수, 잘린 글자나 추가 문구, 좌표 여유의 안팎을 각각 비교한다. |
