# spec_parser.structure.base_figures.discovery_sequence 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.base_figures.discovery_sequence`
- 구현 위치: [../../../../../../../src/spec_parser/structure/base_figures.py](../../../../../../../src/spec_parser/structure/base_figures.py)
- 동작: 검색 서비스 이름 조회 그림의 표제와 두 열, 순번 및 오른쪽 설명을 대조해 그림 문자를 얻는다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출. 제너레이터가 아니다.

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md#범위전제실행-환경)의 Python 3.12 가상환경과 도구 버전을 적용한다.

## 참조 계약

- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)의 `Box` 원문 좌표 네 개로 나타낸 영역
- [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md)의 `Edge` 선 조각과 방향
- [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md)의 `Char` PDF에서 직접 읽은 문자와 배치
- [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md)의 `Fragment` 원문 조각과 문자 ID
- [../50-_sequence_ink/design.md](../50-_sequence_ink/design.md)의 도해의 선 대조
- [../53-_sequence_letters/design.md](../53-_sequence_letters/design.md)의 표기와 문자의 원문 근거 대조

## 사용 조건과 보장

- 사용 전 조건: 모든 원문 자료는 한 문서에서 읽은 가시 좌표와 식별자를 유지한다.
- 정상 완료 시 보장: 전체 조건과 일치하면 그림의 모든 원문 문자를 원래 순서로 반환한다.
- 실패 시 보장: 하나라도 어긋나면 빈 튜플이다. 예기치 않은 내부 예외는 호출자에게 전달한다.
- 호출자 책임: 같은 쪽에서 번호와 원문 순서의 연속성 및 주변 표·도형·캡션의 간섭을 검사한다.

## 호출 정의

```python
def discovery_sequence(
    box: Box, title: str, chars: tuple[Char, ...], edges: tuple[Edge, ...], labels: tuple[Fragment, ...],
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
- `labels`
  - 타입: `tuple[Fragment, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 두 열과 오른쪽 설명에서 표로 추정된 네 원문 줄

## 반환값

- 정확한 타입: `tuple[Char, ...]`
- 전체 조건과 일치하면 그림의 모든 원문 문자를 원래 순서로 반환한다.
- 하나라도 어긋나면 빈 튜플이다.

## 상태·외부 변화

입력과 그 내부 자료를 변경하지 않는다. 파일이나 네트워크에 접근하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md) | `Box` 원문 좌표 네 개로 나타낸 영역 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md) | `Edge` 선 조각과 방향 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md) | `Char` PDF에서 직접 읽은 문자와 배치 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md) | `Fragment` 원문 조각과 문자 ID | 계약 확정·선언 준비 | 구현 착수 전 |
| [../50-_sequence_ink/design.md](../50-_sequence_ink/design.md) | 도해의 선 대조 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../50-_sequence_ink/design.md](../50-_sequence_ink/design.md) | 도해의 선 대조 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../53-_sequence_letters/design.md](../53-_sequence_letters/design.md) | 표기와 문자의 원문 근거 대조 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../53-_sequence_letters/design.md](../53-_sequence_letters/design.md) | 표기와 문자의 원문 근거 대조 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. 1~4자리 ASCII 양수의 Figure 번호와 Unique Discovery Service NQN retrieval for bidirectional authentication 표제를 끝 공백까지 대조한다.
2. 중심이 그림 안에 있는 원문 문자를 식별자 길이와 사전 순서로 정렬하고 사방 1.25포인트까지 겹치는 원래 선을 모은다.
3. 804자 또는 807자에서만 [../50-_sequence_ink/design.md](../50-_sequence_ink/design.md)에 외곽과 선 및 짧은 방식 여부를 전달한다. 일치하면 [../53-_sequence_letters/design.md](../53-_sequence_letters/design.md)에 같은 외곽·선과 정렬한 글자 및 표에서 얻은 네 조각을 전달한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| discovery-sequence | 조회 과정의 두 열과 이중선 및 일곱 번호가 있는 도해 | 두 인쇄 방식에서 원문과 근거를 보존한다. | 인접한 실제 표와 다른 그림, 설명 간격 및 메시지 일부가 다른 경우를 대조한다. |
