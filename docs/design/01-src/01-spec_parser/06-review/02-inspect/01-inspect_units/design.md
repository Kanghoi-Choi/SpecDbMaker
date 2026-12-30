# spec_parser.review.inspect.inspect_units 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.review.inspect.inspect_units`
- 구현 위치: [../../../../../../../src/spec_parser/review/inspect.py](../../../../../../../src/spec_parser/review/inspect.py)
- 동작: 검수 단위를 원문 이미지와 API로 대조하여 지적과 확인 근거를 반환한다.
- 호출 형태: 일반 함수.
- 실행 형태: 동기 일반 호출; 제너레이터가 아니다.
- 분해 검토에서 전송 전 설정·원문 확인, 지침과 단위 요청 구성을 별도 함수로 나눴다. 40줄을 넘는 처리에서 한 단위의 전송, 시간 제한과 응답 검사, 증분 확정까지 오류 순서와 관련 자원 정리를 한 실행 흐름에 유지한다.

## 범위·전제·실행 환경

- [../../../../../design.md](../../../../../design.md#범위전제실행-환경): Python 3.12 가상환경과 고정 도구 버전을 적용한다.

## 참조 계약

- [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md): 출력과 연결하는 원문 조각
- [../../../01-types/32-reviewconfig/design.md](../../../01-types/32-reviewconfig/design.md): 호출자가 지정한 AI 검수 설정
- [../../../01-types/34-unit/design.md](../../../01-types/34-unit/design.md): 원문과 결과를 대조할 단위
- [../../../01-types/38-reviewdelta/design.md](../../../01-types/38-reviewdelta/design.md): 문서를 변경하지 않은 검수 증분
- [../../../01-types/44-snapshot/design.md](../../../01-types/44-snapshot/design.md): 한 버전의 문서와 검수 근거
- [../../../01-types/53-reviewerror/design.md](../../../01-types/53-reviewerror/design.md): code·details로 전달하는 ReviewError 예외
- [../../01-state/01-evaluate/design.md](../../01-state/01-evaluate/design.md): 검수 단위·기록 유효성·영향 해시·현재 상태를 계산한다.
- [../03-_request_policy/design.md](../03-_request_policy/design.md)에서 설정·원문 및 인증 값 검사와 정책 생성 계약을 따른다.
- [../04-_instructions/design.md](../04-_instructions/design.md)에서 시스템 검수 지침 구성 계약을 따른다.
- [../06-_request_body/design.md](../06-_request_body/design.md)에서 검수 단위의 원문 이미지와 요청 직렬화 계약을 따른다.
- [../07-_scope_keys/design.md](../07-_scope_keys/design.md)에서 미리보기와 같은 단위 선택 및 오류 계약을 따른다.
- [../../05-http_worker/design.md](../../05-http_worker/design.md): http_worker 소스의 선언·import·파일 상태
- [../../../01-types/33-reviewpolicy/design.md](../../../01-types/33-reviewpolicy/design.md): 재사용을 판정하는 검수 정책
- [../../../01-types/35-reviewrecord/design.md](../../../01-types/35-reviewrecord/design.md): 검수 한 번의 근거
- [../../../01-types/design.md](../../../01-types/design.md): 공통 자료형·예외 선언 및 직렬화 계산 계약

## 사용 조건과 보장

- 사용 전 조건: 매개변수의 자료 계약과 지정 실행 환경을 준비한다. 위반 검사는 아래 순서로 수행한다.
- 정상 완료 시 보장: 검수 단위를 원문 이미지와 API로 대조하여 지적과 확인 근거를 반환한다. 반환은 아래 경로별 계약을 따른다.
- 실패 시 보장: 아래 상세 동작의 오류를 전달한다. 유효하다고 확정하지 않은 부분 결과를 정상 반환하지 않고 입력은 유지한다.
- 호출자 책임: 자료 계약에 맞는 입력과 필요한 외부 환경을 준비하고 반환값·지적·오류를 구분한다.

## 호출 정의

```python
def inspect_units(snapshot: Snapshot, source_bytes: bytes, config: ReviewConfig) -> ReviewDelta:
    ...
```

암묵적인 수신 객체는 없다. 모든 인자는 선언 순서의 위치 또는 이름으로 전달하며 기본값·가변 인자는 없다. None 허용 인자도 반드시 제공한다.

## 매개변수

### 필수 매개변수

- `snapshot`
  - 타입: `Snapshot`.
  - 전달 방식: 위치 또는 이름. 선언 순서대로 제공하는 필수 인자다.
  - 의미·제약: 원문과 대조할 현재 버전. 참조 자료형의 필드·관계 제약을 함께 적용한다.
- `source_bytes`
  - 타입: `bytes`.
  - 전달 방식: 위치 또는 이름. 선언 순서대로 제공하는 필수 인자다.
  - 의미·제약: document.doc_id와 해시가 같은 원본. 참조 자료형의 필드·관계 제약을 함께 적용한다.
- `config`
  - 타입: `ReviewConfig`.
  - 전달 방식: 위치 또는 이름. 선언 순서대로 제공하는 필수 인자다.
  - 의미·제약: 실행 한도·endpoint·모델·인증 환경변수 이름. 참조 자료형의 필드·관계 제약을 함께 적용한다.

## 반환값

- 정확한 타입: `ReviewDelta`.
- 검수 단위를 원문 이미지와 API로 대조하여 지적과 확인 근거를 반환한다. 반환은 아래 경로별 계약을 따른다.
- 아래 상세 동작의 오류를 전달한다. 유효하다고 확정하지 않은 부분 결과를 정상 반환하지 않고 입력은 유지한다.

## 상태·외부 변화

원본 Snapshot을 변경하지 않는다. 호출 동안만 페이지 PNG 캐시·인증 값·HTTP 작업 프로세스를 보유하고 종료 전에 해제한다. 설정한 API에는 지정 범위의 PDF 페이지와 파싱 근거를 전송한다. 파일 저장은 수행하지 않는다.

## 외부 형식

고정 시스템 지침은 [../04-_instructions/design.md](../04-_instructions/design.md)의 외부 형식을 따른다. 검수 단위의 자료와 PNG를 담은 user 메시지 및 전체 요청 본문은 [../06-_request_body/design.md](../06-_request_body/design.md)을 따른다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| `spec_parser.types.Fragment`: [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md) | 출력과 연결하는 원문 조각 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `spec_parser.types.ReviewConfig`: [../../../01-types/32-reviewconfig/design.md](../../../01-types/32-reviewconfig/design.md) | 호출자가 지정한 AI 검수 설정 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `spec_parser.types.Unit`: [../../../01-types/34-unit/design.md](../../../01-types/34-unit/design.md) | 원문과 결과를 대조할 단위 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `spec_parser.types.ReviewDelta`: [../../../01-types/38-reviewdelta/design.md](../../../01-types/38-reviewdelta/design.md) | 문서를 변경하지 않은 검수 증분 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `spec_parser.types.Snapshot`: [../../../01-types/44-snapshot/design.md](../../../01-types/44-snapshot/design.md) | 한 버전의 문서와 검수 근거 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `ReviewError`: [../../../01-types/53-reviewerror/design.md](../../../01-types/53-reviewerror/design.md) | code·details로 전달하는 ReviewError 예외 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `spec_parser.review.state.evaluate`: [../../01-state/01-evaluate/design.md](../../01-state/01-evaluate/design.md) | 검수 단위·기록 유효성·영향 해시·현재 상태를 계산한다. | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `spec_parser.review.state.evaluate`: [../../01-state/01-evaluate/design.md](../../01-state/01-evaluate/design.md) | 실제 호출의 반환·오류·외부 변화 대조 | 해당 대상 구현 완료·검증 통과 | 실제 대상을 연결한 검증 전 |
| [../03-_request_policy/design.md](../03-_request_policy/design.md) | 설정·원문 및 인증 값 검사와 정책 생성 | 선언·계약 확정, 연결할 때는 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../04-_instructions/design.md](../04-_instructions/design.md) | 시스템 검수 지침 구성 | 선언·계약 확정, 연결할 때는 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../06-_request_body/design.md](../06-_request_body/design.md) | 검수 단위의 원문 이미지와 요청 직렬화 | 선언·계약 확정, 연결할 때는 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../07-_scope_keys/design.md](../07-_scope_keys/design.md) | 지정한 단위와 지문을 먼저 모두 비교한다. | 선언과 계약 확정, 연결할 때는 구현 검증 | 구현 착수 전, 연결 시험 전 |
| `http_worker.py`: [../../05-http_worker/design.md](../../05-http_worker/design.md) | http_worker 소스의 선언·import·파일 상태 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `http_worker.py`: [../../05-http_worker/design.md](../../05-http_worker/design.md) | 실제 호출의 반환·오류·외부 변화 대조 | 해당 대상 구현 완료·검증 통과 | 실제 대상을 연결한 검증 전 |
| `spec_parser.types.ReviewPolicy`: [../../../01-types/33-reviewpolicy/design.md](../../../01-types/33-reviewpolicy/design.md) | 재사용을 판정하는 검수 정책 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `spec_parser.types.ReviewRecord`: [../../../01-types/35-reviewrecord/design.md](../../../01-types/35-reviewrecord/design.md) | 검수 한 번의 근거 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `types.py`: [../../../01-types/design.md](../../../01-types/design.md) | 공통 자료형·예외 선언 및 직렬화 계산 계약 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| [../../01-state/03-explain/design.md](../../01-state/03-explain/design.md) | 현재 상태와 같은 확인 목록 | 사용할 계약 확정 및 선언 준비, 연결 시 해당 구현 검증 | 구현 착수 전과 연결 검증 전 |
| [../../20-protocol/design.md](../../20-protocol/design.md) | 확인 요청과 응답 지적·추가 근거 검사 | 사용할 계약 확정 및 선언 준비, 연결 시 해당 구현 검증 | 구현 착수 전과 연결 검증 전 |

