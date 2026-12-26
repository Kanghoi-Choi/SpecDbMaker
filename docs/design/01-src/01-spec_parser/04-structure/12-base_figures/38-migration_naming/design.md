# spec_parser.structure.base_figures.migration_naming 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.base_figures.migration_naming`
- 구현 위치: [../../../../../../../src/spec_parser/structure/base_figures.py](../../../../../../../src/spec_parser/structure/base_figures.py)
- 동작: 컨트롤러 이동 예시에서 두 서브시스템 이름 및 설명과 그림의 원문 획을 확인해 소속 문자를 결정한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출. 제너레이터가 아니다.

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md#범위전제실행-환경)의 Python 3.12 가상환경과 도구 버전을 적용한다.

## 참조 계약

- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)의 `Box` 원문 좌표 네 개로 나타낸 영역
- [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md)의 `Char` PDF에서 직접 읽은 문자와 배치
- [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md)의 `Edge` 선 조각과 방향
- [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md)의 `Fragment` 원문 조각과 문자 ID
- [../36-_migration_strokes/design.md](../36-_migration_strokes/design.md)의 모든 선의 배치 확인
- [../37-_migration_names/design.md](../37-_migration_names/design.md)의 그림 이름과 표 근거 대조

## 사용 조건과 보장

- 사용 전 조건: 모든 원문 자료는 한 문서에서 읽은 가시 좌표와 식별자를 유지한다.
- 정상 완료 시 보장: 위쪽 이동 설명을 포함한 원문 문자를 원래 순서로 반환한다.
- 실패 시 보장: 조건이 하나라도 어긋나면 빈 튜플을 반환한다. 예기치 않은 내부 예외는 호출자에게 전달한다.
- 호출자 책임: 표제의 근거와 문자 번호의 연속성 및 여백과 다른 영역의 간섭을 확인한다.

## 호출 정의

```python
def migration_naming(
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
  - 의미·제약: 두 서브시스템 설명에 해당하는 텍스트 표 근거 네 줄로, 배열 순서에 제약을 두지 않는다.

## 반환값

- 정확한 타입: `tuple[Char, ...]`
- 위쪽 이동 설명을 포함한 원문 문자를 원래 순서로 반환한다.
- 조건이 하나라도 어긋나면 빈 튜플을 반환한다.

## 상태·외부 변화

입력과 그 내부 자료를 변경하지 않는다. 파일이나 네트워크에 접근하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md) | `Box` 원문 좌표 네 개로 나타낸 영역 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md) | `Char` PDF에서 직접 읽은 문자와 배치 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md) | `Edge` 선 조각과 방향 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md) | `Fragment` 원문 조각과 문자 ID | 계약 확정·선언 준비 | 구현 착수 전 |
| [../36-_migration_strokes/design.md](../36-_migration_strokes/design.md) | 모든 선의 배치 확인 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../36-_migration_strokes/design.md](../36-_migration_strokes/design.md) | 모든 선의 배치 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../37-_migration_names/design.md](../37-_migration_names/design.md) | 그림 이름과 표 근거 대조 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../37-_migration_names/design.md](../37-_migration_names/design.md) | 그림 이름과 표 근거 대조 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. 한 줄의 Host Managed Live Migration Host and Controller Naming 제목과 1~4자리의 양수 ASCII 그림 번호 및 끝 공백을 확인한다.
2. 좌우와 아래 2포인트, 위쪽 41포인트까지 겹치는 선을 확인한다. 모든 선이 그림 안에 있어야 하며 [../36-_migration_strokes/design.md](../36-_migration_strokes/design.md)로 두 서브시스템의 그림과 화살표를 확인한다.
3. 그림의 윗변보다 15포인트 위에서 아래까지 중심이 포함된 문자를 원문 식별자의 길이와 사전 순서로 정렬한다. [../37-_migration_names/design.md](../37-_migration_names/design.md)에서 네 조각의 표 근거와 479자를 대조한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| migration-naming | 출발지와 목적지의 두 줄이 표처럼 검출된 이동 그림 | 선과 이름 및 제목의 모든 근거가 맞으면 원문 전체 반환 | 네 판에서 순서와 소속을 비교하고 다른 표제·선·글자 및 그림 안팎의 간섭을 대조한다. |
