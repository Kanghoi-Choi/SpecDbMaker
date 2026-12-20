# spec_parser.structure.compose._ruled_heading 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose._ruled_heading`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: SPDM 절의 본문·책갈피·목차 단서와 실제 한 줄 제목·여백 번호가 일치하는지 확인한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출. 제너레이터가 아니다.

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md#범위전제실행-환경)의 Python 3.12 가상환경과 도구 버전을 적용한다.

## 참조 계약

- [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md)의 `LayoutPage` 한 페이지의 배치 분석 결과
- [../../../01-types/24-section/design.md](../../../01-types/24-section/design.md)의 `Section` 문서 섹션과 전체 경로
- [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md)의 `Line` 배치 분석의 줄
- [../../../01-types/28-hint/design.md](../../../01-types/28-hint/design.md)의 `Hint` 배치 분석의 제목 단서
- [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md)의 `Fragment` 출력과 연결하는 원문 조각
- [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md)의 `Char` PDF에서 직접 추출한 문자
- [../14-_source_sequence/design.md](../14-_source_sequence/design.md)의 한 페이지 안에서 실제 원문 문자 번호의 연속성을 검사한다.
- [../286-_heading_mark/design.md](../286-_heading_mark/design.md)의 절 제목 왼쪽의 실제 행 번호 위치와 원문 순서를 대조한다.

## 사용 조건과 보장

- 사용 전 조건: 쪽 배치 단서와 절의 소속 및 제목 원문이 있다.
- 정상 완료 시 보장: 세 출처와 인쇄된 한 줄 및 여백 번호가 모두 일치하면 참이다.
- 실패 시 보장: 근거가 하나라도 맞지 않으면 거짓이다. 예상하지 않은 내부 예외는 전달한다.
- 호출자 책임: 입력 계약을 지키고 결과와 입력의 내부 자료를 불변으로 취급한다.

## 호출 정의

```python
def _ruled_heading(page: LayoutPage, section: Section, line: Line) -> bool:
    ...
```

암묵적인 수신 객체와 기본값·가변 인자가 없다. 모든 인자는 위치 또는 이름으로 제공한다.

## 매개변수

### 필수 매개변수

- `page`
  - 타입: `LayoutPage`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 제목이 인쇄된 물리 쪽
- `section`
  - 타입: `Section`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 현재 쪽에서 시작하는 절
- `line`
  - 타입: `Line`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 절 원문 조각에 해당하는 줄

## 반환값

- 정확한 타입: `bool`
- 세 출처와 인쇄된 한 줄 및 여백 번호가 모두 일치하면 참이다.
- 근거가 하나라도 맞지 않으면 거짓이다. 예상하지 않은 내부 예외는 전달한다.

## 상태·외부 변화

입력의 내부 값까지 보존하고 지역 자료만 만든다. 파일·네트워크와 전역 상태에 영향을 주지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md) | `LayoutPage` 한 페이지의 배치 분석 결과 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/24-section/design.md](../../../01-types/24-section/design.md) | `Section` 문서 섹션과 전체 경로 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md) | `Line` 배치 분석의 줄 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/28-hint/design.md](../../../01-types/28-hint/design.md) | `Hint` 배치 분석의 제목 단서 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md) | `Fragment` 출력과 연결하는 원문 조각 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md) | `Char` PDF에서 직접 추출한 문자 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../14-_source_sequence/design.md](../14-_source_sequence/design.md) | 한 페이지 안에서 실제 원문 문자 번호의 연속성을 검사한다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../14-_source_sequence/design.md](../14-_source_sequence/design.md) | 호출 결과와 보류 조건 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../286-_heading_mark/design.md](../286-_heading_mark/design.md) | 절 제목 왼쪽의 실제 행 번호 위치와 원문 순서를 대조한다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../286-_heading_mark/design.md](../286-_heading_mark/design.md) | 제목 시작과 번호의 원문 순서 및 좌표 대조 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. 현재 쪽의 비어 있지 않은 확정 대상 절이다. 번호는 0으로 시작하지 않는 한두 자리 정수 하나 또는 둘을 점으로 잇는다. 같은 줄 또는 같은 번호의 단서가 body·outline·toc 하나씩이고 쪽, 번호, 줄 ID와 제목이 모두 일치한다. 절의 보강 근거도 body를 뺀 순서 그대로 일치한다.
2. 제목 원문 조각은 줄의 수평 content 하나이며 캡션이 아니다. 굵은 글자이고 번호 한 단계면 18pt, 두 단계면 13.5pt다. 표시 문자열은 번호와 제목 사이에 공백 한 칸이 있고 원문에는 그 공백이 없을 수도 있다. 모든 글자와 ID가 순서대로 대응한다.
3. 좌우 좌표는 왼쪽 72.75~75.75pt, 오른쪽 539.25pt 미만이며 높이는 글자 크기부터 그보다 0.65pt 큰 값까지다. 크기·높이·왼쪽의 허용차는 0.01pt와 1e-9pt의 합이다.
4. 각 글자는 한 문자이고 수평이며 같은 크기다. 첫 글자가 Helvetica-Bold이면 같은 서체만, SegoeUI-Bold이면 TimesNewRomanPS-BoldMT와 Arial-BoldMT도 허용한다. 마지막으로 옆의 행 번호를 확인한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| _ruled_heading-01 확정 | 실제 인쇄 문구와 세 단서에 같은 번호와 제목이 있다. | 참이다. | 16판 서체와 제목 번호 및 원문 공백을 비교한다. |
| _ruled_heading-02 보류 | 제목 분할·근거 누락·목차 충돌·여백 불일치 | 거짓이다. | 세 단서 중 하나와 줄 또는 소속을 바꾼다. |
