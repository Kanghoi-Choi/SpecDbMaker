# spec_parser.confirmed.ApplicationReceipt 설계

상위 문서는 [../design.md](../design.md)이다.

## 요약

- 종류는 자료형(dataclass)이다.
- 이름은 `spec_parser.confirmed.ApplicationReceipt`이고 구현 위치는 [../../../../../../src/spec_parser/confirmed.py](../../../../../../src/spec_parser/confirmed.py)이다.
- 재실행하지 않고 게시 결과를 다시 확인하는 데 필요한 정보다.
- Python 3.12의 dataclass 설정을 적용한다.

## 범위·전제·실행 환경

Python 3.12 가상환경에서 [../design.md](../design.md)의 경계를 따른다.

## 참조 계약

- [../../01-types/49-envelope/design.md](../../01-types/49-envelope/design.md)에서 예상 ID에 포함되는 필드 계약을 따른다.
- [../../05-bundle_store/04-working/10-expected_id/design.md](../../05-bundle_store/04-working/10-expected_id/design.md)에서 예상 ID 산출 계약을 따른다.

## 사용 조건과 보장

- 사용 전 검사한 후보가 있고 필요한 영역 생성에 모두 성공해야 한다.
- 재실행하지 않고 게시 결과를 다시 확인하는 데 필요한 정보다.
- 생성 중 실패하면 외부 상태를 변경하지 않는다.
- 호출자는 신뢰하는 반환값을 보관하고 원래 작업 사본에서만 재확인한다.

## 선언·생성 설정

```python
@dataclass(frozen=True, slots=True)
class ApplicationReceipt:
    bundle_dir: Path
    previous_id: str
    expected_id: str
    generation: int
    source: str
    sha256: str
    state: DocumentState
```

직접 상속한 필드와 별도 메서드는 없다. `init=True, repr=True, eq=True, order=False, unsafe_hash=False`를 적용한다. `frozen=True, slots=True`로 대입을 막고 `weakref_slot=False, kw_only=False, match_args=True`로 선언 순서의 위치 인자와 패턴 대응을 허용한다.

## 필드

각 행은 필수 인스턴스 필드다. 자동 생성자에 위치 또는 이름으로 전달한다. 기본값과 팩터리가 없으며 전달받은 참조를 저장한다. 모든 필드가 생성자·동등 비교·표시·자동 해시 계산에 참여하고 정렬은 제공하지 않는다.

| 필드 | 타입 | 의미·제약 |
| --- | --- | --- |
| `bundle_dir` | `Path` | 검증을 마친 작업 사본의 실제 절대경로다. |
| `previous_id` | `str` | 사람이 확인한 기존 버전 ID다. |
| `expected_id` | `str` | 후보와 성공 자료를 포함하는 예상 저장 ID다. |
| `generation` | `int` | 무변경은 기존 세대 번호이고 게시 시 기존 번호보다 1 크다. |
| `source` | `str` | 원본 PDF 지문이다. |
| `sha256` | `str` | 확인한 전체 수정 바이트 지문이다. |
| `state` | `DocumentState` | 자료 생성이 성공했을 때의 예상 상태다. |

## 필드 간 제약

- 경로와 네 지문, 문서 상태, 양의 정수 세대를 사용한다. 모든 지문은 SHA-256 소문자 64자리다.
- 기존과 예상 ID가 같으면 저장을 생략한다. 다르면 세대가 2 이상이어야 한다. 재확인에서 경로와 위 조건을 검사한다.
- 버전 ID는 자료 목록·문서·사람 처리·검수·승인과 부모 버전을 모두 포함한다. 이 정보만으로 수정이나 승인 권한을 얻지 못한다.

## 생성·변경 규칙

선언 순서로 할당한다. 생성자는 타입이나 필드 관계를 자동 검사하지 않는다. 이 자료를 만드는 함수가 제약을 보장한다. 같은 타입의 필드 전체로 비교하며, 내부 참조도 변경하지 않는다. 해시할 수 없는 필드가 있으면 객체를 키로 사용하지 않는다.

## 상태·외부 변화

메모리에서만 보유한다. 생성·비교는 파일에 접근하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../01-types/49-envelope/design.md](../../01-types/49-envelope/design.md) | 예상 ID에 포함되는 필드 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../05-bundle_store/04-working/10-expected_id/design.md](../../05-bundle_store/04-working/10-expected_id/design.md) | 예상 ID 산출 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| 01 무변경 | 동일한 이전·예상 ID | 현재 세대만 검사한다. | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
| 02 추가 세대 | 부모와 다른 예상 ID | 기준 다음 번호와 자료 지문으로 대조한다. | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
