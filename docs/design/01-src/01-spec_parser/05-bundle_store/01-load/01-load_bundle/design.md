# spec_parser.bundle_store.load.load_bundle 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.bundle_store.load.load_bundle`
- 구현 위치: [../../../../../../../src/spec_parser/bundle_store/load.py](../../../../../../../src/spec_parser/bundle_store/load.py)
- 동작: CURRENT 한 세대의 형식·경로·해시·자료를 검증해 읽는다.
- 호출 형태: 일반 함수.
- 실행 형태: 동기 일반 호출; 제너레이터가 아니다.
- 현재 포인터로 선택하는 공개 호출을 유지한다. 세대 복원과 공통 오류 처리는 하위 호출에 맡긴다.

## 범위·전제·실행 환경

- [../../../../../design.md](../../../../../design.md#범위전제실행-환경): Python 3.12 가상환경과 고정 도구 버전을 적용한다.

## 참조 계약

- [../02-_load_version/design.md](../02-_load_version/design.md)에서 포인터 한 번 읽기와 해당 세대 전체 복원을 맡는다.

- [../../../01-types/04-issue/design.md](../../../01-types/04-issue/design.md): 확인이 필요한 항목
- [../../../01-types/44-snapshot/design.md](../../../01-types/44-snapshot/design.md): 한 버전의 문서와 검수 근거
- [../../../01-types/45-storedsnapshot/design.md](../../../01-types/45-storedsnapshot/design.md): 저장 계층이 읽거나 게시한 버전
- [../../../01-types/49-envelope/design.md](../../../01-types/49-envelope/design.md): 자기 해시를 포함하지 않는 저장 객체
- [../../../01-types/52-storeerror/design.md](../../../01-types/52-storeerror/design.md): code·details로 전달하는 StoreError 예외
- [../../../04-structure/04-__init__/01-validate_document/design.md](../../../04-structure/04-__init__/01-validate_document/design.md): check_document의 패키지 공개 호출 경계를 제공한다.
- [../../../01-types/48-assetentry/design.md](../../../01-types/48-assetentry/design.md): 저장 manifest의 형식별 자료 항목
- [../../../01-types/50-current/design.md](../../../01-types/50-current/design.md): CURRENT 파일의 현재 버전 포인터
- [../../../01-types/design.md](../../../01-types/design.md): 공통 자료형·예외 선언 및 직렬화 계산 계약

## 사용 조건과 보장

- 사용 전 조건: 매개변수의 자료 계약과 지정 실행 환경을 준비한다. 위반 검사는 아래 순서로 수행한다.
- 정상 완료 시 보장: CURRENT 한 세대의 형식·경로·해시·자료를 검증해 읽는다. 반환은 아래 경로별 계약을 따른다.
- 실패 시 보장: 아래 상세 동작의 오류를 전달한다. 유효하다고 확정하지 않은 부분 결과를 정상 반환하지 않고 입력은 유지한다.
- 호출자 책임: 자료 계약에 맞는 입력과 필요한 외부 환경을 준비하고 반환값·지적·오류를 구분한다.

## 호출 정의

```python
def load_bundle(bundle_dir: Path) -> StoredSnapshot:
    ...
```

암묵적인 수신 객체는 없다. 모든 인자는 선언 순서의 위치 또는 이름으로 전달하며 기본값·가변 인자는 없다. None 허용 인자도 반드시 제공한다.

## 매개변수

### 필수 매개변수

- `bundle_dir`
  - 타입: `Path`.
  - 전달 방식: 위치 또는 이름. 선언 순서대로 제공하는 필수 인자다.
  - 의미·제약: 기존 묶음 폴더의 절대경로. 참조 자료형의 필드·관계 제약을 함께 적용한다.

## 반환값

- 정확한 타입: `StoredSnapshot`.
- CURRENT 한 세대의 형식·경로·해시·자료를 검증해 읽는다. 반환은 아래 경로별 계약을 따른다.
- 아래 상세 동작의 오류를 전달한다. 유효하다고 확정하지 않은 부분 결과를 정상 반환하지 않고 입력은 유지한다.

## 상태·외부 변화

파일·잠금·임시 파일의 획득·해제와 저장 전후 보장은 상세 동작에 따른다. 입력 Snapshot과 원본 바이트는 변경하지 않는다.

## 외부 형식

저장 파일은 source.pdf, CURRENT, snapshots/{generation:08d}-{snapshot_id}.json, assets/{sha256}.{format}이다. CURRENT·Envelope·AssetEntry와 정규 JSON 계약을 참조한다. 불변 파일을 새 버전에서 덮어쓰지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../02-_load_version/design.md](../02-_load_version/design.md) | 현재 포인터로 선택하도록 None을 전달한다. | 계약·선언 준비, 연결 시 구현과 검증 완료 | 구현 착수 전·연결 검증 전 |
| [../../../01-types/58-check_snapshot_records/design.md](../../../01-types/58-check_snapshot_records/design.md) | 기록 형식 검사 | 계약·선언 준비 후 구현 및 검증 통과 | 착수 전에는 계약·선언, 실제 연결 검증 전에는 검증 통과 |
| `spec_parser.types.Issue`: [../../../01-types/04-issue/design.md](../../../01-types/04-issue/design.md) | 확인이 필요한 항목 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `spec_parser.types.Snapshot`: [../../../01-types/44-snapshot/design.md](../../../01-types/44-snapshot/design.md) | 한 버전의 문서와 검수 근거 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `spec_parser.types.StoredSnapshot`: [../../../01-types/45-storedsnapshot/design.md](../../../01-types/45-storedsnapshot/design.md) | 저장 계층이 읽거나 게시한 버전 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `spec_parser.types.Envelope`: [../../../01-types/49-envelope/design.md](../../../01-types/49-envelope/design.md) | 자기 해시를 포함하지 않는 저장 객체 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `StoreError`: [../../../01-types/52-storeerror/design.md](../../../01-types/52-storeerror/design.md) | code·details로 전달하는 StoreError 예외 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `spec_parser.structure.validate_document`: [../../../04-structure/04-__init__/01-validate_document/design.md](../../../04-structure/04-__init__/01-validate_document/design.md) | check_document의 패키지 공개 호출 경계를 제공한다. | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `spec_parser.structure.validate_document`: [../../../04-structure/04-__init__/01-validate_document/design.md](../../../04-structure/04-__init__/01-validate_document/design.md) | 실제 호출의 반환·오류·외부 변화 대조 | 해당 대상 구현 완료·검증 통과 | 실제 대상을 연결한 검증 전 |
| `spec_parser.types.AssetEntry`: [../../../01-types/48-assetentry/design.md](../../../01-types/48-assetentry/design.md) | 저장 manifest의 형식별 자료 항목 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `spec_parser.types.Current`: [../../../01-types/50-current/design.md](../../../01-types/50-current/design.md) | CURRENT 파일의 현재 버전 포인터 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `types.py`: [../../../01-types/design.md](../../../01-types/design.md) | 공통 자료형·예외 선언 및 직렬화 계산 계약 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |

