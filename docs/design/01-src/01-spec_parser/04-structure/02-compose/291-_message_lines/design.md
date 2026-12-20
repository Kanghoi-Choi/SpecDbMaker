# spec_parser.structure.compose._message_lines 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose._message_lines`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: 두 줄 SPDM 메시지 제목의 실제 서체·간격·원문 순서 및 간섭을 대조한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출. 제너레이터가 아니다.

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md#범위전제실행-환경)의 Python 3.12 가상환경과 도구 버전을 적용한다.

## 참조 계약

- [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md)의 `LayoutPage` 한 페이지의 배치 분석 결과
- [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md)의 `Line` 배치 분석의 줄
- [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md)의 `Fragment` 출력과 연결하는 원문 조각
- [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md)의 `Char` PDF에서 직접 추출한 문자
- [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md)의 `Edge` 선·도형의 선 조각
- [../../../01-types/07-imagebox/design.md](../../../01-types/07-imagebox/design.md)의 `ImageBox` 픽셀을 담지 않는 이미지 위치
- [../../../01-types/08-tablecandidate/design.md](../../../01-types/08-tablecandidate/design.md)의 `TableCandidate` 해석 전의 표·셀 후보
- [../../../01-types/17-excluded/design.md](../../../01-types/17-excluded/design.md)의 `Excluded` 본문 제외의 원문 근거
- [../14-_source_sequence/design.md](../14-_source_sequence/design.md)의 한 페이지 안에서 실제 원문 문자 번호의 연속성을 검사한다.
- [../286-_heading_mark/design.md](../286-_heading_mark/design.md)의 절 제목 왼쪽의 실제 행 번호 위치와 원문 순서를 대조한다.

## 사용 조건과 보장

- 사용 전 조건: 두 줄의 표시 문자열이 한 메시지 제목이며 책갈피로 확인됐다.
- 정상 완료 시 보장: 원문의 글자 순서대로 이어진 수평 절 제목 조각 하나를 반환한다.
- 실패 시 보장: 조건이 맞지 않으면 None이다. 예상하지 않은 내부 예외는 전달한다.
- 호출자 책임: 입력 계약을 지키고 결과와 입력의 내부 자료를 불변으로 취급한다.

## 호출 정의

```python
def _message_lines(page: LayoutPage, first: Line, last: Line, number: str) -> Fragment | None:
    ...
```

암묵적인 수신 객체와 기본값·가변 인자가 없다. 모든 인자는 위치 또는 이름으로 제공한다.

## 매개변수

### 필수 매개변수

- `page`
  - 타입: `LayoutPage`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 제목의 쪽
- `first`
  - 타입: `Line`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 절 번호를 포함한 첫 줄
- `last`
  - 타입: `Line`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 남은 절 제목 줄
- `number`
  - 타입: `str`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 두 단계 절 번호

## 반환값

- 정확한 타입: `Fragment | None`
- 원문의 글자 순서대로 이어진 수평 절 제목 조각 하나를 반환한다.
- 조건이 맞지 않으면 None이다. 예상하지 않은 내부 예외는 전달한다.

## 상태·외부 변화

입력의 내부 값까지 보존하고 지역 자료만 만든다. 파일·네트워크와 전역 상태에 영향을 주지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md) | `LayoutPage` 한 페이지의 배치 분석 결과 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md) | `Line` 배치 분석의 줄 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md) | `Fragment` 출력과 연결하는 원문 조각 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md) | `Char` PDF에서 직접 추출한 문자 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md) | `Edge` 선·도형의 선 조각 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/07-imagebox/design.md](../../../01-types/07-imagebox/design.md) | `ImageBox` 픽셀을 담지 않는 이미지 위치 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/08-tablecandidate/design.md](../../../01-types/08-tablecandidate/design.md) | `TableCandidate` 해석 전의 표·셀 후보 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/17-excluded/design.md](../../../01-types/17-excluded/design.md) | `Excluded` 본문 제외의 원문 근거 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../14-_source_sequence/design.md](../14-_source_sequence/design.md) | 한 페이지 안에서 실제 원문 문자 번호의 연속성을 검사한다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../14-_source_sequence/design.md](../14-_source_sequence/design.md) | 호출 결과와 보류 조건 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../286-_heading_mark/design.md](../286-_heading_mark/design.md) | 절 제목 왼쪽의 실제 행 번호 위치와 원문 순서를 대조한다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../286-_heading_mark/design.md](../286-_heading_mark/design.md) | 호출 결과와 보류 조건 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. 두 줄은 서로 다른 실제 줄이고 앞쪽은 캡션이 아니다. 첫 줄의 x=72.75pt, 같은 왼쪽과 오른쪽 539.25pt 미만, 위아래 간격 3.375pt를 확인한다. 첫 줄의 원문에는 번호 뒤의 공백 하나가 없을 수 있다. 마지막 줄의 원문은 표시 문자열과 같다. 허용차는 0.01pt와 1e-9pt의 합이다.
2. 원문 순번이 두 줄에 걸쳐 이어지며 첫 줄 옆 여백 번호와 위치가 일치한다. 줄과 조각의 영역은 같고 각 줄의 높이는 13.5pt이며 두 줄 모두 13.5pt 수평 굵은 Helvetica-Bold 또는 SegoeUI-Bold 한 종류로 인쇄된다. 각 줄에 적힌 실제 단일 문자들과 원문 ID를 모두 확인한다.
3. 제목 첫 줄 위부터 둘째 줄 아래까지 x=72.75~539.25pt의 가로 범위에 다른 비공백 줄이나 비공백 제외 근거, 그림·표·선이 닿으면 보류한다. 두 줄의 합집합 외곽을 사용하고 조각의 원문에는 공백을 새로 넣지 않는다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| _message_lines-01 연결 | 줄이 바뀐 요청·응답 제목과 원래 여백 번호 | 양쪽의 실제 원문을 반환한다. | 양쪽 서체에서 줄 마지막과 다음 첫 글자 순서를 대조한다. |
| _message_lines-02 중단 | 중간에 낀 문자·표·그림·방향 오류·서체나 크기 변화 | None이다. | 겹침과 글자 순서·줄 간격을 바꾼다. |
