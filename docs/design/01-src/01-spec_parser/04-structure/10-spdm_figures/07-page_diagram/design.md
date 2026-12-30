# spec_parser.structure.spdm_figures.page_diagram 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.spdm_figures.page_diagram`
- 구현 위치: [../../../../../../../src/spec_parser/structure/spdm_figures.py](../../../../../../../src/spec_parser/structure/spdm_figures.py)
- 동작: SPDM의 한 도해와 대응하는 표제·영역 및 원본 자료를 확인한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출. 제너레이터가 아니다.
- 분해 검토에서 개별 도해의 위치와 내부 판정은 나누고, 같은 제목의 후보를 수집해 전체에서 정확히 한 도해를 선택하는 순서는 하나로 유지한다.

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md#범위전제실행-환경)의 Python 3.12 가상환경과 도구 버전을 적용한다.

## 참조 계약

- [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md)의 `LayoutPage` 쪽의 배치와 원문 후보
- [../01-diagram/design.md](../01-diagram/design.md)의 `Diagram` 보존할 영역과 표제 및 원문 근거
- [../02-_rectangles/design.md](../02-_rectangles/design.md)의 외곽 탐색
- [../05-_caption_position/design.md](../05-_caption_position/design.md)의 표제와 외곽의 위치 확인
- [../06-_panel/design.md](../06-_panel/design.md)의 내부 영역 수집
- [../04-_certificate_models/design.md](../04-_certificate_models/design.md)의 인증서 상자와 연결 대조
- [../09-_measurement_log/design.md](../09-_measurement_log/design.md)의 측정 응답과 로그를 잇는 두 격자와 선 대조
- [../12-_log_example/design.md](../12-_log_example/design.md)의 두 열의 상자와 연결선 대조
- [../16-_event_flow/design.md](../16-_event_flow/design.md)의 두 참여자와 이벤트 교환 도해 대조
- [../20-_ready_flow/design.md](../20-_ready_flow/design.md)의 응답 준비 메시지와 시간 조건을 확인
- [../23-_exchange_flow/design.md](../23-_exchange_flow/design.md)에 따라 상호 인증의 일반·최적화 그림에서 메시지 순서, 가로 경로와 양쪽 주석을 확인한다.
- [../24-_key_schedule/design.md](../24-_key_schedule/design.md)에 따라 키 일정 그림의 독립 상자 여덟 개와 바깥쪽 이름을 구분하고 아래 동명 표를 제외한다.
- [../25-_flow_intro/design.md](../25-_flow_intro/design.md)에 따라 직전 쪽 표제 앞의 설명에서 같은 그림 번호·이름과 이어지는 여백 번호·문자 순서를 맞춘다.
- [../30-_update_flow/design.md](../30-_update_flow/design.md)에 따라 상단의 두 참여자, 중앙 이름표와 범례를 대조해 직전 쪽의 유사한 두 표제를 구분한다.
- [../35-_short_flow/design.md](../35-_short_flow/design.md)에서 상단 두 이름, 짧은 두 메시지와 그 화살표·설명를 확인한다.
- [../36-_basic_flow/design.md](../36-_basic_flow/design.md)에서 세로선과 아래 세 칸이 있는 기본 상호 인증 예제의 문구를 확인한다.

## 사용 조건과 보장

- 사용 전 조건: 모든 원문 자료는 한 문서에서 읽은 가시 좌표와 식별자를 유지한다.
- 정상 완료 시 보장: 실제 인쇄 위치와 도형이 모두 대응한 하나의 그림 자료를 반환한다.
- 실패 시 보장: 대응이 없거나 둘 이상이면 `None`을 반환한다. 예기치 않은 내부 예외는 호출자에게 전달한다.
- 호출자 책임: 표 추출 실패 및 쪽·절 경계, 문자 귀속과 공유를 점검한 뒤 원래 후보를 근거로 남기고 연결한다.

## 호출 정의

```python
def page_diagram(page: LayoutPage, previous: LayoutPage | None) -> Diagram | None:
    ...
```

