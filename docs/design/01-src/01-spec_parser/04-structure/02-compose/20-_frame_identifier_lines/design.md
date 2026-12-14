# _frame_identifier_lines 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose._frame_identifier_lines`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: 단순한 그림 테두리 안에서 반복된 식별자의 글자 순서를 복원한다.
- 호출 형태: 모듈 내부 일반 함수
- 실행 형태: 동기 일반 호출
- 분해 검토: 그림별 근거 줄의 공통 식별자를 대조한다. 문자 순서 후보 생성과 테두리 검사는 별도 함수에 맡긴다.

## 범위·전제·실행 환경

[../design.md](../design.md)의 Python 3.12 가상환경을 사용한다. 각 쪽의 원문 좌표를 PDF 포인트 단위로 비교한다. 거리와 겹침의 경계에서 부동소수 계산 오차 1e-9포인트를 허용한다.

## 참조 계약

- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)의 좌표 순서와 [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md)의 방향 및 위치를 사용한다.
- [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md)의 실제 원문으로 글꼴별 철자와 공백을 대조한다.
- [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md)의 줄과 [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md)의 원문 문자·글꼴·위치를 사용한다.
- [../13-_region_identifier_lines/design.md](../13-_region_identifier_lines/design.md)의 _region_identifier_lines 계약을 따른다.
- [../14-_source_sequence/design.md](../14-_source_sequence/design.md)의 _source_sequence 계약을 따른다.
- [../19-_plain_frame/design.md](../19-_plain_frame/design.md)의 _plain_frame 계약을 따른다.

## 사용 조건과 보장

- 사용 전 조건: 번호가 있는 Figure 캡션이 유일하게 배정된 비중첩 그림에서 직접 추출한 전체 줄을 사용한다.
- 정상 완료 시 보장: 같은 글꼴의 같은 식별자가 두 문장 이상에서 어긋났고 복원 후 전체 그림의 원문 순서와 일치할 때만 해당 줄을 바꾼다.
- 실패 시 보장: 근거가 모자란 연결은 보류한다. 입력과 외부 자료는 변경하지 않는다.
- 호출자 책임: 문자 조각은 근거로만 보존한다. 기존 그림 본체·분류·불확정 상태·캡션·요청·제외 규칙은 유지하고 캡션 매핑의 조각 번호는 최종 배열에 맞춘다.

## 호출 정의

```python
def _frame_identifier_lines(lines: tuple[Line, ...], box: Box, edges: tuple[Edge, ...]) -> tuple[Line, ...]:
    ...
```

## 매개변수

### 필수 매개변수

- `lines`
  - 타입: `tuple[Line, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미: 원문 글자를 한 그림 안에서 조립한 전체 줄
  - 제약: 원문 순서와 위치를 유지한다. 줄 ID는 고유하며 build_lines가 반환한 공백 줄도 포함한다.
- `box`
  - 타입: `Box`
  - 전달 방식: 위치 또는 이름
  - 의미: 원문에서 해당 그림에 배정된 영역
  - 제약: 현재 페이지의 PDF 좌표에서 왼쪽·위·오른쪽·아래 순서다.
- `edges`
  - 타입: `tuple[Edge, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미: 같은 페이지에서 직접 읽은 선 전체
  - 제약: 방향과 좌표가 정해진 원문 획을 누락 없이 전달한다.

## 반환값

`tuple[Line, ...]`이다. 모든 근거가 일치하면 복원된 전체 줄, 한 가지라도 확인되지 않으면 원래 줄을 그대로 반환한다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md) | 영역의 경계 | 계약·선언 | 구현 착수 전 |
| [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md) | 선의 방향과 위치 | 계약·선언 | 구현 착수 전 |
| [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md) | 그림의 실제 문자 근거 | 계약·선언 | 구현 착수 전 |
| [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md) | 줄 순서와 조각 | 계약·선언 | 구현 착수 전 |
| [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md) | 문자 위치·내용·글꼴 | 계약·선언 | 구현 착수 전 |
| [../13-_region_identifier_lines/design.md](../13-_region_identifier_lines/design.md) | 한 셀이나 한 그림에서 원문 순서가 뒤바뀐 식별자 행을 복원한다. | 계약·선언 | 구현 착수 전 |
| [../13-_region_identifier_lines/design.md](../13-_region_identifier_lines/design.md) | 실제 반환값 대조 | 구현 완료·개별 검증 | 연결 검증 전 |
| [../14-_source_sequence/design.md](../14-_source_sequence/design.md) | 한 페이지 안에서 실제 원문 문자 번호의 연속성을 검사한다. | 계약·선언 | 구현 착수 전 |
| [../14-_source_sequence/design.md](../14-_source_sequence/design.md) | 실제 반환값 대조 | 구현 완료·개별 검증 | 연결 검증 전 |
| [../19-_plain_frame/design.md](../19-_plain_frame/design.md) | 글자 영역의 테두리에 네 변이 있고 내부의 다른 획이 없는지 확인한다. | 계약·선언 | 구현 착수 전 |
| [../19-_plain_frame/design.md](../19-_plain_frame/design.md) | 실제 반환값 대조 | 구현 완료·개별 검증 | 연결 검증 전 |

## 상세 동작

1. 줄이 네 개 미만이면 원래 배열을 쓴다. _region_identifier_lines에 한 그림의 전체 줄을 전달한다. 반환된 줄 중 원래 줄 ID에 없는 줄이 적어도 두 개이고 _plain_frame에서 테두리를 확인한 경우에만 진행한다.
2. 복원된 전체 줄의 문자를 읽기 순서로 이었을 때 _source_sequence가 참이어야 한다. 공백을 포함한 모든 문자 박스의 왼쪽·위·오른쪽과 문자 중심은 그림 안쪽이어야 한다. 아래쪽도 변경된 줄이면 엄격하게 안쪽이어야 한다. 변경하지 않는 줄만 문자 박스 하단이 테두리 하단에 닿거나 0.5포인트 이내로 걸치는 것을 허용한다.
3. 바뀐 줄마다 글꼴 이름에 courier·mono·consolas가 있는 비공백 문자의 인덱스를 모은다. 대소문자는 구분하지 않는다. 연속된 한 구간만 허용하고, 그 양옆은 모두 실제 공백이고 공백 너머에 비공백 문자가 있어야 한다.
4. 모든 변경 줄에서 식별자의 실제 글꼴 이름과 철자 쌍이 하나로 일치할 때만 복원된 줄을 쓴다. 이 비교는 대소문자를 구분한다. 일부 행만 적용하거나 다른 영역의 문자를 덧붙이지 않는다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| frame-repeat | 같은 고정폭 식별자가 다른 두 줄에서 뒤로 옮겨진 그림 설명, 원래 줄바꿈과 괄호 | 해당 두 줄만 복원 | 원래 문자 번호·공백·글꼴·위치와 재호출 결과를 대조한다. |
| frame-hold | 단일 행·다른 이름·여러 식별자·중간 번호 누락·문자 경계 접촉·그림 안의 다른 획·회전 | 기존 근거 유지 | 각 조건을 하나씩 바꾸고 다른 줄과 원래 입력에 변화가 없는지 확인한다. |
| frame-bottom | 변경될 줄과 그대로인 설명 줄이 테두리 아래 끝에 걸치는 경우 | 변경된 줄은 보류한다. 기존 줄은 중심이 내부이고 끝이 허용 범위 안이면 다른 줄의 복원을 막지 않는다. | Opal 79쪽 두 그림과 중심·하단·허용 폭의 양옆을 대조한다. |
