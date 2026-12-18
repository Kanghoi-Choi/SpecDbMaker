# _article_clause 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.layout._article_clause`
- 구현 위치: [../../../../../../../src/spec_parser/structure/layout.py](../../../../../../../src/spec_parser/structure/layout.py)
- 동작: 크기만으로 제목처럼 보이는 영문 요청자·응답자 문장과 용어 정의를 식별한다.
- 호출 형태: 모듈 내부 일반 함수
- 실행 형태: 동기 일반 호출

## 범위·전제·실행 환경

[../design.md](../design.md)의 Python 3.12 가상환경을 사용한다.

## 참조 계약

- [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md)의 표식·크기·굵기·방향·영역 계약을 따른다.
- [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md)의 문자와 좌표 계약을 따른다.
- [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md)의 원문 쪽과 문자 순서 계약을 따른다.

## 사용 조건과 보장

- 사용 전 조건: 제목 판정에 쓸 원문·줄·글꼴을 확보했다.
- 정상 완료 시 보장: 관사와 주체 및 서술부가 보통체 원문에 함께 있을 때만 참이다.
- 실패 시 보장: 입력을 수정하지 않는다. 계약 위반 등 예기치 않은 예외는 호출자에게 전달한다.
- 호출자 책임: 목차와 북마크의 근거를 별도로 보호하고 자동으로 정한 본문 제목에만 적용한다.

## 호출 정의

```python
def _article_clause(line: Line, page_size: float) -> bool:
    ...
```

## 매개변수

### 필수 매개변수

- `line`
  - 타입: `Line`
  - 전달 방식: 위치 또는 이름
  - 의미: 절 제목 후보인 수평 줄
  - 제약: 제목 정규식에서 번호 A를 읽은 줄이다.
- `page_size`
  - 타입: `float`
  - 전달 방식: 위치 또는 이름
  - 의미: 쪽 전체의 수평 글자 크기 중앙값
  - 제약: 양수이며 수평 문자가 있어야 한다.

## 반환값

문장으로 식별했는지를 나타내는 `bool`이다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md) | 표식·크기·굵기·방향·영역 | 계약·선언 | 구현 착수 전 |
| [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md) | 문자와 좌표 | 계약·선언 | 구현 착수 전 |
| [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md) | 원문 쪽과 문자 순서 | 계약·선언 | 구현 착수 전 |

## 상세 동작

1. 수평 보통체여야 하며 크기가 해당 쪽 수평 문자 크기 중앙값의 1.25배를 넘지 않아야 한다.
2. 원문 맨 앞에서 A, Requester 또는 Responder, shall·should·may·can·must·will·intending to 중 하나와 바로 다음 단어의 영문 소문자 첫 글자를 검사한다. 사이 공백은 각각 한 칸이며 대소문자를 구분한다. 표시 문자열도 그 부분이 동일해야 한다. 같은 방식으로 A 뒤의 `measurement manifest refers to a data structure that` 또는 `large SPDM message is an SPDM message whose size is`와 한 칸 뒤의 소문자도 검사한다. 이 범위 뒤의 코드 서체나 표시 공백은 문장 첫 부분의 증거에 넣지 않는다.
3. 해당 부분의 각 문자가 한 글자씩 같은 순서로 있고 방향이 0도이며 굵은 글꼴 없이 동일한 서체여야 한다. 문자별 크기와 줄 크기 차이는 0.01포인트 이내로 한정하고 10⁻⁹포인트의 실수 표현 오차만 허용한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| article-sentence | 크기만 두드러진 요청자·응답자 문장과 뒤에 코드가 붙는 줄 | 원래 관사와 서술부가 모두 일치하면 참이다. | SPDM에서 해당 원문과 글꼴을 대조한다. |
| article-title | Annex·Appendix·점과 괄호·하위 번호·실제 제목 서체·탭과 합성 공백·크기 차이 | 관사로 단정하지 않는다. | 서술부 뒤까지 위치별로 서체·크기와 원문 공백을 바꾸어 대조한다. |
| article-definition | 표 아래 측정 명세와 큰 메시지의 정의, 서술부 누락·서체 변경 | 정의 첫 문구가 보통체 원문에 있으면 참이다. | SPDM 4판의 6곳과 진짜 제목·단어 사이의 탭·합성 공백을 비교한다. |
