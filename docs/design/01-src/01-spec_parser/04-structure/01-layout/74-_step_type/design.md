# spec_parser.structure.layout._step_type 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.layout._step_type`
- 구현 위치: [../../../../../../../src/spec_parser/structure/layout.py](../../../../../../../src/spec_parser/structure/layout.py)
- 동작: 처리 단계 번호의 보통체와 설명의 굵은체, 인접 줄 문자 순서를 확인한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출. 제너레이터가 아니다.

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md#범위전제실행-환경)의 Python 3.12 가상환경과 도구 버전을 적용한다.

## 참조 계약

- [../../../01-types/10-page/design.md](../../../01-types/10-page/design.md)의 `Page` 한 페이지의 추출 결과
- [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md)의 `Line` 배치 분석의 줄
- [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md)의 `Fragment` 출력과 연결하는 원문 조각
- [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md)의 `Char` PDF에서 직접 추출한 문자
- [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md)의 `Edge` 선·도형의 선 조각
- [../../../01-types/07-imagebox/design.md](../../../01-types/07-imagebox/design.md)의 `ImageBox` 픽셀을 담지 않는 이미지 위치
- [../../../01-types/08-tablecandidate/design.md](../../../01-types/08-tablecandidate/design.md)의 `TableCandidate` 해석 전의 표·셀 후보

## 사용 조건과 보장

- 사용 전 조건: 절차 문구와 번호가 있는 수평 줄 및 인접한 줄이다.
- 정상 완료 시 보장: 해당 쪽의 원문 글자·인쇄 간격·서체와 도형 간섭을 모두 확인하면 참이다.
- 실패 시 보장: 근거가 하나라도 맞지 않으면 거짓이다. 예상하지 않은 내부 예외는 전달한다.
- 호출자 책임: 입력 계약을 지키고 결과와 입력의 내부 자료를 불변으로 취급한다.

## 호출 정의

```python
def _step_type(page: Page, before: Line, item: Line, tail: Line | None) -> bool:
    ...
```

암묵적인 수신 객체와 기본값·가변 인자가 없다. 모든 인자는 위치 또는 이름으로 제공한다.

## 매개변수

### 필수 매개변수

- `page`
  - 타입: `Page`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 단계가 인쇄된 원본 쪽
- `before`
  - 타입: `Line`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 단계 직전의 안내 또는 앞 단계 마지막 줄
- `item`
  - 타입: `Line`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 단계의 번호와 문구
- `tail`
  - 타입: `Line | None`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 첫 단계만 뒤따르는 굵은 둘째 줄

## 반환값

- 정확한 타입: `bool`
- 해당 쪽의 원문 글자·인쇄 간격·서체와 도형 간섭을 모두 확인하면 참이다.
- 근거가 하나라도 맞지 않으면 거짓이다. 예상하지 않은 내부 예외는 전달한다.

## 상태·외부 변화

입력의 내부 값까지 보존하고 지역 자료만 만든다. 파일·네트워크와 전역 상태에 영향을 주지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/10-page/design.md](../../../01-types/10-page/design.md) | `Page` 한 페이지의 추출 결과 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md) | `Line` 배치 분석의 줄 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md) | `Fragment` 출력과 연결하는 원문 조각 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md) | `Char` PDF에서 직접 추출한 문자 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md) | `Edge` 선·도형의 선 조각 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/07-imagebox/design.md](../../../01-types/07-imagebox/design.md) | `ImageBox` 픽셀을 담지 않는 이미지 위치 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/08-tablecandidate/design.md](../../../01-types/08-tablecandidate/design.md) | `TableCandidate` 해석 전의 표·셀 후보 | 계약 확정·선언 준비 | 구현 착수 전 |

## 상세 동작

1. 정상 612×792pt 쪽이다. 번호 줄은 굵은체로 판정되며 9.95~10.03pt이고 x=90pt에서 시작한다. 실제 설명은 네 번째 글자부터 x=108pt에서 시작한다. 위치 허용차는 0.05pt다. 셋째 글자와 넷째 글자의 간격은 6.8~7pt다. 이 함수의 크기·위치·간격 경계 비교에는 반올림 오차 1e-9pt를 허용한다.
2. 앞줄은 보통체로 번호 줄과 7.5pt 떨어져 있다. 이어진 뒷줄이 있으면 굵은체로 x=108pt에서 시작하고 번호 줄과의 간격이 1.5pt다. 간격 허용차는 0.1pt다.
3. 각 줄의 동일한 외곽과 수평 content 원문, ID와 문자를 대조한다. 각 줄의 글자는 왼쪽이 엄격히 증가하고 한 문자씩 끊김 없이 인쇄한 순번을 가지며 위쪽과 크기는 0.01pt 이내에서 맞는다. 앞줄과 번호·점·공백만 ArialMT, 그 밖의 설명은 Arial-BoldMT다.
4. 앞줄 위부터 마지막 줄 아래까지 가로 72~543pt에 닿는 표·그림·선이 없어야 한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| _step_type-01 일치 | 앞줄과 순번이 이어진 분리 서체의 항목 | 참이다. | 두 판의 번호와 선택적인 뒤 이음 줄을 대조한다. |
| _step_type-02 보류 | 번호도 굵은체이거나 순번·간섭·들여쓰기·간격이 다름 | 거짓이다. | 서체와 간격 경계, 회전·표·다른 획을 바꾼다. |
