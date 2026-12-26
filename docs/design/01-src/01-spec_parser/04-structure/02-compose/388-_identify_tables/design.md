# spec_parser.structure.compose._identify_tables 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose._identify_tables`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: 이름공간 식별 표제를 가진 네 열의 표에서 함께 잡힌 두 열 비트 표를 검증한 원래 칸으로 분리한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출. 제너레이터가 아니다.

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md#범위전제실행-환경)의 Python 3.12 가상환경과 도구 버전을 적용한다.

## 참조 계약

- [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md)의 `LayoutPage` 쪽의 배치와 원문 후보
- [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md)의 `Line` 원문 문자와 줄의 배치
- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)의 `Box` 원문 좌표 네 개로 나타낸 영역
- [../../../01-types/08-tablecandidate/design.md](../../../01-types/08-tablecandidate/design.md)의 `TableCandidate` 원문 격자와 표의 칸 후보
- [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md)의 `Char` PDF에서 직접 읽은 문자와 배치
- [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md)의 `Edge` 선 조각과 방향
- [../383-_identify_grids/design.md](../383-_identify_grids/design.md)의 본문과 설명 칸 안 두 열의 원래 격자 분리
- [../14-_source_sequence/design.md](../14-_source_sequence/design.md)의 표제부터 본문 끝까지 원문 순번 확인
- [../386-_identify_bits/design.md](../386-_identify_bits/design.md)의 원문에 인쇄된 열 경계와 실제 비트 범위 확인
- [../387-_identify_values/design.md](../387-_identify_values/design.md)의 함께 추출된 형제 표 및 하위 값 표의 위치와 내용 대조

## 사용 조건과 보장

- 사용 전 조건: 모든 원문 자료는 한 문서에서 읽은 가시 좌표와 식별자를 유지한다.
- 정상 완료 시 보장: 두 표를 각각 원래 칸과 위치로 반환한다.
- 실패 시 보장: 판독 근거가 충분하지 않으면 빈 사전을 반환한다. 예기치 않은 내부 예외는 호출자에게 전달한다.
- 호출자 책임: NVM Command Set의 원래 후보 하나에서만 사용한다. 절·다른 표제 및 겹침과 다른 도형을 최종 확인하고 원래 문자와 후보를 보존한다.

## 호출 정의

```python
def _identify_tables(
    page: LayoutPage, title: Line, candidate: TableCandidate, excluded: set[str],
) -> dict[Box, tuple[Box, ...]]:
    ...
```

모듈 함수이므로 암묵적인 수신 객체가 없다. 모든 인자는 선언 순서를 따르며 생략할 수 없다.

## 매개변수

### 필수 매개변수

- `page`
  - 타입: `LayoutPage`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 원래 표 후보와 획·문자가 있는 쪽
- `title`
  - 타입: `Line`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 현재 식별 표의 원래 번호 표제
- `candidate`
  - 타입: `TableCandidate`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 해당 쪽에서 단일하게 검출된 바깥 표 후보
- `excluded`
  - 타입: `set[str]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 제목·여백 등 이미 따로 처리한 문자 번호

## 반환값

- 정확한 타입: `dict[Box, tuple[Box, ...]]`
- 두 표를 각각 원래 칸과 위치로 반환한다.
- 판독 근거가 충분하지 않으면 빈 사전을 반환한다.

## 상태·외부 변화

입력과 그 내부 자료를 변경하지 않는다. 파일이나 네트워크에 접근하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md) | `LayoutPage` 쪽의 배치와 원문 후보 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md) | `Line` 원문 문자와 줄의 배치 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md) | `Box` 원문 좌표 네 개로 나타낸 영역 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/08-tablecandidate/design.md](../../../01-types/08-tablecandidate/design.md) | `TableCandidate` 원문 격자와 표의 칸 후보 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md) | `Char` PDF에서 직접 읽은 문자와 배치 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md) | `Edge` 선 조각과 방향 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../383-_identify_grids/design.md](../383-_identify_grids/design.md) | 본문과 설명 칸 안 두 열의 원래 격자 분리 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../383-_identify_grids/design.md](../383-_identify_grids/design.md) | 본문과 설명 칸 안 두 열의 원래 격자 분리 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../14-_source_sequence/design.md](../14-_source_sequence/design.md) | 표제부터 본문 끝까지 원문 순번 확인 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../14-_source_sequence/design.md](../14-_source_sequence/design.md) | 표제부터 본문 끝까지 원문 순번 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../386-_identify_bits/design.md](../386-_identify_bits/design.md) | 원문에 인쇄된 열 경계와 실제 비트 범위 확인 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../386-_identify_bits/design.md](../386-_identify_bits/design.md) | 원문에 인쇄된 열 경계와 실제 비트 범위 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../387-_identify_values/design.md](../387-_identify_values/design.md) | 함께 추출된 형제 표 및 하위 값 표의 위치와 내용 대조 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../387-_identify_values/design.md](../387-_identify_values/design.md) | 함께 추출된 형제 표 및 하위 값 표의 위치와 내용 대조 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. 정상 쪽의 굵은 수평 한 줄 Figure 번호 표제 전체가 원래의 이름공간 식별 표제에 일치해야 한다. 표제는 같은 쪽에서 가로로 표 범위 안에 있고 본체보다 6~9포인트 위에 있어야 한다. 같은 원래 후보가 중복될 수 없다. 표제 조각과 실제 굵은 문자의 원문·방향·번호가 같아야 한다.
2. [../383-_identify_grids/design.md](../383-_identify_grids/design.md)에 원래 셀 후보와 외곽을 전달한다. 표제 아래부터 표 끝까지의 모든 글자를 원문 순서로 모은다. 다른 쪽 또는 제외 대상이 들어가면 보류한다. 표제 오른쪽에는 독립된 수평 공백 하나가 있어야 하며 [../14-_source_sequence/design.md](../14-_source_sequence/design.md)에서 표제부터 공백과 본문을 거쳐 원문 번호가 이어지는지 확인한다.
3. [../386-_identify_bits/design.md](../386-_identify_bits/design.md)로 두 표의 같은 바이트와 원문 선을 대조한 뒤 다른 겹치는 표 전체를 [../387-_identify_values/design.md](../387-_identify_values/design.md)에서 확인한다. 모두 일치한 때만 두 표의 격자를 반환한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| identify-table | 번호 표제와 네 종류의 바이트·두 열 비트 범위가 일치하는 표 | 네 열의 본문과 두 열의 하위 표 | 원래 셀과 보존한 형제·자식 표의 원문 위치와 문자를 비교한다. |
| identify-hold | 제목·쪽·추출 실패·다른 표·겹침·설명 불일치 | 빈 사전 | 보류 시 원문과 후보, 검토 기록을 대조한다. |
