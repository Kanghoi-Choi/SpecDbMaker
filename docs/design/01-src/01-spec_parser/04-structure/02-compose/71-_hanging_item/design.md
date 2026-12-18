# _hanging_item 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose._hanging_item`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: 글머리표나 번호 뒤의 본문에 맞춰 줄을 바꾼 미완 목록을 확인한다.
- 호출 형태: 모듈 내부 일반 함수
- 실행 형태: 동기 일반 호출
- 분해 검토: 일반 목록과 절차의 글꼴·문구를 구분하고 공통 본문 접점, 표식과 선 검사를 함께 적용한다.

## 범위·전제·실행 환경

[../design.md](../design.md)의 Python 3.12 가상환경을 사용한다.

## 참조 계약

- [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md)의 표식·크기·굵기·방향·영역 계약을 따른다.
- [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md)의 문자와 좌표 계약을 따른다.
- [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md)의 원문 쪽과 문자 순서 계약을 따른다.
- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)의 쪽에서의 좌표와 영역 크기 계약을 따른다.
- [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md)의 선의 방향과 범위 계약을 따른다.
- [../14-_source_sequence/design.md](../14-_source_sequence/design.md)의 같은 쪽 연속 문자 번호 확인 계약을 따른다.
- [../66-_inline_gap/design.md](../66-_inline_gap/design.md)의 행 사이의 장애물 판정 계약을 따른다.
- [../69-_item_number/design.md](../69-_item_number/design.md)의 표식에 인접한 여백 숫자 계약을 따른다.
- [../70-_reference_url/design.md](../70-_reference_url/design.md)의 PDF 경로의 줄바꿈 계약을 따른다.

## 사용 조건과 보장

- 사용 전 조건: 여백 번호를 판독하는 서식에서 표·그림·단·새 문단 경계를 제외한 인접한 줄이 주어진다.
- 정상 완료 시 보장: 첫 본문과 뒤 행의 위치와 글자 흐름이 일치하는 미완 목록만 인정한다.
- 실패 시 보장: 입력을 수정하지 않는다. 계약 위반 등 예기치 않은 예외는 호출자에게 전달한다.
- 호출자 책임: 뒤 문단의 내부 줄과 다음 문단의 경계는 보존하고 목록과의 경계만 연결한다.

## 호출 정의

```python
def _hanging_item(
    previous: Line, following: Line, marker: str, width: float, numbers: tuple[Fragment, ...],
    backgrounds: list[tuple[Box, set[str]]], edges: tuple[Edge, ...],
) -> bool:
    ...
```

## 매개변수

### 필수 매개변수

- `previous`
  - 타입: `Line`
  - 전달 방식: 위치 또는 이름
  - 의미: 목록의 첫 줄
  - 제약: 인접한 다음 문단과 같은 확정 절의 한 줄이다.
- `following`
  - 타입: `Line`
  - 전달 방식: 위치 또는 이름
  - 의미: 바로 뒤 문단의 첫 줄
  - 제약: 목록과 같은 쪽·절의 수평 본문이다.
- `marker`
  - 타입: `str`
  - 전달 방식: 위치 또는 이름
  - 의미: 첫 줄의 목록 표식
  - 제약: 실제로 읽은 글머리표 또는 양의 정수와 마침표다.
- `width`
  - 타입: `float`
  - 전달 방식: 위치 또는 이름
  - 의미: 해당 쪽 너비
  - 제약: 양수다.
- `numbers`
  - 타입: `tuple[Fragment, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미: 해당 쪽의 여백 숫자
  - 제약: 원문 문자 ID를 가진 수평 여백 숫자들이다.
- `backgrounds`
  - 타입: `list[tuple[Box, set[str]]]`
  - 전달 방식: 위치 또는 이름
  - 의미: 현재 쪽에서 확인한 코드 배경
  - 제약: 배경의 범위와 배경 안의 비공백 문자 ID를 전달한다.
- `edges`
  - 타입: `tuple[Edge, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미: 쪽의 원래 선들
  - 제약: 해당 쪽 좌표로 추출한 선이다.

## 반환값

두 줄을 같은 목록에 배치할지 나타내는 `bool`이다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md) | 표식·크기·굵기·방향·영역 | 계약·선언 | 구현 착수 전 |
| [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md) | 문자와 좌표 | 계약·선언 | 구현 착수 전 |
| [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md) | 원문 쪽과 문자 순서 | 계약·선언 | 구현 착수 전 |
| [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md) | 쪽에서의 좌표와 영역 크기 | 계약·선언 | 구현 착수 전 |
| [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md) | 선의 방향과 범위 | 계약·선언 | 구현 착수 전 |
| [../14-_source_sequence/design.md](../14-_source_sequence/design.md) | 같은 쪽 연속 문자 번호 확인 | 계약·선언 | 구현 착수 전 |
| [../14-_source_sequence/design.md](../14-_source_sequence/design.md) | 호출 결과 대조 | 구현 완료·개별 검증 통과 | 연결 검증 전 |
| [../66-_inline_gap/design.md](../66-_inline_gap/design.md) | 행 사이의 장애물 판정 | 계약·선언 | 구현 착수 전 |
| [../66-_inline_gap/design.md](../66-_inline_gap/design.md) | 호출 결과 대조 | 구현 완료·개별 검증 통과 | 연결 검증 전 |
| [../69-_item_number/design.md](../69-_item_number/design.md) | 표식에 인접한 여백 숫자 | 계약·선언 | 구현 착수 전 |
| [../69-_item_number/design.md](../69-_item_number/design.md) | 호출 결과 대조 | 구현 완료·개별 검증 통과 | 연결 검증 전 |
| [../70-_reference_url/design.md](../70-_reference_url/design.md) | PDF 경로의 줄바꿈 | 계약·선언 | 구현 착수 전 |
| [../70-_reference_url/design.md](../70-_reference_url/design.md) | 호출 결과 대조 | 구현 완료·개별 검증 통과 | 연결 검증 전 |

