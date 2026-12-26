# spec_parser.structure.base_figures._utf_shapes 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.base_figures._utf_shapes`
- 구현 위치: [../../../../../../../src/spec_parser/structure/base_figures.py](../../../../../../../src/spec_parser/structure/base_figures.py)
- 동작: UTF-8 도해의 외곽과 내부 획을 한 배율로 맞추고 상자와 화살표 및 표기의 경로를 확인한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출. 제너레이터가 아니다.

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md#범위전제실행-환경)의 Python 3.12 가상환경과 도구 버전을 적용한다.

## 참조 계약

- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)의 `Box` 원문 좌표 네 개로 나타낸 영역
- [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md)의 `Edge` 선 조각과 방향
- [../23-_utf_scale/design.md](../23-_utf_scale/design.md)의 외곽과 내부 배율 확인
- [../25-_utf_links/design.md](../25-_utf_links/design.md)의 화살표와 네 원의 겹선
- [../01-_outlines/design.md](../01-_outlines/design.md)의 각 상자의 네 변
- [../02-_same_ink/design.md](../02-_same_ink/design.md)의 상자 경계와 방향 대조
- [../24-_utf_mark/design.md](../24-_utf_mark/design.md)의 화살표 사이의 표기 경로 확인

## 사용 조건과 보장

- 사용 전 조건: 모든 원문 자료는 한 문서에서 읽은 가시 좌표와 식별자를 유지한다.
- 정상 완료 시 보장: 모든 획을 확인하면 정규화할 수평 원점, 수직 원점, 가로 배율, 세로 배율을 반환한다.
- 실패 시 보장: 하나라도 다르면 빈 튜플이다. 예기치 않은 내부 예외는 호출자에게 전달한다.
- 호출자 책임: 입력 자료를 보존하고 보류 시 기존 후보를 사용한다.

## 호출 정의

```python
def _utf_shapes(box: Box, edges: tuple[Edge, ...]) -> tuple[float, ...]:
    ...
```

모듈 함수이므로 암묵적인 수신 객체가 없다. 모든 인자는 선언 순서를 따르며 생략할 수 없다.

## 매개변수

### 필수 매개변수

- `box`
  - 타입: `Box`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 현재 쪽의 닫힌 도해 외곽
- `edges`
  - 타입: `tuple[Edge, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 외곽 안에 있는 모든 원문 획. 중복과 방향을 유지한다.

## 반환값

- 정확한 타입: `tuple[float, ...]`
- 모든 획을 확인하면 정규화할 수평 원점, 수직 원점, 가로 배율, 세로 배율을 반환한다.
- 하나라도 다르면 빈 튜플이다.

## 상태·외부 변화

입력과 그 내부 자료를 변경하지 않는다. 파일이나 네트워크에 접근하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md) | `Box` 원문 좌표 네 개로 나타낸 영역 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md) | `Edge` 선 조각과 방향 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../23-_utf_scale/design.md](../23-_utf_scale/design.md) | 외곽과 내부 배율 확인 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../23-_utf_scale/design.md](../23-_utf_scale/design.md) | 외곽과 내부 배율 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../25-_utf_links/design.md](../25-_utf_links/design.md) | 화살표와 네 원의 겹선 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../25-_utf_links/design.md](../25-_utf_links/design.md) | 화살표와 네 원의 겹선 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../01-_outlines/design.md](../01-_outlines/design.md) | 각 상자의 네 변 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../01-_outlines/design.md](../01-_outlines/design.md) | 각 상자의 네 변 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../02-_same_ink/design.md](../02-_same_ink/design.md) | 상자 경계와 방향 대조 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../02-_same_ink/design.md](../02-_same_ink/design.md) | 상자 경계와 방향 대조 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../24-_utf_mark/design.md](../24-_utf_mark/design.md) | 화살표 사이의 표기 경로 확인 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../24-_utf_mark/design.md](../24-_utf_mark/design.md) | 화살표 사이의 표기 경로 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. [../23-_utf_scale/design.md](../23-_utf_scale/design.md)에 외곽과 안쪽의 원래 획을 보내 두 축의 원점과 배율을 얻는다. 네 번째 선이 가로이면 먼저 인쇄된 상자 24획을 맨 뒤로 옮겨 다른 판과 같은 순서로 놓는다. 각 축의 원점을 빼고 배율로 나누어 내부 위치를 대조한다.
2. [../25-_utf_links/design.md](../25-_utf_links/design.md)에 연결선·원과 표기 테두리를 보낸다. [../01-_outlines/design.md](../01-_outlines/design.md)로 위의 두 이름과 안쪽 네 설명을 두른 사각형을 만들고 [../02-_same_ink/design.md](../02-_same_ink/design.md)에 실제 획과 함께 보낸다. 가로와 세로, 세로와 기타 또는 모두 기타인 세 가지 방향 분류를 구별한다.
3. 가운데 표기 윤곽에서 세로 두 획은 상자 옆변과 같은 방향이고, 가로 다섯 획은 가로선이 있는 판에서만 수평이다. 그 밖의 획은 기타여야 한다. [../24-_utf_mark/design.md](../24-_utf_mark/design.md)에 해당 경로를 전달한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| utf-shapes | 바깥 테두리 안의 인쇄 순서와 외곽 | 정규화한 모든 구성 요소가 대응할 때만 원점과 배율 | 두 인쇄 순서와 3가지 방향 분류, 상자와 선의 변동 및 누락을 대조한다. |
