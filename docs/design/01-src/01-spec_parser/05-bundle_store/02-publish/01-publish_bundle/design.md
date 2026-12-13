# spec_parser.bundle_store.publish.publish_bundle 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.bundle_store.publish.publish_bundle`
- 구현 위치: [../../../../../../../src/spec_parser/bundle_store/publish.py](../../../../../../../src/spec_parser/bundle_store/publish.py)
- 동작: 원본·자료·새 버전을 검증하고 CURRENT를 원자적으로 게시한다.
- 호출 형태: 일반 함수.
- 실행 형태: 동기 일반 호출; 제너레이터가 아니다.
- 분해 검토: 검사·계산의 우선순위와 부분 실패의 경계가 동일 결과를 정하므로 현재 단계 순서를 한 함수에 유지한다. 자료 정의와 외부 작업 프로세스는 별도 소유 대상으로 분리했다. 40줄 초과 가능성을 검토했으며 이 함수의 한 결과를 확정하는 지역 상태를 여러 보조 호출로 전달하지 않도록 유지한다.

## 범위·전제·실행 환경

- [../../../../../design.md](../../../../../design.md#범위전제실행-환경): Python 3.12 가상환경과 고정 도구 버전을 적용한다.

## 참조 계약

- [../../../01-types/13-assetresult/design.md](../../../01-types/13-assetresult/design.md): 영역 한 형식의 생성 결과
- [../../../01-types/44-snapshot/design.md](../../../01-types/44-snapshot/design.md): 한 버전의 문서와 검수 근거
- [../../../01-types/45-storedsnapshot/design.md](../../../01-types/45-storedsnapshot/design.md): 저장 계층이 읽거나 게시한 버전
- [../../../01-types/49-envelope/design.md](../../../01-types/49-envelope/design.md): 자기 해시를 포함하지 않는 저장 객체
- [../../../01-types/52-storeerror/design.md](../../../01-types/52-storeerror/design.md): code·details로 전달하는 StoreError 예외
- [../../01-load/01-load_bundle/design.md](../../01-load/01-load_bundle/design.md): CURRENT 한 세대의 형식·경로·해시·자료를 검증해 읽는다.
- [../../../04-structure/04-__init__/01-validate_document/design.md](../../../04-structure/04-__init__/01-validate_document/design.md): check_document의 패키지 공개 호출 경계를 제공한다.
- [../../../01-types/48-assetentry/design.md](../../../01-types/48-assetentry/design.md): 저장 manifest의 형식별 자료 항목
- [../../../01-types/50-current/design.md](../../../01-types/50-current/design.md): CURRENT 파일의 현재 버전 포인터
- [../../../01-types/design.md](../../../01-types/design.md): 공통 자료형·예외 선언 및 직렬화 계산 계약

## 사용 조건과 보장

- 사용 전 조건: 매개변수의 자료 계약과 지정 실행 환경을 준비한다. 위반 검사는 아래 순서로 수행한다.
- 정상 완료 시 보장: 원본·자료·새 버전을 검증하고 CURRENT를 원자적으로 게시한다. 반환은 아래 경로별 계약을 따른다.
- 실패 시 보장: 아래 상세 동작의 오류를 전달한다. 유효하다고 확정하지 않은 부분 결과를 정상 반환하지 않고 입력은 유지한다.
- 호출자 책임: 자료 계약에 맞는 입력과 필요한 외부 환경을 준비하고 반환값·지적·오류를 구분한다.

## 호출 정의

```python
def publish_bundle(bundle_dir: Path, expected_id: str | None, source_bytes: bytes | None, snapshot: Snapshot, assets: tuple[AssetResult, ...]) -> StoredSnapshot:
    ...
```

암묵적인 수신 객체는 없다. 모든 인자는 선언 순서의 위치 또는 이름으로 전달하며 기본값·가변 인자는 없다. None 허용 인자도 반드시 제공한다.

## 매개변수

### 필수 매개변수

- `bundle_dir`
  - 타입: `Path`.
  - 전달 방식: 위치 또는 이름. 선언 순서대로 제공하는 필수 인자다.
  - 의미·제약: 신규 또는 기존 묶음 절대경로. 참조 자료형의 필드·관계 제약을 함께 적용한다.
- `expected_id`
  - 타입: `str | None`.
  - 전달 방식: 위치 또는 이름. 선언 순서대로 제공하는 필수 인자다.
  - 의미·제약: 신규는 None; 기존은 기준 64자리 해시. 참조 자료형의 필드·관계 제약을 함께 적용한다.
- `source_bytes`
  - 타입: `bytes | None`.
  - 전달 방식: 위치 또는 이름. 선언 순서대로 제공하는 필수 인자다.
  - 의미·제약: 신규는 원본 bytes; 기존은 None. 참조 자료형의 필드·관계 제약을 함께 적용한다.
- `snapshot`
  - 타입: `Snapshot`.
  - 전달 방식: 위치 또는 이름. 선언 순서대로 제공하는 필수 인자다.
  - 의미·제약: 게시할 완전한 버전. 참조 자료형의 필드·관계 제약을 함께 적용한다.
- `assets`
  - 타입: `tuple[AssetResult, ...]`.
  - 전달 방식: 위치 또는 이름. 선언 순서대로 제공하는 필수 인자다.
  - 의미·제약: 새 자료 결과; 필요하지 않으면 빈 튜플. 참조 자료형의 필드·관계 제약을 함께 적용한다.

## 반환값

- 정확한 타입: `StoredSnapshot`.
- 원본·자료·새 버전을 검증하고 CURRENT를 원자적으로 게시한다. 반환은 아래 경로별 계약을 따른다.
- 아래 상세 동작의 오류를 전달한다. 유효하다고 확정하지 않은 부분 결과를 정상 반환하지 않고 입력은 유지한다.

StoredSnapshot.source_bytes에는 load_bundle이 읽고 검증한 원본 바이트가 포함된다. 게시 후 반환도 같은 계약이며 Snapshot·Envelope 직렬화 필드는 바뀌지 않는다.

## 상태·외부 변화

파일·잠금·임시 파일의 획득·해제와 저장 전후 보장은 상세 동작에 따른다. 입력 Snapshot과 원본 바이트는 변경하지 않는다.

## 외부 형식

저장 파일은 source.pdf, CURRENT, snapshots/{generation:08d}-{snapshot_id}.json, assets/{sha256}.{format}이다. CURRENT·Envelope·AssetEntry와 정규 JSON 계약을 참조한다. 불변 파일을 새 버전에서 덮어쓰지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/58-check_snapshot_records/design.md](../../../01-types/58-check_snapshot_records/design.md) | 기록 형식 검사 | 계약·선언 준비 후 구현 및 검증 통과 | 착수 전에는 계약·선언, 실제 연결 검증 전에는 검증 통과 |
| `spec_parser.types.AssetResult`: [../../../01-types/13-assetresult/design.md](../../../01-types/13-assetresult/design.md) | 영역 한 형식의 생성 결과 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `spec_parser.types.Snapshot`: [../../../01-types/44-snapshot/design.md](../../../01-types/44-snapshot/design.md) | 한 버전의 문서와 검수 근거 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `spec_parser.types.StoredSnapshot`: [../../../01-types/45-storedsnapshot/design.md](../../../01-types/45-storedsnapshot/design.md) | 저장 계층이 읽거나 게시한 버전 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `spec_parser.types.Envelope`: [../../../01-types/49-envelope/design.md](../../../01-types/49-envelope/design.md) | 자기 해시를 포함하지 않는 저장 객체 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `StoreError`: [../../../01-types/52-storeerror/design.md](../../../01-types/52-storeerror/design.md) | code·details로 전달하는 StoreError 예외 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `spec_parser.bundle_store.load.load_bundle`: [../../01-load/01-load_bundle/design.md](../../01-load/01-load_bundle/design.md) | CURRENT 한 세대의 형식·경로·해시·자료를 검증해 읽는다. | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `spec_parser.bundle_store.load.load_bundle`: [../../01-load/01-load_bundle/design.md](../../01-load/01-load_bundle/design.md) | 실제 호출의 반환·오류·외부 변화 대조 | 해당 대상 구현 완료·검증 통과 | 실제 대상을 연결한 검증 전 |
| `spec_parser.structure.validate_document`: [../../../04-structure/04-__init__/01-validate_document/design.md](../../../04-structure/04-__init__/01-validate_document/design.md) | check_document의 패키지 공개 호출 경계를 제공한다. | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `spec_parser.structure.validate_document`: [../../../04-structure/04-__init__/01-validate_document/design.md](../../../04-structure/04-__init__/01-validate_document/design.md) | 실제 호출의 반환·오류·외부 변화 대조 | 해당 대상 구현 완료·검증 통과 | 실제 대상을 연결한 검증 전 |
| `spec_parser.types.AssetEntry`: [../../../01-types/48-assetentry/design.md](../../../01-types/48-assetentry/design.md) | 저장 manifest의 형식별 자료 항목 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `spec_parser.types.Current`: [../../../01-types/50-current/design.md](../../../01-types/50-current/design.md) | CURRENT 파일의 현재 버전 포인터 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `types.py`: [../../../01-types/design.md](../../../01-types/design.md) | 공통 자료형·예외 선언 및 직렬화 계산 계약 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |

