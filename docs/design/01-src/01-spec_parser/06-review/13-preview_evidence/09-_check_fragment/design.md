# spec_parser.review.preview_evidence._check_fragment 설계

상위 [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.review.preview_evidence._check_fragment`
- 구현 위치: [../../../../../../../src/spec_parser/review/preview_evidence.py](../../../../../../../src/spec_parser/review/preview_evidence.py)
- 동작: 선택한 조각의 문자와 빈칸 영역을 실제 원문과 대조한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출

## 범위·전제·실행 환경

[../design.md](../design.md)의 실행 환경을 따른다. 호출할 때 필요한 값은 아래 매개변수로 받는다.

## 참조 계약

- [../design.md](../design.md) · 수정 전 원문 조각과 지적별 근거 대조
- [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md) · 원문 쪽·위치·문자 ID·전사·역할·회전
- [../../../03-pdf_source/01-read/04-page_transform/design.md](../../../03-pdf_source/01-read/04-page_transform/design.md) · 물리 쪽의 표시 좌표 변환

## 사용 조건과 보장

- 사용 전 조건: 아래 매개변수에 지정한 값과 참조 계약을 따른다.
- 정상 완료 시 보장: 선택 조각의 전사·문자 위치와 빈칸 조건을 통과하면 값을 반환하지 않는다.
- 실패 시 보장: 정규화나 문자 대조에 실패하면 호출자에게 오류를 전달한다. 원본은 변경하지 않는다.
- 호출자 책임: 검사에 실패한 중간 값을 결과에 포함하지 않는다.

## 호출 정의

```python
def _check_fragment(fragment: Fragment, chars: dict[str, tuple[str, Box, int | None]], empty: bool) -> None:
```

암묵적으로 전달되는 인자는 없다.

## 매개변수

### 필수 매개변수

| 이름 | 타입 | 전달 방식 | 의미·제약 |
| --- | --- | --- | --- |
| `fragment` | `Fragment` | 위치 또는 이름 | 선택한 수정 전 원문 조각 |
| `chars` | `dict[str, tuple[str, Box, int \| None]]` | 위치 또는 이름 | 현재 쪽의 문자 ID별 원문과 사각형 |
| `empty` | `bool` | 위치 또는 이름 | 미판독에서 빈칸으로 바꾸는 셀 영역인지 여부 |

## 반환값

`None` · 선택 조각의 전사·문자 위치와 빈칸 조건을 통과하면 값을 반환하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md) | 원문 쪽·위치·문자 ID·전사·역할·회전 | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |
| [../../../03-pdf_source/01-read/04-page_transform/design.md](../../../03-pdf_source/01-read/04-page_transform/design.md) | 물리 쪽의 표시 좌표 변환 | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |

## 상세 동작

1. ID 순으로 현재 쪽의 원문 글자를 찾는다. ID가 없거나 글자가 조각과 겹치지 않거나 연결한 전사가 raw_text와 다르면 거절한다. 조각에서 회전을 지정하면 모든 글자 방향이 일치해야 한다.
2. 빈칸을 지정하면 영역 안에 공백이 아닌 문자의 중심점이 있는지도 살핀다. 왼쪽·위쪽을 포함하고 오른쪽·아래쪽은 제외한다.
3. 원본 대조가 실패하면 ValueError를 발생시킨다. 실제 글자가 없는 위치에 문자 ID를 부여하지 않는다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| _check_fragment-1 문자 | 전사 위조 또는 위치가 다른 글자 | 대조 실패 | 합성 PDF의 글자와 좌표를 대조한다. |
| _check_fragment-2 빈칸 | 글자 중심이 경계 안에 있는 빈칸 요청 | 대조 실패 | 경계 양쪽과 공백에 대해 대조한다. |
| _check_fragment-3 회전 | 글자 위치와 전사가 같아도 방향이 다름 | 대조 실패 | 실제 문자 행렬과 저장 방향을 다르게 둔다. |