모듈 함수이므로 암묵적인 수신 객체가 없다. 모든 인자는 선언 순서를 따르며 생략할 수 없다.

## 매개변수

### 필수 매개변수

- `page`
  - 타입: `LayoutPage`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 도해를 찾을 현재 쪽의 배치
- `previous`
  - 타입: `LayoutPage | None`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 물리적으로 바로 앞 쪽의 배치. 사용할 수 없으면 None을 전달한다.

## 반환값

- 정확한 타입: `Diagram | None`
- 실제 인쇄 위치와 도형이 모두 대응한 하나의 그림 자료를 반환한다.
- 대응이 없거나 둘 이상이면 `None`을 반환한다.

## 상태·외부 변화

입력과 그 내부 자료를 변경하지 않는다. 파일이나 네트워크에 접근하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md) | `LayoutPage` 쪽의 배치와 원문 후보 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../01-diagram/design.md](../01-diagram/design.md) | `Diagram` 보존할 영역과 표제 및 원문 근거 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../02-_rectangles/design.md](../02-_rectangles/design.md) | 외곽 탐색 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../02-_rectangles/design.md](../02-_rectangles/design.md) | 외곽 탐색 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../05-_caption_position/design.md](../05-_caption_position/design.md) | 표제와 외곽의 위치 확인 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../05-_caption_position/design.md](../05-_caption_position/design.md) | 표제와 외곽의 위치 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../06-_panel/design.md](../06-_panel/design.md) | 내부 영역 수집 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../06-_panel/design.md](../06-_panel/design.md) | 내부 영역 수집 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../04-_certificate_models/design.md](../04-_certificate_models/design.md) | 인증서 상자와 연결 대조 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../04-_certificate_models/design.md](../04-_certificate_models/design.md) | 인증서 상자와 연결 대조 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../09-_measurement_log/design.md](../09-_measurement_log/design.md) | 측정 응답과 로그를 잇는 두 격자와 선 대조 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../09-_measurement_log/design.md](../09-_measurement_log/design.md) | 측정 응답과 로그를 잇는 두 격자와 선 대조 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../12-_log_example/design.md](../12-_log_example/design.md) | 두 열의 상자와 연결선 대조 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../12-_log_example/design.md](../12-_log_example/design.md) | 두 열의 상자와 연결선 대조 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../16-_event_flow/design.md](../16-_event_flow/design.md) | 두 참여자와 이벤트 교환 도해 대조 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../16-_event_flow/design.md](../16-_event_flow/design.md) | 두 참여자와 이벤트 교환 도해 대조 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../20-_ready_flow/design.md](../20-_ready_flow/design.md) | 응답 준비 요청과 응답이 오가는 네 화살표와 대기 조건이 같은 그림에 속하는지 확인한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../20-_ready_flow/design.md](../20-_ready_flow/design.md) | 응답 준비 요청과 응답이 오가는 네 화살표와 대기 조건이 같은 그림에 속하는지 확인한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../23-_exchange_flow/design.md](../23-_exchange_flow/design.md) | 상호 인증의 일반·최적화 그림에서 메시지 순서, 가로 경로와 양쪽 주석을 확인한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../23-_exchange_flow/design.md](../23-_exchange_flow/design.md) | 상호 인증의 일반·최적화 그림에서 메시지 순서, 가로 경로와 양쪽 주석을 확인한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../24-_key_schedule/design.md](../24-_key_schedule/design.md) | 키 일정 그림의 독립 상자 여덟 개와 바깥쪽 이름을 구분하고 아래 동명 표를 제외한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../24-_key_schedule/design.md](../24-_key_schedule/design.md) | 키 일정 그림의 독립 상자 여덟 개와 바깥쪽 이름을 구분하고 아래 동명 표를 제외한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../25-_flow_intro/design.md](../25-_flow_intro/design.md) | 직전 쪽 표제 앞의 설명에서 같은 그림 번호·이름과 이어지는 여백 번호·문자 순서를 맞춘다. | 선언·계약 확정, 연결 시 구현 검증 통과 | 호출부 작성 전, 연결 검증 전 |
| [../30-_update_flow/design.md](../30-_update_flow/design.md) | 상단의 두 참여자, 중앙 이름표와 범례를 대조해 직전 쪽의 유사한 두 표제를 구분한다. | 선언·계약 확정, 연결 시 구현 검증 통과 | 호출부 작성 전, 연결 검증 전 |
| [../35-_short_flow/design.md](../35-_short_flow/design.md) | 상단 두 이름, 짧은 두 메시지와 그 화살표·설명 | 선언·계약 확정, 연결 시 구현 검증 통과 | 호출부 작성 전, 연결 검증 전 |
| [../36-_basic_flow/design.md](../36-_basic_flow/design.md) | 세로선과 아래 세 칸이 있는 기본 상호 인증 예제의 문구 | 선언·계약 확정, 연결 시 구현 검증 통과 | 호출부 작성 전, 연결 검증 전 |

