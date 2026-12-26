# spec_parser.structure.base_figures.queue_creation 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.base_figures.queue_creation`
- 구현 위치: [../../../../../../../src/spec_parser/structure/base_figures.py](../../../../../../../src/spec_parser/structure/base_figures.py)
- 동작: 큐 생성 순서도의 양쪽 이름과 설명이 여덟 연결선과 함께 인쇄된 경우 전체 그림 문자를 반환한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출. 제너레이터가 아니다.

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md#범위전제실행-환경)의 Python 3.12 가상환경과 도구 버전을 적용한다.

## 참조 계약

- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)의 `Box` 원문 좌표 네 개로 나타낸 영역
- [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md)의 `Char` PDF에서 직접 읽은 문자와 배치
- [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md)의 `Edge` 선 조각과 방향
- [../66-_creation_axes/design.md](../66-_creation_axes/design.md)의 축과 두 그림자 및 비율
- [../67-_creation_links/design.md](../67-_creation_links/design.md)의 축과 빗선 및 완료 표시와 괄호
- [../68-_creation_messages/design.md](../68-_creation_messages/design.md)의 화살촉과 윤곽선 문자 묶음
- [../69-_creation_labels/design.md](../69-_creation_labels/design.md)의 두 축의 이름·설명과 중앙 표기

## 사용 조건과 보장

- 사용 전 조건: 모든 원문 자료는 한 문서에서 읽은 가시 좌표와 식별자를 유지한다.
- 정상 완료 시 보장: 표제와 축, 문자 배치, 두 그림자가 맞는 도해의 원문 문자 89개를 반환한다.
- 실패 시 보장: 대응하지 않으면 빈 튜플이다. 예기치 않은 내부 예외는 호출자에게 전달한다.
- 호출자 책임: 입력 자료를 보존하고 보류 시 기존 후보를 사용한다.

## 호출 정의

```python
def queue_creation(
    box: Box, title: str, chars: tuple[Char, ...], edges: tuple[Edge, ...], images: tuple[Box, ...],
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
- `images`
  - 타입: `tuple[Box, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 완료 표시와 오른쪽 괄호에 인쇄된 두 이미지 외곽

## 반환값

- 정확한 타입: `tuple[Char, ...]`
- 표제와 축, 문자 배치, 두 그림자가 맞는 도해의 원문 문자 89개를 반환한다.
- 대응하지 않으면 빈 튜플이다.

## 상태·외부 변화

입력과 그 내부 자료를 변경하지 않는다. 파일이나 네트워크에 접근하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md) | `Box` 원문 좌표 네 개로 나타낸 영역 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md) | `Char` PDF에서 직접 읽은 문자와 배치 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md) | `Edge` 선 조각과 방향 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../66-_creation_axes/design.md](../66-_creation_axes/design.md) | 축과 두 그림자 및 비율 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../66-_creation_axes/design.md](../66-_creation_axes/design.md) | 축과 두 그림자 및 비율 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../67-_creation_links/design.md](../67-_creation_links/design.md) | 축과 빗선 및 완료 표시와 괄호 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../67-_creation_links/design.md](../67-_creation_links/design.md) | 축과 빗선 및 완료 표시와 괄호 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../68-_creation_messages/design.md](../68-_creation_messages/design.md) | 화살촉과 윤곽선 문자 묶음 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../68-_creation_messages/design.md](../68-_creation_messages/design.md) | 화살촉과 윤곽선 문자 묶음 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../69-_creation_labels/design.md](../69-_creation_labels/design.md) | 두 축의 이름·설명과 중앙 표기 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../69-_creation_labels/design.md](../69-_creation_labels/design.md) | 두 축의 이름·설명과 중앙 표기 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. Figure와 공백, 0으로 시작하지 않는 1~4자리 번호, 콜론과 공백, Queue Creation Flow와 공백의 한 줄 표제인지 본다. 후보 왼쪽 85, 오른쪽 65, 위아래 2포인트 이내와 교차하는 모든 획을 모은다.
2. [../66-_creation_axes/design.md](../66-_creation_axes/design.md)의 축과 배율을 얻고 그중 5,979획만 수식 글자가 추출된 형식으로 본다. 후보의 위아래 2포인트 안에 있으며 왼쪽 축 기준으로 정규화한 문자 중심이 -85 초과 285 미만인 문자를 원문 번호 길이와 문자열 순으로 정렬한다.
3. [../69-_creation_labels/design.md](../69-_creation_labels/design.md)로 양쪽의 이름·설명과 수식 위치를 대조한다. 5,985획 형식의 바깥 이중선 여덟 획을 빼고 나머지를 정규화한다. [../67-_creation_links/design.md](../67-_creation_links/design.md)와 [../68-_creation_messages/design.md](../68-_creation_messages/design.md)로 두 축, 완료 상자와 괄호 및 선과 화살촉·글자 윤곽 묶음을 확인한 경우에만 원문 문자를 반환한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| queue-creation | 축 양옆에 설명과 두 이름이 인쇄된 그림 | 문자와 선, 그림자 및 표제가 하나의 인쇄 형식과 맞을 때 89자 | 부호가 추출된 형식과 바깥 테두리가 있는 형식 및 없는 형식, 유사한 다른 순서도와 원문 간섭을 비교한다. |
