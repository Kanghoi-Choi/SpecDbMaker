# spec_parser.structure.compose._table_bar 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose._table_bar`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: 한 표의 변경 근거와 홀짝 쪽 바깥의 세로 표시가 일대일로 대응하는지 확인한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출. 제너레이터가 아니다.

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md#범위전제실행-환경)의 Python 3.12 가상환경과 도구 버전을 적용한다.

## 참조 계약

- [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md)의 `LayoutPage` 쪽의 배치와 원문 후보
- [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md)의 `Edge` 선 조각과 방향
- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)의 `Box` 원문 좌표 네 개로 나타낸 영역
- [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md)의 `Fragment` 원문 조각과 문자 ID
- [../249-_revision_frame/design.md](../249-_revision_frame/design.md)의 네 변과 외곽 확인
- [../371-_change_rows/design.md](../371-_change_rows/design.md)의 반복 참조의 변경 흔적과 각 행의 위치 대조
- [../457-_wrapped_change/design.md](../457-_wrapped_change/design.md)의 줄을 바꾼 한 인용 쌍의 세 위치와 원문 대조

## 사용 조건과 보장

- 사용 전 조건: 모든 원문 자료는 한 문서에서 읽은 가시 좌표와 식별자를 유지한다.
- 정상 완료 시 보장: 지정한 모든 조건을 만족할 때에만 참이다.
- 실패 시 보장: 근거가 모자라거나 충돌하면 거짓이다. 예기치 않은 내부 예외는 호출자에게 전달한다.
- 호출자 책임: 셀 변경을 확인한 판독 결과만 전달하고 대응이 확정된 경우 원문 위치를 해당 표의 근거로 연결한다.

## 호출 정의

```python
def _table_bar(
    page: LayoutPage, edges: tuple[Edge, ...], table: Box, groups: tuple[tuple[Fragment, ...], ...],
    obstacles: tuple[Box, ...],
) -> bool:
    ...
```

모듈 함수이므로 암묵적인 수신 객체가 없다. 모든 인자는 선언 순서를 따르며 생략할 수 없다.

## 매개변수

### 필수 매개변수

- `page`
  - 타입: `LayoutPage`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 도해를 찾을 현재 쪽의 배치
- `edges`
  - 타입: `tuple[Edge, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 별도 후보로 잡힌 여백 표시의 원문 네 획
- `table`
  - 타입: `Box`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 소속을 확인할 최상위 표의 외곽
- `groups`
  - 타입: `tuple[tuple[Fragment, ...], ...]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 한 셀씩 구분한 변경 표시의 원문 근거
- `obstacles`
  - 타입: `tuple[Box, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 그 표와 표시를 제외한 다른 영역 및 절 제목의 위치. 안쪽 표를 포함하는 바깥 셀의 위치도 모두 포함한다.

## 반환값

- 정확한 타입: `bool`
- 지정한 모든 조건을 만족할 때에만 참이다.
- 근거가 모자라거나 충돌하면 거짓이다.

## 상태·외부 변화

입력과 그 내부 자료를 변경하지 않는다. 파일이나 네트워크에 접근하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md) | `LayoutPage` 쪽의 배치와 원문 후보 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md) | `Edge` 선 조각과 방향 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md) | `Box` 원문 좌표 네 개로 나타낸 영역 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md) | `Fragment` 원문 조각과 문자 ID | 계약 확정·선언 준비 | 구현 착수 전 |
| [../249-_revision_frame/design.md](../249-_revision_frame/design.md) | 네 변과 외곽 확인 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../249-_revision_frame/design.md](../249-_revision_frame/design.md) | 네 변과 외곽 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../371-_change_rows/design.md](../371-_change_rows/design.md) | 반복 참조의 변경 흔적과 각 행의 위치 대조 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../371-_change_rows/design.md](../371-_change_rows/design.md) | 반복 참조의 변경 흔적과 각 행의 위치 대조 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../457-_wrapped_change/design.md](../457-_wrapped_change/design.md) | 줄을 바꾼 한 인용 쌍의 세 위치와 원문 대조 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../457-_wrapped_change/design.md](../457-_wrapped_change/design.md) | 줄을 바꾼 한 인용 쌍의 세 위치와 원문 대조 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. [../249-_revision_frame/design.md](../249-_revision_frame/design.md)에 네 획을 넘겨 닫힌 직사각형인지 확인한다. 612×792포인트인 정상 쪽만 처리한다.
2. 왼쪽 시작은 짝수 쪽 36, 홀수 쪽은 쪽 너비에서 35.9포인트를 뺀 곳과 0.01포인트 이내다. 폭은 0.72에서 0.001포인트 이내이고 세로 범위는 쪽 높이의 7~93%다. 표는 쪽 너비의 10~90% 안이고 표시가 위아래로 넘는 길이는 2포인트 이하다.
3. 높이가 겹치는 장애물이나 여백 번호·제외 영역·이미지가 없어야 한다. 비공백 글자가 막대에 닿거나 해당 높이의 글자 중심이 하나라도 표 밖에 있으면 보류한다. 외곽에 닿는 원문 획은 주어진 네 개뿐이어야 한다. 위치의 경계에서 0.000000001포인트 표현 오차를 허용한다.
4. 높이가 겹치는 변경 근거가 있는 셀이 하나뿐이어야 한다. 그 셀의 근거는 같은 쪽에서 문자 번호를 중복하지 않는 표 안쪽의 위치 근거여야 한다. [../371-_change_rows/design.md](../371-_change_rows/design.md)에 외곽과 해당 셀의 근거를 주어 줄 전체의 높이를 대조한다.
5. 일반적인 줄별 쌍이 맞지 않을 때만 [../457-_wrapped_change/design.md](../457-_wrapped_change/design.md)에 같은 쪽, 막대 외곽과 같은 셀 근거를 넘겨 세 위치가 두 줄의 한 인용 쌍에 정확히 대응하는지 확인한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| table-margin | 짝수 쪽 왼쪽과 홀수 쪽 오른쪽의 한 줄과 여러 줄 | 대응하는 경우에만 참 | 실제 두 방향의 표·셀·변경 획의 아래쪽과 세로선 양 끝을 대조한다. |
| table-other | 다른 영역, 두 셀 동시 변경, 이미지나 다른 방향, 미확인 선 | 거짓 | 경계·누락·중복·차이 조건과 실패한 쪽을 대조한다. |
| table-wrapped | 한 셀에서 두 줄로 갈라진 세 위치 | 세 위치 모두가 같은 원문 인용 쌍일 때만 참 | 밑줄 또는 취소선이 나뉜 경우와 여러 인용·다른 셀·추가 막대의 간섭을 비교한다. |
