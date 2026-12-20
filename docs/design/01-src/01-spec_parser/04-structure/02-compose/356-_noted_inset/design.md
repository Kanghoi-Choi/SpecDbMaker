# spec_parser.structure.compose._noted_inset 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose._noted_inset`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: 여백 메모가 안쪽 표를 가리킬 때 거기에 겹친 빈 영역과 실제 두 격자를 구별한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출. 제너레이터가 아니다.

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md#범위전제실행-환경)의 Python 3.12 가상환경과 도구 버전을 적용한다.

## 참조 계약

- [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md)의 `LayoutPage` 한 페이지의 배치 분석 결과
- [../../../01-types/08-tablecandidate/design.md](../../../01-types/08-tablecandidate/design.md)의 `TableCandidate` 해석 전의 표·셀 후보
- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)의 `Box` 가시 페이지 위치의 네 좌표
- [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md)의 `Edge` 선·도형의 선 조각
- [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md)의 `Char` PDF에서 직접 추출한 문자
- [../346-_note_reference/design.md](../346-_note_reference/design.md)의 여백 메모 위치에 맞는 표 안의 두 그림 참조와 변경 표시를 대조한다.
- [../352-_inset_source/design.md](../352-_inset_source/design.md)의 안팎 표가 한 후보인 영역의 번호 표제와 연속된 실제 원문을 확인한다.
- [../353-_byte_inset/design.md](../353-_byte_inset/design.md)의 다섯 열 바이트 표에 포함된 별도 비트 표와 설명 칸의 관계를 확인한다.
- [../355-_value_inset/design.md](../355-_value_inset/design.md)의 네 비트의 전체 값 범위와 비트 표 안에 들어간 두 열 값 표를 대조한다.

## 사용 조건과 보장

- 사용 전 조건: 호출자가 NVMe Base의 여백 메모와 잘림 근거를 확인한다. 메모가 하나이며 원래 표와 다른 도형의 충돌을 먼저 처리한다.
- 정상 완료 시 보장: 바깥 표의 외곽과 셀, 안쪽 표의 외곽과 셀을 순서대로 돌려준다.
- 실패 시 보장: 불확실하면 None이다. 예상하지 않은 내부 예외는 전달한다.
- 호출자 책임: 입력 계약을 지키고 결과와 입력의 내부 자료를 불변으로 취급한다.

## 호출 정의

```python
def _noted_inset(
    page: LayoutPage, box: Box, cells: tuple[Box | None, ...], areas: tuple[Box, ...], blocked: set[str],
) -> tuple[Box, tuple[Box, ...], Box, tuple[Box, ...]] | None:
    ...
```

암묵적인 수신 객체와 기본값·가변 인자가 없다. 모든 인자는 위치 또는 이름으로 제공한다.

## 매개변수

### 필수 매개변수

- `page`
  - 타입: `LayoutPage`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 여백 메모의 테두리·연결선·화살촉만 분리한 쪽
- `box`
  - 타입: `Box`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 표 후보 외곽
- `cells`
  - 타입: `tuple[Box | None, ...]`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 실제 추출 순서의 셀 후보
- `areas`
  - 타입: `tuple[Box, ...]`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 한 메모의 외곽·연결선·화살촉·여백 위치
- `blocked`
  - 타입: `set[str]`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 절 제목·제외 글자의 ID

## 반환값

- 정확한 타입: `tuple[Box, tuple[Box, ...], Box, tuple[Box, ...]] | None`
- 바깥 표의 외곽과 셀, 안쪽 표의 외곽과 셀을 순서대로 돌려준다.
- 불확실하면 None이다. 예상하지 않은 내부 예외는 전달한다.

## 상태·외부 변화

입력의 내부 값까지 보존하고 지역 자료만 만든다. 파일·네트워크와 전역 상태에 영향을 주지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md) | `LayoutPage` 한 페이지의 배치 분석 결과 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/08-tablecandidate/design.md](../../../01-types/08-tablecandidate/design.md) | `TableCandidate` 해석 전의 표·셀 후보 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md) | `Box` 가시 페이지 위치의 네 좌표 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md) | `Edge` 선·도형의 선 조각 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md) | `Char` PDF에서 직접 추출한 문자 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../346-_note_reference/design.md](../346-_note_reference/design.md) | 여백 메모 위치에 맞는 표 안의 두 그림 참조와 변경 표시를 대조한다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../346-_note_reference/design.md](../346-_note_reference/design.md) | 호출 결과와 보류 조건 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../352-_inset_source/design.md](../352-_inset_source/design.md) | 안팎 표가 한 후보인 영역의 번호 표제와 연속된 실제 원문을 확인한다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../352-_inset_source/design.md](../352-_inset_source/design.md) | 표 원문 전체의 위치·순번 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../353-_byte_inset/design.md](../353-_byte_inset/design.md) | 다섯 열 바이트 표에 포함된 별도 비트 표와 설명 칸의 관계를 확인한다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../353-_byte_inset/design.md](../353-_byte_inset/design.md) | 다섯 열 바이트 표의 설명과 내부 비트 배정 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../355-_value_inset/design.md](../355-_value_inset/design.md) | 네 비트의 전체 값 범위와 비트 표 안에 들어간 두 열 값 표를 대조한다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../355-_value_inset/design.md](../355-_value_inset/design.md) | 두 열 값 표의 위치와 값 범위 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. 원래 표 후보 전체와 문자, 메모가 가리키는 반복 참조를 확인한다. 14칸의 여섯 번째 또는 56칸의 마흔여섯 번째가 표 오른쪽에서 끝나고 연결선 1.53pt 위에서 시작해야 한다. 세로 위치 오차는 0.001pt까지 허용한다.
2. 빈 영역에 걸친 글자나 윗변 부근의 실제 가로획이 없어야 한다. 각 형식의 바이트 또는 값 표를 확인하고 안팎 격자를 구분한다.
3. 빈 영역과 두 표의 오른쪽·아래쪽 위치를 대조한다. 바깥 설명 칸 하나에 전체 안쪽 표와 위쪽 설명이 들어가며 오른쪽 안쪽 칸 하나 안에서 두 참조를 함께 읽어야 한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| _noted_inset-01 nested | 편집 메모가 내부 표의 반복 참조를 가리킴 | 안팎 두 격자 | 두 쪽의 원래 글자 및 경계를 대조한다. |
| _noted_inset-02 hold | 빈 칸이 실제 셀이거나 다른 표·위치·본문과 충돌 | None | 점유 문자·획·추출 실패·순번 반례를 확인한다. |