구현 착수를 위해 사용 대상 전체의 구현 완료를 기다리지 않는다. 계약·선언으로 독립 구현하고 실제 연결 검증 시 필요한 구현만 준비한다. 문서 번호는 착수·호출 순서가 아니다.

## 상세 동작

1단계 문서 검사 후 공통 검사를 수행한다. 실패는 STORE_INTEGRITY로 변환한다.

1. 인자 조합·JSON 직렬화 가능성·AssetResult 중복 키를 검사한다. validate_document(snapshot.document)를 호출하고 StructureError면 STORE_INTEGRITY다. Snapshot의 필드와 기록은 읽기 계약의 필드·타입을 검사한다. 지적 반환은 여기서 내용을 바꾸지 않는다.
2. 생성이면 부모가 존재하고 bundle_dir가 없는지 확인한 뒤 mkdir(exist_ok=False)한다. snapshots·assets·.pending을 만든다. 기존 결과면 해당 폴더가 존재해야 한다. 경로의 링크·reparse point와 묶음 밖 이동은 거부한다.
3. .lock을 생성 또는 읽기·쓰기 모드로 열고 길이가 0이면 바이트 0을 기록해 flush한다. 파일 위치를 0으로 둔다. Windows는 msvcrt.locking(fd,LK_NBLCK,1), Linux는 fcntl.flock(fd,LOCK_EX|LOCK_NB)로 비차단 잠금을 한 번 요청한다. 충돌은 STORE_BUSY다. 잠금 파일은 삭제하지 않는다.
4. 잠금 후 신규는 CURRENT가 없음을 확인하고 source_bytes의 해시==document.doc_id를 검사한다. 기존은 load_bundle(bundle_dir)를 호출해 base를 얻고 base.snapshot_id==expected_id를 검사한다. 다르면 STALE_SNAPSHOT이다. document.doc_id가 기존과 다르면 STORE_INTEGRITY다.
5. 신규 generation=1,parent_id=null, 기존은 base.generation+1,parent_id=expected_id다. Snapshot과 새 자료 바이트가 이전과 같아도 호출받은 게시를 생략하지 않는다. 기존 Envelope.asset_manifest를 검증한 CURRENT 경로에서 읽어 자료 사전을 시작한다. 새 assets의 같은 키는 이번 버전의 manifest에서만 대체한다. document.asset_requests에 없는 키는 이번 manifest에서 제거한다. 과거 파일은 남긴다.
6. 모든 요청 키에 대해 새 결과 또는 기존 manifest가 있어야 한다. 요청의 page·bbox·formats가 바뀐 키는 기존 성공 바이트를 재사용하지 않고 새 AssetResult가 필요하다. 실패 결과의 issue.id는 snapshot.issues에 있어야 한다. 누락·조건 불일치는 STORE_INTEGRITY다.
7. 새 원본·성공 자료·Envelope는 .pending/{최종 파일명}.tmp에 wb로 작성한다. write 완료→flush→os.fsync→close→다시 읽어 길이·해시 확인 순서다. 임시 파일 이름은 최종 digest 기반이며 잠금 안에서만 사용한다. 신규 원본의 임시 이름은 source-{doc_id}.pdf.tmp다.
8. 각 성공 자료의 최종 파일이 이미 있으면 길이·해시가 같을 때만 재사용하고 다르면 STORE_INTEGRITY다. 없으면 같은 파일시스템 안에서 os.replace로 임시 파일을 최종 위치에 이동한다. 원본도 같은 방법으로 신규에만 source.pdf로 게시한다. 기존 원본은 쓰지 않는다.
9. 정렬한 manifest로 Envelope를 C 직렬화하고 해시·파일명을 계산해 snapshots에 완전히 게시한다. 같은 이름의 파일이 이미 있으면 바이트가 같은 경우만 재사용한다. 새 Envelope가 참조하는 모든 파일이 존재하고 해시가 맞는지 다시 확인한다.
10. C(CURRENT)를 묶음 루트의 CURRENT.next에 기록·flush·fsync·close한다. POSIX에서는 원본·자료·스냅숏 디렉터리를 fsync한 뒤 os.replace(CURRENT.next,CURRENT)를 수행하고 묶음 디렉터리도 fsync한다. Windows에서는 파일 fsync 후 같은 디렉터리의 os.replace를 사용한다. OS·장치의 정전 내구성을 확대 보장하지 않는다.
11. CURRENT 교체가 커밋 지점이다. 교체 호출·직후 확인에서 오류가 생기면 CURRENT를 한 번 다시 읽는다. 새 snapshot_id면 load_bundle로 새 결과를 확인해 성공 반환한다. 이전 ID면 STORE_IO, 읽기 불가·제3의 값이면 STORE_IO(details.commit_state="unknown")다. 신규에서 이전 CURRENT 부재도 미커밋 실패다.
12. 정상 교체 뒤 load_bundle(bundle_dir)를 한 번 호출해 새 ID와 같은지 확인하고 StoredSnapshot을 반환한다. finally에서 열린 파일을 닫고 OS 잠금을 해제한다. .pending의 이 호출 임시 파일만 정리하되 정리 실패가 커밋 결과를 바꾸지 않게 한다. 최종 파일·과거 버전·원본·.lock은 삭제하지 않는다.

