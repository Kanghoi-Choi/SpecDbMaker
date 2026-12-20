# spec_parser.structure.compose._registry_intro 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose._registry_intro`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: 등록 기관 표제와 표 사이의 두 줄 안내문을 확인한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출. 제너레이터가 아니다.

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md#범위전제실행-환경)의 Python 3.12 가상환경과 도구 버전을 적용한다.

## 참조 계약

- [../../../01-types/25-element/design.md](../../../01-types/25-element/design.md)의 `Element` 파싱한 문단·그림·표 등 요소
- [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md)의 `Fragment` 출력과 연결하는 원문 조각
- [../../../01-types/19-textcontent/design.md](../../../01-types/19-textcontent/design.md)의 `TextContent` 출력 텍스트

## 사용 조건과 보장

- 사용 전 조건: 표제와 안내문의 소속을 대조했다.
- 정상 완료 시 보장: 두 가지 지정 문형 중 하나와 두 줄의 위치·원문이 모두 일치하면 참이다.
- 실패 시 보장: 근거가 하나라도 맞지 않으면 거짓이다. 예상하지 않은 내부 예외는 전달한다.
- 호출자 책임: 입력 계약을 지키고 결과와 입력의 내부 자료를 불변으로 취급한다.

## 호출 정의

```python
def _registry_intro(parts: tuple[Element, ...], label: Fragment) -> bool:
    ...
```

암묵적인 수신 객체와 기본값·가변 인자가 없다. 모든 인자는 위치 또는 이름으로 제공한다.

## 매개변수

### 필수 매개변수

- `parts`
  - 타입: `tuple[Element, ...]`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 두 표 사이에 놓인 순서 그대로의 요소
- `label`
  - 타입: `Fragment`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 등록 기관 표제의 원문 근거

## 반환값

- 정확한 타입: `bool`
- 두 가지 지정 문형 중 하나와 두 줄의 위치·원문이 모두 일치하면 참이다.
- 근거가 하나라도 맞지 않으면 거짓이다. 예상하지 않은 내부 예외는 전달한다.

## 상태·외부 변화

입력의 내부 값까지 보존하고 지역 자료만 만든다. 파일·네트워크와 전역 상태에 영향을 주지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/25-element/design.md](../../../01-types/25-element/design.md) | `Element` 파싱한 문단·그림·표 등 요소 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md) | `Fragment` 출력과 연결하는 원문 조각 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/19-textcontent/design.md](../../../01-types/19-textcontent/design.md) | `TextContent` 출력 텍스트 | 계약 확정·선언 준비 | 구현 착수 전 |

## 상세 동작

1. 별도 표제 없는 문단 한두 개의 표시를 공백 하나로 이어 붙인다. For algorithm encoding in extended algorithm fields, 뒤에 consult the respective registry or standards body가 오며 unless otherwise specified는 그 앞에서 쉼표와 함께 나타나거나 그 뒤에 나타나야 한다. 문장은 마침표로 닫힌다.
2. 표제와 같은 쪽의 수평 본문 두 줄이고 각각 문자 ID가 있어야 한다. 왼쪽 차이 0.01pt 이하, 표제부터 매 줄 사이의 간격이 양수이고 12pt 이하다. 좌표 허용 오차는 1e-9pt다.
3. 두 줄의 원문을 공백 하나로 이어 표시와 대조한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| _registry_intro-01 허용 문형 | 두 문형 각각 한 문단 또는 두 문단 | 표시와 원문 및 위치가 같으면 참이다. | 두 문형과 줄 간격 경계값을 대조한다. |
| _registry_intro-02 개입 | 다른 문단, 목록, 각주, 원문 일부 누락 | 거짓이다. | 종류, 내용, 위치를 바꾸어 확인한다. |