구현 착수를 위해 사용 대상 전체의 구현 완료를 기다리지 않는다. 계약·선언으로 독립 구현하고 실제 연결 검증 시 필요한 구현만 준비한다. 문서 번호는 착수·호출 순서가 아니다.

## 상세 동작

### 설정 검사·정책 준비

1. 공통 정책 준비 함수를 authenticate=True로 호출한다. 현재 문서와 원문, 제공자 설정·인증 값을 검사하고 검수 정책과 지문 및 인증 값을 얻는다.
2. 모델의 이미지 지원 여부는 호출자 설정의 전제다. 실제 API가 거절하면 단위 실패다. 모델·endpoint를 자동 교체하거나 모델 목록을 추가 호출하지 않는다. 요청은 명시된 endpoint 하나에만 전송하고 HTTP 리다이렉트는 따라가지 않는다.
3. 반환받은 정책을 Snapshot 복사본의 review_policy에 넣어 explain으로 평가한다. 원문 해시 불일치는 CONFIG다. 이전 instruction_version의 기록은 보존하지만 이번 정책의 성공으로 재사용하지 않는다. 지침 3·4·5는 같은 평가에서 만든 확인 목록을 재사용한다. 선택 목록이 있으면 지침과 관계없이 [../07-_scope_keys/design.md](../07-_scope_keys/design.md)에 현재 평가·정책 지문·설정을 전달한다. 전체가 일치하지 않으면 이미지 생성이나 전송 전에 CONFIG로 중단한다.
4. 선택한 버전의 시스템 지침을 만든다. Authorization="Bearer "+환경변수 값, Content-Type="application/json"이다. 선택한 endpoint·model은 아래 대화·이미지 입력 형식과 실행·응답 흐름의 응답 계약을 지원해야 한다. 이미지 미지원·호환되지 않는 요청·응답은 해당 단위 실패로 남긴다. 제공자 이름만으로 호환성을 판단하지 않는다.

