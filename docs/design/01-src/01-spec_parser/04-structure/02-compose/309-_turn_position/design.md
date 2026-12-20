# spec_parser.structure.compose._turn_position 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose._turn_position`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: 무번호 SPDM 표제 아래 남은 빈 본문과 다음 쪽 위에 이어진 표의 위치를 확인한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출. 제너레이터가 아니다.

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md#범위전제실행-환경)의 Python 3.12 가상환경과 도구 버전을 적용한다.

## 참조 계약

- [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md)의 `Line` 배치 분석의 줄
- [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md)의 `Fragment` 출력과 연결하는 원문 조각
- [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md)의 `LayoutPage` 한 페이지의 배치 분석 결과
- [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md)의 `Char` PDF에서 직접 추출한 문자
- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)의 `Box` 가시 페이지 위치의 네 좌표
- [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md)의 `Edge` 선·도형의 선 조각
- [../../../01-types/07-imagebox/design.md](../../../01-types/07-imagebox/design.md)의 `ImageBox` 픽셀을 담지 않는 이미지 위치
- [../../../01-types/08-tablecandidate/design.md](../../../01-types/08-tablecandidate/design.md)의 `TableCandidate` 해석 전의 표·셀 후보

## 사용 조건과 보장

- 사용 전 조건: 표제와 다음 쪽 표를 확인한다. 원문의 문자 및 표제 내용 검사는 호출자가 함께 한다.
- 정상 완료 시 보장: 행 번호와 쪽 번호 및 쪽 사이 인쇄 흐름이 모두 일치하면 참이다.
- 실패 시 보장: 근거가 하나라도 맞지 않으면 거짓이다. 예상하지 않은 내부 예외는 전달한다.
- 호출자 책임: 입력 계약을 지키고 결과와 입력의 내부 자료를 불변으로 취급한다.

## 호출 정의

```python
def _turn_position(line: Line, first: LayoutPage, last: LayoutPage, box: Box) -> bool:
    ...
```

암묵적인 수신 객체와 기본값·가변 인자가 없다. 모든 인자는 위치 또는 이름으로 제공한다.

## 매개변수

### 필수 매개변수

- `line`
  - 타입: `Line`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 실제 문단과 대조할 표제 줄
- `first`
  - 타입: `LayoutPage`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 표제가 남은 쪽
- `last`
  - 타입: `LayoutPage`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 표의 시작 쪽
- `box`
  - 타입: `Box`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 실제 표의 첫 근거 외곽

## 반환값

- 정확한 타입: `bool`
- 행 번호와 쪽 번호 및 쪽 사이 인쇄 흐름이 모두 일치하면 참이다.
- 근거가 하나라도 맞지 않으면 거짓이다. 예상하지 않은 내부 예외는 전달한다.

## 상태·외부 변화

입력의 내부 값까지 보존하고 지역 자료만 만든다. 파일·네트워크와 전역 상태에 영향을 주지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md) | `Line` 배치 분석의 줄 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md) | `Fragment` 출력과 연결하는 원문 조각 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md) | `LayoutPage` 한 페이지의 배치 분석 결과 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md) | `Char` PDF에서 직접 추출한 문자 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md) | `Box` 가시 페이지 위치의 네 좌표 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md) | `Edge` 선·도형의 선 조각 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/07-imagebox/design.md](../../../01-types/07-imagebox/design.md) | `ImageBox` 픽셀을 담지 않는 이미지 위치 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/08-tablecandidate/design.md](../../../01-types/08-tablecandidate/design.md) | `TableCandidate` 해석 전의 표·셀 후보 | 계약 확정·선언 준비 | 구현 착수 전 |

## 상세 동작

1. 인접한 정상 612×792pt 쪽이며 두 인쇄 번호가 각각 물리 번호와 같다. 첫 쪽의 Helvetica-Bold 표제는 왼쪽 72.75pt, 윗변은 쪽 높이 60% 이후이고 아랫변은 715pt 이내다. 다음 쪽의 단 하나의 같은 외곽 표는 위 91.125pt, 너비가 쪽의 75% 이상이고 표제보다 오른쪽으로 더 길고 왼쪽은 표제와 2.1pt 이내다.
2. 표제 윗변에 걸치거나 그 아래로 내려온 여백 번호는 하나다. 같은 쪽 수평 content인 세 자리(자료형 표제 SPDM data types일 때만 두 자리) 양의 십진수이며 첫 자리가 0이 아니다. 왼쪽 35.25pt에서 시작해 표제 왼쪽 바깥에 끝나고 윗변 차이는 0.3pt 이내다. 원문 번호는 최대 19자리이며 여백 번호의 모든 글자가 표제 바로 앞에서 이어진다. 지정한 왼쪽·윗변 좌표 허용차는 0.01pt이며 길이 허용차와 왼쪽 차이·윗변 차이에 1e-9pt까지 반올림을 허용한다.
3. 앞쪽에 표제 윗변부터 다른 비공백 줄이 없고 다음 쪽 시작부터 표 위까지도 비어 있다. 앞쪽 표제 윗변부터 715pt 앞까지, 다음 쪽 70pt 뒤부터 표 위 0.5pt 전까지 추가 표·이미지·선이 간섭하면 보류한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| _turn_position-01 정상 | 두 인접 쪽의 떨어진 제목과 표 | 참이다. | 위치·자료형 제목의 두 자리 및 나머지의 세 자리 여백 번호와 원문 문자를 확인한다. |
| _turn_position-02 보류 | 쪽 누락·어긋난 영역·다른 줄·표·도해·겹침 | 거짓이다. | 경계와 서체·위치, 번호 ID와 다른 요소를 변경한다. |
