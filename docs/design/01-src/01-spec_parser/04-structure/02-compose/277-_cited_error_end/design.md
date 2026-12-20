# spec_parser.structure.compose._cited_error_end 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose._cited_error_end`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: 마지막 오류 표 조각의 소속을 이웃 표의 표제와 실제 셀 인용으로 확인한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출. 제너레이터가 아니다.

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md#범위전제실행-환경)의 Python 3.12 가상환경과 도구 버전을 적용한다.

## 참조 계약

- [../../../01-types/25-element/design.md](../../../01-types/25-element/design.md)의 `Element` 파싱한 문단·그림·표 등 요소
- [../../../01-types/22-tablecontent/design.md](../../../01-types/22-tablecontent/design.md)의 `TableContent` 표의 의미 구조
- [../../../01-types/19-textcontent/design.md](../../../01-types/19-textcontent/design.md)의 `TextContent` 출력 텍스트
- [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md)의 `Fragment` 출력과 연결하는 원문 조각
- [../../../01-types/21-cell/design.md](../../../01-types/21-cell/design.md)의 `Cell` 병합·중첩을 표현하는 표 셀
- [../../../01-types/23-merge/design.md](../../../01-types/23-merge/design.md)의 `Merge` 페이지·사람 병합의 계보
- [../252-_error_rows/design.md](../252-_error_rows/design.md)의 오류 응답 표의 모든 칸이 단일 머리행을 둔 직사각형인지 확인하고 실제 행·열 순으로 읽는다.
- [../276-_error_citations/design.md](../276-_error_citations/design.md)의 실제 오류 코드 표의 세 인용 번호와 다음 응답 지연 표의 필드 및 설명을 대조한다.

## 사용 조건과 보장

- 사용 전 조건: 같은 크기의 정상 쪽에서 인접 표가 확정됐으며 사이의 요소·모호한 영역과 표 추출 실패가 없다.
- 정상 완료 시 보장: 완전한 인용과 실제 후속 표가 뒷받침하는 마지막 조각이면 참이다. 실제 병합은 별도 격자 및 여백 확인이 필요하다.
- 실패 시 보장: 근거가 하나라도 맞지 않으면 거짓이다. 예상하지 않은 내부 예외는 전달한다.
- 호출자 책임: 입력 계약을 지키고 결과와 입력의 내부 자료를 불변으로 취급한다.

## 호출 정의

```python
def _cited_error_end(left: Element, right: Element, neighbor: Element, page: int) -> bool:
    ...
```

암묵적인 수신 객체와 기본값·가변 인자가 없다. 모든 인자는 위치 또는 이름으로 제공한다.

## 매개변수

### 필수 매개변수

- `left`
  - 타입: `Element`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 앞쪽의 마지막 표
- `right`
  - 타입: `Element`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 뒤쪽의 첫 무표제 조각
- `neighbor`
  - 타입: `Element`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 앞 또는 뒤의 인용 대조 표
- `page`
  - 타입: `int`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 앞 표 끝의 물리 쪽

## 반환값

- 정확한 타입: `bool`
- 완전한 인용과 실제 후속 표가 뒷받침하는 마지막 조각이면 참이다. 실제 병합은 별도 격자 및 여백 확인이 필요하다.
- 근거가 하나라도 맞지 않으면 거짓이다. 예상하지 않은 내부 예외는 전달한다.

## 상태·외부 변화

입력의 내부 값까지 보존하고 지역 자료만 만든다. 파일·네트워크와 전역 상태에 영향을 주지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/25-element/design.md](../../../01-types/25-element/design.md) | `Element` 파싱한 문단·그림·표 등 요소 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/22-tablecontent/design.md](../../../01-types/22-tablecontent/design.md) | `TableContent` 표의 의미 구조 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/19-textcontent/design.md](../../../01-types/19-textcontent/design.md) | `TextContent` 출력 텍스트 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md) | `Fragment` 출력과 연결하는 원문 조각 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/21-cell/design.md](../../../01-types/21-cell/design.md) | `Cell` 병합·중첩을 표현하는 표 셀 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/23-merge/design.md](../../../01-types/23-merge/design.md) | `Merge` 페이지·사람 병합의 계보 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../252-_error_rows/design.md](../252-_error_rows/design.md) | 오류 응답 표의 모든 칸이 단일 머리행을 둔 직사각형인지 확인하고 실제 행·열 순으로 읽는다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../252-_error_rows/design.md](../252-_error_rows/design.md) | 호출 결과와 보류 조건 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../276-_error_citations/design.md](../276-_error_citations/design.md) | 실제 오류 코드 표의 세 인용 번호와 다음 응답 지연 표의 필드 및 설명을 대조한다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../276-_error_citations/design.md](../276-_error_citations/design.md) | 세 인용과 실제 오류·지연 필드의 대응 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. 세 표는 같은 확정 절의 대상 표이며 불확실·관련 요소가 없어야 한다. 뒤쪽 조각에는 표제나 병합이 없어야 한다.
2. 다섯 열의 코드 표라면 뒤에 오는 응답 지연 표가 이웃한다. 나머지는 이웃한 앞쪽 코드 표에 이어 같은 쪽에서 시작한 응답 지연 표다. 오류 코드 표는 이미 둘 이상의 조각이 이어져야 하고 지연 표에는 아직 병합이 없어야 한다. 코드 표 다음의 지연 표는 마지막 조각 쪽 또는 그다음 쪽에 시작한다.
3. 두 표제는 하나씩 해당 표 시작 쪽에 인쇄돼 수평 원문과 일치하고 번호가 하나 증가해야 한다. 세 표의 실제 행을 복원하고 이웃한 표의 모든 칸에 수평 원문이 있는지 확인한다.
4. 코드 표의 마지막 1~7개 데이터 행은 0x43 또는 0x45에서 시작하거나, 응답 지연 표의 마지막 한 행만 이어져야 한다. 뒤에서 반복한 머리행을 한 번만 남긴 다음 오류 코드 전체와 실제 응답 지연 행 및 세 인용을 대조한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| _cited_error_end-01 인접 표 | 이전 쪽의 누적 코드 표와 끝 행 또는 지연 표의 끝 한 행 | 독립적 인용 확인에 성공하면 참이다. | 실제 표와 이웃 표의 표제·근거·필드를 대조한다. |
| _cited_error_end-02 보류 | 근거 손상·병합 없는 코드 표·중복이나 다른 절 | 거짓이다. | 분할 쪽, 이전 인용, 번호 또는 표제 근거를 바꾼다. |
