# spec_parser.structure.compose._heading_rules 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose._heading_rules`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: 세 쪽 이상에서 반복된 SPDM 절 제목 아래의 가로선만 모은다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출. 제너레이터가 아니다.

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md#범위전제실행-환경)의 Python 3.12 가상환경과 도구 버전을 적용한다.

## 참조 계약

- [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md)의 `LayoutPage` 한 페이지의 배치 분석 결과
- [../../../01-types/24-section/design.md](../../../01-types/24-section/design.md)의 `Section` 문서 섹션과 전체 경로
- [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md)의 `Line` 배치 분석의 줄
- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)의 `Box` 가시 페이지 위치의 네 좌표
- [../287-_ruled_heading/design.md](../287-_ruled_heading/design.md)의 SPDM 절의 본문·책갈피·목차 단서와 실제 한 줄 제목·여백 번호가 일치하는지 확인한다.
- [../288-_heading_rule/design.md](../288-_heading_rule/design.md)의 절 제목 아래 SPDM 구분선의 네 변과 주변 간섭을 원문에서 확인한다.

## 사용 조건과 보장

- 사용 전 조건: SPDM의 절 구성과 표 추출 실패 여부가 확정됐다.
- 정상 완료 시 보장: 개별적으로 확인된 물리 쪽과 구분선 외곽의 집합을 반환한다.
- 실패 시 보장: 조건을 만족하는 반복이 없으면 빈 집합이다. 예상하지 않은 내부 예외는 전달한다.
- 호출자 책임: 입력 계약을 지키고 결과와 입력의 내부 자료를 불변으로 취급한다.

## 호출 정의

```python
def _heading_rules(
    pages: tuple[LayoutPage, ...], sections: list[Section], failures: set[int],
) -> set[tuple[int, Box]]:
    ...
```

암묵적인 수신 객체와 기본값·가변 인자가 없다. 모든 인자는 위치 또는 이름으로 제공한다.

## 매개변수

### 필수 매개변수

- `pages`
  - 타입: `tuple[LayoutPage, ...]`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 문서의 전체 쪽
- `sections`
  - 타입: `list[Section]`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 범위를 반영한 절 목록
- `failures`
  - 타입: `set[int]`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 표 후보 추출 실패 쪽 번호

## 반환값

- 정확한 타입: `set[tuple[int, Box]]`
- 개별적으로 확인된 물리 쪽과 구분선 외곽의 집합을 반환한다.
- 조건을 만족하는 반복이 없으면 빈 집합이다. 예상하지 않은 내부 예외는 전달한다.

## 상태·외부 변화

입력의 내부 값까지 보존하고 지역 자료만 만든다. 파일·네트워크와 전역 상태에 영향을 주지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md) | `LayoutPage` 한 페이지의 배치 분석 결과 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/24-section/design.md](../../../01-types/24-section/design.md) | `Section` 문서 섹션과 전체 경로 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md) | `Line` 배치 분석의 줄 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md) | `Box` 가시 페이지 위치의 네 좌표 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../287-_ruled_heading/design.md](../287-_ruled_heading/design.md) | SPDM 절의 본문·책갈피·목차 단서와 실제 한 줄 제목·여백 번호가 일치하는지 확인한다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../287-_ruled_heading/design.md](../287-_ruled_heading/design.md) | 세 출처 및 원문 번호 일치 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../288-_heading_rule/design.md](../288-_heading_rule/design.md) | 절 제목 아래 SPDM 구분선의 네 변과 주변 간섭을 원문에서 확인한다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../288-_heading_rule/design.md](../288-_heading_rule/design.md) | 네 변과 주변 내용의 위치 비교 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. 절을 원문 시작 쪽별로 묶고 문서 순서대로 정상 쪽을 확인한다. 표 추출 실패 쪽과 절 시작이 없는 쪽은 건너뛴다.
2. 절의 원문 조각과 일치한 줄이 하나인 경우만 세 출처와 여백 번호를 확인한다. 통과한 제목의 구분선이 원문에서 독립된 경우 해당 쪽과 외곽을 모은다.
3. 해당하는 물리 쪽이 서로 다른 세 개 이상일 때만 결과를 사용한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| _heading_rules-01 반복 | 같은 쪽에 여러 절과 서로 다른 쪽의 절이 있음 | 세 쪽부터 확인한 각 선이 남는다. | 정상 쪽 수가 임계 양쪽이 되도록 비교한다. |
| _heading_rules-02 보류 | 표 실패·제목 충돌·선의 간섭 | 해당 쪽 또는 해당 선을 수에 넣지 않는다. | 쪽·절·원문 순서와 개수를 대조한다. |
