# spec_parser.structure.compose._field_reference 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose._field_reference`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: 두 코드 배경 사이의 점으로 이어지는 필드 이름과 별표를 확인한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출. 제너레이터가 아니다.

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md#범위전제실행-환경)의 Python 3.12 가상환경과 도구 버전을 적용한다.

## 참조 계약

- [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md)의 `Char` PDF에서 직접 추출한 문자
- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)의 `Box` 가시 페이지 위치의 네 좌표
- [../246-_field_row/design.md](../246-_field_row/design.md)의 일반 문구와 코드가 같은 줄인지 서체·위치와 원문 순서로 확인한다.
- [../248-_field_code/design.md](../248-_field_code/design.md)의 코드 이름 구간 계약을 따른다.

## 사용 조건과 보장

- 사용 전 조건: 읽을 수 있는 표의 칸 또는 절 소속이 분명한 일반 줄에서 매핑으로 확인한 삽입 공백 뒤 위치를 받는다.
- 정상 완료 시 보장: 이어진 이름 쌍이며 마침표와 배경의 간격도 맞으면 True다. 표시값과 원문 매핑은 바꾸지 않는다.
- 실패 시 보장: 근거가 하나라도 맞지 않으면 거짓이다. 예상하지 않은 내부 예외는 전달한다.
- 호출자 책임: 입력 계약을 지키고 결과와 입력의 내부 자료를 불변으로 취급한다.

## 호출 정의

```python
def _field_reference(
    chars: tuple[Char, ...], offset: int, owned: dict[str, Box], in_cell: bool,
) -> bool:
    ...
```

암묵적인 수신 객체와 기본값·가변 인자가 없다. 모든 인자는 위치 또는 이름으로 제공한다.

## 매개변수

### 필수 매개변수

- `chars`
  - 타입: `tuple[Char, ...]`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 일반 줄에 속한 원문 문자다. 문자 하나가 한 글자다.
- `offset`
  - 타입: `int`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 점 바로 다음 글자의 원문 문자 배열 안의 0부터 센 위치다.
- `owned`
  - 타입: `dict[str, Box]`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 이 줄에 속하는 코드의 문자 ID와 배경 외곽이다.
- `in_cell`
  - 타입: `bool`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 표 안의 일반 칸이면 참이며 그 밖에는 본문이다.

## 반환값

- 정확한 타입: `bool`
- 이어진 이름 쌍이며 마침표와 배경의 간격도 맞으면 True다. 표시값과 원문 매핑은 바꾸지 않는다.
- 근거가 하나라도 맞지 않으면 거짓이다. 예상하지 않은 내부 예외는 전달한다.

## 상태·외부 변화

입력의 내부 값까지 보존하고 지역 자료만 만든다. 파일·네트워크와 전역 상태에 영향을 주지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md) | `Char` PDF에서 직접 추출한 문자 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md) | `Box` 가시 페이지 위치의 네 좌표 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../246-_field_row/design.md](../246-_field_row/design.md) | 일반 문구와 코드가 같은 줄인지 서체·위치와 원문 순서로 확인한다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../246-_field_row/design.md](../246-_field_row/design.md) | 표와 본문에서 서체·기준 크기·문자 연속성 대조 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../248-_field_code/design.md](../248-_field_code/design.md) | 코드 배경 안의 명칭을 원래의 고정폭 공백까지 포함해 찾는다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../248-_field_code/design.md](../248-_field_code/design.md) | 각 배경의 실제 내부 공백과 이름 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. 위치가 2 이상이고 글자 수보다 작아야 한다. 바로 앞이 배경 밖의 점이고 그 전 문자와 현재 문자가 서로 다른 코드 배경에 속해야 한다. 점의 왼쪽은 앞 배경 끝과 0.001포인트 이내, 오른쪽에서 뒤 배경 시작까지는 0 이상 0.01포인트 이하다. 뒤 배경 시작에서 첫 코드 글자까지 여백이 그 크기의 0.4배와 0.001포인트 이내로 맞아야 한다.
2. [../248-_field_code/design.md](../248-_field_code/design.md)에 줄의 문자 배열과 색인, 해당 배경을 전달해 앞뒤 코드를 차례로 구한다. 양쪽 모두 비지 않아야 하고 앞 코드 끝과 뒤 코드 시작은 각각 점 바로 전후의 문자여야 한다. 점과 두 구간을 표이면 7.5, 본문이면 9포인트를 기준으로 같은 줄인지 대조한다. 두 코드의 원문을 구간별로 차례대로 붙여 각 이름을 만든다. 이름은 공백과 대소문자 및 기호까지 그대로 대조한다.
3. SVH와 ID는 표에서만 참이다. 그 밖의 이름은 두 배경의 위아래 좌표가 각각 0.001포인트 이내이고 앞 배경의 왼쪽 여백은 첫 글자 크기의 0.4배와 0.001포인트 이내로 맞아야 한다. 앞 배경의 오른쪽 여백이 마지막 글자 크기의 0.4배와 0.01포인트 이내여야 한다. 앞 단계부터 거리 상한에는 10⁻⁹포인트의 표현 오차를 허용한다.
4. 표와 본문 모두 `[${message_name}].${field_name}`과 `KEY_EXCHANGE.OpaqueData` 및 `Hash.Length`를 받는다. 표에서는 `Request attributes.Erase`, `KEY_PAIR_INFO.CurrentKeyUsage`, `KEY_PAIR_INFO.CurrentAsymAlgo`도 받는다.
5. 본문에서는 `[FINISH].SPDM Header Fields`, `[FINISH].Signature`, `[FINISH_RSP].SPDM Header fields`, `KEY_EXCHANGE_RSP.MutAuthRequested`, `FINISH.Param2`, `ENCAPSULATED_RESPONSE_ACK.EncapsulatedRequest`, `SET_CERTIFICATE.Param1`을 받는다. 뒤 글자가 별표 하나인 본문은 왼쪽 전체가 다음 정규식과 일치해야 한다. 그 밖의 이름은 보류한다.

```text
\[(?:KEY_EXCHANGE|PSK_EXCHANGE|FINISH|PSK_FINISH)(?:_RSP)?\]
```

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| _field_reference-01 field-reference | SPDM의 필드 표기·이름·[FINISH_RSP].*와 점 양쪽의 코드 배경 | 해당 위치에서 인접한 두 이름만 참이다. | 1.1.2~1.3.0의 문단·표·목록에서 문자 ID와 배경 경계를 확인한다. |
| _field_reference-02 field-reference-stop | 문장 경계와 다른 이름, 배경 누락, 잘린 이름·높이·간격·소속 변경 | 거짓이다. | 1.3.0의 77·128쪽과 서로 다른 이름·별표와 여백 허용치 안팎을 대조한다. |
| _field_reference-03 field-space | 고정폭 이름 안에 실제 공백 한 칸이 있고 점 뒤에 삽입 공백이 있다. | 단어 사이 공백만 유지할 대상이다. | SPDM 1.3.0의 185쪽, 공백 폭과 배경 소속을 바꾼 경우, 다른 코드 ID 누락을 대조한다. |
| _field_reference-04 field-header | 목록의 요청과 응답 헤더 명칭, 본문에 있는 Hash.Length | 문서에서 인쇄한 대소문자대로 인식한다. | SPDM 1.2.0~1.3.0의 각 목록에서 양쪽 대소문자를 바꾸거나 실제 공백을 제거한 경우와 1.3.0의 226쪽을 대조한다. |
