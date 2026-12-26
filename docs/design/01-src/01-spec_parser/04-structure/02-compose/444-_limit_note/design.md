# spec_parser.structure.compose._limit_note 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose._limit_note`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: 전력 제한 해제 예시의 최대 전력 머리에 붙은 번호를 실제 작은 공백 다음으로 복원한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출. 제너레이터가 아니다.

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md#범위전제실행-환경)의 Python 3.12 가상환경과 도구 버전을 적용한다.

## 참조 계약

- [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md)의 `Line` 원문 문자와 줄의 배치
- [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md)의 `Char` PDF에서 직접 읽은 문자와 배치
- [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md)의 `Fragment` 원문 조각과 문자 ID
- [../../../01-types/57-textrun/design.md](../../../01-types/57-textrun/design.md)의 `TextRun` 줄 연결 결과
- [../14-_source_sequence/design.md](../14-_source_sequence/design.md)의 같은 쪽의 연속된 문자 번호
- [../110-_header_text/design.md](../110-_header_text/design.md)의 정확한 문자 위치의 위첨자와 매핑 복원

## 사용 조건과 보장

- 사용 전 조건: 모든 원문 자료는 한 문서에서 읽은 가시 좌표와 식별자를 유지한다.
- 정상 완료 시 보장: 네 줄에서 원문 공백과 위첨자 순서를 복원한 텍스트 및 대응을 반환한다.
- 실패 시 보장: 머리글과 위첨자 근거가 다르면 None이다. 예기치 않은 내부 예외는 호출자에게 전달한다.
- 호출자 책임: 전체 격자와 사례를 확인한 뒤 세 번째 예시의 최대 전력 칸에만 적용한다. 보류 시 표 전체를 기존 후보로 유지한다.

## 호출 정의

```python
def _limit_note(lines: tuple[Line, ...]) -> TextRun | None:
    ...
```

모듈 함수이므로 암묵적인 수신 객체가 없다. 모든 인자는 선언 순서를 따르며 생략할 수 없다.

## 매개변수

### 필수 매개변수

- `lines`
  - 타입: `tuple[Line, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 해제 예시의 최대 전력 머리 한 칸에서 조립한 원래 줄들

## 반환값

- 정확한 타입: `TextRun | None`
- 네 줄에서 원문 공백과 위첨자 순서를 복원한 텍스트 및 대응을 반환한다.
- 머리글과 위첨자 근거가 다르면 None이다.

## 상태·외부 변화

입력과 그 내부 자료를 변경하지 않는다. 파일이나 네트워크에 접근하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md) | `Line` 원문 문자와 줄의 배치 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md) | `Char` PDF에서 직접 읽은 문자와 배치 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md) | `Fragment` 원문 조각과 문자 ID | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/57-textrun/design.md](../../../01-types/57-textrun/design.md) | `TextRun` 줄 연결 결과 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../14-_source_sequence/design.md](../14-_source_sequence/design.md) | 같은 쪽의 연속된 문자 번호 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../14-_source_sequence/design.md](../14-_source_sequence/design.md) | 같은 쪽의 연속된 문자 번호 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../110-_header_text/design.md](../110-_header_text/design.md) | 정확한 문자 위치의 위첨자와 매핑 복원 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../110-_header_text/design.md](../110-_header_text/design.md) | 정확한 문자 위치의 위첨자와 매핑 복원 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. 굵은 Arial로 인쇄한 Maximum, Power와 따로 빠진 숫자 1, 두 공백이 뒤에 있는 (MP) 순서의 네 줄만 대조한다. 회전 없는 현재 쪽의 원문과 조각·번호 및 수평 방향이 같아야 한다.
2. 첫째·둘째 줄, 약어와 첫 공백, 번호, 끝 공백 순으로 이었을 때 [../14-_source_sequence/design.md](../14-_source_sequence/design.md)의 번호가 연속이어야 한다. 두 공백은 각각 6과 9포인트이고 다른 글자는 모두 9포인트이다.
3. 닫는 괄호와 비교하면 끝 공백은 같은 높이, 작은 공백은 0.63포인트 위에 있다. 크기와 이 두 높이 차이의 오차는 0.01포인트로 둔다. 숫자는 4.95~5.05포인트 위에 있다. 괄호부터 끝 공백까지 이웃 간격의 절댓값은 0.1포인트 이하다. 범위에 산술 오차 10억분의 1포인트를 반영한다.
4. [../110-_header_text/design.md](../110-_header_text/design.md)에 원문 세 줄과 약어 줄, 앞에서 다섯 글자를 지난 위치 및 번호를 전달해 공백과 번호의 인용을 유지한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| limit-note | 해제 예시의 MP와 작은 공백 및 위첨자 1 | 공백 두 개 사이에 1이 원문 위치로 이어진다. | 번호 순서·작은 공백 위치·크기·간격이 달라지면 보류하고 실제 텍스트와 매핑을 대조한다. |