## 상세 동작

1. 읽기에 실패하거나 여백 번호 또는 선이 없는 현재 쪽은 보류한다. 직전 쪽이 있으면 먼저 살피고 현재 쪽을 살핀다. 번호가 붙은 굵은 캡션은 전체 원문이 `Figure `, 0으로 시작하지 않는 1~4자리 ASCII 번호와 ` — `에 이어 지정한 표제 본문으로 끝나야 한다. 표제 본문에 맞는 판독 함수를 한 개 지정한다.
   - 무번호 굵은 캡션은 Mutual authentication key exchange example 또는 Optimized mutual authentication key exchange example인 경우에 한해 상호 인증 후보로 추가한다.
   - 번호가 붙은 KEY_UPDATE protocol example flow와 KEY_UPDATE protocol change all keys example flow는 직전 쪽의 단독 표제로 제한한다. [../25-_flow_intro/design.md](../25-_flow_intro/design.md)에 직전 쪽, 표제, `illustrates a typical key update`, 각각 2~3행과 3행을 전달한다. 제목과 설명이 맞지 않거나 직전 쪽의 표제 뒤로 다른 문장이 오거나 그림 쪽에 동일한 표제 한 줄이 중복 인쇄되면 보류한다.
   - 같은 조건으로 직전 쪽 표제 앞에서 `Responder authentication: Runtime challenge-response flow`는 두 줄, `Measurement retrieval flow`는 네 줄과 공통 첫 구절 `shows the high-level request-response`를 확인한다. `Mutual authentication basic flow`는 한 줄의 설명과 `illustrates, as an example, the basic mutual authentication flow.`를 확인한다. 여백 번호를 별도로 인쇄한 판의 순서도 직전 쪽 전체 여백 번호의 위치·순서를 확인한 후에만 허용한다.
