# spec_parser.review.correction_io._field_type 설계

상위 [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.review.correction_io._field_type`
- 구현 위치: [../../../../../../../src/spec_parser/review/correction_io.py](../../../../../../../src/spec_parser/review/correction_io.py)
- 동작: 변경 또는 요소의 판별 필드로 중첩 선언을 선택한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출

## 범위·전제·실행 환경

[../design.md](../design.md)의 실행 환경을 따른다. 호출할 때 필요한 값은 아래 매개변수로 받는다.

## 참조 계약

- [../design.md](../design.md) · 수정안 JSON 복원과 재생성할 영역 선택
- [../../../01-types/42-correctionset/design.md](../../../01-types/42-correctionset/design.md) · 수정 파일과 중첩 값의 제약
- [../../../01-types/design.md](../../../01-types/design.md) · 변경·요소·영역·스냅숏과 오류의 선언

## 사용 조건과 보장

- 사용 전 조건: 아래 매개변수에 지정한 값과 참조 계약을 따른다.
- 정상 완료 시 보장: 판별식으로 정해진 타입 또는 원래 선언을 반환한다.
- 실패 시 보장: 알 수 없는 컬렉션 또는 잘못된 키의 KeyError·TypeError를 복원 경계에 전달한다.
- 호출자 책임: 검사에 실패한 중간 값을 결과에 포함하지 않는다.

## 호출 정의

```python
def _field_type(expected: object, obj: dict[str, object], name: str, declared: object) -> object:
```

암묵적으로 전달되는 인자는 없다.

## 매개변수

### 필수 매개변수

| 이름 | 타입 | 전달 방식 | 의미·제약 |
| --- | --- | --- | --- |
| `expected` | `object` | 위치 또는 이름 | 이 위치가 요구하는 선언 또는 타입 힌트 |
| `obj` | `dict[str, object]` | 위치 또는 이름 | 필드 집합이 검사된 JSON 객체 |
| `name` | `str` | 위치 또는 이름 | 복원할 필드명 |
| `declared` | `object` | 위치 또는 이름 | 해당 필드의 선언 타입 |

## 반환값

`object` · 판별식으로 정해진 타입 또는 원래 선언을 반환한다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/42-correctionset/design.md](../../../01-types/42-correctionset/design.md) | 수정 파일과 중첩 값의 제약 | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |
| [../../../01-types/design.md](../../../01-types/design.md) | 변경·요소·영역·스냅숏과 오류의 선언 | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |

## 상세 동작

1. Change의 key는 pages일 때 int, 나머지는 str이다. value는 delete면 NoneType, 나머지는 pages·sections·elements·asset_requests에 각각 PageData·Section·Element·RegionRequest를 쓴다.
2. Element의 content에는 figure면 FigureContent, table이면 TableContent, 나머지는 TextContent를 쓴다. 그 외 필드는 선언을 돌려준다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| _field_type-1 판별 | 표의 put과 요소 delete | TableContent와 NoneType을 각각 선택한다. | 두 분기의 반환 타입을 대조한다. |
