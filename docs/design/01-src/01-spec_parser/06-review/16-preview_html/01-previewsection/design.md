# spec_parser.review.preview_html.PreviewSection 설계

상위 [../design.md](../design.md)

## 요약

- 종류: 자료형(dataclass)
- 이름: `spec_parser.review.preview_html.PreviewSection`
- 구현 위치: [../../../../../../../src/spec_parser/review/preview_html.py](../../../../../../../src/spec_parser/review/preview_html.py)
- 용도: 서로 다른 화면에서 공유하는 표시용 표
- Python 버전: 3.12

## 범위·전제·실행 환경

[../design.md](../design.md)의 실행 환경을 따른다. 별도의 파일이나 실행 상태를 요구하지 않는다.

## 참조 계약

- [../design.md](../design.md) · 저장 전 변경과 근거를 비교하는 오프라인 보고서

## 사용 조건과 보장

- 사용 전 조건: 아래 선언의 필수 필드와 해당 값의 제약을 확인한다.
- 정상 완료 시 보장: 모든 행은 열 수와 같은 개수의 문자열을 가진다. HTML 태그와 일반 텍스트를 섞지 않는다.
- 실패 시 보장: 인자가 누락되면 객체를 만들 수 없다. 생성 실패로 파일이나 전달된 값을 변경하지 않는다.
- 사용자 책임: 생성한 필드와 내부 자료는 읽기 전용으로 취급한다.

## 선언·생성 설정

```python
@dataclass(frozen=True, slots=True)
class PreviewSection:
    title: str
    headers: tuple[str, ...]
    rows: tuple[tuple[str, ...], ...]
    hint: str
    folded: bool
```

- 생성자: 자동 생성한다. 모든 필드를 선언 순서대로 위치 또는 이름으로 제공한다.
- 생성 기능: init·repr·eq는 True, order·unsafe_hash는 False다. 모든 필드가 생성·표시·동등 비교에 참여하고 해시는 비교 필드를 따른다.
- 변경·저장 방식: frozen·slots는 True, weakref_slot은 False다. 직접 작성한 메서드나 상속 필드는 없다.
- 호출·패턴 대응: kw_only는 False, match_args는 True다. 선언 순서대로 위치 패턴에 대응한다.

## 필드

| 필드 | 타입 | 의미와 제약 | 제공·접근 |
| --- | --- | --- | --- |
| `title` | `str` | 표의 제목 | 필수 · 위치 또는 이름 |
| `headers` | `tuple[str, ...]` | 비어 있지 않은 열 제목 | 필수 · 위치 또는 이름 |
| `rows` | `tuple[tuple[str, ...], ...]` | 원래 순서를 보존한 각 행의 텍스트 | 필수 · 위치 또는 이름 |
| `hint` | `str` | 해석할 때 필요한 안내, 빈 문자열 허용 | 필수 · 위치 또는 이름 |
| `folded` | `bool` | HTML에서 처음 접어 놓을 때 True | 필수 · 위치 또는 이름 |

모든 행은 인스턴스 필드이며 기본값·팩터리가 없다. 생성자가 전달받은 값을 그대로 보관한다. 생성 기능은 위 공통 설정을 따른다.

## 필드 간 제약

모든 행은 열 수와 같은 개수의 문자열을 가진다. HTML 태그와 일반 텍스트를 섞지 않는다.

## 생성·변경 규칙

생성자는 의미를 검사하지 않는다. preview_sections와 각 표의 구성 함수에서 열과 행을 맞춘다. 생성 뒤 필드 재대입과 내부 컨테이너 수정을 금한다. 동등 비교는 모든 필드에 적용한다. 정렬과 해시 가능성은 보장하지 않는다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| PreviewSection-1 대응 | 세 열의 전후 표 | 각 행도 세 칸이다. | 표 머리글과 실제 필드 수를 비교한다. |
