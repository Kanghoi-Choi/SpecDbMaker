# spec_parser.review.figure_draft._selected 설계

상위 문서는 [../design.md](../design.md)이다.

## 요약

- 종류는 일반 함수이다.
- 이름은 `spec_parser.review.figure_draft._selected`이고 구현 위치는 [../../../../../../../src/spec_parser/review/figure_draft.py](../../../../../../../src/spec_parser/review/figure_draft.py)이다.
- 같은 판본과 근거를 보고 선택한 그림만 다시 찾아 중복 없이 정렬한다.
- 수신 객체 없이 동기적으로 호출한다. 중간 값을 산출하지 않는다.

## 범위·전제·실행 환경

Python 3.12 가상환경에서 [../design.md](../design.md)의 경계를 따른다.

## 참조 계약

- [../../../01-types/45-storedsnapshot/design.md](../../../01-types/45-storedsnapshot/design.md)에서 기준 사본·세대와 원문 바이트 계약을 따른다.
- [../01-figurechoice/design.md](../01-figurechoice/design.md)에서 그림 하나에 대한 사용자의 선택 계약을 따른다.
- [../../28-figure_cases/01-figurecase/design.md](../../28-figure_cases/01-figurecase/design.md)에서 한 그림에서 선택할 지적과 원문 계약을 따른다.
- [../../28-figure_cases/16-figure_cases/design.md](../../28-figure_cases/16-figure_cases/design.md)에서 현재 판단 가능 범위 재계산 계약을 따른다.
- [../../08-feedback/18-_is_digest/design.md](../../08-feedback/18-_is_digest/design.md)에서 소문자 SHA-256 유효성 계약을 따른다.
- [../../../01-types/59-recheck_text/design.md](../../../01-types/59-recheck_text/design.md)에서 읽을 수 있는 입력 계약을 따른다.
- [../../../01-types/54-correctionerror/design.md](../../../01-types/54-correctionerror/design.md)에서 잘못된 선택과 오래된 버전 거부 계약을 따른다.

## 사용 조건과 보장

- 사용 전 같은 사본에 대해 사람이 최신 원문과 지적을 검토했다. 내부 정의에는 검증된 현재 그림만 전달한다.
- 각각 한 번 선택된 그림과 결정의 쌍을 원래 검토 목록의 순서로 돌려준다.
- 선택·자료·기준 불일치는 전체를 거부한다. 일부만 변경하지 않는다. 잘못된 입력은 CorrectionError, 손상된 기준의 상태 계산 오류는 ReviewError로 전파한다.
- 호출자가 실제 선택·작업자·확인 의사를 확인하고 수정안 바이트와 영향을 사용자에게 보여 준 뒤 별도의 확인을 받아야 한다. 실제 저장은 기존 확인 후 반영 절차를 따른다.

## 호출 정의

```python
def _selected(
    base: StoredSnapshot, choices: tuple[FigureChoice, ...],
) -> tuple[tuple[FigureCase, FigureChoice], ...]:
    ...
```

암묵적으로 전달하는 인자와 가변 인자는 없다.

## 매개변수

### 필수 매개변수

| 이름 | 타입 | 전달 방식 | 의미·제약 |
| --- | --- | --- | --- |
| `base` | `StoredSnapshot` | 위치 또는 이름 | 검수용 현재 사본 |
| `choices` | `tuple[FigureChoice, ...]` | 위치 또는 이름 | 한 판에서 직접 확인한 서로 다른 그림에 대한 선택 목록. 한 건 이상 |

## 반환값

반환 타입은 `tuple[tuple[FigureCase, FigureChoice], ...]`이다. 각각 한 번 선택된 그림과 결정의 쌍을 원래 검토 목록의 순서로 돌려준다.

## 상태·외부 변화

전달된 사본과 선택은 변경하지 않는다. 파일이나 네트워크 접근이 없다. 처리 이력과 사용자 승인·검수 기록을 저장하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/45-storedsnapshot/design.md](../../../01-types/45-storedsnapshot/design.md) | 기준 사본·세대와 원문 바이트 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../01-figurechoice/design.md](../01-figurechoice/design.md) | 그림 하나에 대한 사용자의 선택 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../28-figure_cases/01-figurecase/design.md](../../28-figure_cases/01-figurecase/design.md) | 한 그림에서 선택할 지적과 원문 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../28-figure_cases/16-figure_cases/design.md](../../28-figure_cases/16-figure_cases/design.md) | 현재 판단 가능 범위 재계산 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../08-feedback/18-_is_digest/design.md](../../08-feedback/18-_is_digest/design.md) | 소문자 SHA-256 유효성 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/59-recheck_text/design.md](../../../01-types/59-recheck_text/design.md) | 읽을 수 있는 입력 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/54-correctionerror/design.md](../../../01-types/54-correctionerror/design.md) | 잘못된 선택과 오래된 버전 거부 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |

## 상세 동작

1. 선택마다 자료형과 필드·유효한 지문, 명시적인 그림 확인과 사유를 점검한다. 중복 ID는 한 건도 허용하지 않는다.
2. 기준 사본에서 후보를 다시 계산한다. ID 및 선택 지문, 캡션의 유무, 내부 표 후보 확인 여부가 대조 당시와 모두 같아야 한다.
3. 원래 순서로 모으고 요청한 수와 다르면 전부 거부한다. 이미 처리된 그림이나 다른 판의 선택은 섞을 수 없다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| 01 반대 순서 | 둘 이상의 독립 그림을 거꾸로 선택 | 목록의 순서로 정렬 | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
| 02 거부 | 서로 다른 판·사유 공백·그림 확인 생략·제목 오지정·격자 확인 생략·중복 | 한 건도 만들지 않는다. | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
