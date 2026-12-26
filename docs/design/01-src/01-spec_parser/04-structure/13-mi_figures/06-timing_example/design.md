# spec_parser.structure.mi_figures.timing_example 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.mi_figures.timing_example`
- 구현 위치: [../../../../../../../src/spec_parser/structure/mi_figures.py](../../../../../../../src/spec_parser/structure/mi_figures.py)
- 동작: 전원 표시 두 줄이 표로 검출된 가동 시간 예시에서 상태와 범례까지 원문 문자를 구한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출. 제너레이터가 아니다.

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md#범위전제실행-환경)의 Python 3.12 가상환경과 도구 버전을 적용한다.

## 참조 계약

- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)의 `Box` 원문 좌표 네 개로 나타낸 영역
- [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md)의 `Char` PDF에서 직접 읽은 문자와 배치
- [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md)의 `Edge` 선 조각과 방향
- [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md)의 `Fragment` 원문 조각과 문자 ID
- [../03-_timing_axis/design.md](../03-_timing_axis/design.md)의 세로 구분선·빗선과 가로축 대조
- [../01-_timing_braces/design.md](../01-_timing_braces/design.md)의 위아래 괄호의 위치와 간격 대조
- [../02-_timing_marks/design.md](../02-_timing_marks/design.md)의 겹선 시점 여덟 개 대조
- [../04-_timing_words/design.md](../04-_timing_words/design.md)의 도해 표기와 시간 약어 범례 확인
- [../05-_power_cells/design.md](../05-_power_cells/design.md)의 전원 두 이름의 정렬된 줄 확인

## 사용 조건과 보장

- 사용 전 조건: 모든 원문 자료는 한 문서에서 읽은 가시 좌표와 식별자를 유지한다.
- 정상 완료 시 보장: 본체 이름과 시간 그림 및 범례 원문 277자를 원래 순서대로 반환한다.
- 실패 시 보장: 하나라도 다르면 빈 튜플이다. 예기치 않은 내부 예외는 호출자에게 전달한다.
- 호출자 책임: 입력 자료를 보존하고 보류 시 기존 후보를 사용한다.

## 호출 정의

```python
def timing_example(
    box: Box, title: str, chars: tuple[Char, ...], edges: tuple[Edge, ...], labels: tuple[Fragment, ...],
    grid: Box, cells: tuple[Box | None, ...],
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
  - 의미·제약: 공백을 보존한 한 줄 표제
- `chars`
  - 타입: `tuple[Char, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 쪽의 가용 문자
- `edges`
  - 타입: `tuple[Edge, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 중복과 원문 순서를 보존한 쪽의 모든 획
- `labels`
  - 타입: `tuple[Fragment, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 정렬된 두 행으로 검출된 원문 네 조각
- `grid`
  - 타입: `Box`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 표 후보의 원래 외곽
- `cells`
  - 타입: `tuple[Box | None, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 줄의 정렬에서 얻은 표의 원래 칸

## 반환값

- 정확한 타입: `tuple[Char, ...]`
- 본체 이름과 시간 그림 및 범례 원문 277자를 원래 순서대로 반환한다.
- 하나라도 다르면 빈 튜플이다.

## 상태·외부 변화

입력과 그 내부 자료를 변경하지 않는다. 파일이나 네트워크에 접근하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md) | `Box` 원문 좌표 네 개로 나타낸 영역 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md) | `Char` PDF에서 직접 읽은 문자와 배치 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md) | `Edge` 선 조각과 방향 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md) | `Fragment` 원문 조각과 문자 ID | 계약 확정·선언 준비 | 구현 착수 전 |
| [../03-_timing_axis/design.md](../03-_timing_axis/design.md) | 세로 구분선·빗선과 가로축 대조 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../03-_timing_axis/design.md](../03-_timing_axis/design.md) | 세로 구분선·빗선과 가로축 대조 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../01-_timing_braces/design.md](../01-_timing_braces/design.md) | 위아래 괄호의 위치와 간격 대조 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../01-_timing_braces/design.md](../01-_timing_braces/design.md) | 위아래 괄호의 위치와 간격 대조 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../02-_timing_marks/design.md](../02-_timing_marks/design.md) | 겹선 시점 여덟 개 대조 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../02-_timing_marks/design.md](../02-_timing_marks/design.md) | 겹선 시점 여덟 개 대조 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../04-_timing_words/design.md](../04-_timing_words/design.md) | 도해 표기와 시간 약어 범례 확인 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../04-_timing_words/design.md](../04-_timing_words/design.md) | 도해 표기와 시간 약어 범례 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../05-_power_cells/design.md](../05-_power_cells/design.md) | 전원 두 이름의 정렬된 줄 확인 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../05-_power_cells/design.md](../05-_power_cells/design.md) | 전원 두 이름의 정렬된 줄 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. 표제는 Figure와 공백, 0으로 시작하지 않는 1~4자리 번호, 콜론과 공백 뒤 Operational Time Example Timing Diagram과 끝 공백이다. 본체 너비가 452.7~453.4, 높이가 312.6~313.8포인트이며 각 끝에서 10억분의 1포인트보다 더 안쪽이어야 한다.
2. 본체의 왼쪽 위를 기준으로 좌우 2포인트, 위 41포인트, 아래 56포인트까지 늘린 범위와 만나는 획을 모은다. 본체 크기를 가로 421, 세로 289.8로 맞춰 [../03-_timing_axis/design.md](../03-_timing_axis/design.md)의 축과 [../01-_timing_braces/design.md](../01-_timing_braces/design.md)의 괄호, [../02-_timing_marks/design.md](../02-_timing_marks/design.md)의 눈금을 대조한다.
3. 같은 범위에 중심이 들어오는 모든 글자를 원문 번호의 길이와 문자열순으로 모은다. [../04-_timing_words/design.md](../04-_timing_words/design.md)의 표기와 [../05-_power_cells/design.md](../05-_power_cells/design.md)의 전원 이름 네 칸이 모두 맞으면 원문 문자를 반환한다. 글자 번호 연속성과 원래 표제 줄 및 간섭은 호출자가 확인한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| timing-example | 전원을 켜고 끄는 표시가 두 줄씩 정렬된 가동 시간 예시 | 규격 그림의 원문 글자 277자 | 세 판본의 크기 차이와 첫 글자·번호·네 칸·도형 추가·마지막 범례 및 그 아래 절을 비교한다. |
