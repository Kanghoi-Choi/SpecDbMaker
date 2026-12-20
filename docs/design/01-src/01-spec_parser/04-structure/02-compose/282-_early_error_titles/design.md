# spec_parser.structure.compose._early_error_titles 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose._early_error_titles`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: 한 절의 초기 오류 응답 표 전체를 대조하여 각 표의 시작 중 표제가 빠진 곳과 기대 문구를 찾는다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출. 제너레이터가 아니다.

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md#범위전제실행-환경)의 Python 3.12 가상환경과 도구 버전을 적용한다.

## 참조 계약

- [../../../01-types/25-element/design.md](../../../01-types/25-element/design.md)의 `Element` 파싱한 문단·그림·표 등 요소
- [../../../01-types/22-tablecontent/design.md](../../../01-types/22-tablecontent/design.md)의 `TableContent` 표의 의미 구조
- [../../../01-types/19-textcontent/design.md](../../../01-types/19-textcontent/design.md)의 `TextContent` 출력 텍스트
- [../../../01-types/21-cell/design.md](../../../01-types/21-cell/design.md)의 `Cell` 병합·중첩을 표현하는 표 셀
- [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md)의 `Fragment` 출력과 연결하는 원문 조각
- [../../../01-types/23-merge/design.md](../../../01-types/23-merge/design.md)의 `Merge` 페이지·사람 병합의 계보
- [../252-_error_rows/design.md](../252-_error_rows/design.md)의 오류 응답 표의 모든 칸이 단일 머리행을 둔 직사각형인지 확인하고 실제 행·열 순으로 읽는다.
- [../281-_early_error_rows/design.md](../281-_early_error_rows/design.md)의 SPDM 1.1의 오류 응답 표 다섯 개의 필드와 상호 인용을 대조해 기대 표제의 순서를 확인한다.

## 사용 조건과 보장

- 사용 전 조건: 병합 전이며 제목이 모호하거나 참조·판독 실패가 있는 표는 묶음 전체를 보류했다.
- 정상 완료 시 보장: 기존 표제가 없는 시작 표의 ID에서 해당 문구로 가는 사전을 반환한다.
- 실패 시 보장: 일치하지 않거나 대상이 없으면 빈 사전이다. 예상하지 않은 내부 예외는 전달한다.
- 호출자 책임: 입력 계약을 지키고 결과와 입력의 내부 자료를 불변으로 취급한다.

## 호출 정의

```python
def _early_error_titles(tables: tuple[Element, ...]) -> dict[str, str]:
    ...
```

암묵적인 수신 객체와 기본값·가변 인자가 없다. 모든 인자는 위치 또는 이름으로 제공한다.

## 매개변수

### 필수 매개변수

- `tables`
  - 타입: `tuple[Element, ...]`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 확정 절에 속한 모든 표를 원문 순으로 놓은 값

## 반환값

- 정확한 타입: `dict[str, str]`
- 기존 표제가 없는 시작 표의 ID에서 해당 문구로 가는 사전을 반환한다.
- 일치하지 않거나 대상이 없으면 빈 사전이다. 예상하지 않은 내부 예외는 전달한다.

## 상태·외부 변화

입력의 내부 값까지 보존하고 지역 자료만 만든다. 파일·네트워크와 전역 상태에 영향을 주지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/25-element/design.md](../../../01-types/25-element/design.md) | `Element` 파싱한 문단·그림·표 등 요소 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/22-tablecontent/design.md](../../../01-types/22-tablecontent/design.md) | `TableContent` 표의 의미 구조 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/19-textcontent/design.md](../../../01-types/19-textcontent/design.md) | `TextContent` 출력 텍스트 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/21-cell/design.md](../../../01-types/21-cell/design.md) | `Cell` 병합·중첩을 표현하는 표 셀 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md) | `Fragment` 출력과 연결하는 원문 조각 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/23-merge/design.md](../../../01-types/23-merge/design.md) | `Merge` 페이지·사람 병합의 계보 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../252-_error_rows/design.md](../252-_error_rows/design.md) | 오류 응답 표의 모든 칸이 단일 머리행을 둔 직사각형인지 확인하고 실제 행·열 순으로 읽는다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../252-_error_rows/design.md](../252-_error_rows/design.md) | 호출 결과와 보류 조건 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../281-_early_error_rows/design.md](../281-_early_error_rows/design.md) | SPDM 1.1의 오류 응답 표 다섯 개의 필드와 상호 인용을 대조해 기대 표제의 순서를 확인한다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../281-_early_error_rows/design.md](../281-_early_error_rows/design.md) | 다섯 표의 실제 코드·인용·필드 및 기관 순서 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. 같은 절에 속한 대상 표이고 불확실·관련 요소·병합이 없으며 첫 조각은 evidence여야 한다. 단일 머리와 전체 행이 판독되고 각 칸의 글자 근거가 있으며 그 쪽의 수평 원문이어야 한다.
2. 직전 표와 머리가 같은 연속 조각은 표제가 없고 바로 다음 쪽이어야 하며 둘까지만 한 묶음으로 본다. 실제 병합 없이 첫 조각과 나머지 데이터 행을 함께 대조한다.
3. 전체 필드와 인용이 확인한 다섯 표제와 기존 표제 및 그 단일 원문이 순서대로 일치하고 표제의 표지가 없을 때만, 시작 조각 중 표제와 매핑이 모두 없는 표를 고른다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| _early_error_titles-01 시작 | 일부만 표제가 있고 두 쪽에 걸친 표도 있음 | 미연결 첫 조각에만 문구가 있다. | 인쇄된 머리글·셀 배열과 각 결과의 표 ID를 대조한다. |
| _early_error_titles-02 보류 | 다른 절·미판독·일부 수직 원문·기존 표제 충돌·건너뛴 쪽 | 빈 사전이다. | 조각 증거·머리·기존 표제·쪽을 바꾼다. |
