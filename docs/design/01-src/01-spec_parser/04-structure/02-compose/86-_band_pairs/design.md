# _band_pairs 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose._band_pairs`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: 조건절과 같은 주어를 다음 쪽에서 반복하는 전폭 배경의 쌍을 확인한다.
- 호출 형태: 모듈 내부 일반 함수
- 실행 형태: 동기 일반 호출

## 범위·전제·실행 환경

[../design.md](../design.md)의 Python 3.12 가상환경을 사용한다.

## 참조 계약

- [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md)의 쪽 크기·번호·배치·제외와 선분 계약을 따른다.
- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)의 쪽에서의 좌표와 영역 크기 계약을 따른다.
- [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md)의 줄의 글자 크기·본문·방향과 위치 계약을 따른다.
- [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md)의 문자의 번호·영역·방향·크기와 글꼴 계약을 따른다.
- [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md)의 선 위치 계약을 따른다.
- [../../../01-types/07-imagebox/design.md](../../../01-types/07-imagebox/design.md)의 이미지 위치 계약을 따른다.
- [../../../01-types/08-tablecandidate/design.md](../../../01-types/08-tablecandidate/design.md)의 표 후보 위치 계약을 따른다.
- [../84-_band_frame/design.md](../84-_band_frame/design.md)의 전폭 배경의 네 변 검사 계약을 따른다.
- [../85-_band_lines/design.md](../85-_band_lines/design.md)의 배경과 본문 줄 대조 계약을 따른다.

## 사용 조건과 보장

- 사용 전 조건: 원문 배치와 추출 실패 상태를 검사한 뒤의 쪽들이다.
- 정상 완료 시 보장: 동일한 두 쪽 너비·서체·안쪽 여백과 조건절의 주어 및 문단 종결이 확인된 배경을 제공한다.
- 실패 시 보장: 입력을 수정하지 않는다. 계약 위반 등 예기치 않은 예외는 호출자에게 전달한다.
- 호출자 책임: 표·제목·캡션과의 간섭을 확인한 뒤 양쪽에 실제로 복원된 줄과 같은 쌍만 연결한다.

## 호출 정의

```python
def _band_pairs(
    pages: tuple[LayoutPage, ...], failures: set[int],
) -> dict[int, tuple[Box, tuple[str, ...], bool]]:
    ...
```

## 매개변수

### 필수 매개변수

- `pages`
  - 타입: `tuple[LayoutPage, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미: 원문 전체의 배치
  - 제약: 쪽 번호 순서대로 제공한다.
- `failures`
  - 타입: `set[int]`
  - 전달 방식: 위치 또는 이름
  - 의미: 표 추출 실패가 있는 쪽 번호
  - 제약: 실패 지적의 모든 쪽을 포함한다.

## 반환값

쪽 번호를 키로 하며 전체 배경 범위, 줄 ID 순서 및 아래쪽 여부를 값으로 하는 `dict[int, tuple[Box, tuple[str, ...], bool]]`이다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md) | 쪽 크기·번호·배치·제외와 선분 | 계약·선언 | 구현 착수 전 |
| [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md) | 쪽에서의 좌표와 영역 크기 | 계약·선언 | 구현 착수 전 |
| [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md) | 줄의 글자 크기·본문·방향과 위치 | 계약·선언 | 구현 착수 전 |
| [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md) | 문자의 번호·영역·방향·크기와 글꼴 | 계약·선언 | 구현 착수 전 |
| [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md) | 선의 범위 | 계약·선언 | 구현 착수 전 |
| [../../../01-types/07-imagebox/design.md](../../../01-types/07-imagebox/design.md) | 이미지의 범위 | 계약·선언 | 구현 착수 전 |
| [../../../01-types/08-tablecandidate/design.md](../../../01-types/08-tablecandidate/design.md) | 표 후보의 범위 | 계약·선언 | 구현 착수 전 |
| [../84-_band_frame/design.md](../84-_band_frame/design.md) | 전폭 배경의 네 변 검사 | 계약·선언 | 구현 착수 전 |
| [../84-_band_frame/design.md](../84-_band_frame/design.md) | 호출 결과 대조 | 구현 완료·개별 검증 통과 | 연결 검증 전 |
| [../85-_band_lines/design.md](../85-_band_lines/design.md) | 배경과 본문 줄 대조 | 계약·선언 | 구현 착수 전 |
| [../85-_band_lines/design.md](../85-_band_lines/design.md) | 호출 결과 대조 | 구현 완료·개별 검증 통과 | 연결 검증 전 |

## 상세 동작

1. 쪽 번호 순으로 인접한 같은 크기의 두 쪽에서 원문이나 표 추출에 실패한 쪽 및 이미 짝을 정한 쪽은 건너뛴다. 앞쪽에는 아래가 쪽 높이 80% 이상이며 쉼표, 한 칸, then, 한 칸으로 끝나는 줄이 있어야 한다.
2. 각각 아래와 위에 _band_frame을 적용한다. 두 배경의 왼쪽과 오른쪽이 같고 앞쪽의 마지막 배경 아래가 높이의 80% 이상이며 뒤쪽 첫 배경 위가 높이의 20% 이하여야 한다. 앞쪽 배경 아래와 뒤쪽 배경 위에 별도 줄·표·이미지가 없어야 한다. 뒤쪽 배경 위에는 선이 없어야 하고 앞쪽 배경 아래에는 선이 없거나 네 개여야 한다. 선 좌표의 반올림 차이로 0.001포인트를 허용한다.
3. _band_lines의 양쪽 글꼴이 같으며 각 첫 줄 글자 크기 차이가 0.01포인트 이내여야 한다. 실수 오차 10⁻⁹포인트를 허용한다. 첫 문단은 대문자로 시작하고 마지막은 마침표와 공백으로 끝난다. 마지막 줄을 제외한 모든 줄의 오른쪽 끝이 배경 오른쪽에서 쪽 너비의 1%보다 더 왼쪽에 있으면 보류한다.
4. 앞쪽 마지막 줄의 If 다음에 대문자로 시작한 영숫자·이음표 단어와 소문자로 시작하는 소문자·이음표 단어 1~5개가 한 칸씩으로 구분되어 나온다. 그 주어와 is 또는 are, 영숫자·이음표·공백으로 된 조건과 쉼표, 공백, then, 공백으로 끝난다.
5. 다음 쪽 첫 줄이 정확히 같은 주어와 한 칸, shall, 한 칸으로 시작하면 각 쪽의 전체 배경과 줄 ID 및 아래쪽 여부를 보관한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| band-pair | 쪽을 넘어가는 같은 조건의 주어와 의무 표현 | 양쪽 묶음을 모두 선택한다. | Base 98~99쪽의 조건절·주어와 각 줄의 배치를 대조한다. |
| band-refuse | 경계 사이에 끼어든 줄·표·이미지·선 또는 다른 주어·미완 문장·추출 실패·다른 위치 또는 소속 | 배경 판정을 보류하거나 소속이 다른 두 항목은 연결하지 않는다. | 다른 6종과 조건·페이지 실패·위치 경계 반례를 비교한다. |
