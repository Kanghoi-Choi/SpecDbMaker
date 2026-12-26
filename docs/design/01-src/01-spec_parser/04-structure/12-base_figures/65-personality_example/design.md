# spec_parser.structure.base_figures.personality_example 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.base_figures.personality_example`
- 구현 위치: [../../../../../../../src/spec_parser/structure/base_figures.py](../../../../../../../src/spec_parser/structure/base_figures.py)
- 동작: 세 설정 예시에서 표로 검출된 네 칸과 이미지·설명·범례가 모두 맞으면 한 그림의 원문을 반환한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출. 제너레이터가 아니다.

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md#범위전제실행-환경)의 Python 3.12 가상환경과 도구 버전을 적용한다.

## 참조 계약

- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)의 `Box` 원문 좌표 네 개로 나타낸 영역
- [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md)의 `Char` PDF에서 직접 읽은 문자와 배치
- [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md)의 `Edge` 선 조각과 방향
- [../61-_setting_frames/design.md](../61-_setting_frames/design.md)의 열다섯 상자 기준
- [../62-_setting_ink/design.md](../62-_setting_ink/design.md)의 선과 내부 이미지 대조
- [../63-_setting_names/design.md](../63-_setting_names/design.md)의 설정과 성격의 원문 대조
- [../64-_setting_legend/design.md](../64-_setting_legend/design.md)의 인쇄한 범례와 배치 공백 확인

## 사용 조건과 보장

- 사용 전 조건: 모든 원문 자료는 한 문서에서 읽은 가시 좌표와 식별자를 유지한다.
- 정상 완료 시 보장: 전체 조건과 일치하면 그림의 모든 원문 문자를 원래 순서로 반환한다.
- 실패 시 보장: 하나라도 어긋나면 빈 튜플이다. 예기치 않은 내부 예외는 호출자에게 전달한다.
- 호출자 책임: 첫 209자는 표제에서 이어지고 나머지 144자는 별도의 연속한 문자 번호인지 확인한다. 인접 표·제목·절과 쪽 경계를 확인하고 원문을 보존한다.

## 호출 정의

```python
def personality_example(
    box: Box, title: str, chars: tuple[Char, ...], edges: tuple[Edge, ...], images: tuple[Box, ...],
    cells: tuple[tuple[Box | None, ...], ...],
) -> tuple[Char, ...]:
    ...
```

모듈 함수이므로 암묵적인 수신 객체가 없다. 모든 인자는 선언 순서를 따르며 생략할 수 없다.

## 매개변수

### 필수 매개변수

- `box`
  - 타입: `Box`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 그림과 표로 잡힌 영역을 모두 감싼 원래 외곽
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
- `images`
  - 타입: `tuple[Box, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 쪽에 그린 각 글자 상자의 내부 이미지 절대 좌표를 인쇄 순서대로 제공한다.
- `cells`
  - 타입: `tuple[tuple[Box | None, ...], ...]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 한 쪽에서 별도 표로 잡힌 두 후보 각각의 원래 두 칸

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
| [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md) | `Char` PDF에서 직접 읽은 문자와 배치 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md) | `Edge` 선 조각과 방향 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../61-_setting_frames/design.md](../61-_setting_frames/design.md) | 열다섯 상자 기준 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../61-_setting_frames/design.md](../61-_setting_frames/design.md) | 열다섯 상자 기준 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../62-_setting_ink/design.md](../62-_setting_ink/design.md) | 선과 내부 이미지 대조 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../62-_setting_ink/design.md](../62-_setting_ink/design.md) | 선과 내부 이미지 대조 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../63-_setting_names/design.md](../63-_setting_names/design.md) | 설정과 성격의 원문 대조 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../63-_setting_names/design.md](../63-_setting_names/design.md) | 설정과 성격의 원문 대조 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../64-_setting_legend/design.md](../64-_setting_legend/design.md) | 인쇄한 범례와 배치 공백 확인 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../64-_setting_legend/design.md](../64-_setting_legend/design.md) | 인쇄한 범례와 배치 공백 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. 1~4자리의 0으로 시작하지 않는 ASCII Figure 번호와 `Example Personalities and Associated Settings` 및 끝 공백이 맞아야 한다. 표 후보 두 개에 각 두 칸이 있어야 한다.
2. 그림 왼쪽 위에서 첫 두 칸은 각각 (302.64, 13.04, 350.866, 36.992), (302.64, 36.992, 350.866, 61.028)이다. 나머지는 (396.77, 146.2825, 452.57, 168.75), (452.57, 146.2825, 458.953, 168.75)이다. 각 좌표는 0.001포인트와 계산 오차 10억분의 1 이내로 확인한다.
3. 그림 바깥 왼쪽 13, 오른쪽 2, 위 14, 아래 34포인트까지 양의 길이로 겹치는 선과 그 범위에 중심이 있는 문자를 고른다. 문자는 원문 번호 길이와 사전 순으로 정렬한다.
4. [../61-_setting_frames/design.md](../61-_setting_frames/design.md)의 상자, 외곽과 선 및 이미지로 [../62-_setting_ink/design.md](../62-_setting_ink/design.md)를 확인한다. 첫 209자는 [../64-_setting_legend/design.md](../64-_setting_legend/design.md)에서 그림 배치 공백과 두 줄 범례를, 나머지 144자는 [../63-_setting_names/design.md](../63-_setting_names/design.md)에서 각 이름을 대조한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| personality-example | 두 설정은 세로로 붙고 오른쪽 아래 이름에는 큰 틀의 선이 들어간 경우 | 두 표를 하나의 그림으로 읽을 수 있으면 원문 353자를 순서대로 반환 | 원래 후보와 위치가 다르거나 다른 글자가 끼어든 경우, 가려진 범례가 있는 경우를 대조한다. |
