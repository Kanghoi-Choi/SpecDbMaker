# spec_parser.structure.compose._code_label 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose._code_label`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: 무번호 SPDM 코드 표제와 직전에 배치된 행 번호의 원문·간격을 대조한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출. 제너레이터가 아니다.

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md#범위전제실행-환경)의 Python 3.12 가상환경과 도구 버전을 적용한다.

## 참조 계약

- [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md)의 `LayoutPage` 한 페이지의 배치 분석 결과
- [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md)의 `Line` 배치 분석의 줄
- [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md)의 `Fragment` 출력과 연결하는 원문 조각
- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)의 `Box` 가시 페이지 위치의 네 좌표
- [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md)의 `Char` PDF에서 직접 추출한 문자
- [../300-_spdm_label/design.md](../300-_spdm_label/design.md)의 일반 SPDM 표제 서식과 여백 번호 확인

## 사용 조건과 보장

- 사용 전 조건: 표제와 표를 읽은 쪽을 준다.
- 정상 완료 시 보장: 서식과 실제 문자 순서 및 간격이 일치하면 참이다.
- 실패 시 보장: 근거가 하나라도 맞지 않으면 거짓이다. 예상하지 않은 내부 예외는 전달한다.
- 호출자 책임: 입력 계약을 지키고 결과와 입력의 내부 자료를 불변으로 취급한다.

## 호출 정의

```python
def _code_label(page: LayoutPage, label: Line, box: Box) -> bool:
    ...
```

암묵적인 수신 객체와 기본값·가변 인자가 없다. 모든 인자는 위치 또는 이름으로 제공한다.

## 매개변수

### 필수 매개변수

- `page`
  - 타입: `LayoutPage`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 표제와 행 번호가 있는 쪽
- `label`
  - 타입: `Line`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 무번호 캡션 후보
- `box`
  - 타입: `Box`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 표 외곽

## 반환값

- 정확한 타입: `bool`
- 서식과 실제 문자 순서 및 간격이 일치하면 참이다.
- 근거가 하나라도 맞지 않으면 거짓이다. 예상하지 않은 내부 예외는 전달한다.

## 상태·외부 변화

입력의 내부 값까지 보존하고 지역 자료만 만든다. 파일·네트워크와 전역 상태에 영향을 주지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md) | `LayoutPage` 한 페이지의 배치 분석 결과 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md) | `Line` 배치 분석의 줄 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md) | `Fragment` 출력과 연결하는 원문 조각 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md) | `Box` 가시 페이지 위치의 네 좌표 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md) | `Char` PDF에서 직접 추출한 문자 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../300-_spdm_label/design.md](../300-_spdm_label/design.md) | SPDM 무번호 표제와 직전 여백 번호의 서체·인쇄 간격·문자 순번을 대조한다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../300-_spdm_label/design.md](../300-_spdm_label/design.md) | 공통 서체·간격·여백 번호·문자 대조 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. 두 코드 표명에 한해 [../300-_spdm_label/design.md](../300-_spdm_label/design.md)에 쪽·표제·표 외곽을 넘겨 다음을 확인한다. 정상 쪽에서 수평 content 원문과 줄 외곽·순번·텍스트가 같은 굵은 캡션이다. 정확히 SPDM request codes 또는 SPDM response codes이며 실제 연속 문자가 수평의 Helvetica-Bold 9pt다.
2. 줄 크기 9pt, 왼쪽 72.75pt와의 허용차는 각 0.01pt다. 표 왼쪽과 차이가 2.1pt 이내이고 표 윗변이 표제 아래 글자 크기 1.5배 초과 1.65배 이내에 있다. 상한은 1e-9pt 반올림 오차를 허용한다.
3. 표 왼쪽 바깥에서 윗변이 표제와 0.3pt와 반올림 오차 이내인 행 번호가 하나다. 같은 쪽 수평 content 양의 십진수 1~4자리로 첫 자리 0이 없고, 표제의 첫 문자 번호는 최대 19자리다. 번호의 모든 원문 ID는 음수 없이 표제 바로 앞까지 차례로 이어진다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| _code_label-01 정상 | 9pt 굵은 표제와 바로 앞 순번 | 참이다. | 원문과 여백 번호를 비교한다. |
| _code_label-02 보류 | 겹친 번호·다른 서체·잘못된 근거·거리 초과 | 거짓이다. | 허용차 양쪽과 ID·위치·회전을 변형한다. |
