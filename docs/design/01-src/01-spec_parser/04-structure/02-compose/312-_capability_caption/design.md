# spec_parser.structure.compose._capability_caption 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose._capability_caption`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: 기능 조회 메시지의 버전 설명과 코드 표 참조로 SPDM 무번호 표제를 연결할지 판정한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출. 제너레이터가 아니다.

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md#범위전제실행-환경)의 Python 3.12 가상환경과 도구 버전을 적용한다.

## 참조 계약

- [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md)의 `LayoutPage` 한 페이지의 배치 분석 결과
- [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md)의 `Line` 배치 분석의 줄
- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)의 `Box` 가시 페이지 위치의 네 좌표
- [../301-_spdm_columns/design.md](../301-_spdm_columns/design.md)의 SPDM 표제 직후 또는 쪽 첫 글자부터 인쇄된 열 순서로 대조하여 연속된 첫 행들을 반환한다.
- [../305-_wide_table/design.md](../305-_wide_table/design.md)의 SPDM 무번호 제목과 표 사이의 간격·간섭 및 첫 행의 실제 높이를 확인한다.
- [../311-_capability_break/design.md](../311-_capability_break/design.md)의 두 줄만 나온 기능 응답 표의 다음 쪽 반복 머리와 코드 행을 원문에서 확인한다.

## 사용 조건과 보장

- 사용 전 조건: 확정된 네 열 표와 한 줄 무번호 제목을 받는다.
- 정상 완료 시 보장: 같은 쪽 또는 쪽 경계의 요청·응답 코드와 제목의 인쇄가 맞으면 참이다.
- 실패 시 보장: 근거가 하나라도 맞지 않으면 거짓이다. 예상하지 않은 내부 예외는 전달한다.
- 호출자 책임: 입력 계약을 지키고 결과와 입력의 내부 자료를 불변으로 취급한다.

## 호출 정의

```python
def _capability_caption(
    page: LayoutPage, label: Line, box: Box, cells: tuple[Box, ...], following: LayoutPage | None,
) -> bool:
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
- `cells`
  - 타입: `tuple[Box, ...]`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 표 안쪽 코드 배경 등을 구분한 뒤 확정된 실제 칸
- `following`
  - 타입: `LayoutPage | None`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 추출 실패와 범위 제외 절이 없는 바로 다음 쪽 또는 None

## 반환값

- 정확한 타입: `bool`
- 같은 쪽 또는 쪽 경계의 요청·응답 코드와 제목의 인쇄가 맞으면 참이다.
- 근거가 하나라도 맞지 않으면 거짓이다. 예상하지 않은 내부 예외는 전달한다.

## 상태·외부 변화

입력의 내부 값까지 보존하고 지역 자료만 만든다. 파일·네트워크와 전역 상태에 영향을 주지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md) | `LayoutPage` 한 페이지의 배치 분석 결과 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md) | `Line` 배치 분석의 줄 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md) | `Box` 가시 페이지 위치의 네 좌표 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../301-_spdm_columns/design.md](../301-_spdm_columns/design.md) | SPDM 표제 직후 또는 쪽 첫 글자부터 인쇄된 열 순서로 대조하여 연속된 첫 행들을 반환한다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../301-_spdm_columns/design.md](../301-_spdm_columns/design.md) | 호출 결과와 보류 조건 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../305-_wide_table/design.md](../305-_wide_table/design.md) | SPDM 무번호 제목과 표 사이의 간격·간섭 및 첫 행의 실제 높이를 확인한다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../305-_wide_table/design.md](../305-_wide_table/design.md) | 호출 결과와 보류 조건 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../311-_capability_break/design.md](../311-_capability_break/design.md) | 두 줄만 나온 기능 응답 표의 다음 쪽 반복 머리와 코드 행을 원문에서 확인한다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../311-_capability_break/design.md](../311-_capability_break/design.md) | 두 쪽의 반복 머리와 코드 원문 독립 판정 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. 제목이 GET_CAPABILITIES request message format 또는 Successful CAPABILITIES response message format이며 넓은 간격의 표제 조건을 만족한다.
2. 머리 원문은 Byteoffset, Field, Size(bytes), Description이며 첫 행은 0, SPDMVersion, 1과 Shall be theSPDMVersionas described inSPDM version.이다. 다음은 1, RequestResponseCode, 1 및 요청 0xE1=GET_CAPABILITIES. SeeTable 4 — SPDM request codes. 또는 응답 0x61=CAPABILITIES. SeeTable 5 — SPDM response codes.다. 공백은 인쇄 문자의 실제 값만 비교한다.
3. 44칸인 표는 첫 세 행을 한 번에 확인한다. 응답만 8칸인 경우 같은 쪽에서 두 행을 확인한 뒤, 승인된 다음 쪽의 맨 앞에서 이어진 반복 머리와 코드 행이 정확히 같은 조합인지 본다. 후속 조각 병합은 원래 연결 판정을 유지한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| _capability_caption-01 일치 | 네 개의 기능 요청·응답 표제 | 참이다. | 1.2.0과 1.2.1의 표제 원문, 쪽과 반복 머리의 차이를 비교한다. |
| _capability_caption-02 보류 | 표가 나뉜 요청, 코드와 버전·참조 불일치, 후속 쪽 없음 | 거짓이다. | 응답과 요청 이름을 바꾸고 머리·필드·버전·설명 문자열을 변형한다. |
