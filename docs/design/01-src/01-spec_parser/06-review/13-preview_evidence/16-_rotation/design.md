# spec_parser.review.preview_evidence._rotation 설계

상위 [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.review.preview_evidence._rotation`
- 구현 위치: [../../../../../../../src/spec_parser/review/preview_evidence.py](../../../../../../../src/spec_parser/review/preview_evidence.py)
- 동작: 문자 행렬에서 직각 회전 여부를 계산한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출

## 범위·전제·실행 환경

[../design.md](../design.md)의 실행 환경을 따른다. 호출할 때 필요한 값은 아래 매개변수로 받는다.

## 참조 계약

- [../design.md](../design.md) · 수정 전 원문 조각과 지적별 근거 대조
- [../../../03-pdf_source/01-read/02-read_source/design.md](../../../03-pdf_source/01-read/02-read_source/design.md) · 원문 문자 ID와 회전 판정

## 사용 조건과 보장

- 사용 전 조건: 아래 매개변수에 지정한 값과 참조 계약을 따른다.
- 정상 완료 시 보장: 방향이 명확하면 0·90·180·270, 그 외에는 None을 반환한다.
- 실패 시 보장: 형식 오류는 PDF 대조 경계에 전달한다.
- 호출자 책임: 검사에 실패한 중간 값을 결과에 포함하지 않는다.

## 호출 정의

```python
def _rotation(matrix: tuple[float, ...]) -> int | None:
```

암묵적으로 전달되는 인자는 없다.

## 매개변수

### 필수 매개변수

| 이름 | 타입 | 전달 방식 | 의미·제약 |
| --- | --- | --- | --- |
| `matrix` | `tuple[float, ...]` | 위치 또는 이름 | 추출한 원문 글자의 여섯 행렬 성분 |

## 반환값

`int | None` · 정규화된 직각 방향 또는 확정 불가 표시다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../03-pdf_source/01-read/02-read_source/design.md](../../../03-pdf_source/01-read/02-read_source/design.md) | 원문 문자 ID와 회전 판정 | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |

## 상세 동작

1. 두 기저 벡터의 길이가 양수이고 행렬식이 양수여야 한다. 직교 허용 오차 0.1도를 넘으면 None으로 처리한다.
2. 첫 벡터 방향과 네 직각의 원형 거리 중 최소를 구하고 0.1도 이하일 때만 해당 방향을 반환한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| _rotation-1 회전 | 직각과 기울어진 행렬 | 직각은 해당 각도, 허용 오차 밖은 None | 원문 추출기의 회전 기준과 비교한다. |
