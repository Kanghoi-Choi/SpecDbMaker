# spec_parser.review.figure_cases._source_index 설계

상위 문서는 [../design.md](../design.md)이다.

## 요약

- 종류는 일반 함수이다.
- 이름은 `spec_parser.review.figure_cases._source_index`이고 구현 위치는 [../../../../../../../src/spec_parser/review/figure_cases.py](../../../../../../../src/spec_parser/review/figure_cases.py)이다.
- 절 제목·쪽 제외 항목·표 셀까지 같은 글자나 위치를 공유하는 근거를 찾는다.
- 수신 객체 없이 동기적으로 호출한다. 중간 값을 산출하지 않는다.

## 범위·전제·실행 환경

Python 3.12 가상환경에서 [../design.md](../design.md)의 경계를 따른다.

## 참조 계약

- [../../../01-types/27-documentdata/design.md](../../../01-types/27-documentdata/design.md)에서 문서·현재 자산과 지적 계약을 따른다.
- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)에서 영역 좌표 계약을 따른다.
- [../../13-preview_evidence/03-_parts/design.md](../../13-preview_evidence/03-_parts/design.md)에서 그림·문단·표와 셀·절·쪽의 원문 조각 계약을 따른다.

## 사용 조건과 보장

- 사용 전 한 판의 검수 기록과 문서가 같은 버전이어야 한다. 내부 함수에는 검증된 판의 원문 위치·ID·지적을 넘긴다.
- 쪽별 위치와 소유자 목록, 그림에 포함된 문자 ID의 전체 사용 횟수를 반환한다.
- 하나의 그림에 귀속할 수 없으면 해당 후보를 제외한다. 입력 무결성 오류는 ReviewError로 전파한다.
- 호출자가 앞뒤 원문 및 캡션과 그림 안의 글자를 모두 보여 주고, 사람이 확인한 각 그림과 판단 근거만 후속 절차에 전달한다.

## 호출 정의

```python
def _source_index(
    document: DocumentData,
) -> tuple[dict[int, list[tuple[str | None, Box]]], Counter[str]]:
    ...
```

암묵적으로 전달하는 인자와 가변 인자는 없다.

## 매개변수

### 필수 매개변수

| 이름 | 타입 | 전달 방식 | 의미·제약 |
| --- | --- | --- | --- |
| `document` | `DocumentData` | 위치 또는 이름 | 현재 판의 검증된 문서 |

## 반환값

반환 타입은 `tuple[dict[int, list[tuple[str | None, Box]]], Counter[str]]`이다. 쪽별 위치와 소유자 목록, 그림에 포함된 문자 ID의 전체 사용 횟수를 반환한다.

## 상태·외부 변화

문서·원문 조각·지적·지문과 기존 판독 및 승인 기록을 변경하지 않는다. 파일·네트워크 접근이나 AI 호출이 없다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/27-documentdata/design.md](../../../01-types/27-documentdata/design.md) | 문서·현재 자산과 지적 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md) | 영역 좌표 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../13-preview_evidence/03-_parts/design.md](../../13-preview_evidence/03-_parts/design.md) | 그림·문단·표와 셀·절·쪽의 원문 조각 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |

## 상세 동작

1. 그림에 속한 원문 문자 ID를 추려 참조 횟수를 계산할 대상으로 삼는다. 캡션도 포함한다.
2. 절과 요소의 모든 원문 조각과 표 셀을 조사한다. 쪽의 여백 번호와 제외 근거도 소유자 없음으로 조사한다. 좌표와 원문 문자 ID는 서로 독립적으로 대조한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| 01 침범 | 표 셀·본문·절 중 하나와 그림이 문자나 영역 공유 | 양쪽을 그대로 기록한다. | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
