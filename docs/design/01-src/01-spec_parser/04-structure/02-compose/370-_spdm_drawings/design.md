# spec_parser.structure.compose._spdm_drawings 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose._spdm_drawings`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: SPDM의 확정된 절 안에서만 표제와 그림을 원문 문자 번호로 함께 예약한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출. 제너레이터가 아니다.

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md#범위전제실행-환경)의 Python 3.12 가상환경과 도구 버전을 적용한다.

## 참조 계약

- [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md)의 `LayoutPage` 쪽의 배치와 원문 후보
- [../../../01-types/24-section/design.md](../../../01-types/24-section/design.md)의 `Section` 절의 직접 범위와 확정 상태
- [../../../01-types/09-headinghint/design.md](../../../01-types/09-headinghint/design.md)의 `HeadingHint` 미연결 제목 단서
- [../../10-spdm_figures/01-diagram/design.md](../../10-spdm_figures/01-diagram/design.md)의 `Diagram` 그림과 표제의 원문 자료
- [../14-_source_sequence/design.md](../14-_source_sequence/design.md)의 원본 문자 번호 연속 여부 대조
- [../393-_ready_frames/design.md](../393-_ready_frames/design.md)의 굵은 표제 속 고정폭 이름과 배경 확인
- [../../10-spdm_figures/07-page_diagram/design.md](../../10-spdm_figures/07-page_diagram/design.md)의 도형과 표제 위치 확인

## 사용 조건과 보장

- 사용 전 조건: 여백 번호 판독을 적용한 SPDM 문서의 절과 범위가 정해져 있다.
- 정상 완료 시 보장: 표제 하나와 도해 하나가 대응한 쪽 번호별로 보존할 원문 자료를 반환한다.
- 실패 시 보장: 해당하지 않는 쪽은 결과에서 생략한다. 예기치 않은 내부 예외는 호출자에게 전달한다.
- 호출자 책임: 예약된 표제와 내부 내용을 한 번만 구성하고 기존 그림의 검토 상태를 유지한다.

## 호출 정의

```python
def _spdm_drawings(
    pages: dict[int, LayoutPage], sections: list[Section], unlocated: list[HeadingHint],
    failures: set[int], heading_ids: set[str],
) -> dict[int, Diagram]:
    ...
```

모듈 함수이므로 암묵적인 수신 객체가 없다. 모든 인자는 선언 순서를 따르며 생략할 수 없다.

## 매개변수

### 필수 매개변수

- `pages`
  - 타입: `dict[int, LayoutPage]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 물리 쪽 번호로 찾는 각 쪽의 배치
- `sections`
  - 타입: `list[Section]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 문서 순서에 따른 절과 소속 범위
- `unlocated`
  - 타입: `list[HeadingHint]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 본문 절에 연결하지 못한 원문 책갈피 단서
- `failures`
  - 타입: `set[int]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 표 탐지 실패 쪽 번호
- `heading_ids`
  - 타입: `set[str]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 제목으로 소비한 문자 ID

## 반환값

- 정확한 타입: `dict[int, Diagram]`
- 표제 하나와 도해 하나가 대응한 쪽 번호별로 보존할 원문 자료를 반환한다.
- 해당하지 않는 쪽은 결과에서 생략한다.

## 상태·외부 변화

입력과 그 내부 자료를 변경하지 않는다. 파일이나 네트워크에 접근하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md) | `LayoutPage` 쪽의 배치와 원문 후보 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/24-section/design.md](../../../01-types/24-section/design.md) | `Section` 절의 직접 범위와 확정 상태 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/09-headinghint/design.md](../../../01-types/09-headinghint/design.md) | `HeadingHint` 미연결 제목 단서 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../10-spdm_figures/01-diagram/design.md](../../10-spdm_figures/01-diagram/design.md) | `Diagram` 그림과 표제의 원문 자료 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../14-_source_sequence/design.md](../14-_source_sequence/design.md) | 원본 문자 번호 연속 여부 대조 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../14-_source_sequence/design.md](../14-_source_sequence/design.md) | 원본 문자 번호 연속 여부 대조 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../393-_ready_frames/design.md](../393-_ready_frames/design.md) | 응답 준비 흐름과 요청 표의 여백 번호·문구·실제 코드 배경이 모두 맞는 한 줄을 확인한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../393-_ready_frames/design.md](../393-_ready_frames/design.md) | 응답 준비 흐름과 요청 표의 여백 번호·문구·실제 코드 배경이 모두 맞는 한 줄을 확인한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../../10-spdm_figures/07-page_diagram/design.md](../../10-spdm_figures/07-page_diagram/design.md) | 배치·표제·선 대조 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../../10-spdm_figures/07-page_diagram/design.md](../../10-spdm_figures/07-page_diagram/design.md) | 배치·표제·선 대조 | 구현 완료·필수 검증 통과 | 실제 연결 검증 전 |

## 상세 동작

1. 표 탐지 실패 쪽은 제외한다. 현재 쪽과, 직전 쪽이 없거나 실패한 경우는 None, 그렇지 않으면 직전 쪽을 [../../10-spdm_figures/07-page_diagram/design.md](../../10-spdm_figures/07-page_diagram/design.md)에 전달한다. 후보가 없으면 다음 쪽으로 간다. 줄 표시와 원래 조각에 차이가 있는 표제는 표제 쪽과 줄을 [../393-_ready_frames/design.md](../393-_ready_frames/design.md)에 보내 코드 양옆의 삽입 공백과 실제 여덟 획을 추가 확인한다.
2. 표제와 도해를 아우르는 처음과 끝을 (쪽, 세로 위치) 쌍으로 정한다. 시작 전에 끝나는 마지막 절이 확정된 직접 대상이어야 한다. 쪽이 없거나 그 절의 시작 쪽 다음부터 도해 쪽까지 미연결된 단서가 있거나, 표제·도형 범위에 닿는 절 제목이 있으면 보류한다.
3. 내부 줄의 문자를 ID 길이와 ID 문자열 순으로 정렬한다. 이 열과 표제 원래 문자 열을 각각 [../14-_source_sequence/design.md](../14-_source_sequence/design.md)에 넘긴다. 모두 연속이고 첫 ID의 쪽 번호는 원래 영역의 쪽과 맞아야 한다. 문자가 중복되거나 절 제목, 관련 두 쪽의 여백 번호 또는 제외 문자와 겹치면 보류한다.
4. 쪽별로 후보를 기록하고 원문 표제의 줄 ID가 둘 이상에 쓰이면 관련 후보를 모두 제외한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| spdm-owners | 정상 제목·도해와 쪽 사이의 절 경계 | 같은 절에서만 연결 | 직전 쪽과 같은 쪽의 표제, 미연결 책갈피·제목과 겹친 입력을 대조한다. |
| spdm-chars | 합자가 포함된 도해와 누락·중복 문자 | ID가 연속이고 별도인 경우만 반환 | 같은 글자의 서로 다른 ID, 표제·제외 문자와의 공유를 확인한다. |
| spdm-title-code | 굵은 응답 준비 표제 안의 둥근 코드 배경 | 자리와 글꼴·획이 갖춰질 때만 연결 | 원문 번호와 표시 공백, 배경 한 획을 따로 바꿔 확인한다. |
