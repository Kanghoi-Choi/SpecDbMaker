# spec_parser.structure.compose._numbered_error_position 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose._numbered_error_position`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: 오류 표제의 앞 번호와 양쪽 표의 가로 위치 및 쪽 전환 간격을 대조한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출. 제너레이터가 아니다.

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md#범위전제실행-환경)의 Python 3.12 가상환경과 도구 버전을 적용한다.

## 참조 계약

- [../../../01-types/25-element/design.md](../../../01-types/25-element/design.md)의 `Element` 파싱한 문단·그림·표 등 요소
- [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md)의 `Fragment` 출력과 연결하는 원문 조각
- [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md)의 `LayoutPage` 한 페이지의 배치 분석 결과
- [../../../01-types/19-textcontent/design.md](../../../01-types/19-textcontent/design.md)의 `TextContent` 출력 텍스트
- [../../../01-types/18-textmap/design.md](../../../01-types/18-textmap/design.md)의 `TextMap` 출력 문자와 원문의 대응

## 사용 조건과 보장

- 사용 전 조건: 표 두 개와 한 줄 표제 및 선택적 안내문이 같은 확정 절에 있다. 두 쪽의 크기와 읽기 순서를 확인했다.
- 정상 완료 시 보장: 앞 제목 및 표 위치와 다음 표 시작 좌표가 대응하면 참이다.
- 실패 시 보장: 근거가 하나라도 맞지 않으면 거짓이다. 예상하지 않은 내부 예외는 전달한다.
- 호출자 책임: 입력 계약을 지키고 결과와 입력의 내부 자료를 불변으로 취급한다.

## 호출 정의

```python
def _numbered_error_position(
    source: Element, label: Element, note: Element | None, target: Element,
    first: LayoutPage, last: LayoutPage, centered: bool, number: int, name: str,
) -> bool:
    ...
```

암묵적인 수신 객체와 기본값·가변 인자가 없다. 모든 인자는 위치 또는 이름으로 제공한다.

## 매개변수

### 필수 매개변수

- `source`
  - 타입: `Element`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 표제 앞의 표
- `label`
  - 타입: `Element`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 표제 문단
- `note`
  - 타입: `Element | None`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 등록 기관 안내문 또는 없음
- `target`
  - 타입: `Element`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 표제가 가리키는 후보 표
- `first`
  - 타입: `LayoutPage`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 앞 표와 표제가 있는 배치
- `last`
  - 타입: `LayoutPage`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 후보 표 첫 부분의 배치
- `centered`
  - 타입: `bool`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 표제의 중앙 정렬 여부
- `number`
  - 타입: `int`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 현재 표의 번호
- `name`
  - 타입: `str`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 번호와 줄표를 제거한 제목

## 반환값

- 정확한 타입: `bool`
- 앞 제목 및 표 위치와 다음 표 시작 좌표가 대응하면 참이다.
- 근거가 하나라도 맞지 않으면 거짓이다. 예상하지 않은 내부 예외는 전달한다.

## 상태·외부 변화

입력의 내부 값까지 보존하고 지역 자료만 만든다. 파일·네트워크와 전역 상태에 영향을 주지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/25-element/design.md](../../../01-types/25-element/design.md) | `Element` 파싱한 문단·그림·표 등 요소 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md) | `Fragment` 출력과 연결하는 원문 조각 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md) | `LayoutPage` 한 페이지의 배치 분석 결과 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/19-textcontent/design.md](../../../01-types/19-textcontent/design.md) | `TextContent` 출력 텍스트 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/18-textmap/design.md](../../../01-types/18-textmap/design.md) | `TextMap` 출력 문자와 원문의 대응 | 계약 확정·선언 준비 | 구현 착수 전 |

## 상세 동작

1. 612×792pt인 쪽에서 두 표의 왼끝은 73.125pt에서 0.375pt 이내, 오른끝은 538.875pt다. 제목이 오른쪽을 넘어가지 않으며 번호는 2 이상이다. 좌표 허용차는 0.01pt에 1e-9pt를 더한 값이다.
2. 앞 표제가 있다면 같은 쪽의 실제 수평 원문과 문자별 대응으로 확인한 바로 전 번호여야 한다. 등록 기관 앞에는 응답 지연 표제, 공급자 앞에는 등록 기관 표제가 온다. 응답 지연은 앞에 표제 없는 오류 코드 끝 부분만 허용한다.
   - 공급자 앞의 등록 기관 표제는 반드시 있어야 한다. 안내문이 표제와 기관 표 사이에 올 수 있어 표제만 바로 전 쪽에 있기도 하다. 이때 표제의 아래가 쪽 높이의 75% 이상이고 그 쪽의 원문 순번이 표제 전체에서 연속한 경우에만 허용한다.
3. 안내문이 있으면 그 마지막 줄, 없으면 제목의 아래와 표 사이 간격은 중앙 표제에서 8.106pt이고 왼쪽 표제에서 14.634pt다. 안내문의 아래가 쪽 높이의 80% 이상이고 다음 쪽의 표가 91.125pt에서 시작해도 된다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| _numbered_error_position-01 대응 | 앞 표제 유무와 안내문 위치가 다른 표 | 폭과 번호·위치가 모두 맞으면 참이다. | 같은 쪽, 다음 쪽을 나눠 본다. |
| _numbered_error_position-02 보류 | 다른 앞 번호나 제목, 다른 폭·높이 또는 간격 | 거짓이다. | 경계 안팎의 값을 확인한다. |
| _numbered_error_position-03 이전 쪽 | 등록 기관 표제가 앞 쪽 아래에 있고 기관 격자와 공급자 제목은 다음 쪽에 있음 | 한 쪽 차이와 원문 매핑이 명백하면 참이다. | 1.2.0의 99~100쪽 및 1.2.1의 101~102쪽과 이전 번호·원문·쪽 차이 반례를 대조한다. |
