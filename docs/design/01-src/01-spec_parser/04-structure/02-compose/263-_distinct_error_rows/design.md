# spec_parser.structure.compose._distinct_error_rows 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose._distinct_error_rows`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: 이어질 수 없는 오류 응답 표의 제목 쌍과 실제 필드·값·설명을 대조한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출. 제너레이터가 아니다.

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md#범위전제실행-환경)의 Python 3.12 가상환경과 도구 버전을 적용한다.

## 참조 계약

- [../../../01-types/22-tablecontent/design.md](../../../01-types/22-tablecontent/design.md)의 `TableContent` 표의 의미 구조
- [../../../01-types/21-cell/design.md](../../../01-types/21-cell/design.md)의 `Cell` 병합·중첩을 표현하는 표 셀
- [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md)의 `Fragment` 출력과 연결하는 원문 조각
- [../252-_error_rows/design.md](../252-_error_rows/design.md)의 단일 머리행과 모든 칸의 내용 복원
- [../253-_error_tables/design.md](../253-_error_tables/design.md)의 오류 코드와 응답 지연 필드 경계 확인
- [../259-_error_fields/design.md](../259-_error_fields/design.md)의 표 이름에 대응한 전체 필드 순서·값 확인

## 사용 조건과 보장

- 사용 전 조건: 두 표의 소속과 제목이 확인됐다.
- 정상 완료 시 보장: 알려진 서로 다른 두 종류의 오류 표에서 실제 필드의 전환을 확인할 때만 참이다.
- 실패 시 보장: 근거가 하나라도 맞지 않으면 거짓이다. 예상하지 않은 내부 예외는 전달한다.
- 호출자 책임: 입력 계약을 지키고 결과와 입력의 내부 자료를 불변으로 취급한다.

## 호출 정의

```python
def _distinct_error_rows(
    previous: str, following: str, left: TableContent, right: TableContent,
) -> bool:
    ...
```

암묵적인 수신 객체와 기본값·가변 인자가 없다. 모든 인자는 위치 또는 이름으로 제공한다.

## 매개변수

### 필수 매개변수

- `previous`
  - 타입: `str`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 앞 표의 번호 없는 제목
- `following`
  - 타입: `str`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 뒤 표의 번호 없는 제목
- `left`
  - 타입: `TableContent`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 앞의 표 전체
- `right`
  - 타입: `TableContent`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 뒤쪽 표의 내용

## 반환값

- 정확한 타입: `bool`
- 알려진 서로 다른 두 종류의 오류 표에서 실제 필드의 전환을 확인할 때만 참이다.
- 근거가 하나라도 맞지 않으면 거짓이다. 예상하지 않은 내부 예외는 전달한다.

## 상태·외부 변화

입력의 내부 값까지 보존하고 지역 자료만 만든다. 파일·네트워크와 전역 상태에 영향을 주지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/22-tablecontent/design.md](../../../01-types/22-tablecontent/design.md) | `TableContent` 표의 의미 구조 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/21-cell/design.md](../../../01-types/21-cell/design.md) | `Cell` 병합·중첩을 표현하는 표 셀 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md) | `Fragment` 출력과 연결하는 원문 조각 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../252-_error_rows/design.md](../252-_error_rows/design.md) | 단일 머리행과 모든 칸의 내용 복원 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../252-_error_rows/design.md](../252-_error_rows/design.md) | 호출 결과와 보류 조건 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../253-_error_tables/design.md](../253-_error_tables/design.md) | 오류 코드와 응답 지연 필드 경계 확인 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../253-_error_tables/design.md](../253-_error_tables/design.md) | 호출 결과와 보류 조건 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../259-_error_fields/design.md](../259-_error_fields/design.md) | 표 이름에 대응한 전체 필드 순서·값 확인 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../259-_error_fields/design.md](../259-_error_fields/design.md) | 호출 결과와 보류 조건 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. 두 표의 좌표 순으로 모든 칸을 읽고 모든 셀에 원문 ID가 있으며 그 조각이 모두 수평인지 확인한다.
2. Error code and error data 다음 ResponseNotReady extended error data이면 앞 코드 표 전체의 연속성과 최종 0xFF 및 뒤의 응답 지연 필드를 대조한다.
3. Registry or standards body ID 다음 ExtendedErrorData format for vendor or other standards-defined ERROR response message이면 등록 기관 열 전체와 공급자 바이트 필드 전체를 대조한다.
4. ExtendedErrorData format for 뒤에 각각 ResponseTooLarge와 LargeResponse가 오는 두 표는 단일 데이터 행을 요구한다. 두 머리는 Byte offset, Field, Size (bytes), Description이며 앞 표의 size 첫 소문자도 허용한다. 두 행은 각각 0·ActualSize·4와 0·Handle·1이다. 앞 설명은 The size of the actual response. 또는 Shall be the size of the actual response. 이어야 한다. 뒤 설명은 Shall be a unique value that identifies the Large SPDM Response 다음 공백으로 시작하고 See CHUNK_GET request and CHUNK_RESPONSE response message. 로 끝나야 한다. 나머지는 거짓이다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| _distinct_error_rows-01 서로 다른 구조 | 코드와 응답 지연, 등록 기관과 공급자, 실제 길이와 핸들 | 해당 제목과 모든 셀이 맞아야 참이다. | 첫 필드와 마지막 값, 응답 단위와 설명을 대조한다. |
| _distinct_error_rows-02 보류 | 같은 종류, 바뀐 제목·설명, 불완전한 셀 | 거짓이다. | 원문과 셀 구조 및 개별 값을 바꾼다. |
