# spec_parser.structure.compose._margin_notes 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose._margin_notes`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: NVMe 편집 메모의 여백 테두리와 모든 메모의 선·문자·잘림을 확인해 그림에서 분리할 근거를 구한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출. 제너레이터가 아니다.

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md#범위전제실행-환경)의 Python 3.12 가상환경과 도구 버전을 적용한다.

## 참조 계약

- [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md)의 `LayoutPage` 한 페이지의 배치 분석 결과
- [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md)의 `Line` 배치 분석의 줄
- [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md)의 `Char` PDF에서 직접 추출한 문자
- [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md)의 `Edge` 선·도형의 선 조각
- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)의 `Box` 가시 페이지 위치의 네 좌표
- [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md)의 `Fragment` 출력과 연결하는 원문 조각
- [../../../01-types/07-imagebox/design.md](../../../01-types/07-imagebox/design.md)의 `ImageBox` 픽셀을 담지 않는 이미지 위치
- [../../../01-types/08-tablecandidate/design.md](../../../01-types/08-tablecandidate/design.md)의 `TableCandidate` 해석 전의 표·셀 후보
- [../../../01-types/28-hint/design.md](../../../01-types/28-hint/design.md)의 `Hint` 배치 분석의 제목 단서
- [../../../01-types/04-issue/design.md](../../../01-types/04-issue/design.md)의 `Issue` 확인이 필요한 항목
- [../313-_note_outline/design.md](../313-_note_outline/design.md)의 NVMe의 오른쪽 여백에 잘린 편집 메모의 글자와 둥근 모서리를 포함한 테두리를 대조한다.
- [../314-_note_pointer/design.md](../314-_note_pointer/design.md)의 여백 메모의 사선과 본문 쪽 수평선을 인쇄된 접점으로 확인한다.
- [../315-_note_clipping/design.md](../315-_note_clipping/design.md)의 잘림 지적의 위치와 원본 외곽을 편집 메모 끝 글자의 실제 위치와 대조한다.
- [../317-_note_tip/design.md](../317-_note_tip/design.md)의 편집 메모의 본문 쪽 화살촉 세 획이 같은 순번의 수평선 시작점에 맞는지 확인한다.

## 사용 조건과 보장

- 사용 전 조건: NVMe Base의 여백 메모를 검토하며 원문 획 순서가 유지된다.
- 정상 완료 시 보장: 메모 전체가 명백하면 원문 획 위치 번호의 집합과 각 줄 ID에 대응하는 근거 외곽 튜플의 사전이다.
- 실패 시 보장: 보류하면 빈 집합과 빈 사전이다. 예상하지 않은 내부 예외는 전달한다.
- 호출자 책임: 입력 계약을 지키고 결과와 입력의 내부 자료를 불변으로 취급한다.

## 호출 정의

```python
def _margin_notes(
    page: LayoutPage, issues: tuple[Issue, ...], excluded: set[str],
) -> tuple[set[int], dict[str, tuple[Box, ...]]]:
    ...
```

암묵적인 수신 객체와 기본값·가변 인자가 없다. 모든 인자는 위치 또는 이름으로 제공한다.

## 매개변수

### 필수 매개변수

- `page`
  - 타입: `LayoutPage`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 정상적인 표 추출과 쪽 전체 배치
- `issues`
  - 타입: `tuple[Issue, ...]`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 배치 원문과 함께 받은 지적
- `excluded`
  - 타입: `set[str]`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 제목·여백 등으로 분리된 모든 문자 ID

## 반환값

- 정확한 타입: `tuple[set[int], dict[str, tuple[Box, ...]]]`
- 메모 전체가 명백하면 원문 획 위치 번호의 집합과 각 줄 ID에 대응하는 근거 외곽 튜플의 사전이다.
- 보류하면 빈 집합과 빈 사전이다. 예상하지 않은 내부 예외는 전달한다.

## 상태·외부 변화

