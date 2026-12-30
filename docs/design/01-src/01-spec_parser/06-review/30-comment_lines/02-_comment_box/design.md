# spec_parser.review.comment_lines._comment_box 설계

상위 문서는 [../design.md](../design.md)이다.

## 요약

- 종류는 일반 함수이다.
- 이름은 `spec_parser.review.comment_lines._comment_box`이고 구현 위치는 [../../../../../../../src/spec_parser/review/comment_lines.py](../../../../../../../src/spec_parser/review/comment_lines.py)이다.
- 한 쪽에 인쇄된 정의 예시의 표제와 미확정 자산, 경계·종류 및 구조 지적을 대조한다.
- 수신 객체 없이 동기적으로 호출한다. 중간 값을 산출하지 않는다.

## 범위·전제·실행 환경

Python 3.12 가상환경에서 [../design.md](../design.md)의 경계를 따른다.

## 참조 계약

- [../../../01-types/25-element/design.md](../../../01-types/25-element/design.md)에서 정의 예시의 미확정 요소 계약을 따른다.
- [../../../01-types/20-figurecontent/design.md](../../../01-types/20-figurecontent/design.md)에서 한 자산의 그림 계약을 따른다.
- [../../../01-types/04-issue/design.md](../../../01-types/04-issue/design.md)에서 대상과 원래 행렬 계약을 따른다.
- [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md)에서 보존할 원문 조각 계약을 따른다.
- [../../28-figure_cases/02-_figureindex/design.md](../../28-figure_cases/02-_figureindex/design.md)에서 같은 판의 원문·지적과 처리 색인 계약을 따른다.
- [../../08-feedback/17-_canonical/design.md](../../08-feedback/17-_canonical/design.md)에서 원문 값의 정규 바이트 계약을 따른다.
- [../../28-figure_cases/05-_inside/design.md](../../28-figure_cases/05-_inside/design.md)에서 영역 포함 검사 계약을 따른다.
- [../../28-figure_cases/11-_drawing/design.md](../../28-figure_cases/11-_drawing/design.md)에서 이미지와 선 후보의 경계 검사 계약을 따른다.
- [../07-_comment_border/design.md](../07-_comment_border/design.md)에서 네 변과 모서리를 한 개씩 갖춘 테두리 확인 계약을 따른다.

## 사용 조건과 보장

- 사용 전 현재 판의 검수 기록과 문서 및 원문 지적이 일치한다. 내부 함수에는 검증된 판의 자료를 전달한다.
- 확정된 절에 속하며 같은 쪽의 해당 정의 예시 한 개와 연결되면 참이다.
- 후보의 위치·번호·소유나 지적과 일치하지 않으면 해당 범위를 보류한다. 판의 무결성 오류는 ReviewError로 전파한다.
- 호출자가 원문 쪽·제목·상자·해당 줄과 공백을 포함한 내용을 보여 주고 한 줄마다 사람이 확인하도록 한다. 사람이 판단할 수 없는 줄은 기존 검수에서 따로 확인한다.

## 호출 정의

```python
def _comment_box(element: Element, kind: Issue, structure: Issue, index: _FigureIndex) -> bool:
    ...
```

암묵적으로 전달하는 인자와 가변 인자는 없다.

## 매개변수

### 필수 매개변수

| 이름 | 타입 | 전달 방식 | 의미·제약 |
| --- | --- | --- | --- |
| `element` | `Element` | 위치 또는 이름 | 지적들이 가리키는 미확정 그림 |
| `kind` | `Issue` | 위치 또는 이름 | 조립 단계의 종류 확인 지적 |
| `structure` | `Issue` | 위치 또는 이름 | 현재 활성 구조 지적 |
| `index` | `_FigureIndex` | 위치 또는 이름 | 판 전체의 자산·근거와 상태 |

## 반환값

반환 타입은 `bool`이다. 확정된 절에 속하며 같은 쪽의 해당 정의 예시 한 개와 연결되면 참이다.

## 상태·외부 변화

판독이나 수정·승인을 실행하지 않는다. 읽은 문서와 검수 상태를 바꾸지 않고 파일·네트워크에 접근하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/25-element/design.md](../../../01-types/25-element/design.md) | 정의 예시의 미확정 요소 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/20-figurecontent/design.md](../../../01-types/20-figurecontent/design.md) | 한 자산의 그림 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/04-issue/design.md](../../../01-types/04-issue/design.md) | 대상과 원래 행렬 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md) | 보존할 원문 조각 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../28-figure_cases/02-_figureindex/design.md](../../28-figure_cases/02-_figureindex/design.md) | 같은 판의 원문·지적과 처리 색인 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../08-feedback/17-_canonical/design.md](../../08-feedback/17-_canonical/design.md) | 원문 값의 정규 바이트 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../28-figure_cases/05-_inside/design.md](../../28-figure_cases/05-_inside/design.md) | 영역 포함 검사 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../28-figure_cases/11-_drawing/design.md](../../28-figure_cases/11-_drawing/design.md) | 이미지와 선 후보의 경계 검사 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../07-_comment_border/design.md](../07-_comment_border/design.md) | 네 변과 모서리를 한 개씩 갖춘 테두리 확인 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |

## 상세 동작

1. 추가 연결·병합이 없고 하나의 미확정 그림과 전용 자산 한 개, 제목 한 줄이 있어야 한다. 표제는 Definition of otherName using the DMTF OID이고 가로로 인쇄되며 자산보다 위에 있다.
2. 구조 지적은 요소의 미확정 상태를 가리킨다. 종류 지적의 근거·대상·쪽·자산 범위와 첫 원문 영역은 같아야 한다. 후보가 한 개이며 다른 이미지가 없고 여덟 획이 영역에 맞는 닫힌 테두리를 이루는지 확인한다.
3. 제목과 영역을 제외한 조각은 같은 쪽의 영역 안에 전부 있어야 한다. 문자가 비었거나 주석을 담은 근거와 역할이 다르면 거부한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| 01 정의 상자 | 한 별도 자산에 여덟 획의 테두리 및 같은 원문 영역과 제목 | 참 | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
| 02 다른 도해 | 일반 그림, 사진 혼합, 표 후보, 제목 공유·누락 | 거짓 | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