## 상세 동작

1. 목록은 •·◦·▪ 또는 1~99 뒤에 마침표가 붙은 표식과 공백으로 시작하고 첫 줄 끝은 영문자·숫자·쉼표·슬래시 중 하나다. 다음 줄은 영문자·숫자·여는 소괄호 중 하나로 시작한다. 둘 다 수평인 비캡션 보통체다.
2. 첫 줄 너비와 오른쪽 위치는 쪽 너비의 55%, 70% 이상이다. 경계 글자는 같은 SegoeUI 또는 그 기울임 글꼴이며 크기 차이는 0.01포인트 이하다. 글꼴 이름에 여섯 자 대문자와 더하기 기호가 붙은 부분 글꼴을 허용한다. 경계 문자와 앞줄 본문 첫 문자는 수평이다.
   - 예외적으로 ArialMT의 응답자 절차와 인증서 해시 목록도 확인한다. 번호와 점·본문 첫 문자 및 접점 두 문자는 모두 9포인트에서 0.01포인트 이내의 수평 ArialMT다. 첫 본문 문자는 번호에서 15.5포인트 오른쪽이며 허용차는 0.01포인트다. 두 행의 원문 번호가 처음부터 끝까지 연속한다. 오차에는 10⁻⁹포인트를 더한다.
   - 두 행을 한 칸으로 이은 표시가 1. The Responder shall construct 로 시작해 and the Requester shall construct 구문과 M2 message transcripts. For Responder authentication, see the 구문을 포함하거나 같은 두 주체의 절차로 시작해 over their observed messages: 로 끝나는지 확인한다. 3번은 3. Hash of the specified certificate chain 으로 시작하고 public key in its provisioned format, if a certificate is not used. 로 끝나야 한다. 이때만 시작과 끝 및 다음 첫 글자에 같은 ArialMT를 허용한다.
3. 행 간격은 앞줄 끝 문자 크기의 0.35~0.65배이고 다음 행은 앞줄보다 8~36포인트 더 들어간다. 원문 표식과 순번이 확인돼야 한다. 표식과 본문 사이에 빠진 문자가 있으면 _item_number에서 여백 번호가 확인돼야 한다. 첫 본문 문자부터 다음 줄 첫 문자까지 이어지며 _inline_gap으로 두 줄 사이의 선을 확인한다.
4. 경계가 슬래시인 경우 _reference_url에서 PDF 주소를 확인한다. 앞줄 본문 첫 글자가 Consolas이면 확인된 배경 왼쪽에서 크기의 0.4배 떨어진 문자의 위치와 다음 행 시작을 비교한다. 위에서 허용한 ArialMT 절차 이외에는 본문 첫 글꼴도 SegoeUI 또는 그 기울임 글꼴이고 끝 문자와 크기 차이 0.01포인트 이내여야 한다. 본문 시작과 다음 행 시작의 가로 차이는 0.002포인트까지 허용한다. 포함 경계는 실수 표현 오차 10⁻⁹포인트까지 허용한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| hanging-list | 참고문헌·일반 글머리표·숫자 표식과 첫 줄의 들여쓰기 | 이어서 읽을 목록만 연결하고 실제 문자를 그대로 둔다. | SPDM 11·12·17·62·64·92·95·97·100·124·132쪽의 표식과 줄 위치 및 이어진 뒤 문단을 대조한다. |
| hanging-boundary | 다른 단, 종결 문장, 여백 번호 누락, 장애물과 어긋난 코드 배경 | 독립된 문단으로 남는다. | 실제 떨어진 설명과 조건을 하나씩 변경한 자료, 나머지 6종을 함께 확인한다. |
| hanging-steps | 응답자와 요청자 절차 1번 및 인증서 해시 3번 | 조건에 맞는 다음 행만 연결 | SPDM 1.2.4 92·108쪽, 1.3.1 153쪽, 1.4.0 233쪽 등 11곳과 오프셋·순번·서체를 바꾼 경우를 대조한다. |
