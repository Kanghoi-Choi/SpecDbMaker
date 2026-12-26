# spec_parser.structure.compose._request_labels 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose._request_labels`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: 요청 순서 표의 세 머리글과 전체 원문 순서를 확인한 뒤 첫 열의 문구를 얻는다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출. 제너레이터가 아니다.

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md#범위전제실행-환경)의 Python 3.12 가상환경과 도구 버전을 적용한다.

## 참조 계약

- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)의 `Box` 원문 좌표 네 개로 나타낸 영역
- [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md)의 `Char` PDF에서 직접 읽은 문자와 배치
- [../14-_source_sequence/design.md](../14-_source_sequence/design.md)의 칸 순서와 원문 번호의 연속성 검사

## 사용 조건과 보장

- 사용 전 조건: 원래 격자에서 모든 글자의 칸 경계와 실제 선을 먼저 대조한다.
- 정상 완료 시 보장: 모든 행의 첫 열 원문을 공백 삽입 없이 전달한다.
- 실패 시 보장: 확인할 수 없으면 빈 튜플이다. 예기치 않은 내부 예외는 호출자에게 전달한다.
- 호출자 책임: 첫 열의 요청과 끝 열의 식을 같은 행끼리 확인한다.

## 호출 정의

```python
def _request_labels(
    rows: tuple[tuple[Box, ...], ...], chars: tuple[Char, ...],
) -> tuple[str, ...]:
    ...
```

모듈 함수이므로 암묵적인 수신 객체가 없다. 모든 인자는 선언 순서를 따르며 생략할 수 없다.

## 매개변수

### 필수 매개변수

- `rows`
  - 타입: `tuple[tuple[Box, ...], ...]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 세 조각을 모아 만든 임시 격자의 행과 열 순서
- `chars`
  - 타입: `tuple[Char, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 같은 쪽에서 제외 문자를 뺀 원문 전체

## 반환값

- 정확한 타입: `tuple[str, ...]`
- 모든 행의 첫 열 원문을 공백 삽입 없이 전달한다.
- 확인할 수 없으면 빈 튜플이다.

## 상태·외부 변화

입력과 그 내부 자료를 변경하지 않는다. 파일이나 네트워크에 접근하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md) | `Box` 원문 좌표 네 개로 나타낸 영역 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md) | `Char` PDF에서 직접 읽은 문자와 배치 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../14-_source_sequence/design.md](../14-_source_sequence/design.md) | 칸 순서와 원문 번호의 연속성 검사 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../14-_source_sequence/design.md](../14-_source_sequence/design.md) | 칸 순서와 원문 번호의 연속성 검사 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. 각 칸 안에 중심이 있는 글자를 원문 ID 길이와 사전 순으로 정렬한다. 세 칸이 모두 있고 각 칸에 수평 낱글자가 있어야 한다.
2. 머리행에는 Requests, Implementation requirements, M1/M2=Concatenate (A, B, C)가 이 순서대로 있어야 한다. 글꼴은 Helvetica-Bold이고 7.5포인트다. 각 머리글 안에서는 이웃한 글자의 왼쪽이 증가하고 높이가 같아야 한다. 크기와 위쪽 좌표에는 0.001포인트에 10억분의 1포인트를 더한 오차를 허용한다.
3. [../14-_source_sequence/design.md](../14-_source_sequence/design.md)에 행과 열 순서로 모은 원문을 전달한다. 공백·문장 부호를 포함한 전체 원문이 연속된 경우에만 머리행부터 각 행의 첫 칸 문구를 순서대로 반환한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| request-labels | 머리행과 3열인 요청 순서 표 | 첫 열 원문을 머리부터 그대로 반환 | 세 가지 판의 머리글과 인쇄된 대소문자를 비교한다. |
| request-labels-hold | 머리글 변경, 빈 칸, 원문 번호 공백, 행 순서 변경 | 빈 튜플 | 한 칸과 한 글자를 바꾸어 각각 대조한다. |
