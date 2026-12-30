# spec_parser.structure.spdm_figures._panel 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.spdm_figures._panel`
- 구현 위치: [../../../../../../../src/spec_parser/structure/spdm_figures.py](../../../../../../../src/spec_parser/structure/spdm_figures.py)
- 동작: 닫힌 도해 외곽에 속한 문자·선·표 후보를 한 그림의 근거로 모은다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출. 제너레이터가 아니다.
- 분해 검토에서 직사각형 외부로 나온 요소, 겹치는 셀과 문자 근거는 한 번에 모은 대상 전부에 공통으로 확인한다. 예외적인 셀 중첩은 독립된 판정에 맡긴다.

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md#범위전제실행-환경)의 Python 3.12 가상환경과 도구 버전을 적용한다.

## 참조 계약

- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)의 `Box` 원문 좌표 네 개로 나타낸 영역
- [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md)의 `LayoutPage` 쪽의 배치와 원문 후보
- [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md)의 `Line` 원문 문자와 줄의 배치
- [../01-diagram/design.md](../01-diagram/design.md)의 `Diagram` 보존할 영역과 표제 및 원문 근거
- [../26-_update_inset/design.md](../26-_update_inset/design.md)에 따라 작은 이름표의 테두리와 안쪽 선을 겹쳐 읽은 세 가지 격자 및 두 칸 격자를 확인한다.
- [../../../01-types/08-tablecandidate/design.md](../../../01-types/08-tablecandidate/design.md)의 `TableCandidate` 원문 격자와 표의 칸 후보

## 사용 조건과 보장

- 사용 전 조건: 모든 원문 자료는 한 문서에서 읽은 가시 좌표와 식별자를 유지한다.
- 정상 완료 시 보장: 외곽에 걸치는 자료가 없는 그림의 원래 구성 요소를 반환한다.
- 실패 시 보장: 근거가 어긋나면 `None`을 반환한다. 예기치 않은 내부 예외는 호출자에게 전달한다.
- 호출자 책임: 입력 자료를 보존하고 보류 시 기존 후보를 사용한다.

## 호출 정의

```python
def _panel(page: LayoutPage, box: Box, title: Line) -> Diagram | None:
    ...
```

모듈 함수이므로 암묵적인 수신 객체가 없다. 모든 인자는 선언 순서를 따르며 생략할 수 없다.

## 매개변수

### 필수 매개변수

- `page`
  - 타입: `LayoutPage`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 도해를 찾을 현재 쪽의 배치
- `box`
  - 타입: `Box`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 현재 쪽의 닫힌 도해 외곽
- `title`
  - 타입: `Line`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 위치와 표기 확인이 끝난 캡션

## 반환값

- 정확한 타입: `Diagram | None`
- 외곽에 걸치는 자료가 없는 그림의 원래 구성 요소를 반환한다.
- 근거가 어긋나면 `None`을 반환한다.

## 상태·외부 변화

입력과 그 내부 자료를 변경하지 않는다. 파일이나 네트워크에 접근하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md) | `Box` 원문 좌표 네 개로 나타낸 영역 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md) | `LayoutPage` 쪽의 배치와 원문 후보 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md) | `Line` 원문 문자와 줄의 배치 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../01-diagram/design.md](../01-diagram/design.md) | `Diagram` 보존할 영역과 표제 및 원문 근거 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../26-_update_inset/design.md](../26-_update_inset/design.md) | 작은 이름표의 테두리와 안쪽 선을 겹쳐 읽은 세 가지 격자 및 두 칸 격자를 확인한다. | 선언·계약 확정, 연결 시 구현 검증 통과 | 호출부 작성 전, 연결 검증 전 |
| [../../../01-types/08-tablecandidate/design.md](../../../01-types/08-tablecandidate/design.md) | `TableCandidate` 원문 격자와 표의 칸 후보 | 계약 확정·선언 준비 | 구현 착수 전 |

## 상세 동작