### 공통 오류 처리·자원 정리

- STORE_BUSY·STALE_SNAPSHOT은 새 CURRENT를 쓰지 않는다. 입력·해시·경로·참조 위반은 STORE_INTEGRITY, 파일 동작 실패는 STORE_IO다. 자동 재시도하지 않는다.
- 생성 도중 실패하면 완성되지 않은 새 폴더가 남을 수 있다. CURRENT가 없거나 검증되지 않으면 정상 묶음으로 읽지 않는다. 사용자는 새 출력 경로로 다시 실행할 수 있다.
- 기존 묶음의 교체 전 실패는 이전 CURRENT를 유지한다. 교체 후 결과를 확인할 수 없는 경우 이전 결과가 유지됐다고 반환하지 않는다.
- 게시되지 않은 최종 자료·스냅숏이 남아도 CURRENT에서 참조하지 않으므로 현재 버전에 섞이지 않는다. 다음 호출은 같은 해시 파일을 검증해 재사용할 수 있다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| publish_bundle-01 2·4~12단계 신규 | 신규 원문 A·Snapshot S | generation=1,parent_id=null,source hash=A,CURRENT→H(Envelope) | 고정 입력·외부 응답·실패 주입으로 호출 순서·반환·오류·입력 불변과 자원 정리를 대조한다. |
| publish_bundle-02 4~12단계 추가 버전 | A 기준 수정 후 B | generation+1,parent_id=A,기존 A의 모든 파일 해시 불변 | 고정 입력·외부 응답·실패 주입으로 호출 순서·반환·오류·입력 불변과 자원 정리를 대조한다. |
| publish_bundle-03 3~4단계 경합 | A를 읽은 두 프로세스 | 첫 게시 성공; 둘째는 잠금 중이면 STORE_BUSY, 이후면 STALE_SNAPSHOT | 고정 입력·외부 응답·실패 주입으로 호출 순서·반환·오류·입력 불변과 자원 정리를 대조한다. |
| publish_bundle-04 7~9단계 미커밋 실패 | 자료 기록·Envelope 기록 중 실패 | CURRENT 이전 값, 정상 이전 버전을 읽을 수 있음 | 고정 입력·외부 응답·실패 주입으로 호출 순서·반환·오류·입력 불변과 자원 정리를 대조한다. |
| publish_bundle-05 11단계 커밋 재확인 | os.replace 성공 뒤 예외 | 새 CURRENT를 확인하면 새 버전 성공 반환 | 고정 입력·외부 응답·실패 주입으로 호출 순서·반환·오류·입력 불변과 자원 정리를 대조한다. |
| publish_bundle-06 11단계 결과 불명 | 교체 뒤 CURRENT 접근 실패 | STORE_IO,commit_state="unknown" | 고정 입력·외부 응답·실패 주입으로 호출 순서·반환·오류·입력 불변과 자원 정리를 대조한다. |
| publish_bundle-07 6단계 자료 재생성 조건 | 같은 asset_id의 bbox 변경, 새 바이트 없음 | STORE_INTEGRITY, 기존 그림 파일로 잘못 표시하지 않음 | 고정 입력·외부 응답·실패 주입으로 호출 순서·반환·오류·입력 불변과 자원 정리를 대조한다. |
| publish_bundle-08 5·8~12단계 동일 바이트 재게시 | Snapshot 동일·재생성 자료도 이전과 같은 바이트 | 자료 파일 재사용 가능, generation+1의 새 Envelope·CURRENT 게시, 이전 버전 유지 | 고정 입력·외부 응답·실패 주입으로 호출 순서·반환·오류·입력 불변과 자원 정리를 대조한다. |

각 파일 단계에 실패를 주입하고 이전·현재 해시와 남은 파일을 확인한다. 파일 게시 성공 여부와 인간의 최종 승인 여부를 혼동하지 않는다.
