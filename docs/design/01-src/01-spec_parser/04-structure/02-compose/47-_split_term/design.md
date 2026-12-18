# _split_term 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose._split_term`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: 두 쪽에 갈린 약어와 대문자 명사가 같은 문단에서 반복되는 규격 용어인지 확인한다.
- 호출 형태: 모듈 내부 일반 함수
- 실행 형태: 동기 일반 호출

## 범위·전제·실행 환경

[../design.md](../design.md)의 Python 3.12 가상환경을 사용한다.

## 참조 계약

- [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md)의 표식·크기·굵기·방향·영역 계약을 따른다.
- [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md)의 문자와 좌표 계약을 따른다.
- [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md)의 원문 쪽과 문자 순서 계약을 따른다.
- [../154-_paragraph_pair/design.md](../154-_paragraph_pair/design.md)의 쪽 경계 본문 비교 계약을 따른다.

## 사용 조건과 보장

- 사용 전 조건: 두 문단은 같은 확정 섹션의 보통 본문이고 앞 문장이 종결되지 않았다.
- 정상 완료 시 보장: 두 쪽 경계에서 나뉜 표현과 같은 문단에 있는 온전한 표현이 대응할 때만 참이다.
- 실패 시 보장: 입력을 수정하지 않는다. 계약 위반 등 예기치 않은 예외는 호출자에게 전달한다.
- 호출자 책임: 문단 경계에서 소속·방향·높이·배경·실제 단 분리와 지적을 확인하고 본문과 조각을 연결한다.

## 호출 정의

```python
def _split_term(left: tuple[Line, ...], right: tuple[Line, ...], width: float) -> bool:
    ...
```

## 매개변수

### 필수 매개변수

- `left`
  - 타입: `tuple[Line, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미: 앞 문단의 줄들
  - 제약: 첫 쪽의 순서대로 정렬한 줄이다.
- `right`
  - 타입: `tuple[Line, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미: 뒤 문단의 줄들
  - 제약: 다음 쪽의 순서대로 정렬한 줄이다.
- `width`
  - 타입: `float`
  - 전달 방식: 위치 또는 이름
  - 의미: 앞쪽의 너비
  - 제약: PDF 포인트 단위의 양수다.

## 반환값

두 문단 사이의 용어가 이어질 때 참인 `bool`이다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md) | 표식·크기·굵기·방향·영역 | 계약·선언 | 구현 착수 전 |
| [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md) | 문자와 좌표 | 계약·선언 | 구현 착수 전 |
| [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md) | 원문 쪽과 문자 순서 | 계약·선언 | 구현 착수 전 |
| [../154-_paragraph_pair/design.md](../154-_paragraph_pair/design.md) | 문단의 줄·서체 대조 및 공백 정리 | 계약·선언 | 호출부 작성 전 |
| [../154-_paragraph_pair/design.md](../154-_paragraph_pair/design.md) | 문단의 줄·서체 대조 및 공백 정리 | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |

## 상세 동작

1. 두 문단의 줄과 앞쪽 너비를 [../154-_paragraph_pair/design.md](../154-_paragraph_pair/design.md)에 전달한다.
2. 결과가 없거나 뒤쪽 첫 줄의 첫 글자가 대문자가 아니면 거짓이다.
3. 반환된 앞뒤 문단 문자열로 다음 두 경우만 허용하며 표기와 대소문자를 구분한다.
4. 앞 문단은 공백 다음 or NVM으로 끝나고 Create NVM Set operation과 Endurance Group or NVM을 포함한다. 뒤 문단은 Set to be created. 다음 한 칸으로 시작한다.
5. 또는 앞 문단이 공백 다음 in all NVMe-MI로 끝나고 양옆 공백과 함께 in all NVMe-MI Messages가 등장한다. 뒤 문단은 Messages in the out-of-band mechanism. 다음 한 칸으로 시작하고 공백 다음 in all NVMe-MI Messages in the in-band tunneling mechanism.을 포함한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| term-page | 생성 대상과 메시지의 대문자 명사가 다음 쪽 첫 단어인 두 문단 | 같은 표현의 반복과 배치가 대응하면 참이다. | Base 164~165쪽과 MI 35~36쪽의 양쪽 문장과 원문 문자 및 배치를 대조한다. |
| term-guard | 실제 별도 문장, 반복 용어 누락, 한 줄짜리 항목, 다른 단·글꼴·불연속 번호 | 거짓이다. | 조건을 하나씩 제거하거나 간격·방향 경계를 변경해 확인한다. |
