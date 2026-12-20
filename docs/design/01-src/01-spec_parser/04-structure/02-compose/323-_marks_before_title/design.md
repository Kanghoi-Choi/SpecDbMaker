# spec_parser.structure.compose._marks_before_title 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose._marks_before_title`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: 인쇄된 그림 표제 바로 앞줄의 변경 표시와 제목까지의 원문 순서를 확인한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출. 제너레이터가 아니다.

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md#범위전제실행-환경)의 Python 3.12 가상환경과 도구 버전을 적용한다.

## 참조 계약

- [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md)의 `Line` 배치 분석의 줄
- [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md)의 `Char` PDF에서 직접 추출한 문자
- [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md)의 `Edge` 선·도형의 선 조각
- [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md)의 `Fragment` 출력과 연결하는 원문 조각
- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)의 `Box` 가시 페이지 위치의 네 좌표
- [../14-_source_sequence/design.md](../14-_source_sequence/design.md)의 앞줄의 마지막 공백부터 표제 끝까지의 문자 순번을 확인한다.
- [../251-_revision_marks/design.md](../251-_revision_marks/design.md)의 한 줄의 변경 표시 두 구간을 본문 글자와 대조한다.

## 사용 조건과 보장

- 사용 전 조건: 제목 후보가 하나뿐인 도형을 대상으로 한다. 실제 캡션의 연결과 소속은 호출자가 확인한다.
- 정상 완료 시 보장: 직전 본문과 대응하는 밑줄과 취소선 외곽 및 각 구간의 원문 ID를 순서대로 반환한다.
- 실패 시 보장: 연결이 불확실하면 빈 튜플을 반환한다. 예상하지 못한 내부 예외는 전달한다.
- 호출자 책임: 입력 계약을 지키고 결과와 입력의 내부 자료를 불변으로 취급한다.

## 호출 정의

```python
def _marks_before_title(
    lines: tuple[Line, ...], title: tuple[Line, ...], edges: tuple[Edge, ...], excluded_ids: set[str],
) -> tuple[tuple[Box, set[str]], ...]:
    ...
```

암묵적인 수신 객체와 기본값·가변 인자가 없다. 모든 인자는 위치 또는 이름으로 제공한다.

## 매개변수

### 필수 매개변수

- `lines`
  - 타입: `tuple[Line, ...]`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 같은 쪽에서 위치순으로 정리한 본래 줄들
- `title`
  - 타입: `tuple[Line, ...]`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 가까운 번호 그림의 한두 줄짜리 인쇄 표제
- `edges`
  - 타입: `tuple[Edge, ...]`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 분리한 한 도형의 모든 획
- `excluded_ids`
  - 타입: `set[str]`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 절 제목 등 본문에서 제외한 원문 ID

## 반환값

- 정확한 타입: `tuple[tuple[Box, set[str]], ...]`
- 직전 본문과 대응하는 밑줄과 취소선 외곽 및 각 구간의 원문 ID를 순서대로 반환한다.
- 연결이 불확실하면 빈 튜플을 반환한다. 예상하지 못한 내부 예외는 전달한다.

## 상태·외부 변화

입력의 내부 값까지 보존하고 지역 자료만 만든다. 파일·네트워크와 전역 상태에 영향을 주지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md) | `Line` 배치 분석의 줄 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md) | `Char` PDF에서 직접 추출한 문자 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md) | `Edge` 선·도형의 선 조각 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md) | `Fragment` 출력과 연결하는 원문 조각 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md) | `Box` 가시 페이지 위치의 네 좌표 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../14-_source_sequence/design.md](../14-_source_sequence/design.md) | 앞줄의 마지막 공백부터 표제 끝까지의 문자 순번을 확인한다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../14-_source_sequence/design.md](../14-_source_sequence/design.md) | 호출 결과와 보류 조건 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../251-_revision_marks/design.md](../251-_revision_marks/design.md) | 한 줄의 변경 표시 두 구간을 본문 글자와 대조한다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../251-_revision_marks/design.md](../251-_revision_marks/design.md) | 호출 결과와 보류 조건 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. 제목은 위치순으로 연속한 한두 줄이고 바로 앞에 같은 쪽의 문장이 있어야 한다. 제목은 Figure, 한 칸, 0으로 시작하지 않는 십진수 1~5자리, 쌍점, 한 칸 이상과 비공백으로 시작한다.
2. 각 제목 줄은 수평 0도이며 굵은 캡션으로 원문과 문자 및 순서가 동일하고 제외한 문자가 없다. 글꼴은 Arial-BoldMT 9 또는 9.96pt이고 첫 줄 크기는 9.96pt다. 크기 오차 0.01pt와 반올림 여유 1e-9pt를 적용한다.
3. 앞줄은 수평 조각이며 마지막 문자가 ASCII 공백이다. 마지막 공백 아래와 줄 아래의 차이는 글머리 기호를 고려해 0.06pt 이내다. 공백 아래에서 제목 위까지 간격은 반올림 여유를 두고 13.4~13.6pt다. 마지막 공백부터 표제 끝까지 _source_sequence로 확인한다.
4. 도형의 모든 획, 원래 줄과 제외 ID로 _revision_marks를 호출한다. 확인한 두 표시 모두 앞줄에 속해야 한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| _marks_before_title-01 label-prior | 한 줄에 반복한 그림 참조와 다음 한두 줄의 실제 제목 | 앞줄의 두 구간을 반환한다. | 본문 반복과 표제 번호가 같거나 다른 예를 대조한다. |
| _marks_before_title-02 label-hold | 비연속 순번, 굵기·높이·끝 공백·회전·간격·제외 문자 변화 | 빈 결과 | 모서리 손실·글자 차이·경계 바로 안팎을 확인한다. |
