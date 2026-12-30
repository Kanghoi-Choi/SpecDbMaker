# spec_parser.review.inspect 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.review.inspect`
- 구현 위치: [../../../../../../../src/spec_parser/review/__init__.py](../../../../../../../src/spec_parser/review/__init__.py)
- 동작: inspect_units의 패키지 공개 호출 경계를 제공한다.
- 호출 형태: 일반 함수.
- 실행 형태: 동기 일반 호출; 제너레이터가 아니다.

## 범위·전제·실행 환경

- [../../../../../design.md](../../../../../design.md#범위전제실행-환경): Python 3.12 가상환경과 고정 도구 버전을 적용한다.

## 참조 계약

- [../../../01-types/32-reviewconfig/design.md](../../../01-types/32-reviewconfig/design.md): 호출자가 지정한 AI 검수 설정
- [../../../01-types/38-reviewdelta/design.md](../../../01-types/38-reviewdelta/design.md): 문서를 변경하지 않은 검수 증분
- [../../../01-types/44-snapshot/design.md](../../../01-types/44-snapshot/design.md): 한 버전의 문서와 검수 근거
- [../../02-inspect/01-inspect_units/design.md](../../02-inspect/01-inspect_units/design.md): 검수 단위를 원문 이미지와 API로 대조하여 지적과 확인 근거를 반환한다.

## 사용 조건과 보장

- 사용 전 조건: 전달 대상의 사용 전 조건과 같은 조건을 요구한다.
- 정상 완료 시 보장: 전달 대상과 같은 완료 범위를 보장한다.
- 실패 시 보장: 하위 오류와 실패 후 상태를 바꾸지 않는다.
- 호출자 책임: 전달 대상의 호출자 책임을 따른다. 저장·승인 완료 범위를 하위 계약보다 넓게 해석하지 않는다.

## 호출 정의

```python
def inspect(snapshot: Snapshot, source_bytes: bytes, config: ReviewConfig) -> ReviewDelta:
    ...
```

암묵적인 수신 객체는 없다. 모든 인자는 선언 순서의 위치 또는 이름으로 전달하며 기본값·가변 인자는 없다. None 허용 인자도 반드시 제공한다.

## 매개변수

### 필수 매개변수

- `snapshot`
  - 타입: `Snapshot`.
  - 전달 방식: 위치 또는 이름. 선언 순서대로 제공하는 필수 인자다.
  - 의미·제약: 대조할 버전. 참조 자료형의 필드·관계 제약을 함께 적용한다.
- `source_bytes`
  - 타입: `bytes`.
  - 전달 방식: 위치 또는 이름. 선언 순서대로 제공하는 필수 인자다.
  - 의미·제약: 원본 PDF. 참조 자료형의 필드·관계 제약을 함께 적용한다.
- `config`
  - 타입: `ReviewConfig`.
  - 전달 방식: 위치 또는 이름. 선언 순서대로 제공하는 필수 인자다.
  - 의미·제약: 검수 실행 설정. 참조 자료형의 필드·관계 제약을 함께 적용한다.

## 반환값

- 정확한 타입: `ReviewDelta`.
- 전달 대상과 같은 완료 범위를 보장한다.
- 하위 오류와 실패 후 상태를 바꾸지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| `spec_parser.types.ReviewConfig`: [../../../01-types/32-reviewconfig/design.md](../../../01-types/32-reviewconfig/design.md) | 호출자가 지정한 AI 검수 설정 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `spec_parser.types.ReviewDelta`: [../../../01-types/38-reviewdelta/design.md](../../../01-types/38-reviewdelta/design.md) | 문서를 변경하지 않은 검수 증분 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `spec_parser.types.Snapshot`: [../../../01-types/44-snapshot/design.md](../../../01-types/44-snapshot/design.md) | 한 버전의 문서와 검수 근거 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `spec_parser.review.inspect.inspect_units`: [../../02-inspect/01-inspect_units/design.md](../../02-inspect/01-inspect_units/design.md) | 검수 단위를 원문 이미지와 API로 대조하여 지적과 확인 근거를 반환한다. | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `spec_parser.review.inspect.inspect_units`: [../../02-inspect/01-inspect_units/design.md](../../02-inspect/01-inspect_units/design.md) | 실제 호출의 반환·오류·외부 변화 대조 | 해당 대상 구현 완료·검증 통과 | 실제 대상을 연결한 검증 전 |

구현 착수를 위해 사용 대상 전체의 구현 완료를 기다리지 않는다. 계약·선언으로 독립 구현하고 실제 연결 검증 시 필요한 구현만 준비한다. 문서 번호는 착수·호출 순서가 아니다.

## 상세 동작

1. 아래 호출을 정확히 한 번 실행한다. 인자를 변경하지 않는다.

```python
return inspect_units(snapshot, source_bytes, config)
```

2. 반환값을 그대로 전달한다. 하위 예외를 그대로 전달하고 자동 재시도하지 않는다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| inspect-01 상세 동작·사용 조건과 보장 | 계약에 맞는 인자와 고정 반환값 | inspect_units 1회·동일 인자, 위 반환식의 결과 | 고정 입력·외부 응답·실패 주입으로 호출 순서·반환·오류·입력 불변과 자원 정리를 대조한다. |
| inspect-02 상세 동작·사용 조건과 보장 | 하위에서 계약상 예외 발생 | 같은 예외 전달·추가 호출 0회 | 고정 입력·외부 응답·실패 주입으로 호출 순서·반환·오류·입력 불변과 자원 정리를 대조한다. |
