# spec_parser.review.preview.CorrectionPreview 설계

상위 [../design.md](../design.md)

## 요약

- 종류: 자료형(dataclass)
- 이름: `spec_parser.review.preview.CorrectionPreview`
- 구현 위치: [../../../../../../../src/spec_parser/review/preview.py](../../../../../../../src/spec_parser/review/preview.py)
- 용도: 한 판의 게시 전 예상 결과
- Python 버전: 3.12

## 범위·전제·실행 환경

[../design.md](../design.md)의 실행 환경을 따른다. 별도의 파일이나 실행 상태를 요구하지 않는다.

## 참조 계약

- [../design.md](../design.md) · 한 판의 수정 전후와 검수 영향 계산
- [../../../01-types/42-correctionset/design.md](../../../01-types/42-correctionset/design.md) · 수정자와 기준 버전·변경·처리 제약
- [../../../01-types/39-assessment/design.md](../../../01-types/39-assessment/design.md) · 검수 상태와 지적별 근거 지문
- [../../../01-types/45-storedsnapshot/design.md](../../../01-types/45-storedsnapshot/design.md) · 묶음의 저장 폴더·원본·기준 버전·세대
- [../01-previewstate/design.md](../01-previewstate/design.md) · 한 시점의 검수 상태 요약
- [../02-unitimpact/design.md](../02-unitimpact/design.md) · 영향받은 한 검수 단위

## 사용 조건과 보장

- 사용 전 조건: 아래 선언의 필수 필드와 해당 값의 제약을 확인한다.
- 정상 완료 시 보장: 수정안은 기준 버전과 일치한다. 지적 구분은 상호 배타적이고 각 목록은 ID순이다. 자료 생성 예정은 해결 수에 포함하지 않는다. 게시 필요 여부와 실제 저장은 구분한다.
- 실패 시 보장: 인자가 누락되면 객체를 만들 수 없다. 생성 실패로 파일이나 전달된 값을 변경하지 않는다.
- 사용자 책임: 생성한 필드와 내부 자료는 읽기 전용으로 취급한다.

## 선언·생성 설정

```python
@dataclass(frozen=True, slots=True)
class CorrectionPreview:
    bundle_dir: Path
    snapshot_id: str
    generation: int
    source: str
    spec: DocumentSpec
    sha256: str
    corrections: CorrectionSet
    before: PreviewState
    after: PreviewState
    changes: tuple[tuple[Change, Change], ...]
    units: tuple[UnitImpact, ...]
    bindings: dict[str, tuple[str | None, str | None]]
    added: tuple[str, ...]
    resolved: tuple[str, ...]
    remaining: tuple[str, ...]
    reopened: tuple[str, ...]
    pending_assets: tuple[str, ...]
    expired_failures: tuple[str, ...]
    render_requests: tuple[RegionRequest, ...]
    approval_cleared: bool
    would_publish: bool
```

- 생성자: 자동 생성한다. 모든 필드를 선언 순서대로 위치 또는 이름으로 제공한다.
- 생성 기능: init·repr·eq는 True, order·unsafe_hash는 False다. 모든 필드가 생성·표시·동등 비교에 참여하고 해시는 비교 필드를 따른다.
- 변경·저장 방식: frozen·slots는 True, weakref_slot은 False다. 직접 작성한 메서드나 상속 필드는 없다.
- 호출·패턴 대응: kw_only는 False, match_args는 True다. 선언 순서대로 위치 패턴에 대응한다.

## 필드

