# spec_parser.review.preview.UnitImpact 설계

상위 [../design.md](../design.md)

## 요약

- 종류: 자료형(dataclass)
- 이름: `spec_parser.review.preview.UnitImpact`
- 구현 위치: [../../../../../../../src/spec_parser/review/preview.py](../../../../../../../src/spec_parser/review/preview.py)
- 용도: 영향받은 한 검수 단위
- Python 버전: 3.12

## 범위·전제·실행 환경

[../design.md](../design.md)의 실행 환경을 따른다. 별도의 파일이나 실행 상태를 요구하지 않는다.

## 참조 계약

- [../design.md](../design.md) · 한 판의 수정 전후와 검수 영향 계산
- [../../../01-types/39-assessment/design.md](../../../01-types/39-assessment/design.md) · 검수 상태와 지적별 근거 지문

## 사용 조건과 보장

- 사용 전 조건: 아래 선언의 필수 필드와 해당 값의 제약을 확인한다.
- 정상 완료 시 보장: 한쪽은 반드시 존재한다. 사라진 단위의 미검수 표시는 False다. 양쪽의 내용이나 미검수 여부가 달라야 한다.
- 실패 시 보장: 인자가 누락되면 객체를 만들 수 없다. 생성 실패로 파일이나 전달된 값을 변경하지 않는다.
- 사용자 책임: 생성한 필드와 내부 자료는 읽기 전용으로 취급한다.

## 선언·생성 설정

```python
@dataclass(frozen=True, slots=True)
class UnitImpact:
    id: str
    before_hash: str | None
    after_hash: str | None
    before_pages: tuple[int, ...]
    after_pages: tuple[int, ...]
    before_missing: bool
    after_missing: bool
```

- 생성자: 자동 생성한다. 모든 필드를 선언 순서대로 위치 또는 이름으로 제공한다.
- 생성 기능: init·repr·eq는 True, order·unsafe_hash는 False다. 모든 필드가 생성·표시·동등 비교에 참여하고 해시는 비교 필드를 따른다.
- 변경·저장 방식: frozen·slots는 True, weakref_slot은 False다. 직접 작성한 메서드나 상속 필드는 없다.
- 호출·패턴 대응: kw_only는 False, match_args는 True다. 선언 순서대로 위치 패턴에 대응한다.

## 필드

| 필드 | 타입 | 의미와 제약 | 제공·접근 |
| --- | --- | --- | --- |
| `id` | `str` | 기준·후보를 잇는 단위 ID | 필수 · 위치 또는 이름 |
| `before_hash` | `str \| None` | 수정 전 내용 지문, 추가면 None | 필수 · 위치 또는 이름 |
| `after_hash` | `str \| None` | 수정 후 내용 지문, 삭제면 None | 필수 · 위치 또는 이름 |
| `before_pages` | `tuple[int, ...]` | 기준 단위의 물리 쪽 목록, 없으면 빈 튜플 | 필수 · 위치 또는 이름 |
| `after_pages` | `tuple[int, ...]` | 예상 단위의 물리 쪽 목록, 없으면 빈 튜플 | 필수 · 위치 또는 이름 |
| `before_missing` | `bool` | 기준의 미검수 목록 포함 여부 | 필수 · 위치 또는 이름 |
| `after_missing` | `bool` | 후보의 미검수 목록 포함 여부 | 필수 · 위치 또는 이름 |

모든 행은 인스턴스 필드이며 기본값·팩터리가 없다. 생성자가 전달받은 값을 그대로 보관한다. 생성 기능은 위 공통 설정을 따른다.

## 필드 간 제약

한쪽은 반드시 존재한다. 사라진 단위의 미검수 표시는 False다. 양쪽의 내용이나 미검수 여부가 달라야 한다.

## 생성·변경 규칙

생성자는 의미를 검사하지 않는다. _units가 ID별 대응을 계산한다. 생성 뒤 필드 재대입과 내부 컨테이너 수정을 금한다. 동등 비교는 모든 필드에 적용한다. 정렬과 해시 가능성은 보장하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/39-assessment/design.md](../../../01-types/39-assessment/design.md) | 검수 상태와 지적별 근거 지문 | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| UnitImpact-1 추가 | 새 병합 단위 | 이전 지문 없음·새 쪽 목록 존재 | 기준에만 없는 ID의 요약을 대조한다. |
