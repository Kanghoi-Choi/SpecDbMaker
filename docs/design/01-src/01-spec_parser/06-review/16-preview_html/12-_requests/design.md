# spec_parser.review.preview_html._requests 설계

상위 [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.review.preview_html._requests`
- 구현 위치: [../../../../../../../src/spec_parser/review/preview_html.py](../../../../../../../src/spec_parser/review/preview_html.py)
- 동작: 변경 대상·지적 처리 근거와 영역 재생성 계획을 분리한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출

## 범위·전제·실행 환경

[../design.md](../design.md)의 실행 환경을 따른다. 호출할 때 필요한 값은 아래 매개변수로 받는다.

## 참조 계약

- [../design.md](../design.md) · 저장 전 변경과 근거를 비교하는 오프라인 보고서
- [../../14-preview/design.md](../../14-preview/design.md) · 게시 전 한 판의 결과와 검수 단위·근거 지문
- [../../../01-types/40-change/design.md](../../../01-types/40-change/design.md) · 전체 객체 교체와 삭제
- [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md) · 원문 위치와 문자
- [../02-_json/design.md](../02-_json/design.md) · 필드의 실제 값과 타입을 읽을 수 있는 JSON으로 표시한다.
- [../06-_fragment/design.md](../06-_fragment/design.md) · 원문 위치와 전사를 표시한다.
- [../01-previewsection/design.md](../01-previewsection/design.md) · 서로 다른 화면에서 공유하는 표시용 표

## 사용 조건과 보장

- 사용 전 조건: 아래 매개변수에 지정한 값과 참조 계약을 따른다.
- 정상 완료 시 보장: 객체·처리·자료 세 표를 각각 반환한다.
- 실패 시 보장: 잘못된 입력과 변환 오류를 호출자에게 전달한다. 파일을 쓰거나 내용을 전송하지 않는다.
- 호출자 책임: 결과의 일반 문자열을 표시할 때 HTML 본문과 구분한다.

## 호출 정의

```python
def _requests(result: CorrectionPreview) -> tuple[PreviewSection, ...]:
```

암묵적으로 전달되는 인자는 없다.

## 매개변수

### 필수 매개변수

| 이름 | 타입 | 전달 방식 | 의미·제약 |
| --- | --- | --- | --- |
| `result` | `CorrectionPreview` | 위치 또는 이름 | 한 판에 대한 검사 완료 결과 |

## 반환값

`tuple[PreviewSection, ...]` · 객체·처리·자료 세 표를 각각 반환한다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../14-preview/design.md](../../14-preview/design.md) | 게시 전 한 판의 결과와 검수 단위·근거 지문 | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |
| [../../../01-types/40-change/design.md](../../../01-types/40-change/design.md) | 전체 객체 교체와 삭제 | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |
| [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md) | 원문 위치와 문자 | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |
| [../02-_json/design.md](../02-_json/design.md) | 필드의 실제 값과 타입을 읽을 수 있는 JSON으로 표시한다. | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |
| [../06-_fragment/design.md](../06-_fragment/design.md) | 원문 위치와 전사를 표시한다. | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |
| [../01-previewsection/design.md](../01-previewsection/design.md) | 서로 다른 화면에서 공유하는 표시용 표 | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |

## 상세 동작

1. 변경 요청마다 종류와 키, 추가·교체·삭제 여부를 포함한다. 동일한 값의 요청도 한 행이다.
2. 처리 순서대로 지적·사람의 이유·각 조각을 표시한다. 자료 생성 성공이 필요한 처리는 유보라고 적는다. reopen은 자동 해소한 지적의 재검토 요청으로 표시한다.
3. 요청 영역·쪽·사각형과 형식을 순서대로 나열한다. 실제 파일은 생성하지 않는다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| _requests-1 한 표 | 두 지적과 한 표 수정 | 처리 두 행과 객체 한 행 | 독립 행 수를 비교한다. |
