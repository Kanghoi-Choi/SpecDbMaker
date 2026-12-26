# spec_parser.structure.compose._ready_text 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose._ready_text`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: 응답 준비 흐름과 요청 표의 이름·참조 문구에서 원문과 표시 순서가 확인된 코드 글자를 찾는다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출. 제너레이터가 아니다.

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md#범위전제실행-환경)의 Python 3.12 가상환경과 도구 버전을 적용한다.

## 참조 계약

- [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md)의 `Line` 원문 문자와 줄의 배치
- [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md)의 `Char` PDF에서 직접 읽은 문자와 배치
- [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md)의 `Fragment` 원문 조각과 문자 ID
- [../../../01-types/18-textmap/design.md](../../../01-types/18-textmap/design.md)의 행 표시와 삽입 공백의 문자 매핑
- [../14-_source_sequence/design.md](../14-_source_sequence/design.md)의 원문 번호 순서와 연속성 확인

## 사용 조건과 보장

- 사용 전 조건: 모든 원문 자료는 한 문서에서 읽은 가시 좌표와 식별자를 유지한다.
- 정상 완료 시 보장: 표시 순서대로 원래 코드 문자 묶음을 반환한다.
- 실패 시 보장: 맞지 않는 경우에는 빈 튜플이다. 예기치 않은 내부 예외는 호출자에게 전달한다.
- 호출자 책임: 원문 배경의 여덟 획과 해당 줄의 여백 번호 및 영역을 확인한다.

## 호출 정의

```python
def _ready_text(line: Line) -> tuple[tuple[Char, ...], ...]:
    ...
```

모듈 함수이므로 암묵적인 수신 객체가 없다. 모든 인자는 선언 순서를 따르며 생략할 수 없다.

## 매개변수

### 필수 매개변수

- `line`
  - 타입: `Line`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 실제 줄과 표시 문자 및 배정된 번호를 가진 표제 또는 참조문 후보

## 반환값

- 정확한 타입: `tuple[tuple[Char, ...], ...]`
- 표시 순서대로 원래 코드 문자 묶음을 반환한다.
- 맞지 않는 경우에는 빈 튜플이다.

## 상태·외부 변화

입력과 그 내부 자료를 변경하지 않는다. 파일이나 네트워크에 접근하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md) | `Line` 원문 문자와 줄의 배치 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md) | `Char` PDF에서 직접 읽은 문자와 배치 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md) | `Fragment` 원문 조각과 문자 ID | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/18-textmap/design.md](../../../01-types/18-textmap/design.md) | 행 표시와 삽입 공백의 문자 매핑 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../14-_source_sequence/design.md](../14-_source_sequence/design.md) | 원문 번호 순서와 연속성 확인 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../14-_source_sequence/design.md](../14-_source_sequence/design.md) | 원문 번호 순서와 연속성 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. 수평 9포인트 캡션 후보의 표시와 원문 조각에서 영역·방향·문자 ID가 같아야 한다. 글자가 [../14-_source_sequence/design.md](../14-_source_sequence/design.md)에서 이어져야 한다. 문구는 Figure 또는 Table에 공백, 1~4자리 양의 십진수와 공백·긴 대시·공백으로 시작한다.
2. 그림은 RESPOND_IF_READY와 flow leading to completion, 표는 같은 코드와 request message format을 사용한다. 굵은 줄은 이 제목까지다. 일반 줄이면 shows the, 같은 코드 및 그림의 경우 `flow:`, 표의 경우 마침표가 붙은 request message format을 더한다.
3. 표시 줄은 문구 사이에만 공백 하나씩을 삽입하고 원래 조각과 개별 문자에는 해당 공백이 없어야 한다. 삽입 매핑의 범위와 순서를 모두 대조한다. 원래 용도가 본문인 한 조각에서 한 글자마다 text 매핑 한 개가 있고 원래 글자에만 조각 번호 0과 해당 한 글자의 순서 범위가 있어야 한다.
4. 일반 문구는 ArialMT, 코드는 Consolas이며 굵은 줄에서는 각각 Arial-BoldMT와 Consolas-Bold다. 일반 글자 크기는 9포인트, 코드는 7.65포인트이며 오차는 0.001포인트와 수치 오차 10억분의 1포인트까지다. 각 글자가 낱글자이며 문구 사이의 가로 간격은 2.25포인트 초과 6포인트 미만이다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| ready-text | 그림·표의 굵은 제목과 두 코드를 포함한 소개 문장 | 제목은 한 묶음, 소개 문장은 두 묶음 | 참조 번호와 인쇄 표제 번호를 각각 보존하고 명칭·마침 기호·삽입 공백의 위치와 개수를 대조한다. |
| ready-text-hold | 다른 서체·실제 공백·위치 이동·끊긴 원문 | 빈 튜플 | 번호·원문 글자·굵기·기호·각 문구의 위치를 하나씩 변경한다. |
| ready-mapping | 첫 글자 매핑 누락, 잘못된 원문 범위와 삽입 공백 | 빈 튜플 | 표시·원문 내용은 유지하고 매핑 필드와 순서만 바꿔 확인한다. |
