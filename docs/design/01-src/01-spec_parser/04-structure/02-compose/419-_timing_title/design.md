# spec_parser.structure.compose._timing_title 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose._timing_title`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: 시간 표의 앞뒤 여백 번호와 원문 네 쪽을 확인한 뒤 한 줄 표제를 첫 표에 연결한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출. 제너레이터가 아니다.

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md#범위전제실행-환경)의 Python 3.12 가상환경과 도구 버전을 적용한다.

## 참조 계약

- [../../../01-types/25-element/design.md](../../../01-types/25-element/design.md)의 `Element` 앞뒤의 표와 원문 표제
- [../../../01-types/19-textcontent/design.md](../../../01-types/19-textcontent/design.md)의 `TextContent` 표제와 선택 표식
- [../../../01-types/18-textmap/design.md](../../../01-types/18-textmap/design.md)의 `TextMap` 표제의 표시 문자와 원문 대응
- [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md)의 `Fragment` 원문 조각과 문자 ID
- [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md)의 `Line` 원문 문자와 줄의 배치
- [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md)의 `LayoutPage` 쪽의 배치와 원문 후보
- [../269-_printed_table_label/design.md](../269-_printed_table_label/design.md)의 문단·원문 한 줄·글자 인용 검사
- [../254-_error_margin/design.md](../254-_error_margin/design.md)의 표제 바로 앞 번호 확인
- [../60-_footer_box/design.md](../60-_footer_box/design.md)의 첫 쪽과 다음 절의 같은 꼬리말 확인
- [../418-_timing_numbers/design.md](../418-_timing_numbers/design.md)의 표제 쪽과 다음 절의 여백 순번 확인
- [../417-_timing_pages/design.md](../417-_timing_pages/design.md)의 중간 네 쪽의 원문과 격자 및 행 확인

## 사용 조건과 보장

- 사용 전 조건: 모든 원문 자료는 한 문서에서 읽은 가시 좌표와 식별자를 유지한다.
- 정상 완료 시 보장: 네 쪽의 근거를 모두 확인할 수 있을 때만 표제 원문을 인용한 첫 표 사본을 제공한다.
- 실패 시 보장: 근거가 모자라면 None을 반환한다. 예기치 않은 내부 예외는 호출자에게 전달한다.
- 호출자 책임: 문단이 별도 인용되지 않고 상위 격자가 모두 확실한지 확인해야 한다. 성공 시에만 앞 표제 문단을 대체하고 네 표의 순서를 등록해 기존 병합 규칙과 함께 검사한다.

## 호출 정의

```python
def _timing_title(
    label: Element, tables: tuple[Element, ...], line: Line, pages: tuple[LayoutPage, ...],
) -> Element | None:
    ...
```

모듈 함수이므로 암묵적인 수신 객체가 없다. 모든 인자는 선언 순서를 따르며 생략할 수 없다.

## 매개변수

### 필수 매개변수

- `label`
  - 타입: `Element`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 표 바로 앞쪽에 따로 인쇄된 마지막 문단
