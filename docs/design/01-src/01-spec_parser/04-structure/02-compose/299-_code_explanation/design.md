# spec_parser.structure.compose._code_explanation 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose._code_explanation`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: SPDM 응답 코드 설명 두 줄의 단일 강조 구간과 배경 도형을 확인한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출. 제너레이터가 아니다.

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md#범위전제실행-환경)의 Python 3.12 가상환경과 도구 버전을 적용한다.

## 참조 계약

- [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md)의 `LayoutPage` 한 페이지의 배치 분석 결과
- [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md)의 `Line` 배치 분석의 줄
- [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md)의 `Fragment` 출력과 연결하는 원문 조각
- [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md)의 `Char` PDF에서 직접 추출한 문자
- [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md)의 `Edge` 선·도형의 선 조각
- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)의 `Box` 가시 페이지 위치의 네 좌표
- [../14-_source_sequence/design.md](../14-_source_sequence/design.md)의 한 페이지 안에서 실제 원문 문자 번호의 연속성을 검사한다.
- [../73-_rounded_frame/design.md](../73-_rounded_frame/design.md)의 네 변과 둥근 모서리가 하나의 사각형을 이루는지 확인한다.

## 사용 조건과 보장

- 사용 전 조건: 응답 코드 절의 설명 두 줄을 원문 순서로 받는다.
- 정상 완료 시 보장: 인쇄 문자와 강조 구간 및 선의 구성이 일치하면 참이다.
- 실패 시 보장: 근거가 하나라도 맞지 않으면 거짓이다. 예상하지 않은 내부 예외는 전달한다.
- 호출자 책임: 입력 계약을 지키고 결과와 입력의 내부 자료를 불변으로 취급한다.

## 호출 정의

```python
def _code_explanation(page: LayoutPage, first: Line, last: Line, token: str) -> bool:
    ...
```

암묵적인 수신 객체와 기본값·가변 인자가 없다. 모든 인자는 위치 또는 이름으로 제공한다.

## 매개변수

### 필수 매개변수

- `page`
  - 타입: `LayoutPage`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 해당 설명의 원문 쪽
- `first`
  - 타입: `Line`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 첫 줄
- `last`
  - 타입: `Line`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 둘째 줄
- `token`
  - 타입: `str`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 제자리에서 인쇄된 강조 문구

## 반환값

- 정확한 타입: `bool`
- 인쇄 문자와 강조 구간 및 선의 구성이 일치하면 참이다.
- 근거가 하나라도 맞지 않으면 거짓이다. 예상하지 않은 내부 예외는 전달한다.

## 상태·외부 변화

입력의 내부 값까지 보존하고 지역 자료만 만든다. 파일·네트워크와 전역 상태에 영향을 주지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md) | `LayoutPage` 한 페이지의 배치 분석 결과 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md) | `Line` 배치 분석의 줄 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md) | `Fragment` 출력과 연결하는 원문 조각 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md) | `Char` PDF에서 직접 추출한 문자 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md) | `Edge` 선·도형의 선 조각 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md) | `Box` 가시 페이지 위치의 네 좌표 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../14-_source_sequence/design.md](../14-_source_sequence/design.md) | 한 페이지 안에서 실제 원문 문자 번호의 연속성을 검사한다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../14-_source_sequence/design.md](../14-_source_sequence/design.md) | 호출 결과와 보류 조건 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../73-_rounded_frame/design.md](../73-_rounded_frame/design.md) | 네 변과 둥근 모서리가 하나의 사각형을 이루는지 확인한다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../73-_rounded_frame/design.md](../73-_rounded_frame/design.md) | 호출 결과와 보류 조건 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. 쪽 내 수평 content 조각의 실제 문자·순번과 원문, 공백을 제외한 줄 내용을 확인한다. 전체 실제 문자는 같은 쪽에서 끊김 없이 이어지고, 줄 크기는 9pt, 윗변 차이는 13.5pt다. 크기·간격 비교는 0.01pt에 반올림 1e-9pt까지 허용한다.
2. 수평 Helvetica 9pt가 아닌 글자를 순서대로 모으면 첫 줄의 Request Response Code, 둘째 줄의 ERROR 또는 첫 줄의 Implementation requirement 하나가 연속적으로 인쇄되어 있다. 앞 두 종류는 Menlo-Regular 7.65pt, 마지막은 Helvetica-Bold 9pt다.
3. 첫 줄의 위 2pt부터 둘째 줄의 아래 2pt까지 모든 획을 모은다. 굵은체에는 획이 없다. 고정폭은 정확히 여덟 획의 둥근 상자가 강조 구간의 모든 글자를 엄격히 포함한다. 높이 11.965pt, 양쪽 글자 끝과의 여백은 각각 3.06pt다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| _code_explanation-01 정상 | 두 고정폭 코드와 굵은 머리 이름 | 각 쌍에서 참이다. | 실제 25·26쪽의 글꼴과 선을 확인한다. |
| _code_explanation-02 보류 | 배경 누락·다른 강조·다른 쪽 순번·혼합 서체·위치 오류 | 거짓이다. | 순서와 범위, 획, 문자 정보를 변형한다. |