입력의 내부 값까지 보존하고 지역 자료만 만든다. 파일·네트워크와 전역 상태에 영향을 주지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md) | `LayoutPage` 한 페이지의 배치 분석 결과 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md) | `Line` 배치 분석의 줄 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md) | `Char` PDF에서 직접 추출한 문자 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md) | `Edge` 선·도형의 선 조각 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md) | `Box` 가시 페이지 위치의 네 좌표 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md) | `Fragment` 출력과 연결하는 원문 조각 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/07-imagebox/design.md](../../../01-types/07-imagebox/design.md) | `ImageBox` 픽셀을 담지 않는 이미지 위치 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/08-tablecandidate/design.md](../../../01-types/08-tablecandidate/design.md) | `TableCandidate` 해석 전의 표·셀 후보 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/28-hint/design.md](../../../01-types/28-hint/design.md) | `Hint` 배치 분석의 제목 단서 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/04-issue/design.md](../../../01-types/04-issue/design.md) | `Issue` 확인이 필요한 항목 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../313-_note_outline/design.md](../313-_note_outline/design.md) | NVMe의 오른쪽 여백에 잘린 편집 메모의 글자와 둥근 모서리를 포함한 테두리를 대조한다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../313-_note_outline/design.md](../313-_note_outline/design.md) | 단일 메모 외곽과 텍스트의 일치·보류 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../314-_note_pointer/design.md](../314-_note_pointer/design.md) | 여백 메모의 사선과 본문 쪽 수평선을 인쇄된 접점으로 확인한다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../314-_note_pointer/design.md](../314-_note_pointer/design.md) | 원문 순서의 사선·수평선 대응 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../315-_note_clipping/design.md](../315-_note_clipping/design.md) | 잘림 지적의 위치와 원본 외곽을 편집 메모 끝 글자의 실제 위치와 대조한다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../315-_note_clipping/design.md](../315-_note_clipping/design.md) | 글자 외곽과 실제 잘림 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../317-_note_tip/design.md](../317-_note_tip/design.md) | 편집 메모의 본문 쪽 화살촉 세 획이 같은 순번의 수평선 시작점에 맞는지 확인한다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../317-_note_tip/design.md](../317-_note_tip/design.md) | 수평선 시작점·화살촉의 대조와 보류 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. 정상 612×792pt에서 오른쪽 끝이 550pt를 넘는 줄을 위부터 모은다. 다른 표·이미지가 이 경계를 넘지 않고, 해당 줄은 중복되거나 제목에 쓰이지 않아야 한다. 원문 처음에 줄마다 두 획씩 있고 바로 이어지는 두 획은 가로 549.1pt부터 612pt까지의 쪽 상단과 가로 549.1pt의 전면 세로선이다. 같은 외곽의 전면 세로선이 반복되면 보류한다.
2. 그 뒤 오른쪽 끝이 550pt를 넘는 획은 각 메모당 다섯이다. 549.5pt 초과 550pt 이하 또는 544.66pt 부근(오차 0.01pt와 반올림 1e-9pt)에 끝나는 다른 획이 없다. 메모 글자는 중복되거나 본문·제외 ID와 겹치지 않는다. 실제 표가 여백선에 닿아도 그 표의 오른쪽 경계 획은 메모로 취급하지 않는다.
3. 각 줄에 원문 순서의 연속 다섯 획을 대조하고 메모 외곽이 위아래로 겹치지 않아야 한다. 각 끝 문자의 잘림과 같은 순번의 사선·수평선을 확인한다. 테두리 바로 앞의 연속 세 획을 같은 순번 수평선에 대조해 화살촉도 확인한다. 한 곳이라도 다르면 전체를 보류한다.
4. 처음 두 획씩과 여백 경계 두 획, 화살촉과 메모 테두리 획들만 선택한다. 선택한 각 외곽의 획은 전체 원문에 한 번만 있어야 한다. 각 줄에 메모 상자·연결선·화살촉·공유 여백의 원래 영역을 그 순서로 대응한다. 원문 선과 글자를 수정하지 않는다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| _margin_notes-01 정상 | 한 개 또는 여러 메모를 가진 원문 | 해당 위치의 획 번호와 줄별 외곽 네 개다. | 2.4 9쪽 13개, 특히 305쪽의 수평선 겹침과 641쪽의 오른쪽 표 변을 비교한다. |
| _margin_notes-02 보류 | 제목·다른 문자 겹침·잘림 지적 누락·순서 불일치·전면 세로선·화살촉 등 같은 외곽 중복·추가 획 | 빈 결과다. | 메모 중 하나만 바꾼 쪽과 실제 다른 판본을 대조한다. |
