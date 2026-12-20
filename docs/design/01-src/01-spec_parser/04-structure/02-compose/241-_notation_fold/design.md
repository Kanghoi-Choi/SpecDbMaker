# spec_parser.structure.compose._notation_fold 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose._notation_fold`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: 세 줄에 나뉜 중괄호와 Payload의 실제 배경 세 개와 아래첨자 위치를 대조한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출. 제너레이터가 아니다.

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md#범위전제실행-환경)의 Python 3.12 가상환경과 도구 버전을 적용한다.

## 참조 계약

- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)의 `Box` 가시 페이지 위치의 네 좌표
- [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md)의 `Char` PDF에서 직접 추출한 문자
- [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md)의 `Edge` 선·도형의 선 조각
- [../14-_source_sequence/design.md](../14-_source_sequence/design.md)의 셀의 연속 원문 순서 확인
- [../19-_plain_frame/design.md](../19-_plain_frame/design.md)의 가운데 배경의 네 변 대조
- [../198-_folded_frame/design.md](../198-_folded_frame/design.md)의 머리와 꼬리의 반쪽 둥근 배경 검출
- [../199-_folded_text/design.md](../199-_folded_text/design.md)의 각 행의 여백·글자·고정폭 대조
- [../239-_notation_text/design.md](../239-_notation_text/design.md)의 둥근 배경에 함께 인쇄한 기호와 S의 아래첨자를 원문 순서와 서체·간격으로 대조한다.

## 사용 조건과 보장

- 사용 전 조건: 기호 정의 표의 왼쪽 한 칸 전체를 원문 순서로 전달한다.
- 정상 완료 시 보장: 모두 맞으면 첫 줄과 마지막 줄 순서로 해당 선의 other 모서리 영역 네 개, 맞지 않으면 빈 튜플이다.
- 실패 시 보장: 불일치하면 빈 튜플이다. 예상하지 않은 오류는 전달한다.
- 호출자 책임: 입력 계약을 지키고 결과와 입력의 내부 자료를 불변으로 취급한다.

## 호출 정의

```python
def _notation_fold(
    group: tuple[Char, ...], edges: tuple[Edge, ...], chars: tuple[Char, ...],
) -> tuple[Box, ...]:
    ...
```

암묵적인 수신 객체와 기본값·가변 인자가 없다. 모든 인자는 위치 또는 이름으로 제공한다.

## 매개변수

### 필수 매개변수

- `group`
  - 타입: `tuple[Char, ...]`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 같은 칸에서 확인할 글자를 공백을 포함해 원문 순서로 넘긴다.
- `edges`
  - 타입: `tuple[Edge, ...]`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 해당 쪽의 선과 곡선 전체다.
- `chars`
  - 타입: `tuple[Char, ...]`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 배치에서 제외한 문자 외에 해당 쪽에서 남은 원문 문자 전체다.

## 반환값

- 정확한 타입: `tuple[Box, ...]`
- 모두 맞으면 첫 줄과 마지막 줄 순서로 해당 선의 other 모서리 영역 네 개, 맞지 않으면 빈 튜플이다.
- 불일치하면 빈 튜플이다. 예상하지 않은 오류는 전달한다.

## 상태·외부 변화

입력의 내부 값까지 보존하고 지역 자료만 만든다. 파일·네트워크와 전역 상태에 영향을 주지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md) | `Box` 가시 페이지 위치의 네 좌표 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md) | `Char` PDF에서 직접 추출한 문자 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md) | `Edge` 선·도형의 선 조각 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../14-_source_sequence/design.md](../14-_source_sequence/design.md) | 셀의 연속 원문 순서 확인 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../14-_source_sequence/design.md](../14-_source_sequence/design.md) | 호출 결과와 보류 조건 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../19-_plain_frame/design.md](../19-_plain_frame/design.md) | 가운데 배경의 네 변 대조 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../19-_plain_frame/design.md](../19-_plain_frame/design.md) | 호출 결과와 보류 조건 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../198-_folded_frame/design.md](../198-_folded_frame/design.md) | 머리와 꼬리의 반쪽 둥근 배경 검출 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../198-_folded_frame/design.md](../198-_folded_frame/design.md) | 호출 결과와 보류 조건 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../199-_folded_text/design.md](../199-_folded_text/design.md) | 각 행의 여백·글자·고정폭 대조 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../199-_folded_text/design.md](../199-_folded_text/design.md) | 호출 결과와 보류 조건 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../239-_notation_text/design.md](../239-_notation_text/design.md) | 둥근 배경에 함께 인쇄한 기호와 S의 아래첨자를 원문 순서와 서체·간격으로 대조한다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../239-_notation_text/design.md](../239-_notation_text/design.md) | 전체 표기와 꺾인 끝 줄의 아래첨자 대조 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. 글자들을 붙여 `{Payload}` 또는 `{Payload}::[[SX]]`이어야 한다. _source_sequence로 확인한 연속 원문이고 각 글자는 글꼴이 같고 한 글자다.
2. P의 왼쪽 위를 x, y로 둔다. _folded_frame에 첫 줄의 왼쪽 x, 오른쪽 첫 글자 끝, 위아래 y−13.566과 y−3.595, 전체 선과 참을 보낸다. 끝 줄에는 왼쪽 x, 마지막 글자 끝에 2.55를 더한 오른쪽, 위아래 y+8.934와 y+18.905, 전체 선과 거짓을 보낸다. 좌표 단위는 포인트다.
3. 두 배경의 왼쪽은 x와 일치하고 _folded_text에 첫 배경, 전체 글자와 참을 넘긴 결과가 여는 중괄호 한 글자와 같다. 중괄호 윗면은 각각 y보다 11.25포인트 위와 아래다. 일치에는 0.001포인트와 경계 계산 오차 10⁻⁹포인트를 허용한다.
4. 첫 줄 아래와 끝 줄 위 사이 열린 구간에 걸치고 x에서 왼쪽 0.001포인트까지, d의 끝에서 오른쪽 0.01포인트까지와 닿거나 겹치는 선이 네 개여야 한다. 왼쪽은 x이고 나머지는 해당 선의 최소 외곽을 쓰며 _plain_frame으로 검사한다. 이 배경과 전체 글자, None을 _folded_text에 보내 얻은 글자가 Payload 일곱 글자와 같다.
5. 끝 줄이 중괄호만 가지면 _folded_text에 끝 배경, 전체 글자, 거짓을 넘긴 결과가 끝 한 글자와 같아야 한다. 첨자를 가지면 _notation_text에 끝 배경, 아홉 번째 글자부터 끝까지, 참을 넘겨 확인한다. 조건을 모두 만족하면 양끝 배경의 모서리만 순서대로 모은다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| _notation_fold-01 1~3단계 배치 | 두 기호의 세 줄 및 다른 문자·행 위치·글꼴 | 일치한 첫 줄과 마지막 줄만 인정 | 세 줄의 순서와 간격, 닫히지 않은 배경을 따로 변경한다. |
| _notation_fold-02 4~5단계 본문 | 누락된 가운데 획, 아래첨자 없는 X, 닫는 괄호 외 글자 | 빈 튜플 | 실물 위치에서 네 변과 마지막 글자 크기를 바꿔 확인한다. |
