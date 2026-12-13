# spec_parser.review.http_worker.main 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.review.http_worker.main`
- 구현 위치: [../../../../../../../src/spec_parser/review/http_worker.py](../../../../../../../src/spec_parser/review/http_worker.py)
- 동작: 파이프로 받은 검수 요청 하나를 전송하고 비밀값 없는 응답 하나를 출력한다.
- 호출 형태: 일반 함수.
- 실행 형태: 동기 일반 호출; 제너레이터가 아니다.
- 분해 검토: 프레임 수신·단일 HTTP 생명주기·응답 정제를 한 프로세스 호출에서 처리한다. 리다이렉트 재정의는 별도 메서드로 분리했으며 나머지 단계는 단일 응답 확정까지 함께 유지한다.

## 범위·전제·실행 환경

- [../../../../../design.md](../../../../../design.md#범위전제실행-환경): Python 3.12 가상환경과 고정 도구 버전을 적용한다.

## 참조 계약

- [../01-no_redirect/design.md](../01-no_redirect/design.md): HTTP 리다이렉트 거부
- [../../../01-types/design.md](../../../01-types/design.md): 공통 자료형·예외 선언 및 직렬화 계산 계약

## 사용 조건과 보장

- 사용 전 조건: inspect_units의 파이프 프로토콜과 부모의 전체 제한 시간이 필요하다.
- 정상 완료 시 보장: 최대 한 HTTP 요청의 정제한 응답 객체 하나를 출력한다.
- 실패 시 보장: 인증·예외 본문을 로그로 내보내지 않는다. 이미 서버가 처리한 요청을 자동 재전송하지 않는다.
- 호출자 책임: 부모가 시간 초과 시 kill 후 communicate로 회수한다. 비정상 종료·파이프 실패·프로토콜 위반은 NETWORK 단위 실패로 처리한다.

## 호출 정의

```python
def main() -> int:
    ...
```

암묵적인 수신 객체는 없다. 모든 인자는 선언 순서의 위치 또는 이름으로 전달하며 기본값·가변 인자는 없다. None 허용 인자도 반드시 제공한다.

## 반환값

- 정확한 타입: `int`.
- 최대 한 HTTP 요청의 정제한 응답 객체 하나를 출력한다.
- 인증·예외 본문을 로그로 내보내지 않는다. 이미 서버가 처리한 요청을 자동 재전송하지 않는다.

## 상태·외부 변화

stdin·stdout과 HTTP 연결을 사용한다. 프로세스가 소유한 연결은 종료 전에 닫고 부모가 파이프·프로세스를 회수한다.

## 외부 형식

입력은 8바이트 길이 접두어와 C({endpoint,headers,body_base64,response_limit})다. 출력은 길이 접두어 없이 C({status,body_base64,error}) 한 개이며 뒤에 로그를 붙이지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| `NoRedirect`: [../01-no_redirect/design.md](../01-no_redirect/design.md) | HTTP 리다이렉트 거부 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `types.py`: [../../../01-types/design.md](../../../01-types/design.md) | 공통 자료형·예외 선언 및 직렬화 계산 계약 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |

구현 착수를 위해 사용 대상 전체의 구현 완료를 기다리지 않는다. 계약·선언으로 독립 구현하고 실제 연결 검증 시 필요한 구현만 준비한다. 문서 번호는 착수·호출 순서가 아니다.

## 상세 동작

1. sys.stdin.buffer에서 8바이트 길이를 정확히 읽는다. 중간 EOF면 실패 응답을 만든다. unsigned big-endian 길이만큼 반복해서 읽고 누적 길이가 같아지면 종료한다. 프레임은 UTF-8 엄격 JSON으로 복원한다.
2. endpoint·headers·body_base64·response_limit 키와 타입을 확인한다. body_base64를 엄격한 표준 Base64로 복원한다. endpoint는 HTTPS host가 있고 userinfo·fragment가 없어야 한다. response_limit는 bool이 아닌 양의 정수다. 입력 프로토콜 실패는 status=0,error=NETWORK,body_base64=빈 문자열로 처리한다.
3. urllib.request.build_opener(NoRedirect())로 생성한 opener에서 urllib.request.Request(endpoint,data=요청 바이트,headers=headers,method="POST")를 한 번 연다. 인증 값·URL·본문은 출력하거나 로그에 남기지 않는다.
4. 응답에서 response_limit+1바이트까지 읽는다. 상한을 초과하면 error=RESPONSE_SIZE이고 실제 2xx status와 빈 body_base64를 반환한다. 비2xx와 HTTPError는 error=HTTP·해당 status·빈 body_base64다. 네트워크 예외는 error=NETWORK·status=0·빈 body_base64다. 2xx·상한 이내이면 error=None, status=응답 상태, body_base64=응답 바이트의 표준 Base64다.
5. HTTP 응답을 finally에서 닫는다. 정상·실패 응답 모두 C({status,body_base64,error}) 하나만 sys.stdout.buffer에 기록하고 flush한다. stderr에는 헤더·예외 본문을 기록하지 않는다. 쓰기 길이가 다르거나 출력·flush가 실패하면 1, 출력 완료면 0을 반환한다.
6. 시간 제한·kill은 호출한 inspect_units가 소유한다. worker는 자동 재시도·후속 리다이렉트 요청을 하지 않는다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| main-01 상세 동작·사용 조건과 보장 | 고정 200 응답·상한 이내 | 요청 1회, error=None, 응답 바이트 일치 | 고정 입력·외부 응답·실패 주입으로 호출 순서·반환·오류·입력 불변과 자원 정리를 대조한다. |
| main-02 상세 동작·사용 조건과 보장 | 302와 다른 주소 Location | 최초 요청만, 후속 요청 0회, error=HTTP | 고정 입력·외부 응답·실패 주입으로 호출 순서·반환·오류·입력 불변과 자원 정리를 대조한다. |
| main-03 상세 동작·사용 조건과 보장 | 상한+1바이트 응답 | RESPONSE_SIZE, 본문 반환 없음 | 고정 입력·외부 응답·실패 주입으로 호출 순서·반환·오류·입력 불변과 자원 정리를 대조한다. |
| main-04 상세 동작·사용 조건과 보장 | 연결 실패·입력 중간 EOF | NETWORK·status=0, 비밀값 출력 없음 | 고정 입력·외부 응답·실패 주입으로 호출 순서·반환·오류·입력 불변과 자원 정리를 대조한다. |
| main-05 출력 실패 | 일부 바이트만 기록하거나 flush 실패 | 종료 코드 1, 재요청 0회 | 출력 스트림 대역과 실제 자식 프로세스의 종료 결과를 확인한다. |
