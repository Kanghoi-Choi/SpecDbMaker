# _field_words 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose._field_words`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: 코드 사이 일반 문자와 양옆의 이름이 같은 문장에 속하는지 확인한다.
- 호출 형태: 모듈 내부 일반 함수
- 실행 형태: 동기 일반 호출

## 범위·전제·실행 환경

[../design.md](../design.md)의 Python 3.12 가상환경을 사용한다.

## 참조 계약

- [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md)의 원문 문자와 서체·크기 계약을 따른다.

## 사용 조건과 보장

- 사용 전 조건: 같은 행의 일반 문자와 확인된 필드 배경의 코드를 가로 위치순으로 받는다.
- 정상 완료 시 보장: 인접 필드와 결합되는 표현이고 원문 순번과 글꼴, 배치가 맞을 때만 참이다.
- 실패 시 보장: 입력을 수정하지 않는다. 계약 위반 등 예기치 않은 예외는 호출자에게 전달한다.
- 호출자 책임: 이름 양쪽의 외곽과 다른 격자선을 검사한다.

## 호출 정의

```python
def _field_words(
    words: tuple[Char, ...], left: tuple[Char, ...], right: tuple[Char, ...],
) -> bool:
    ...
```

## 매개변수

### 필수 매개변수

- `words`
  - 타입: `tuple[Char, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미: 일반 글자
  - 제약: 필드에 이어진 표현
- `left`
  - 타입: `tuple[Char, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미: 앞쪽 코드
  - 제약: 해당 배경이 없으면 빈 튜플
- `right`
  - 타입: `tuple[Char, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미: 뒤쪽 코드
  - 제약: 배경 안쪽의 실제 글자

## 반환값

두 필드 사이 또는 필드 앞의 문장임을 확인하면 True이며 그 밖에는 False다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md) | 원문 문자와 서체·크기 | 계약·선언 | 구현 착수 전 |
| [../14-_source_sequence/design.md](../14-_source_sequence/design.md) | 같은 행의 글자 순서 대조 | 계약·선언 | 호출부 작성 전 |
| [../14-_source_sequence/design.md](../14-_source_sequence/design.md) | 같은 행의 글자 순서 대조 | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |

## 상세 동작

1. 뒤쪽 코드와 일반 문자가 모두 있다. 한 글자가 한 문자이고 같은 쪽의 원문 순번이 이어져야 한다. 보통 글자는 회전 없이 7.5±0.01포인트이며 위쪽 차이는 0.001포인트까지다. 전체 문자 사이 간격은 −0.001~6포인트다.
2. 고정폭 배경 안의 글자가 모두 Menlo-Regular이면 일반 글자는 Helvetica, DejaVuSansMono이면 SegoeUI다. 코드도 회전이 없고 6.375±0.01포인트이며 일반 글자보다 0.70~0.95포인트 아래다. 수치 비교에 10⁻⁹포인트의 표현 오차를 더한다.
3. or는 PSK_FINISH와 KEY_UPDATE 또는 KEY_UPDATE와 HEARTBEAT 사이에 있고, 점 뒤 If는 KeyPairID와 KeyUsageCap 또는 AsymAlgoCap 사이에 있다. 점 하나로 이어지는 SVH.ID도 확인한다.
4. the same as 뒤의 SPDMVersion과 SPDMVersion of the DELIVER_ENCAPSULATED_RESPONSE를 확인한다. 공백과 대소문자가 모두 같아야 한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| field-words | 짧은 문장, 본문 순서가 다른 명칭, 간격이 다른 문자 | 이름과 위치가 맞는 일반 문구만 허용 | SPDM 1.1.2의 69·119쪽, 1.1.3의 139·141쪽, 1.2.1의 85쪽, 1.3.0의 198·213쪽과 변형 입력을 대조한다. |
