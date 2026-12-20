# spec_parser.structure.layout._number_in_prose 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.layout._number_in_prose`
- 구현 위치: [../../../../../../../src/spec_parser/structure/layout.py](../../../../../../../src/spec_parser/structure/layout.py)
- 동작: 절 단서로 오인한 NVMe 보통체 줄에서 앞줄과 문구·인쇄가 이어진 숫자를 구분한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출. 제너레이터가 아니다.

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md#범위전제실행-환경)의 Python 3.12 가상환경과 도구 버전을 적용한다.

## 참조 계약

- [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md)의 `Line` 배치 분석의 줄
- [../../../01-types/10-page/design.md](../../../01-types/10-page/design.md)의 `Page` 한 페이지의 추출 결과
- [../../../01-types/09-headinghint/design.md](../../../01-types/09-headinghint/design.md)의 `HeadingHint` 북마크의 섹션 단서
- [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md)의 `Edge` 선·도형의 선 조각
- [../../../01-types/07-imagebox/design.md](../../../01-types/07-imagebox/design.md)의 `ImageBox` 픽셀을 담지 않는 이미지 위치
- [../../../01-types/08-tablecandidate/design.md](../../../01-types/08-tablecandidate/design.md)의 `TableCandidate` 해석 전의 표·셀 후보
- [../71-_wrapped_words/design.md](../71-_wrapped_words/design.md)의 NVMe의 문장이 줄을 넘기며 절처럼 보이는 숫자 양쪽의 문구를 대조한다.
- [../72-_running_type/design.md](../72-_running_type/design.md)의 NVMe 두 줄 본문의 서체와 행간, 원문 문자 번호의 연속성을 대조한다.
- [../77-_field_reference/design.md](../77-_field_reference/design.md)의 책갈피에 없는 숫자의 문맥 대조

## 사용 조건과 보장

- 사용 전 조건: 정상 쪽에서 목차와 북마크가 지지하지 않는 보통체 숫자 후보를 받는다.
- 정상 완료 시 보장: 앞줄이 실제로 이어지고 독립된 절로 볼 수 없는 경우에 참이다.
- 실패 시 보장: 근거가 하나라도 맞지 않으면 거짓이다. 예상하지 않은 내부 예외는 전달한다.
- 호출자 책임: 입력 계약을 지키고 결과와 입력의 내부 자료를 불변으로 취급한다.

## 호출 정의

```python
def _number_in_prose(
    line: Line, number: str, page: Page, lines: tuple[Line, ...], outline: tuple[HeadingHint, ...], mi: bool,
) -> bool:
    ...
```

암묵적인 수신 객체와 기본값·가변 인자가 없다. 모든 인자는 위치 또는 이름으로 제공한다.

## 매개변수

### 필수 매개변수

- `line`
  - 타입: `Line`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 검사할 숫자 제목 후보
- `number`
  - 타입: `str`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 인식한 번호
- `page`
  - 타입: `Page`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 원문 쪽
- `lines`
  - 타입: `tuple[Line, ...]`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 제거되지 않은 쪽의 모든 방향의 줄
- `outline`
  - 타입: `tuple[HeadingHint, ...]`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 전체 책갈피
- `mi`
  - 타입: `bool`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 관리 인터페이스 규격 여부

## 반환값

- 정확한 타입: `bool`
- 앞줄이 실제로 이어지고 독립된 절로 볼 수 없는 경우에 참이다.
- 근거가 하나라도 맞지 않으면 거짓이다. 예상하지 않은 내부 예외는 전달한다.

## 상태·외부 변화

입력의 내부 값까지 보존하고 지역 자료만 만든다. 파일·네트워크와 전역 상태에 영향을 주지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md) | `Line` 배치 분석의 줄 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/10-page/design.md](../../../01-types/10-page/design.md) | `Page` 한 페이지의 추출 결과 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/09-headinghint/design.md](../../../01-types/09-headinghint/design.md) | `HeadingHint` 북마크의 섹션 단서 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md) | `Edge` 선·도형의 선 조각 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/07-imagebox/design.md](../../../01-types/07-imagebox/design.md) | `ImageBox` 픽셀을 담지 않는 이미지 위치 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/08-tablecandidate/design.md](../../../01-types/08-tablecandidate/design.md) | `TableCandidate` 해석 전의 표·셀 후보 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../71-_wrapped_words/design.md](../71-_wrapped_words/design.md) | NVMe의 문장이 줄을 넘기며 절처럼 보이는 숫자 양쪽의 문구를 대조한다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../71-_wrapped_words/design.md](../71-_wrapped_words/design.md) | 원본 문구를 이어 읽을 수 있는지 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../72-_running_type/design.md](../72-_running_type/design.md) | NVMe 두 줄 본문의 서체와 행간, 원문 문자 번호의 연속성을 대조한다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../72-_running_type/design.md](../72-_running_type/design.md) | 두 줄의 글꼴과 위치 및 원문 연속성 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../77-_field_reference/design.md](../77-_field_reference/design.md) | NVMe에서 절 번호에 없는 그림·필드·크기·판본 번호의 앞뒤 문맥을 대조한다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../77-_field_reference/design.md](../77-_field_reference/design.md) | 책갈피 번호가 없는 문구의 적격 여부 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. 실제 문자가 있는 보통체 줄이고 후보를 남은 줄에서 찾을 수 있어야 한다. 적용할 문구의 판정과 별개로 번호가 0이면 책갈피에 없어야 한다. 책갈피와 연결하는 양의 번호는 다른 쪽의 번호와 정확히 한 번 일치하고 실제 제목이 비어 있거나 후보의 문장과 일치해서는 안 된다.
2. 후보의 가로 범위와 겹치며 위쪽 간격이 0보다 크고 3.1pt 이내인 비공백 줄이 하나여야 한다. 두 줄의 문구와 서체, 문자 순번 및 배치를 확인한다.
3. 두 줄의 공통 외곽에 닿는 획·표·이미지가 있거나 별도 비공백 줄이 양의 면적으로 겹치면 거짓이다. 제목으로 오인된 행의 body 단서를 만들지 않을지에만 사용하며 줄을 직접 병합하지 않는다.
4. 해당 번호가 책갈피에 전혀 없을 때는 [../77-_field_reference/design.md](../77-_field_reference/design.md)에 두 줄·번호·규격을 준다. 참이면 [../72-_running_type/design.md](../72-_running_type/design.md)의 field에 참을 전달한다. 이 경우 외에는 앞서 정의한 0 또는 양의 번호의 조건 및 기존 문구 대조를 모두 적용한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| _number_in_prose-01 제외 | 실제 장 번호는 다른 쪽에 있고 수치나 참조문이 두 줄로 인쇄됐다. | 참이다. | 앞뒤 원문과 해당 규격의 책갈피를 대조한다. |
| _number_in_prose-02 유지 | 표·다른 표제·동일 쪽 책갈피·간격 초과·원문 단절 | 거짓이다. | 선·표·그림·추가 줄 및 책갈피의 위치와 개수를 바꾼다. |
| _number_in_prose-03 별도 문구 | 1.0, 512, 필드와 그림 번호가 임의의 절로 인식됨 | 책갈피가 없고 문구와 원문이 확인되면 참이다. | 번호와 같은 책갈피를 추가하고 판본·필드·그림 설명을 바꾼다. |
