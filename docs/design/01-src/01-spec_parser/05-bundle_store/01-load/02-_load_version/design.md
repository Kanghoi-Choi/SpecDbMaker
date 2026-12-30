# spec_parser.bundle_store.load._load_version 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.bundle_store.load._load_version`
- 구현 위치: [../../../../../../../src/spec_parser/bundle_store/load.py](../../../../../../../src/spec_parser/bundle_store/load.py)
- 동작: 포인터가 가리키는 현재 세대 또는 확인한 이력의 한 세대를 같은 기준으로 검사해 읽는다.
- 호출 형태: 일반 함수.
- 실행 형태: 동기 일반 호출; 제너레이터가 아니다.
- 분해 검토: 검사·계산의 우선순위와 부분 실패의 경계가 동일 결과를 정하므로 현재 단계 순서를 한 함수에 유지한다. 자료 정의와 외부 작업 프로세스는 별도 소유 대상으로 분리했다. 40줄 초과 가능성을 검토했으며 이 함수의 한 결과를 확정하는 지역 상태를 여러 보조 호출로 전달하지 않도록 유지한다.

## 범위·전제·실행 환경

- [../../../../../design.md](../../../../../design.md#범위전제실행-환경): Python 3.12 가상환경과 고정 도구 버전을 적용한다.

## 참조 계약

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
- 정상 완료 시 보장: 포인터가 가리키는 현재 세대 또는 확인한 이력의 한 세대를 같은 기준으로 검사해 읽는다. 반환은 아래 경로별 계약을 따른다.
- 실패 시 보장: 아래 상세 동작의 오류를 전달한다. 유효하다고 확정하지 않은 부분 결과를 정상 반환하지 않고 입력은 유지한다.
- 호출자 책임: 자료 계약에 맞는 입력과 필요한 외부 환경을 준비하고 반환값·지적·오류를 구분한다.

## 호출 정의

```python
def _load_version(bundle_dir: Path, version: tuple[int, str] | None) -> StoredSnapshot:
    ...
```

암묵적인 수신 객체는 없다. 모든 인자는 선언 순서의 위치 또는 이름으로 전달하며 기본값·가변 인자는 없다. None 허용 인자도 반드시 제공한다.

## 매개변수

### 필수 매개변수

- `bundle_dir`
  - 타입: `Path`.
  - 전달 방식: 위치 또는 이름. 선언 순서대로 제공하는 필수 인자다.
  - 의미·제약: 기존 묶음 폴더의 절대경로. 참조 자료형의 필드·관계 제약을 함께 적용한다.
- `version`
  - 타입은 `tuple[int, str] | None`이며 위치 또는 이름으로 전달하는 필수 인자다.
  - None이면 현재 포인터를 읽는다. 튜플일 때는 대상이 확인한 작업 사본 이력에 속하는지 호출자가 먼저 확인한다. 양의 세대 번호와 SHA-256 ID만으로 읽고 경로를 외부에서 받지 않는다.

## 반환값

- 정확한 타입: `StoredSnapshot`.
- 포인터가 가리키는 현재 세대 또는 확인한 이력의 한 세대를 같은 기준으로 검사해 읽는다. 반환은 아래 경로별 계약을 따른다.
- 아래 상세 동작의 오류를 전달한다. 유효하다고 확정하지 않은 부분 결과를 정상 반환하지 않고 입력은 유지한다.

## 상태·외부 변화

파일·잠금·임시 파일의 획득·해제와 저장 전후 보장은 상세 동작에 따른다. 입력 Snapshot과 원본 바이트는 변경하지 않는다.

## 외부 형식

저장 파일은 source.pdf, CURRENT, snapshots/{generation:08d}-{snapshot_id}.json, assets/{sha256}.{format}이다. CURRENT·Envelope·AssetEntry와 정규 JSON 계약을 참조한다. 불변 파일을 새 버전에서 덮어쓰지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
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

7단계 기록 복원 후 공통 검사를 수행한다. 실패는 STORE_INTEGRITY의 REVIEW로 변환한다.

1. Path·절대경로·폴더 존재를 검사한다. 실패는 STORE_IO. root=bundle_dir.resolve(strict=True)로 고정한다.
2. `version`이 주어지면 정확한 길이 2의 튜플, 양의 정수 세대와 ID로만 고정 경로와 포인터 값을 메모리에 구성한다. 현재 포인터를 읽지도 쓰지도 않는다. 아래에서 CURRENT는 그때 구성한 포인터다. None일 때만 CURRENT를 한 번 읽어 UTF-8로 엄격히 해석한다. JSON 중복 키, NaN·Infinity, 잘못된 타입·추가 키는 STORE_INTEGRITY다. generation은 bool이 아닌 양의 정수, snapshot_id는 64자리 소문자 16진수다. path는 정확히 snapshots/{generation:08d}-{snapshot_id}.json이어야 한다.
3. 두 입력에 동일한 번호·ID·경로 검사를 적용한다. CURRENT의 경로를 root 기준으로 resolve(strict=True)하고 root 내부인지 확인한다. 원본·자료·스냅숏 경로의 각 구성요소에 심볼릭 링크 또는 Windows reparse point가 있으면 STORE_INTEGRITY다. 일반 파일만 읽는다.
4. Envelope 바이트를 읽고 SHA-256==CURRENT.snapshot_id인지 검사한다. UTF-8 엄격 JSON 파싱 후 실제 바이트==C(Envelope), schema_version=1, generation==CURRENT.generation인지 확인한다. 1세대 parent_id는 null, 이후는 64자리 해시다. 과거 파일 전체를 순회하지 않는다.
5. source.pdf 바이트 해시==Envelope.source_sha256==snapshot.document.doc_id인지 확인한다. source.pdf는 일반 파일이고 경로 검사를 통과해야 한다. 원본 내용의 재파싱은 하지 않는다.
6. Snapshot 필드 집합을 확인한다. document는 spec_parser.structure.validate_document(document)를 호출한다. 이 함수는 유효 미확정 상태의 Issue 튜플을 반환하며 무결성 위반 시 StructureError를 발생시킨다. 이때 반환 지적은 읽기 중 추가하지 않고, StructureError만 STORE_INTEGRITY로 변환한다.
7. issues→review_records→human_decisions→approval→review_policy 순서로 필드 집합·타입·상수·null 허용을 검사한다. Issue는 공통 값 계약, 검수 기록은 [../../../01-types/design.md](../../../01-types/design.md#공개-인터페이스)의 전체 정의를 따른다. 문서와 기록은 선언된 dataclass의 필드를 대조한 뒤 안쪽부터 복원한다. 튜플 필드는 배열만 받아 튜플로 바꾸고 자유 JSON의 배열은 리스트로 유지한다. Element.content는 kind에 맞는 자료형으로 복원한다. 기록이 현재 내용에 유효한지와 승인 가능 여부는 검수 계층이 판단한다.
8. asset_manifest는 (asset_id,format) 정렬·유일성을 검사한다. document.asset_requests의 각 asset_id·format 조합과 정확히 같아야 한다. 성공 path는 assets/{sha256}.{format},size는 양의 정수이며 파일 길이·해시를 검사한다. 실패 항목의 issue_id는 snapshot.issues에 있어야 한다. 실패 항목에는 파일 경로가 없다.
9. 페이지·요소·자료 파일에 기록된 임의 경로를 따라가지 않는다. 모든 원문 자료는 앞에서 검증한 고정 원본·manifest 경로로만 읽는다. 전체 검증이 끝나면 CURRENT를 다시 읽지 않고 그때 읽은 세대의 StoredSnapshot(bundle_dir=root, snapshot_id=CURRENT.snapshot_id, generation=CURRENT.generation, snapshot=복원한 Snapshot, source_bytes=5단계에서 읽고 해시를 확인한 원본 바이트)을 반환한다. 원본을 다시 읽지 않는다.

### 공통 오류 처리·자원 정리

- 읽은 CURRENT·Envelope는 지역 변수다. 검증한 원본 바이트의 참조는 StoredSnapshot으로 전달한다. 모든 파일을 with로 닫는다. 정상 반환에 파일 핸들은 없다.
- 파일 누락·권한·I/O 예외는 STORE_IO, JSON·경로·내용·해시·구조 불일치는 STORE_INTEGRITY다. details={path:묶음 내부 상대경로,reason:고정 코드}로 기록하며 인증 값은 없다.
- reason은 INPUT/CURRENT/PATH/ENVELOPE/SOURCE/DOCUMENT/REVIEW/ASSET 중 단계 이름이다. 같은 단계는 위 검사 순서의 첫 오류를 사용한다. 재시도·복구·CURRENT 변경은 하지 않는다.
- 다른 프로세스가 새 CURRENT를 게시해도 이전 불변 파일은 유지되므로 현재 호출은 먼저 읽은 세대를 반환한다. 이 버전에서 변경하려면 게시 단계가 ID를 재검사한다.

## 검증

과거 세대 대조에는 같은 원본·현재 세대와 다른 문서·자료가 있는 실제 두 세대를 쓴다. `version`을 지정하면 현재 포인터 읽기 0회, 이전 세대 자료의 크기와 해시 재검증을 확인한다. 잘못된 번호·경로 형식 ID·이전 자료 손상을 각각 거부해야 한다.

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| _load_version-01 2~9단계 정상 버전 | 정상 generation=2,hash=B | StoredSnapshot(generation=2,snapshot_id=B), 파일 변경 0 | 고정 입력·외부 응답·실패 주입으로 호출 순서·반환·오류·입력 불변과 자원 정리를 대조한다. |
| _load_version-02 2·9단계 CURRENT 고정 | CURRENT 읽기 직후 다른 호출이 C 게시 | 이 호출은 B 반환; 혼합 버전 반환 없음 | 고정 입력·외부 응답·실패 주입으로 호출 순서·반환·오류·입력 불변과 자원 정리를 대조한다. |
| _load_version-03 5단계 원본 해시 | 원본 한 바이트 변경 | STORE_INTEGRITY/SOURCE | 고정 입력·외부 응답·실패 주입으로 호출 순서·반환·오류·입력 불변과 자원 정리를 대조한다. |
| _load_version-04 3·8단계 경로 | 자료 경로 ../outside.png·링크 경유 | STORE_INTEGRITY/PATH 또는 ASSET, 외부 파일 내용 미반환 | 고정 입력·외부 응답·실패 주입으로 호출 순서·반환·오류·입력 불변과 자원 정리를 대조한다. |
| _load_version-05 8단계 실패 자료 | 실패 자료 항목과 같은 Issue 존재 | 정상 읽기; 성공 자료로 위장하지 않음 | 고정 입력·외부 응답·실패 주입으로 호출 순서·반환·오류·입력 불변과 자원 정리를 대조한다. |
| _load_version-06 8단계 자료 누락 | 성공 manifest 파일 누락 | STORE_IO/ASSET | 고정 입력·외부 응답·실패 주입으로 호출 순서·반환·오류·입력 불변과 자원 정리를 대조한다. |
| _load_version-07 2단계 엄격 JSON | JSON에 같은 키 두 번 | STORE_INTEGRITY, 마지막 값으로 덮어 읽지 않음 | 고정 입력·외부 응답·실패 주입으로 호출 순서·반환·오류·입력 불변과 자원 정리를 대조한다. |

정상·변조·누락 묶음을 고정 fixture로 만들고 반환값·예외·파일 해시 불변을 대조한다.

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| _load_version-08 원본 전달 | source.pdf 읽기 1회 뒤 같은 바이트를 검사 | 반환 source_bytes와 검사 바이트가 같고 추가 원본 읽기 0회 | 고정 자료·실패 주입으로 값·순서·입력 불변을 대조한다. |
