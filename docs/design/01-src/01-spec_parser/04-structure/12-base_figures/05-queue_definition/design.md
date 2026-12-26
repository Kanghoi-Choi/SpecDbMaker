# spec_parser.structure.base_figures.queue_definition 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.base_figures.queue_definition`
- 구현 위치: [../../../../../../../src/spec_parser/structure/base_figures.py](../../../../../../../src/spec_parser/structure/base_figures.py)
- 동작: 두 가지 큐 정의의 표제와 상태·선이 일치할 때 그림 안의 원문 문자를 정렬해 제공한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출. 제너레이터가 아니다.

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md#범위전제실행-환경)의 Python 3.12 가상환경과 도구 버전을 적용한다.

## 참조 계약

- [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md)의 `Char` PDF에서 직접 읽은 문자와 배치
- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)의 `Box` 원문 좌표 네 개로 나타낸 영역
- [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md)의 `Edge` 선 조각과 방향
- [../04-_queue_print/design.md](../04-_queue_print/design.md)의 상태·이름·중복 인쇄와 글자 위치
- [../03-_queue_ink/design.md](../03-_queue_ink/design.md)의 상자와 화살표의 위치 및 중복 수

## 사용 조건과 보장

- 사용 전 조건: 모든 원문 자료는 한 문서에서 읽은 가시 좌표와 식별자를 유지한다.
- 정상 완료 시 보장: 실제 그림의 문자와 선이 모두 맞을 때 안쪽 원문 문자를 ID 순서로 제공한다.
- 실패 시 보장: 일치하지 않으면 빈 튜플을 반환한다. 예기치 않은 내부 예외는 호출자에게 전달한다.
- 호출자 책임: NVMe Base에서 표제와 후보의 유일성, 같은 쪽의 문자 번호 연속성, 다른 영역과의 간섭 및 최종 외곽을 확인한다.

## 호출 정의

```python
def queue_definition(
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
- 실제 그림의 문자와 선이 모두 맞을 때 안쪽 원문 문자를 ID 순서로 제공한다.
- 일치하지 않으면 빈 튜플을 반환한다.

## 상태·외부 변화

입력과 그 내부 자료를 변경하지 않는다. 파일이나 네트워크에 접근하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md) | `Char` PDF에서 직접 읽은 문자와 배치 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md) | `Box` 원문 좌표 네 개로 나타낸 영역 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md) | `Edge` 선 조각과 방향 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../04-_queue_print/design.md](../04-_queue_print/design.md) | 상태·이름·중복 인쇄와 글자 위치 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../04-_queue_print/design.md](../04-_queue_print/design.md) | 상태·이름·중복 인쇄와 글자 위치 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../03-_queue_ink/design.md](../03-_queue_ink/design.md) | 상자와 화살표의 위치 및 중복 수 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../03-_queue_ink/design.md](../03-_queue_ink/design.md) | 상자와 화살표의 위치 및 중복 수 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. 공백을 정리한 Figure와 양의 정수 번호 뒤에 Empty 또는 Full Queue Definition이 있고 외곽의 폭은 340 초과 350 미만, 높이는 170 초과 175 미만인 도해만 조사한다.
2. 원문 글자 중심이 외곽 안인 문자를 원문 ID의 길이·사전 순으로 정렬한다. 획은 원래 외곽에 완전히 포함된 것만 고른다.
3. 328획이 있고 [../04-_queue_print/design.md](../04-_queue_print/design.md)에 외곽·문자·가득 찬 상태 여부를, [../03-_queue_ink/design.md](../03-_queue_ink/design.md)에 외곽·획·가득 찬 상태 여부를 전달해 둘 다 맞으면 원문 문자 전체를 제공한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| queue-match | 제목 아래 겹친 큐 정의 그림과 주변 본문 | 그림과 그림자의 문자 전체 또는 빈 튜플 | 빈 큐와 가득 찬 큐를 서로 바꾸거나 그림에 글자·선이 개입한 경우와 실제 원문을 대조한다. |
