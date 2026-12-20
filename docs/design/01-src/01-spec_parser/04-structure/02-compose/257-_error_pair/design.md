# spec_parser.structure.compose._error_pair 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose._error_pair`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: 오류 응답 표제가 앞 표의 끝과 다음 표의 구조·위치에 동시에 맞는지 판단한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출. 제너레이터가 아니다.

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md#범위전제실행-환경)의 Python 3.12 가상환경과 도구 버전을 적용한다.

## 참조 계약

- [../../../01-types/25-element/design.md](../../../01-types/25-element/design.md)의 `Element` 파싱한 문단·그림·표 등 요소
- [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md)의 `LayoutPage` 한 페이지의 배치 분석 결과
- [../../../01-types/22-tablecontent/design.md](../../../01-types/22-tablecontent/design.md)의 `TableContent` 표의 의미 구조
- [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md)의 `Fragment` 출력과 연결하는 원문 조각
- [../../../01-types/19-textcontent/design.md](../../../01-types/19-textcontent/design.md)의 `TextContent` 출력 텍스트
- [../255-_error_label/design.md](../255-_error_label/design.md)의 앞 표 아래의 표제와 원래 줄, 여백 번호, 문자별 대응을 대조한다.
- [../256-_registry_intro/design.md](../256-_registry_intro/design.md)의 등록 기관 표제와 표 사이의 두 줄 안내문을 확인한다.
- [../253-_error_tables/design.md](../253-_error_tables/design.md)의 오류 응답 표제 세 종류별로 앞 표의 끝과 다음 표의 열 이름·필드 순서를 대조한다.

## 사용 조건과 보장

- 사용 전 조건: 표 추출에 성공했고 참조·위치·모호성 충돌이 없는 이웃한 표 쌍이다.
- 정상 완료 시 보장: 표제 이동이 유일한 세 경우에만 참이다. 요소와 배치를 변경하지 않는다.
- 실패 시 보장: 근거가 하나라도 맞지 않으면 거짓이다. 예상하지 않은 내부 예외는 전달한다.
- 호출자 책임: 입력 계약을 지키고 결과와 입력의 내부 자료를 불변으로 취급한다.

## 호출 정의

```python
def _error_pair(
    source: Element, target: Element, between: tuple[Element, ...], first: LayoutPage, last: LayoutPage,
) -> bool:
    ...
```

암묵적인 수신 객체와 기본값·가변 인자가 없다. 모든 인자는 위치 또는 이름으로 제공한다.

## 매개변수

### 필수 매개변수

- `source`
  - 타입: `Element`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 현재 표제를 가진 앞 표
- `target`
  - 타입: `Element`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 다음 표
- `between`
  - 타입: `tuple[Element, ...]`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 사이에 있는 모든 요소
- `first`
  - 타입: `LayoutPage`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 앞 표의 쪽
- `last`
  - 타입: `LayoutPage`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 다음 표의 쪽

## 반환값

- 정확한 타입: `bool`
- 표제 이동이 유일한 세 경우에만 참이다. 요소와 배치를 변경하지 않는다.
- 근거가 하나라도 맞지 않으면 거짓이다. 예상하지 않은 내부 예외는 전달한다.

## 상태·외부 변화

입력의 내부 값까지 보존하고 지역 자료만 만든다. 파일·네트워크와 전역 상태에 영향을 주지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/25-element/design.md](../../../01-types/25-element/design.md) | `Element` 파싱한 문단·그림·표 등 요소 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md) | `LayoutPage` 한 페이지의 배치 분석 결과 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/22-tablecontent/design.md](../../../01-types/22-tablecontent/design.md) | `TableContent` 표의 의미 구조 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md) | `Fragment` 출력과 연결하는 원문 조각 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/19-textcontent/design.md](../../../01-types/19-textcontent/design.md) | `TextContent` 출력 텍스트 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../255-_error_label/design.md](../255-_error_label/design.md) | 앞 표 아래의 표제와 원래 줄, 여백 번호, 문자별 대응을 대조한다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../255-_error_label/design.md](../255-_error_label/design.md) | 이동할 단일 표제의 근거와 문자별 대응 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../256-_registry_intro/design.md](../256-_registry_intro/design.md) | 등록 기관 표제와 표 사이의 두 줄 안내문을 확인한다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../256-_registry_intro/design.md](../256-_registry_intro/design.md) | 등록 기관 안내문 이외의 중간 요소 차단 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../253-_error_tables/design.md](../253-_error_tables/design.md) | 오류 응답 표제 세 종류별로 앞 표의 끝과 다음 표의 열 이름·필드 순서를 대조한다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../253-_error_tables/design.md](../253-_error_tables/design.md) | 양쪽 표 구조와 필드 배열·값 대조 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. 같은 쪽 또는 바로 다음 쪽이고 크기가 같으며 양쪽 배치가 정상이어야 한다. 두 표와 사이 요소 모두 같은 확정 절의 병합·참조·불확실성 없는 대상이고 근거가 있어야 한다. 뒤 표는 자기 쪽의 근거만 있고 표제와 매핑이 없다.
2. 앞 표의 표제를 실제 줄과 대조한다. 번호가 없는 표제는 그대로 쓴다. 맨 앞에 Table, 0으로 시작하지 않는 1~4자리 양의 ASCII 번호, 줄표가 각 일반 공백 하나씩을 사이와 끝에 두고 붙은 경우에만 이 접두사를 판정용 이름에서 뺀다. 등록 기관 이름은 두 줄 안내문을 요구한다. 그 외에는 사이 요소가 없어야 하며 다음 쪽의 표만 허용한다.
3. 뒤 표의 왼쪽은 표제와, 오른쪽은 앞 표와 각각 2pt 이내의 차이만 허용한다. 같은 쪽은 안내문 끝과 표 사이 6~10pt, 다음 쪽은 앞쪽 중간 이후에 끝나고 다음 쪽 위 15% 안에서 시작해야 한다. 좌표 허용 오차는 1e-9pt다.
4. 표제에 맞는 양쪽 머리와 항목, 값의 순서를 검사한 결과를 반환한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| _error_pair-01 세 유형 | 번호 없는 표제, 같은 쪽의 안내문 또는 다음 쪽의 필드 표 | 제목과 셀 구조가 일치하면 참이다. | SPDM 1.1.3, 1.2.2, 1.3.0 및 1.4.0의 표 구성을 대조한다. |
| _error_pair-02 충돌 | 잘못된 쪽, 다른 소속, 이미 붙은 제목, 끼어든 요소, 불확실한 표 | 거짓이다. | 배치 실패·거리·관계·제목·셀을 하나씩 바꾼다. |
