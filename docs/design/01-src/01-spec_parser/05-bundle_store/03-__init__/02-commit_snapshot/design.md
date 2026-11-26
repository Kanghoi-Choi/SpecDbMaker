# spec_parser.bundle_store.commit_snapshot 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.bundle_store.commit_snapshot`
- 구현 위치: [../../../../../../../src/spec_parser/bundle_store/__init__.py](../../../../../../../src/spec_parser/bundle_store/__init__.py)
- 동작: publish_bundle의 패키지 공개 호출 경계를 제공한다.
- 호출 형태: 일반 함수.
- 실행 형태: 동기 일반 호출; 제너레이터가 아니다.

## 범위·전제·실행 환경

- [../../../../../design.md](../../../../../design.md#범위전제실행-환경): Python 3.12 가상환경과 고정 도구 버전을 적용한다.

## 참조 계약

- [../../../01-types/13-assetresult/design.md](../../../01-types/13-assetresult/design.md): 영역 한 형식의 생성 결과
- [../../../01-types/44-snapshot/design.md](../../../01-types/44-snapshot/design.md): 한 버전의 문서와 검수 근거
- [../../../01-types/45-storedsnapshot/design.md](../../../01-types/45-storedsnapshot/design.md): 저장 계층이 읽거나 게시한 버전
- [../../02-publish/01-publish_bundle/design.md](../../02-publish/01-publish_bundle/design.md): 원본·자료·새 버전을 검증하고 CURRENT를 원자적으로 게시한다.

## 사용 조건과 보장

- 사용 전 조건: 전달 대상의 사용 전 조건과 같은 조건을 요구한다.
- 정상 완료 시 보장: 전달 대상과 같은 완료 범위를 보장한다.
- 실패 시 보장: 하위 오류와 실패 후 상태를 바꾸지 않는다.
- 호출자 책임: 전달 대상의 호출자 책임을 따른다. 저장·승인 완료 범위를 하위 계약보다 넓게 해석하지 않는다.

## 호출 정의

```python
def commit_snapshot(bundle_dir: Path, expected_snapshot_id: str, snapshot: Snapshot, assets: tuple[AssetResult, ...]) -> StoredSnapshot:
    ...
```

암묵적인 수신 객체는 없다. 모든 인자는 선언 순서의 위치 또는 이름으로 전달하며 기본값·가변 인자는 없다. None 허용 인자도 반드시 제공한다.

## 매개변수

### 필수 매개변수

- `bundle_dir`
  - 타입: `Path`.
  - 전달 방식: 위치 또는 이름. 선언 순서대로 제공하는 필수 인자다.
  - 의미·제약: 기존 묶음 절대경로. 참조 자료형의 필드·관계 제약을 함께 적용한다.
- `expected_snapshot_id`
  - 타입: `str`.
  - 전달 방식: 위치 또는 이름. 선언 순서대로 제공하는 필수 인자다.
  - 의미·제약: 기준 64자리 소문자 해시. 참조 자료형의 필드·관계 제약을 함께 적용한다.
- `snapshot`
  - 타입: `Snapshot`.
  - 전달 방식: 위치 또는 이름. 선언 순서대로 제공하는 필수 인자다.
  - 의미·제약: 게시할 후보. 참조 자료형의 필드·관계 제약을 함께 적용한다.
- `assets`
  - 타입: `tuple[AssetResult, ...]`.
  - 전달 방식: 위치 또는 이름. 선언 순서대로 제공하는 필수 인자다.
  - 의미·제약: 새 자료; 없으면 빈 튜플. 참조 자료형의 필드·관계 제약을 함께 적용한다.

## 반환값

- 정확한 타입: `StoredSnapshot`.
- 전달 대상과 같은 완료 범위를 보장한다.
- 하위 오류와 실패 후 상태를 바꾸지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| `spec_parser.types.AssetResult`: [../../../01-types/13-assetresult/design.md](../../../01-types/13-assetresult/design.md) | 영역 한 형식의 생성 결과 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `spec_parser.types.Snapshot`: [../../../01-types/44-snapshot/design.md](../../../01-types/44-snapshot/design.md) | 한 버전의 문서와 검수 근거 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `spec_parser.types.StoredSnapshot`: [../../../01-types/45-storedsnapshot/design.md](../../../01-types/45-storedsnapshot/design.md) | 저장 계층이 읽거나 게시한 버전 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `spec_parser.bundle_store.publish.publish_bundle`: [../../02-publish/01-publish_bundle/design.md](../../02-publish/01-publish_bundle/design.md) | 원본·자료·새 버전을 검증하고 CURRENT를 원자적으로 게시한다. | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `spec_parser.bundle_store.publish.publish_bundle`: [../../02-publish/01-publish_bundle/design.md](../../02-publish/01-publish_bundle/design.md) | 실제 호출의 반환·오류·외부 변화 대조 | 해당 대상 구현 완료·검증 통과 | 실제 대상을 연결한 검증 전 |

구현 착수를 위해 사용 대상 전체의 구현 완료를 기다리지 않는다. 계약·선언으로 독립 구현하고 실제 연결 검증 시 필요한 구현만 준비한다. 문서 번호는 착수·호출 순서가 아니다.

## 상세 동작

1. 아래 호출을 정확히 한 번 실행한다. 인자를 변경하지 않는다.

```python
return publish_bundle(bundle_dir, expected_snapshot_id, None, snapshot, assets)
```

2. 반환값을 그대로 전달한다. 하위 예외를 그대로 전달하고 자동 재시도하지 않는다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| commit_snapshot-01 상세 동작·사용 조건과 보장 | 계약에 맞는 인자와 고정 반환값 | publish_bundle 1회·동일 인자, 위 반환식의 결과 | 고정 입력·외부 응답·실패 주입으로 호출 순서·반환·오류·입력 불변과 자원 정리를 대조한다. |
| commit_snapshot-02 상세 동작·사용 조건과 보장 | 하위에서 계약상 예외 발생 | 같은 예외 전달·추가 호출 0회 | 고정 입력·외부 응답·실패 주입으로 호출 순서·반환·오류·입력 불변과 자원 정리를 대조한다. |