### 단위별 대조·응답 검사

1. records=[],issues=[],failures=[],calls=0으로 시작한다. 평가한 전체 단위 중 지정 범위 안의 단위를 순서대로 방문한다. 유효 성공이 있는 단위는 새 요청·기록 없이 건너뛴다. 범위 밖은 렌더링·요청·실패 기록·호출 한도와 쪽 캐시 사용 횟수에서 제외한다.
2. calls==max_calls이면 이후 요청을 중단한다. 아직 처리하지 않은 단위는 unreviewed에 남긴다.
3. 정책에 맞는 추가 확인 요청과 원문을 공통 요청 구성 함수에 전달한다. None이면 failure_code="RENDER" 기록을 추가하고 다음 단위로 간다. 남은 쪽의 이미지 캐시는 호출이 끝날 때 해제한다.
4. 반환받은 요청 바이트의 길이를 검사한다. max_request_bytes를 초과하면 failure_code="REQUEST_SIZE"를 기록하고 전송하지 않는다. 자료를 임의로 자르거나 이미지를 누락하지 않는다.
5. calls를 1 증가시키고 deadline=time.monotonic()+timeout_seconds로 설정한다. HTTP 작업 프로세스를 subprocess.Popen([sys.executable,"-m","spec_parser.review.http_worker"],stdin=PIPE,stdout=PIPE,stderr=PIPE)로 시작한다. Windows에서는 CREATE_NO_WINDOW를 적용한다. 작업 프로세스의 입력 프레임·출력 객체는 담당 소스의 외부 형식을 따른다. response_limit=32×max_output_tokens+1048576이며 body_base64는 직렬화 요청 바이트의 표준 Base64다.
6. 부모는 communicate(input=프로토콜 바이트,timeout=max(0,deadline-time.monotonic()))로 작업 완료를 기다린다. 시간 초과면 worker.kill() 후 communicate로 파이프·자원을 회수하고 TIMEOUT 기록을 만든다. API 작업의 제한 시간은 프로세스 시작부터 결과 대기까지이며 종료 정리 시간은 제외한다. worker는 정상·예외 모두 응답 연결을 닫는다. 서버가 이미 요청을 처리했을 가능성이 있어도 자동 재전송하지 않는다.
7. 응답은 최대 32×max_output_tokens+1048576바이트를 읽고 초과 시 RESPONSE_SIZE다. 비2xx는 HTTP, 네트워크 예외는 NETWORK다. 오류 본문의 인증 관련 문자열을 그대로 기록하지 않는다.
8. 외부 JSON을 중복 키·NaN 없이 읽고 choices 길이=1,choices[0].finish_reason="stop",message.content가 문자열인지 검사한다. tool_calls가 있거나 길이 종료·빈 응답이면 RESPONSE_SHAPE다. content 전체가 단일 JSON이어야 하며 코드 블록 제거·부분 JSON 복구를 하지 않는다. 지침 3·4·5는 메시지의 refusal 값이 null이 아닌 경우도 거부한다.
9. 지침 2의 content 객체 키는 unit_id,content_hash,complete,findings 네 개다. 지침 3·4·5는 check_set, checks도 있어야 하며 [../../20-protocol/02-validate_checks/design.md](../../20-protocol/02-validate_checks/design.md)에 따라 단위 응답 전체를 검사한다. 단위 ID·해시 일치,complete가 bool이고 true여야 한다. false는 INCOMPLETE다. findings 각 항목은 위 고정 필드, 문자열 code/message/suggestion, targets·evidence 배열이다. message·code·targets·evidence는 비어 있을 수 없다. targets의 ID는 Unit.payload의 요소·섹션, 페이지는 Unit.pages 안, bbox는 페이지 안이어야 한다. explanation은 비어 있지 않은 문자열이다. 위반은 RESPONSE_SCHEMA다.
10. [../../20-protocol/05-decode_findings/design.md](../../20-protocol/05-decode_findings/design.md)로 검수 지적을 복원한다. 같은 ID의 다른 내용이 생기면 해당 단위를 RESPONSE_SCHEMA 실패로 처리하고 지적을 일부 반영하지 않는다. 성공 기록의 response는 검증한 content 객체이며 인증·HTTP 헤더를 보존하지 않는다.
11. 성공은 status=success,failure_code=null,findings=생성 지적, 실패는 status=failed,findings=(),response=null,failure_code=위 코드다. 실패한 unit_id를 failures에 추가한다. 한 단위 실패 후 다음 단위로 진행한다.
12. 새 records·issues·policy를 메모리의 Snapshot 복사본에 합쳐 evaluate한다. 지정 범위 밖을 포함한 판본 전체의 최종 missing_unit_ids를 unreviewed로 반환한다. 반환 records는 실제 처리 순서,issues는 id순,failures는 Unit순이다. 원본 Snapshot의 document·기록은 불변이다.

