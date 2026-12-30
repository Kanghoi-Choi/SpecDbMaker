# spec_parser.review.inspect._request_body 설계

상위 문서는 [../design.md](../design.md)이다.

## 요약

- 종류는 일반 함수이다.
- 이름은 `spec_parser.review.inspect._request_body`이고 구현 위치는 [../../../../../../../src/spec_parser/review/inspect.py](../../../../../../../src/spec_parser/review/inspect.py)이다.
- 현재 단위에 필요한 원문·검수 자료·지침을 실제 HTTP 요청 본문과 같은 바이트로 직렬화한다.
- 수신 객체 없이 동기적으로 호출한다. 중간 값을 산출하지 않는다.

## 범위·전제·실행 환경

Python 3.12 가상환경에서 [../design.md](../design.md)의 경계를 따른다.

## 참조 계약

- [../../../01-types/34-unit/design.md](../../../01-types/34-unit/design.md)에서 단위 자료와 내용 지문 계약을 따른다.
- [../../../01-types/33-reviewpolicy/design.md](../../../01-types/33-reviewpolicy/design.md)에서 정책과 모델 옵션 계약을 따른다.
- [../../../01-types/01-jsonvalue/design.md](../../../01-types/01-jsonvalue/design.md)에서 직렬화할 확인 자료 계약을 따른다.
- [../../../01-types/26-pagedata/design.md](../../../01-types/26-pagedata/design.md)에서 원문 쪽 계약을 따른다.
- [../05-_page_image/design.md](../05-_page_image/design.md)에서 전체 영역 이미지 계약을 따른다.
- [../../../01-types/design.md](../../../01-types/design.md)에서 정규 JSON과 UTF-8 변환 계약을 따른다.
- [../../20-protocol/01-check_request/design.md](../../20-protocol/01-check_request/design.md)에서 추가 확인 입력 형식 계약을 따른다.

## 사용 조건과 보장

- 사용 전 검수 실행이나 읽기 전용 예상 산출을 맡은 호출자가 현재 검수 입력을 준비한다.
- 전송할 JSON의 UTF-8 바이트다. 쪽 렌더에 실패한 단위는 None이다.
- 지정된 입력 계약 밖의 예기치 않은 오류는 전파한다. 호출자가 실행을 중단하고 임시 자료를 해제한다.
- 호출자가 빈 값과 실패 사유를 구분한다. 정책과 본문은 현재 호출에만 사용하고 자료·인증 정보가 포함된 상태로 기록하거나 외부에 내보내지 않는다.

## 호출 정의

```python
def _request_body(
    unit: Unit, policy: ReviewPolicy, instruction: str, additional: dict[str, JsonValue],
    pages: dict[int, PageData], source_bytes: bytes, images: dict[int, str | None], remaining: Counter[int],
) -> bytes | None:
    ...
```

암묵적으로 전달하는 인자와 가변 인자는 없다.

## 매개변수

### 필수 매개변수

| 이름 | 타입 | 전달 방식 | 의미·제약 |
| --- | --- | --- | --- |
| `unit` | `Unit` | 위치 또는 이름 | 현재 요청할 단위와 해당 쪽 목록 |
| `policy` | `ReviewPolicy` | 위치 또는 이름 | 정책 지문까지 확인한 설정 |
| `instruction` | `str` | 위치 또는 이름 | 선택한 지침의 전체 문자열 |
| `additional` | `dict[str, JsonValue]` | 위치 또는 이름 | 지침 3·4·5의 확인 요청. 지침 2는 빈 사전 |
| `pages` | `dict[int, PageData]` | 위치 또는 이름 | 현재 원문 쪽 번호별 자료 |
| `source_bytes` | `bytes` | 위치 또는 이름 | 원본 PDF 전체 바이트 |
| `images` | `dict[int, str \| None]` | 위치 또는 이름 | 현재 호출에서만 공유하는 쪽별 임시 이미지 또는 실패 |
| `remaining` | `Counter[int]` | 위치 또는 이름 | 현재 처리할 단위를 포함하는 쪽별 남은 사용 횟수 |

## 반환값

반환 타입은 `bytes | None`이다. 전송할 JSON의 UTF-8 바이트다. 쪽 렌더에 실패한 단위는 None이다.

## 상태·외부 변화

호출자에게 받은 이미지와 남은 횟수 사전의 원소만 제자리에서 바꾼다. 원문·설정·검수 이력·단위는 변경하지 않는다. 파일이나 네트워크에 쓰지 않는다.

## 외부 형식

user.content는 첫 항목 {type:"text",text:C({unit_id,content_hash,kind,payload}).decode("utf-8")}, 이후 페이지 오름차순으로 {type:"text",text:"PDF page {p}"}, {type:"image_url",image_url:{url:"data:image/png;base64,"+PNG의 표준 Base64}}를 번갈아 넣는다. payload의 원문 Fragment.raw_text는 직접 추출된 문자 근거이며 전체 원문을 추출했다는 의미가 아니다. 전체 페이지 이미지를 함께 대조한다.

지침 3·4·5는 첫 text의 기존 네 필드에 [../../20-protocol/01-check_request/design.md](../../20-protocol/01-check_request/design.md)로 준비한 두 필드를 합친다. 전체 요청은 `{model,messages,stream:false,max_tokens:max_output_tokens,...parameters}`이다. 첫 메시지의 역할은 system, 다음은 user다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/34-unit/design.md](../../../01-types/34-unit/design.md) | 단위 자료와 내용 지문 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/33-reviewpolicy/design.md](../../../01-types/33-reviewpolicy/design.md) | 정책과 모델 옵션 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/01-jsonvalue/design.md](../../../01-types/01-jsonvalue/design.md) | 직렬화할 확인 자료 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/26-pagedata/design.md](../../../01-types/26-pagedata/design.md) | 원문 쪽 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../05-_page_image/design.md](../05-_page_image/design.md) | 전체 영역 이미지 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/design.md](../../../01-types/design.md) | 정규 JSON과 UTF-8 변환 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../20-protocol/01-check_request/design.md](../../20-protocol/01-check_request/design.md) | 추가 확인 입력 형식 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |

## 상세 동작

1. 단위 ID·내용 지문·종류·전체 자료와 정책별 추가 확인을 정규 JSON 텍스트로 넣는다. 원래 쪽 순서로 실제 쪽 표기와 PNG 이미지 값을 붙인다. 캐시의 실패는 반복 사용하되 실패 다음의 새 그림을 불필요하게 만들지 않는다.
2. 한 쪽의 마지막 사용 뒤에는 그 쪽의 이미지 또는 실패를 캐시에서 제거한다. 실패한 단위도 모든 쪽의 남은 횟수를 차감한다. 하나라도 실패하면 단위 전체가 실패한다.
3. 정책의 모델·옵션·응답 상한, system과 user 메시지, stream 거짓을 같은 규칙으로 직렬화한다. 보낼 수 있는 크기인지와 호출 횟수 처리는 호출자가 담당한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| 01 재사용 | 두 단위의 일부 쪽이 같고 마지막 단위에서만 다른 쪽을 포함 | 같은 이미지는 한 번만 렌더하며 최종 캐시가 비어 있다. | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
| 02 호출 대조 | 지침별 원문·설정·단위가 동일 | 실제 전송 직전 요청 바이트와 지문이 같다. | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
| 03 실패 | 여러 쪽 중 첫 쪽 실패, 후속 단위는 두 번째 쪽만 사용 | 첫 요청은 없고 두 번째 쪽이 정상 요청된다. | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