1. 그림에 겹치는 원본 이미지가 있으면 보류한다. 외곽과 세로 범위가 겹치는 줄·표 후보와 세로 범위가 겹치거나 맞닿는 선을 입력 순서대로 수집한다.
2. 모은 모든 자료의 네 좌표가 외곽 안에 완전히 들어와야 한다. 경계는 포함한다. 적어도 한 줄이 있고 각 줄에 문자가 있어야 한다. 줄의 원문은 해당 문자의 글을 원래 순서로 붙인 값과 같고 모든 문자는 소속 줄과 같은 방향이어야 한다. 수평만 허용하되 표제가 ` — Event flow diagram`, ` — KEY_UPDATE protocol example flow`, ` — KEY_UPDATE protocol change all keys example flow` 중 하나로 끝나는 경우에만 270도와 방향 미상도 수집한다. 해당 도해의 호출자가 말줄임표와 한 글자씩 분리된 기울어진 줄의 실제 위치와 순서를 추가로 대조한다. 두 KEY_UPDATE 표제, Runtime challenge-response와 Measurement retrieval 및 Mutual authentication basic flow의 표제에서는 모든 내부 줄의 원문 조각에 적힌 쪽·방향·영역·문자 ID도 실제 줄과 일치시킨다. 각 문자 ID는 실제 쪽 번호와 일치해야 하고 중복될 수 없다. 현재 쪽 첫 여백 번호는 도해 왼쪽에 있어야 하고 도해와 세로로 겹치는 유일한 번호다. 같은 쪽의 수평 번호이며 숫자마다 대응하는 연속 문자 ID가 있어야 한다.
3. 표 후보마다 모든 셀에 위치가 있고 최소 한 칸이 있어야 한다. 정렬한 사본으로 각 칸의 폭과 높이가 양수이며 표 안에 있는지 살핀다. 뒤따르는 칸의 왼쪽이 현재 오른쪽 이상이면 그 칸부터 가로로 겹치지 않는다. 그전까지 세로로도 겹치는 칸이 있으면 보류한다. 선만 맞닿은 칸은 허용한다.
   - 두 KEY_UPDATE 표제의 작은 격자에서만 [../26-_update_inset/design.md](../26-_update_inset/design.md)의 안팎 테두리 위치가 맞으면 그 안에 포함된 작은 칸을 허용한다. 여섯 칸인 주 격자는 기존의 겹침 배제 규칙을 유지한다. 작은 격자는 최종 도해 판정에서 위치와 칸 수를 다시 확인한다.
4. 외곽·표제·줄·선·표 후보 순서로 [../01-diagram/design.md](../01-diagram/design.md)을 만든다. 문자 하나의 원문이 여러 글자인 합자도 그대로 둔다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| panel-own | 한 도해와 외곽의 다른 문장 | 내부 근거만 반환 | 외부 겹침·글자 원문·방향을 조금씩 바꾸고 입력 불변을 확인한다. |
| panel-cells | 서로 맞닿거나 침범하는 칸, 표 밖의 칸과 중복된 칸 | 경계를 공유하되 면적이 겹치지 않고 표 안에 있는 칸만 허용 | 각 모양과 위치, 크기와 누락을 바꾸고 원문 후보가 변경되지 않았는지 대조한다. |
| panel-event | 일부 문자가 270도 또는 방향 미상인 경우 | 이벤트 흐름과 두 KEY_UPDATE 예제의 정식 표제에서만 확인 대상으로 전달 | 다른 표제, 문자와 줄의 방향 불일치를 바꿔 대조한다. |
| panel-update | 이름표 안의 작은 상자와 같은 모양의 다른 표 | 두 예제의 정확한 중첩 형태에 한해 수집 | 나머지 제목과 일부 면적이 겹치는 일반 표를 함께 대조한다. |
| panel-update-source | 동일한 쪽으로 위장된 다른 문자 ID 또는 도해 안으로 들어간 번호 | 각각 보류 | 문자 쪽 접두어, 중복 ID와 여백 번호의 쪽·위치·개수·방향과 문자 ID를 변경한다. |