### 공통 오류 처리·자원 정리

설정·자료 계약 위반은 ReviewError로 호출을 종료한다. 단위 전송·응답 실패는 실패 기록으로 남기고 다음 단위를 처리한다. 작업 프로세스와 파이프는 정상·시간 초과·예외 경로 모두 회수하며 인증 값을 오류에 넣지 않는다.

작업 프로세스 비정상 종료·파이프 실패·잘못된 내부 응답 프레임은 NETWORK 단위 실패로 처리한다. 외부 응답 JSON의 형식 실패는 RESPONSE_SHAPE·RESPONSE_SCHEMA와 구분한다.

- 작업 프로세스의 출력, 외부 응답, content를 순서대로 읽는다. 세 경계 모두 객체의 중복 키·비유한 수·잘못된 유니코드를 거부한다. 외부 응답이나 content를 온전한 JSON으로 읽지 못하면 RESPONSE_SHAPE, 읽은 content의 필드·값·근거가 요청과 다르면 RESPONSE_SCHEMA다. 검증을 마친 단위만 기록과 지적을 함께 반영한다.
- AI 요청의 targets는 해당 단위의 요소·섹션 `{"id": ...}` 또는 `{"page": ..., "bbox": ...}`다. 페이지 전체를 가리키는 대상에는 null 좌표를 허용한다. evidence에는 항상 유효한 좌표와 설명이 있어야 한다. 대상은 정규 JSON 바이트 순으로 중복을 제거한다. 인증 값을 되돌려 준 모델 출력은 보존하지 않는다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| 지침 3 항목별 확인 | 같은 단위에서 누락·중복·근거 오류·판단 보류·명시적 일치 | 형식 오류는 단위 전체 실패이며 명시된 보류는 성공 기록에 남는다. | 요청에 사용한 범위와 저장 응답을 다시 대조한다. |
| 지침 4 경계 대조 | 두 쪽의 분리 확인, 여러 단과 유형, 본문만 바뀐 대상·다른 정책·한 쪽 누락 | 전달한 원문을 모두 판독한 현재 정책의 결과만 사용할 수 있고 부분 응답은 실패한다. | 합성 전송에서 JSON과 렌더 범위, 재사용 및 중단의 경계를 검사한다. |
| 지침 5 연결 문구 | 문구 전체와 연결 순서·내용 변조, 지침 4 기록과 비교 | 읽은 내용이 빠지거나 연결이 바뀐 경우 자동 해소하지 않는다. | 합성 전송·응답과 저장 근거를 다시 대조한다. |
| inspect_units-01 대조 1~2단계 호출 상한 | 2개 단위,max_calls=1,첫 complete=true | calls=1,성공 기록 1,두 번째 unreviewed | 고정 입력·외부 응답·실패 주입으로 호출 순서·반환·오류·입력 불변과 자원 정리를 대조한다. |
| inspect_units-02 대조 5~11단계 부분 실패 | 첫 HTTP 500,둘째 정상 | calls=2,실패·성공 각 1,첫 요청 재시도 0 | 고정 입력·외부 응답·실패 주입으로 호출 순서·반환·오류·입력 불변과 자원 정리를 대조한다. |
| inspect_units-03 대조 1단계 재사용 | 원래 성공 기록과 같은 정책·내용 | calls=0,새 records=(),원문 해시 불변 | 고정 입력·외부 응답·실패 주입으로 호출 순서·반환·오류·입력 불변과 자원 정리를 대조한다. |
| inspect_units-04 설정 3단계 정책 버전 | 기존 성공의 instruction_version=1, 현재 지침=2 | 이전 성공을 건너뛰기 근거로 쓰지 않음. 호출 한도 안에서 다시 대조하며 과거 기록 유지 | 고정 입력·외부 응답·실패 주입으로 호출 순서·반환·오류·입력 불변과 자원 정리를 대조한다. |
| inspect_units-05 외부 형식의 캡션 지침 | Figure 캡션의 표·번호 없는 캡션·본문 참조·목록 | 고정 요청에 구분 지침 포함, 캡션 접두어만으로 종류를 바꾸라는 지침 없음 | 고정 입력·외부 응답·실패 주입으로 호출 순서·반환·오류·입력 불변과 자원 정리를 대조한다. |
| inspect_units-06 대조 10~12단계 비수정 | 흐름도를 table로 둔 결과에 AI가 종류 수정안 반환 | AI_FINDING만 추가, kind·uncertain·원문 evidence는 자동 변경하지 않음 | 고정 입력·외부 응답·실패 주입으로 호출 순서·반환·오류·입력 불변과 자원 정리를 대조한다. |
| inspect_units-07 대조 4단계 요청 크기 | 요청 한도 초과 | calls=0,REQUEST_SIZE,미검수 유지 | 고정 입력·외부 응답·실패 주입으로 호출 순서·반환·오류·입력 불변과 자원 정리를 대조한다. |
| inspect_units-scope | 선택한 단위의 앞·사이·뒤에 성공과 미검수가 섞인 판본, 선택의 마지막 지문만 다른 입력 | 유효한 선택의 미검수만 요청한다. 하나라도 틀리면 렌더링·호출·저장이 없다. | 이전 실행의 단위·본문 바이트·성공 기록·미검수와 비교한다. |
| inspect_units-08 설정 1~4단계 제공자 | provider=qwen·deepseek 등, 호환 endpoint·이미지 지원 모델과 정상 고정 응답 | 이름으로 거부하지 않음, 설정된 endpoint·model로 호출, provider를 정책에 보존 | 고정 입력·외부 응답·실패 주입으로 호출 순서·반환·오류·입력 불변과 자원 정리를 대조한다. |
| inspect_units-09 설정 1단계 빈 제공자 | provider가 공백뿐 | CONFIG, API 호출 없음 | 고정 입력·외부 응답·실패 주입으로 호출 순서·반환·오류·입력 불변과 자원 정리를 대조한다. |
| inspect_units-10 대조 8~9단계 응답 검사 | complete=false·해시 불일치·존재하지 않는 ID | 실패 기록, 정상 대조로 인정하지 않음 | 고정 입력·외부 응답·실패 주입으로 호출 순서·반환·오류·입력 불변과 자원 정리를 대조한다. |
| inspect_units-11 대조 10단계 지적 | AI가 수정안 한 개 반환 | Issue 1개,document 해시 불변 | 고정 입력·외부 응답·실패 주입으로 호출 순서·반환·오류·입력 불변과 자원 정리를 대조한다. |
| inspect_units-12 대조 5~6단계 시간 제한 | worker 시간 초과 | kill·자원 회수,TIMEOUT,같은 요청 재전송 없음 | 고정 입력·외부 응답·실패 주입으로 호출 순서·반환·오류·입력 불변과 자원 정리를 대조한다. |
| inspect_units-13 중복과 충돌 | 같은 근거·다른 설명 또는 뒤쪽 지적의 잘못된 좌표 | 한 단위 전체 실패, 지적 0건 | 앞선 단위의 성공만 남고 다음 단위가 이어지는지 확인한다. |
| inspect_units-14 페이지 재사용 | 페이지 단위 둘과 같은 두 페이지의 병합 단위 | 페이지별 PNG 한 번씩 생성 | 실제 전송 전 본문의 페이지 순서와 생성 횟수를 대조한다. |

HTTP worker는 고정 응답 서버로 테스트하고 실제 API의 정확도 평가는 원문 전체 대조로 별도 수행한다.

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| inspect-rotated-table | TCG 표 제목의 순서가 바뀐 결과와 원문 PNG | 기존 대조 계약으로 원문·셀 값 비교; 모델 응답은 자동 수정하지 않음 | 고정 자료·실패 주입으로 값·순서·입력 불변을 대조한다. |
