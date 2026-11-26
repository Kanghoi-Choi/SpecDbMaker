# spec_parser.types.AssetEntry 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 자료형(TypedDict)
- 이름: `spec_parser.types.AssetEntry`
- 구현 위치: [../../../../../../src/spec_parser/types.py](../../../../../../src/spec_parser/types.py)
- 용도: 저장 manifest의 형식별 자료 항목
- 언어·버전: Python 3.12. 가상환경을 사용한다.

## 참조 계약

- [../design.md](../design.md): 공통 직렬화·해시·불변 값 취급.

## 사용 조건과 보장

- 사용 전 조건: 아래 선언과 필드·값 제약을 만족하는 값을 제공한다. 정수 자리에 bool을 허용하지 않는다.
- 정상 완료 시 보장: 선언한 값과 순서를 보존한다. 생성 자체가 의미 검증 완료를 뜻하지 않는다.
- 실패 시 보장: 외부 파일·API를 변경하지 않는다. 호출 계약 위반은 생성·사용 담당 동작의 오류로 처리한다.
- 사용자 책임: 생성·복원·사용 경계에서 제약을 확인하고 내부 가변 값도 불변으로 취급한다.

## 정의

```python
class AssetEntry(TypedDict):
    asset_id: str
    format: Literal["pdf", "png"]
    status: Literal["ok", "failed"]
    sha256: NotRequired[str]
    path: NotRequired[str]
    size: NotRequired[int]
    issue_id: NotRequired[str]
```

TypedDict는 구조를 설명하며 실행 시 일반 dict다. total=True이고 NotRequired 필드만 생략 가능하다. 생성자 기본값·팩터리를 사용하지 않으며 추가 키는 허용하지 않는다.

## 필드·항목

| 필드 | 타입 | 의미·허용값 | 제공·접근 |
| --- | --- | --- | --- |
| `asset_id` | `str` | 자료 ID | 필수 키; 생성 후 읽기 |
| `format` | `Literal["pdf", "png"]` | 자료 형식 | 필수 키; 생성 후 읽기 |
| `status` | `Literal["ok", "failed"]` | 자료 생성 상태 | 필수 키; 생성 후 읽기 |
| `sha256` | `NotRequired[str]` | 성공 바이트의 해시 | 조건부 키; 상태 제약에 따라 제공; 생성 후 읽기 |
| `path` | `NotRequired[str]` | 성공 시 assets/{sha256}.{format} | 조건부 키; 상태 제약에 따라 제공; 생성 후 읽기 |
| `size` | `NotRequired[int]` | 성공 시 양의 바이트 길이 | 조건부 키; 상태 제약에 따라 제공; 생성 후 읽기 |
| `issue_id` | `NotRequired[str]` | 실패 시 Snapshot.issues의 지적 ID | 조건부 키; 상태 제약에 따라 제공; 생성 후 읽기 |

## 필드 간 제약

ok는 asset_id·format·status·sha256·path·size만, failed는 asset_id·format·status·issue_id만 갖는다. 선택 키를 None으로 채우지 않고 반대 상태의 키를 생략한다. 정수에 bool은 허용하지 않는다.

## 생성·변경 규칙

1. 저장·읽기 동작이 정확한 키 집합과 분기별 필드를 검사한다. TypedDict 선언은 런타임 검사기가 아니다.
2. 형식 구성 중 지역 사전은 변경할 수 있으나 게시·전달한 값은 불변으로 취급한다. 사전 동등성으로 비교하고 식별에는 공통 H를 사용한다.

## 외부 형식

[../design.md](../design.md)의 정규 JSON·해시·복원 계약을 따른다. 튜플은 JSON 배열, None은 null이며 자료형 필드는 같은 이름의 객체 키가 된다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| `types.py`: [../design.md](../design.md) | 공통 자료형·예외 선언 및 직렬화 계산 계약 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |

구현 착수를 위해 사용 대상 전체의 구현 완료를 기다리지 않는다. 계약·선언으로 독립 구현하고 실제 연결 검증 시 필요한 구현만 준비한다. 문서 번호는 착수·호출 순서가 아니다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| AssetEntry-01 정의·필드 | 선언 순서와 유효한 대표 값 | 정확한 타입·필드·값 보존 | 선언과 생성값을 대조한다. |
| AssetEntry-02 생성·변경 규칙 | 기존 값과 일부 필드가 다른 후보 | 원래 값 불변·새 값의 차이만 반영 | 처리 전후 필드·정규 표현을 비교한다. |
| AssetEntry-03 값 제약·외부 형식 | 필수 값 누락·잘못된 값·추가 키 또는 비유한수 | 사용·복원 담당 함수가 계약 오류로 거부 | 생성자의 자동 검증으로 오인하지 않고 담당 함수 경계에서 실패를 주입한다. |
