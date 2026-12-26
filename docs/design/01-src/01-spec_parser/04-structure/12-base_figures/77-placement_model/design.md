# spec_parser.structure.base_figures.placement_model 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.base_figures.placement_model`
- 구현 위치: [../../../../../../../src/spec_parser/structure/base_figures.py](../../../../../../../src/spec_parser/structure/base_figures.py)
- 동작: 배치 그림에서 명령과 세 핸들, 네 회수 그룹 및 17개 격자 후보의 대응을 확인한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출. 제너레이터가 아니다.

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md#범위전제실행-환경)의 Python 3.12 가상환경과 도구 버전을 적용한다.

## 참조 계약

- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)의 `Box` 원문 좌표 네 개로 나타낸 영역
- [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md)의 `Char` PDF에서 직접 읽은 문자와 배치
- [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md)의 `Edge` 선 조각과 방향
- [../71-_placement_frames/design.md](../71-_placement_frames/design.md)의 명령과 그룹의 외곽 대조
- [../72-_placement_links/design.md](../72-_placement_links/design.md)의 세 핸들의 연결선과 괄호 대조
- [../73-_placement_heads/design.md](../73-_placement_heads/design.md)의 화살촉과 각 상자의 관계 확인
- [../74-_placement_grid/design.md](../74-_placement_grid/design.md)의 교차한 곳의 열일곱 칸 대응 확인
- [../76-_placement_names/design.md](../76-_placement_names/design.md)의 도해 안의 모든 글자와 줄 확인

## 사용 조건과 보장

- 사용 전 조건: 모든 원문 자료는 한 문서에서 읽은 가시 좌표와 식별자를 유지한다.
- 정상 완료 시 보장: 실제 도해 영역의 글자 663자를 번호순으로 반환한다.
- 실패 시 보장: 확인할 수 없으면 빈 튜플이다. 예기치 않은 내부 예외는 호출자에게 전달한다.
- 호출자 책임: 입력 자료를 보존하고 보류 시 기존 후보를 사용한다.

## 호출 정의

```python
def placement_model(
    box: Box, title: str, chars: tuple[Char, ...], edges: tuple[Edge, ...], cells: tuple[Box | None, ...],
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
- `cells`
  - 타입: `tuple[Box | None, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 도해와 겹친 표 후보의 원래 모든 칸

## 반환값

- 정확한 타입: `tuple[Char, ...]`
- 실제 도해 영역의 글자 663자를 번호순으로 반환한다.
- 확인할 수 없으면 빈 튜플이다.

## 상태·외부 변화

입력과 그 내부 자료를 변경하지 않는다. 파일이나 네트워크에 접근하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md) | `Box` 원문 좌표 네 개로 나타낸 영역 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md) | `Char` PDF에서 직접 읽은 문자와 배치 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md) | `Edge` 선 조각과 방향 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../71-_placement_frames/design.md](../71-_placement_frames/design.md) | 명령과 그룹의 외곽 대조 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../71-_placement_frames/design.md](../71-_placement_frames/design.md) | 명령과 그룹의 외곽 대조 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../72-_placement_links/design.md](../72-_placement_links/design.md) | 세 핸들의 연결선과 괄호 대조 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../72-_placement_links/design.md](../72-_placement_links/design.md) | 세 핸들의 연결선과 괄호 대조 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../73-_placement_heads/design.md](../73-_placement_heads/design.md) | 화살촉과 각 상자의 관계 확인 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../73-_placement_heads/design.md](../73-_placement_heads/design.md) | 화살촉과 각 상자의 관계 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../74-_placement_grid/design.md](../74-_placement_grid/design.md) | 교차한 곳의 열일곱 칸 대응 확인 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../74-_placement_grid/design.md](../74-_placement_grid/design.md) | 교차한 곳의 열일곱 칸 대응 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../76-_placement_names/design.md](../76-_placement_names/design.md) | 도해 안의 모든 글자와 줄 확인 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../76-_placement_names/design.md](../76-_placement_names/design.md) | 도해 안의 모든 글자와 줄 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. Figure와 공백, 0으로 시작하지 않는 1~4자리 번호, 콜론과 공백 뒤 Flexible Data Placement Model 및 공백 한 자인 한 줄 표제다. 너비 465.568포인트, 높이 348.045포인트의 외곽에 0.001포인트 및 계산 오차 10억분의 1포인트를 허용한다.
2. 외곽을 상하좌우로 1.25포인트 넓혀 만나는 모든 획과 빠진 곳 없는 후보의 칸을 그림 왼쪽 위 기준으로 옮긴다. 350획이어야 한다. [../71-_placement_frames/design.md](../71-_placement_frames/design.md)의 상자와 [../72-_placement_links/design.md](../72-_placement_links/design.md)의 연결선, [../73-_placement_heads/design.md](../73-_placement_heads/design.md)의 화살촉이 맞고 [../74-_placement_grid/design.md](../74-_placement_grid/design.md)에서 17칸이 연결선과 핸들 위에 있어야 한다.
3. 외곽 안에 중심이 들어가는 모든 글자를 원문 번호의 길이와 문자열순으로 모은다. [../76-_placement_names/design.md](../76-_placement_names/design.md)의 표기 및 설명이 맞을 때만 원문 문자를 반환한다. 표와 그림의 원문 번호, 별도 후보 및 제목과의 관계는 호출자가 확인한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| placement-model | 가로 막대와 이를 가로지르는 연결선 위에 표 격자를 검출한 배치 도해 | 모든 조건을 만족하면 원문 663자 | 표제·순서와 그림 바깥 글자, 연결선 폭, 격자 이동과 한 칸 누락, 이미지와 주변 절의 간섭을 대조한다. |
