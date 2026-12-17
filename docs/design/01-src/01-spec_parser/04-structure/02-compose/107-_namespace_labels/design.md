# _namespace_labels 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose._namespace_labels`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: NSID 유형의 눈금과 경계, 상태 상자의 표기 위치를 대조한다.
- 호출 형태: 모듈 내부 일반 함수
- 실행 형태: 동기 일반 호출

## 범위·전제·실행 환경

[../design.md](../design.md)의 Python 3.12 가상환경을 사용한다.

## 참조 계약

- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)의 쪽에서의 좌표와 영역 크기 계약을 따른다.
- [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md)의 문자의 번호·영역·방향·크기와 글꼴 계약을 따른다.
- [../106-_namespace_tokens/design.md](../106-_namespace_tokens/design.md)의 모든 표기의 원문과 중심·글꼴 확인 계약을 따른다.

## 사용 조건과 보장

- 사용 전 조건: 막대와 상태 상자가 모두 확인되었다.
- 정상 완료 시 보장: 각 표기가 의미에 맞는 위치에만 있는지 대조한다.
- 실패 시 보장: 입력을 수정하지 않는다. 계약 위반 등 예기치 않은 예외는 호출자에게 전달한다.
- 호출자 책임: 위·아래 도형의 연결을 별도로 대조한다.

## 호출 정의

```python
def _namespace_labels(parts: tuple[Box, ...], rows: tuple[Box, ...], chars: tuple[Char, ...]) -> bool:
    ...
```

## 매개변수

### 필수 매개변수

- `parts`
  - 타입: `tuple[Box, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미: 유형 막대의 네 구간
  - 제약: 왼쪽부터 유효 여부와 브로드캐스트를 나타내는 네 구간이다.
- `rows`
  - 타입: `tuple[Box, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미: 상태도 안의 두 행
  - 제약: 행마다 테두리와 좌우 상자 순인 여섯 개 영역이다.
- `chars`
  - 타입: `tuple[Char, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미: 도해 안 원문 문자
  - 제약: 캡션과 공백만 있는 줄을 뺀 나머지 문자다.

## 반환값

유형과 상태 이름부터 가장자리 눈금까지 모두 맞는 경우에만 참인 bool이다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md) | 쪽에서의 좌표와 영역 크기 | 계약·선언 | 구현 착수 전 |
| [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md) | 문자의 번호·영역·방향·크기와 글꼴 | 계약·선언 | 구현 착수 전 |
| [../106-_namespace_tokens/design.md](../106-_namespace_tokens/design.md) | 모든 표기의 원문과 중심·글꼴 확인 | 계약·선언 | 구현 착수 전 |
| [../106-_namespace_tokens/design.md](../106-_namespace_tokens/design.md) | 호출 결과 대조 | 구현 완료·개별 검증 통과 | 연결 검증 전 |

## 상세 동작

1. 막대 위쪽에 굵은 NSID와 0·1·NN·NN+1·FFFFFFFFh 눈금을 두고 마지막 구간 아래에는 Broadcast Value가 온다. 첫 두 줄과 아래 표기는 막대 위를 기준으로 각각 높이의 −1.5배, −0.5배, 1.5배다.
2. 막대 네 구간과 위아래 두 상태 상자의 중심에는 차례로 Inv.·Valid·Invalid·B, Allocated·Unallocated와 Active·Inactive가 있어야 한다.
3. 두 번째 열과 테두리 오른쪽 사이의 가운데에서 위는 NVM의 끝 공백을 포함한 두 줄의 NVM Subsystem, 아래는 Controller를 굵은 글자로 확인한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| labels | 두 상태의 이름 및 눈금이 바뀐 표기 | 이름·숫자·기호가 맞는 도해만 인정한다. | 실제 위치와 이름을 바꾼 경우를 대조한다. |