- `tables`
  - 타입: `tuple[Element, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 같은 절에 이어지는 병합 전 표 네 개
- `line`
  - 타입: `Line`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 표제 문단의 유일한 원문 줄
- `pages`
  - 타입: `tuple[LayoutPage, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 표제 쪽부터 끝의 다음 절 머리까지 연속한 원문 여섯 쪽

## 반환값

- 정확한 타입: `Element | None`
- 네 쪽의 근거를 모두 확인할 수 있을 때만 표제 원문을 인용한 첫 표 사본을 제공한다.
- 근거가 모자라면 None을 반환한다.

## 상태·외부 변화

입력과 그 내부 자료를 변경하지 않는다. 파일이나 네트워크에 접근하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/25-element/design.md](../../../01-types/25-element/design.md) | `Element` 앞뒤의 표와 원문 표제 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/19-textcontent/design.md](../../../01-types/19-textcontent/design.md) | `TextContent` 표제와 선택 표식 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/18-textmap/design.md](../../../01-types/18-textmap/design.md) | `TextMap` 표제의 표시 문자와 원문 대응 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md) | `Fragment` 원문 조각과 문자 ID | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md) | `Line` 원문 문자와 줄의 배치 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md) | `LayoutPage` 쪽의 배치와 원문 후보 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../269-_printed_table_label/design.md](../269-_printed_table_label/design.md) | 문단·원문 한 줄·글자 인용 검사 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../269-_printed_table_label/design.md](../269-_printed_table_label/design.md) | 문단·원문 한 줄·글자 인용 검사 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../254-_error_margin/design.md](../254-_error_margin/design.md) | 표제 바로 앞 번호 확인 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../254-_error_margin/design.md](../254-_error_margin/design.md) | 표제 바로 앞 번호 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../60-_footer_box/design.md](../60-_footer_box/design.md) | 첫 쪽과 다음 절의 같은 꼬리말 확인 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../60-_footer_box/design.md](../60-_footer_box/design.md) | 첫 쪽과 다음 절의 같은 꼬리말 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../418-_timing_numbers/design.md](../418-_timing_numbers/design.md) | 표제 쪽과 다음 절의 여백 순번 확인 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../418-_timing_numbers/design.md](../418-_timing_numbers/design.md) | 표제 쪽과 다음 절의 여백 순번 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../417-_timing_pages/design.md](../417-_timing_pages/design.md) | 중간 네 쪽의 원문과 격자 및 행 확인 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../417-_timing_pages/design.md](../417-_timing_pages/design.md) | 중간 네 쪽의 원문과 격자 및 행 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. 표제는 `Timing specification for SPDM messages` 한 줄이며 같은 절의 직접 대상인 표 네 개와 이어진다. 각 표의 ID는 달라야 하고 표제는 문단 하나로 남은 원문 조각이어야 한다. 불확실하거나 이미 연결·병합된 문단은 제외한다.
2. 인쇄 번호와 실제 번호가 같은 612×792포인트 원문 여섯 쪽이 판독 실패 없이 이어져야 한다. [../269-_printed_table_label/design.md](../269-_printed_table_label/design.md)에 문단과 원문 줄, 첫 쪽을 전달해 문단의 인용을 대조한다. [../254-_error_margin/design.md](../254-_error_margin/design.md)로 해당 표제 앞 여백 번호도 확인한다. 쪽 높이의 60~80% 사이에 있는 SegoeUI-Bold 제목만 인정한다.
3. 첫 쪽과 마지막 쪽의 [../60-_footer_box/design.md](../60-_footer_box/design.md) 구분선 위치가 같아야 한다. 표제 바로 앞 두 줄이 이 표와 Ownership 열의 의미를 안내하며 첫 줄은 표제 인용부터 whether the timing parameter까지, 다음 줄은 applies to the Responder or Requester. 전체 문구가 맞아야 한다. 표제는 쪽의 마지막 원문 줄이며 표제 윗변부터 꼬리말 직전까지 별도의 선·그림·표 후보가 없어야 한다.
4. [../418-_timing_numbers/design.md](../418-_timing_numbers/design.md)에 표제와 첫 쪽 끝 번호, 마지막 쪽 첫 번호와 첫 제목을 보낸다. 중간 네 쪽과 표는 [../417-_timing_pages/design.md](../417-_timing_pages/design.md)에서 판독한 네 부분과 일치해야 한다.
5. 첫 표의 기존 위치 근거 뒤에 원래 표제를 caption 조각으로 붙인다. 원래 문단 내용을 표제에 사용하고 각 문자의 인용을 caption.text와 새 조각 순번으로 바꾼 표 사본을 반환한다. 나머지 표의 원문 연결은 호출자에게 남긴다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| timing-title | 한 절의 표제·인용 문장·네 쪽 표와 뒤따르는 절 | 한 줄 원문과 표시 대응을 붙인 첫 표의 사본 | 제목과 설명문, 원래 인용 및 머리행, 다음 절 번호와 원문의 대응을 대조한다. |
| timing-title-hold | 중간 표 누락, 다른 인용·절·여백 번호, 그림 간섭, 후속 절 없음 | None | 여섯 쪽의 각 조건을 하나씩 바꾸고 부분 결합이 생기지 않는지 확인한다. |