구현 착수를 위해 사용 대상 전체의 구현 완료를 기다리지 않는다. 계약·선언으로 독립 구현하고 실제 연결 검증 시 필요한 구현만 준비한다. 문서 번호는 착수·호출 순서가 아니다.

## 상세 동작

1. `_load_version(bundle_dir, None)`을 한 번 호출한다. 현재 포인터를 읽는 기본 동작을 고정하고 별도 세대를 받지 않는다.
2. 확인한 `StoredSnapshot`을 그대로 반환한다. 전달받은 저장 오류와 사유도 바꾸지 않는다. 아래 검증의 단계 번호는 공통 복원 절차에 해당한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| load_bundle-01 2~9단계 정상 버전 | 정상 generation=2,hash=B | StoredSnapshot(generation=2,snapshot_id=B), 파일 변경 0 | 고정 입력·외부 응답·실패 주입으로 호출 순서·반환·오류·입력 불변과 자원 정리를 대조한다. |
| load_bundle-02 2·9단계 CURRENT 고정 | CURRENT 읽기 직후 다른 호출이 C 게시 | 이 호출은 B 반환; 혼합 버전 반환 없음 | 고정 입력·외부 응답·실패 주입으로 호출 순서·반환·오류·입력 불변과 자원 정리를 대조한다. |
| load_bundle-03 5단계 원본 해시 | 원본 한 바이트 변경 | STORE_INTEGRITY/SOURCE | 고정 입력·외부 응답·실패 주입으로 호출 순서·반환·오류·입력 불변과 자원 정리를 대조한다. |
| load_bundle-04 3·8단계 경로 | 자료 경로 ../outside.png·링크 경유 | STORE_INTEGRITY/PATH 또는 ASSET, 외부 파일 내용 미반환 | 고정 입력·외부 응답·실패 주입으로 호출 순서·반환·오류·입력 불변과 자원 정리를 대조한다. |
| load_bundle-05 8단계 실패 자료 | 실패 자료 항목과 같은 Issue 존재 | 정상 읽기; 성공 자료로 위장하지 않음 | 고정 입력·외부 응답·실패 주입으로 호출 순서·반환·오류·입력 불변과 자원 정리를 대조한다. |
| load_bundle-06 8단계 자료 누락 | 성공 manifest 파일 누락 | STORE_IO/ASSET | 고정 입력·외부 응답·실패 주입으로 호출 순서·반환·오류·입력 불변과 자원 정리를 대조한다. |
| load_bundle-07 2단계 엄격 JSON | JSON에 같은 키 두 번 | STORE_INTEGRITY, 마지막 값으로 덮어 읽지 않음 | 고정 입력·외부 응답·실패 주입으로 호출 순서·반환·오류·입력 불변과 자원 정리를 대조한다. |

정상·변조·누락 묶음을 고정 fixture로 만들고 반환값·예외·파일 해시 불변을 대조한다.

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| load_bundle-08 원본 전달 | source.pdf 읽기 1회 뒤 같은 바이트를 검사 | 반환 source_bytes와 검사 바이트가 같고 추가 원본 읽기 0회 | 고정 자료·실패 주입으로 값·순서·입력 불변을 대조한다. |
