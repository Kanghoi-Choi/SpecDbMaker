# spec_parser.structure.compose._siis_references 설계

상위 문서는 [../design.md](../design.md)이다.

## 요약

- 종류는 일반 함수이다.
- 이름은 `spec_parser.structure.compose._siis_references`이고 구현 위치는 [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)이다.
- 보조 절의 출처 안내 문구와 원문 순서가 뒷받침하는 SIIS 참고문헌의 주소 줄을 찾는다.
- 수신 객체 없이 동기적으로 호출한다. 중간 값을 산출하지 않는다.

## 범위·전제·실행 환경

Python 3.12 가상환경에서 [../design.md](../design.md)의 경계를 따른다.

## 참조 계약

- [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md)에서 원문 줄·문자와 조각 계약을 따른다.
- [../../../01-types/24-section/design.md](../../../01-types/24-section/design.md)에서 번호·앵커·경로와 확정 여부 계약을 따른다.
- [../503-_siis_citation/design.md](../503-_siis_citation/design.md)에서 출처 안내와 주소를 확인하는 계약을 따른다.

## 사용 조건과 보장

- 사용 전 호출자는 표 후보를 정상적으로 확인한 SIIS 쪽의 원본 배치와 제외 범위를 준비한다.
- 줄 ID마다 위치 판정에 적용할 참고문헌 절 번호를 반환한다. 후보가 없으면 빈 사전이다.
- 근거가 부족하면 추가 판독을 적용하지 않는다. 입력 계약을 벗어난 오류는 전파한다.
- 일반 밑줄 판정과 별도로 독립 사각형에만 추가 규칙을 적용하고 원문과 위치를 보존한다.

## 호출 정의

```python
def _siis_references(
    lines: tuple[Line, ...], sections: list[Section], scopes: dict[str, str | None], excluded_ids: set[str],
) -> dict[str, str]:
    ...
```

암묵적으로 전달하는 인자와 가변 인자는 없다.

## 매개변수

### 필수 매개변수

| 이름 | 타입 | 전달 방식 | 의미·제약 |
| --- | --- | --- | --- |
| `lines` | `tuple[Line, ...]` | 위치 또는 이름 | 윗변·왼쪽·ID 순서로 정렬한 한 쪽의 원래 줄 |
| `sections` | `list[Section]` | 위치 또는 이름 | 제외한 절과 미확정 절을 포함하는 전체 절의 원래 순서 |
| `scopes` | `dict[str, str \| None]` | 위치 또는 이름 | 직접 범위로 판정한 절 ID별 역할 |
| `excluded_ids` | `set[str]` | 위치 또는 이름 | 제목과 여백 번호 등을 포함한 제외 문자 ID |

## 반환값

반환 타입은 `dict[str, str]`이다. 줄 ID마다 위치 판정에 적용할 참고문헌 절 번호를 반환한다. 후보가 없으면 빈 사전이다.

## 상태·외부 변화

인자의 내용과 기존 소속·원문·도형을 수정하지 않는다. 파일 접근과 외부 호출이 없다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md) | 원문 줄·문자와 조각 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/24-section/design.md](../../../01-types/24-section/design.md) | 번호·앵커·경로와 확정 여부 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../503-_siis_citation/design.md](../503-_siis_citation/design.md) | 출처 안내와 주소를 확인하는 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |

## 상세 동작

1. https 주소가 있는 줄의 시작 위치까지 원래 순서에서 마지막 절을 택한다. 부모를 포함한 세 절 모두 확정된 auxiliary여야 한다. Introduction 아래 References to Other Documents의 Approved References·References under development 또는 Document References의 Normative References에서 번호와 제목을 함께 확인한다. 절 사이에서 이어진 주소는 받지 않는다. 1.4.2와 1.5.2는 Approved References, 1.5.3은 References under development, 2.4.2는 Normative References이다. 각 절 제목은 끝 공백 한 칸을 포함한다.
2. 번호가 있는 줄 끝의 출처 안내 뒤에 주소가 있거나, 바로 앞줄의 안내에 이어 주소 또는 두 번째 출처를 따로 인쇄한 경우만 허용한다. 번호·들여쓰기·원문과 문자 순번은 별도 계약에서 대조한다. 주소 글꼴과 밑줄의 형태는 이후에 확인한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| 01 보조 문헌 | 세 경로에 있는 한 줄·두 줄짜리 문헌 | 배치가 맞는 주소 줄에만 절 번호를 연결한다. | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
| 02 범위 | 부모·직속 절의 제목 불일치, 미확정 앵커, 대상 범위, 절이 바뀐 앞줄 | 해당 줄을 제외한다. | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