2. 표제 후보가 있으면 현재 쪽 선에서 [../02-_rectangles/design.md](../02-_rectangles/design.md)로 닫힌 외곽을 찾는다. 쪽의 네 경계 안쪽이고 폭은 쪽의 절반 초과, 높이는 쪽의 15% 초과이며 위쪽 위치가 쪽 높이의 20% 미만인 후보만 쓴다. 단, RESPOND_IF_READY 둘레에 백틱이 있는 표제는 아래쪽 제목으로 한정하고 그 도해의 위쪽은 쪽 높이의 40% 초과 50% 미만이어야 한다. 백틱이 없는 같은 제목은 직전 쪽의 제목으로 한정한다.
3. 각 외곽과 표제 쌍에 현재 쪽·직전 쪽을 함께 전달해 [../05-_caption_position/design.md](../05-_caption_position/design.md)의 위치 조건을 확인한다. 참일 때만 [../06-_panel/design.md](../06-_panel/design.md)에 현재 쪽과 외곽·표제를 주어 도해를 얻는다.
4. `SPDM certificate chain models`이면 [../04-_certificate_models/design.md](../04-_certificate_models/design.md)에, `Measurement Extension Log Example`이면 [../09-_measurement_log/design.md](../09-_measurement_log/design.md)에, `Example for Verifying Measurement Extension Log Entries`이면 [../12-_log_example/design.md](../12-_log_example/design.md)에, `Event flow diagram`이면 [../16-_event_flow/design.md](../16-_event_flow/design.md)에 도해를 주어 확인한다. 응답 준비 흐름은 RESPOND_IF_READY 뒤에 flow leading to completion이 있는 두 표기를 [../20-_ready_flow/design.md](../20-_ready_flow/design.md)에서 확인한다. 상호 인증의 두 무번호 표제와 번호 있는 Optimized session-based mutual authentication example은 [../23-_exchange_flow/design.md](../23-_exchange_flow/design.md)에, 번호 있는 Key schedule은 [../24-_key_schedule/design.md](../24-_key_schedule/design.md)에 원래 도해를 주어 확인한다. 두 KEY_UPDATE 표제는 [../30-_update_flow/design.md](../30-_update_flow/design.md)에서 내부 격자와 줄을 대조한다. 두 짧은 흐름은 [../35-_short_flow/design.md](../35-_short_flow/design.md), 기본 상호 인증은 [../36-_basic_flow/design.md](../36-_basic_flow/design.md)와 대조한다. 모든 후보 중 대응이 정확히 하나일 때만 해당 그림을 반환한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| diagram-match | 여백 번호가 이어지는 직전 쪽 제목과 같은 쪽 아래 제목 | 판본마다 하나의 그림 | SPDM 1.3.0~1.3.2와 1.4.0~1.4.1의 제목·외곽·원문을 대조한다. |
| diagram-none | 래스터, 다른 제목, 후보 중복, 손상된 선 | None | SPDM 1.3.3과 변형 배치를 대조한다. |
| diagram-log | 위쪽은 앞 표제의 도해이고 아래에는 다음 도해의 표제가 있는 쪽 | 대응하는 표제와 도해만 연결한다. | 그림을 인용하는 본문과 내부 소제목, 측정 로그의 다음 그림 표제가 다른 곳으로 이동하지 않는지 대조한다. |
| diagram-example | 연달아 있는 측정 로그 그림과 다음 예시 | 인접하지만 문구와 다른 도해인 경우는 보류한다. | 두 그림의 표제를 맞바꾸고 원래 인쇄와 비교한다. |
| diagram-events | 일부 기호가 회전하고 한 글자씩 분리된 도해 | 정식 제목과 내부 배치가 모두 일치한 경우만 연결 | 다른 절과 다른 그림 표제·내부 기울어진 글자의 순서 및 원문 위치를 비교한다. |
| diagram-ready | 같은 쪽 아래 또는 직전 쪽 표제가 코드 이름을 가진 응답 준비 그림 | 원래 백틱과 표제 위치를 보존해 하나만 연결 | 다른 도해 또는 중복 표제와 실제 소개 문장·아래쪽 표를 구분한다. |
| flow-key-exchange | 상호 인증 예제 및 Key schedule의 인접한 두 표제 | 내부 그림과 위치가 모두 일치하는 제목만 선택 | 앞뒤 도해의 제목과 같은 이름의 표를 교환한다. |
| flow-update | 이전 쪽에 있는 표제가 한 줄인 유사한 예제 두 개와 연달아 있는 도해 | 설명과 내부 모양까지 맞는 표제만 원문과 함께 연결 | 인쇄 번호·설명·경계·다른 표제와 선을 바꾸고 미확정 상태와 다른 근거를 대조한다. |
| flow-pairs | 비슷한 격자의 짧은 응답 그림 두 개와 기본 상호 인증 그림 | 직전 설명·화살표·메시지와 아래쪽 격자가 맞는 제목만 연결 | 세 그림의 제목과 이름표·좌우 설명·획·아래쪽 표를 바꾸어 비교한다. |
| flow-update-duplicate | 그림 아래에 앞쪽과 동일한 제목이 또 있는 경우 | 두 제목 모두 연결하지 않는다. | 다른 번호의 다음 그림 제목이 있는 경우와 대조한다. |