| 필드 | 타입 | 의미와 제약 | 제공·접근 |
| --- | --- | --- | --- |
| `bundle_dir` | `Path` | 기준 저장 묶음의 위치 | 필수 · 위치 또는 이름 |
| `snapshot_id` | `str` | 조회한 기준 버전 | 필수 · 위치 또는 이름 |
| `generation` | `int` | 실제로 읽은 세대 | 필수 · 위치 또는 이름 |
| `source` | `str` | 원본 PDF의 지문 | 필수 · 위치 또는 이름 |
| `spec` | `DocumentSpec` | 규격과 판본 | 필수 · 위치 또는 이름 |
| `sha256` | `str` | 수정안 원본 바이트의 지문 | 필수 · 위치 또는 이름 |
| `corrections` | `CorrectionSet` | 복원한 수정안 전체 | 필수 · 위치 또는 이름 |
| `before` | `PreviewState` | 기준 평가 요약 | 필수 · 위치 또는 이름 |
| `after` | `PreviewState` | 재생성 성공을 전제한 후보 평가 요약 | 필수 · 위치 또는 이름 |
| `changes` | `tuple[tuple[Change, Change], ...]` | 요청 순서의 이전 값과 수정안 한 쌍씩 | 필수 · 위치 또는 이름 |
| `units` | `tuple[UnitImpact, ...]` | 달라진 검수 단위만 ID순으로 정렬 | 필수 · 위치 또는 이름 |
| `bindings` | `dict[str, tuple[str \| None, str \| None]]` | 지문이 추가·변경·소멸된 지적별 전후 근거 | 필수 · 위치 또는 이름 |
| `added` | `tuple[str, ...]` | 이전에 없던 새 지적 | 필수 · 위치 또는 이름 |
| `resolved` | `tuple[str, ...]` | 후보에서 더 이상 열리지 않는 일반 지적 | 필수 · 위치 또는 이름 |
| `remaining` | `tuple[str, ...]` | 계속 열려 있는 지적 | 필수 · 위치 또는 이름 |
| `reopened` | `tuple[str, ...]` | 이전 처리 효력이 사라져 다시 열리는 지적 | 필수 · 위치 또는 이름 |
| `pending_assets` | `tuple[str, ...]` | 실제 재생성 성공이 필요한 지적 | 필수 · 위치 또는 이름 |
| `expired_failures` | `tuple[str, ...]` | 더 이상 현재 단위를 가리키지 않는 검수 실패 표시 | 필수 · 위치 또는 이름 |
| `render_requests` | `tuple[RegionRequest, ...]` | 생성 대상과 형식의 순서, 성공 확정 전 | 필수 · 위치 또는 이름 |
| `approval_cleared` | `bool` | 기준 승인 기록이 후보에서 사라지는지 여부 | 필수 · 위치 또는 이름 |
| `would_publish` | `bool` | 반영이 성공하면 새 버전 게시가 필요한지 여부 | 필수 · 위치 또는 이름 |

모든 행은 인스턴스 필드이며 기본값·팩터리가 없다. 생성자가 전달받은 값을 그대로 보관한다. 생성 기능은 위 공통 설정을 따른다.

## 필드 간 제약

수정안은 기준 버전과 일치한다. 지적 구분은 상호 배타적이고 각 목록은 ID순이다. 자료 생성 예정은 해결 수에 포함하지 않는다. 게시 필요 여부와 실제 저장은 구분한다.

## 생성·변경 규칙

생성자는 의미를 검사하지 않는다. preview_corrections가 전체 검사를 마친 결과만 만든다. 생성 뒤 필드 재대입과 내부 컨테이너 수정을 금한다. 동등 비교는 모든 필드에 적용한다. 정렬과 해시 가능성은 보장하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/42-correctionset/design.md](../../../01-types/42-correctionset/design.md) | 수정자와 기준 버전·변경·처리 제약 | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |
| [../../../01-types/39-assessment/design.md](../../../01-types/39-assessment/design.md) | 검수 상태와 지적별 근거 지문 | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |
| [../../../01-types/45-storedsnapshot/design.md](../../../01-types/45-storedsnapshot/design.md) | 묶음의 저장 폴더·원본·기준 버전·세대 | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |
| [../01-previewstate/design.md](../01-previewstate/design.md) | 한 시점의 검수 상태 요약 | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |
| [../02-unitimpact/design.md](../02-unitimpact/design.md) | 영향받은 한 검수 단위 | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| CorrectionPreview-1 표시 | 같은 영역의 명시적 put | 내용이 같아도 재생성·게시 예정이며 이 호출에서 저장은 없다. | 표시 값과 실제 세대를 대조한다. |
