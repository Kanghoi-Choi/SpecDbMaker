# spec_parser.structure.compose._completion_header 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose._completion_header`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: 완료 큐의 표제·눈금·병합 칸·전체 원문을 확인한 뒤 머리행이 있는 칸과 근거를 구한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출. 제너레이터가 아니다.

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md#범위전제실행-환경)의 Python 3.12 가상환경과 도구 버전을 적용한다.

## 참조 계약

- [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md)의 `LayoutPage` 쪽의 배치와 원문 후보
- [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md)의 `Line` 원문 문자와 줄의 배치
- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)의 `Box` 원문 좌표 네 개로 나타낸 영역
- [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md)의 `Fragment` 원문 조각과 문자 ID
- [../../../01-types/08-tablecandidate/design.md](../../../01-types/08-tablecandidate/design.md)의 `TableCandidate` 원문 격자와 표의 칸 후보
- [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md)의 `Char` PDF에서 직접 읽은 문자와 배치
- [../425-_completion_rows/design.md](../425-_completion_rows/design.md)의 본문의 행별 병합 및 누락 칸 확인
- [../426-_completion_ticks/design.md](../426-_completion_ticks/design.md)의 선과 위치에 맞는 다섯 눈금
- [../14-_source_sequence/design.md](../14-_source_sequence/design.md)의 원문 문자 순서
- [../427-_completion_fields/design.md](../427-_completion_fields/design.md)의 표제와 비트·데이터 필드 대조

## 사용 조건과 보장

- 사용 전 조건: 모든 원문 자료는 한 문서에서 읽은 가시 좌표와 식별자를 유지한다.
- 정상 완료 시 보장: 머리와 본체의 모든 근거가 일치하면 다섯 눈금과 전체 칸 위치를 각각 가로 순서와 행 순서로 반환한다.
- 실패 시 보장: 다른 글자나 격자가 있거나 근거가 모자라면 None이다. 예기치 않은 내부 예외는 호출자에게 전달한다.
- 호출자 책임: 기존 표와 다른 영역의 간섭 및 확정된 섹션 소속, 머리행과 캡션의 연결을 확인한다.

## 호출 정의

```python
def _completion_header(
    page: LayoutPage, title: Line, box: Box, cells: tuple[Box | None, ...], excluded: set[str],
) -> tuple[tuple[Box, ...], tuple[Box, ...]] | None:
    ...
```

모듈 함수이므로 암묵적인 수신 객체가 없다. 모든 인자는 선언 순서를 따르며 생략할 수 없다.

## 매개변수

### 필수 매개변수

- `page`
  - 타입: `LayoutPage`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 후보와 표제가 있는 쪽의 배치
- `title`
  - 타입: `Line`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 표제의 원래 한 줄
- `box`
  - 타입: `Box`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 원래 본체의 표 후보 외곽
- `cells`
  - 타입: `tuple[Box | None, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 본체의 원래 칸
- `excluded`
  - 타입: `set[str]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 다른 자료에 사용하거나 제외한 원문 번호

## 반환값

- 정확한 타입: `tuple[tuple[Box, ...], tuple[Box, ...]] | None`
- 머리와 본체의 모든 근거가 일치하면 다섯 눈금과 전체 칸 위치를 각각 가로 순서와 행 순서로 반환한다.
- 다른 글자나 격자가 있거나 근거가 모자라면 None이다.

## 상태·외부 변화

입력과 그 내부 자료를 변경하지 않는다. 파일이나 네트워크에 접근하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md) | `LayoutPage` 쪽의 배치와 원문 후보 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md) | `Line` 원문 문자와 줄의 배치 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md) | `Box` 원문 좌표 네 개로 나타낸 영역 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md) | `Fragment` 원문 조각과 문자 ID | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/08-tablecandidate/design.md](../../../01-types/08-tablecandidate/design.md) | `TableCandidate` 원문 격자와 표의 칸 후보 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md) | `Char` PDF에서 직접 읽은 문자와 배치 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../425-_completion_rows/design.md](../425-_completion_rows/design.md) | 본문의 행별 병합 및 누락 칸 확인 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../425-_completion_rows/design.md](../425-_completion_rows/design.md) | 본문의 행별 병합 및 누락 칸 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../426-_completion_ticks/design.md](../426-_completion_ticks/design.md) | 선과 위치에 맞는 다섯 눈금 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../426-_completion_ticks/design.md](../426-_completion_ticks/design.md) | 선과 위치에 맞는 다섯 눈금 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../14-_source_sequence/design.md](../14-_source_sequence/design.md) | 원문 문자 순서 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../14-_source_sequence/design.md](../14-_source_sequence/design.md) | 원문 문자 순서 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../427-_completion_fields/design.md](../427-_completion_fields/design.md) | 표제와 비트·데이터 필드 대조 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../427-_completion_fields/design.md](../427-_completion_fields/design.md) | 표제와 비트·데이터 필드 대조 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. 표제와 표가 같은 쪽에서 위아래로 떨어지고 양쪽 가로 중심 차는 2포인트 이하여야 한다. 굵고 회전하지 않은 한 줄 표제의 원문 조각과 모든 문자가 원래 쪽에 속해야 한다. 표제 원문 조각의 역할은 content이며, 본체와 외곽이 같은 원래 표 후보 하나에 모든 칸 위치가 일치해야 한다. 표제의 실제 글자 외곽을 모두 합친 범위가 표제 줄의 외곽과 같아야 한다.
2. [../425-_completion_rows/design.md](../425-_completion_rows/design.md)에 본체와 원래 칸, 쪽의 선을 주고 [../426-_completion_ticks/design.md](../426-_completion_ticks/design.md)에 표제와 얻은 칸 및 원문 선을 전달한다. 눈금 중 두 번째와 네 번째는 원래 칸 경계가 없는 곳에 새 경계를 제공하며 나머지는 기존 칸 경계를 사용한다.
3. 표제 아래에서 본체 끝까지 세로 중심이 있는 모든 문자를 원문 번호 순서로 모은다. 표제의 문자 번호·문구를 원문 조각과 대조하고 표제부터 [../14-_source_sequence/design.md](../14-_source_sequence/design.md)에서 원문 연속성을 확인한다. 회전·제외 문자·낱글자가 아닌 문자는 거절한다.
4. [../427-_completion_fields/design.md](../427-_completion_fields/design.md)에 표제와 열여섯 칸 및 표제 뒤 원문을 주어 모두 일치할 때만 눈금과 칸의 위치를 함께 돌려준다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| completion-head | 머리와 본체가 분리된 두 종류의 완료 큐 | 다섯 눈금과 16칸의 원래 범위 | 표제부터 끝까지 인쇄한 글자와 원문 번호, 표제 밖의 글자와 다른 줄, 눈금과 병합에 대한 반례를 대조한다. |
