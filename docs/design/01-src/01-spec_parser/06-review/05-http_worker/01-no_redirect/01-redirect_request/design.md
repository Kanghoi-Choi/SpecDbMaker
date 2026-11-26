# NoRedirect.redirect_request 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 메서드
- 이름: `NoRedirect.redirect_request`
- 구현 위치: [../../../../../../../../src/spec_parser/review/http_worker.py](../../../../../../../../src/spec_parser/review/http_worker.py)
- 동작: 후속 URL 요청을 만들지 않는다.
- 호출 형태: 인스턴스 메서드; urllib handler가 self를 전달한다.
- 실행 형태: 동기 일반 호출.

## 사용 조건과 보장

- 사용 전 조건: urllib의 redirect handler 호출 규칙.
- 정상 완료 시 보장: 새 요청 객체를 만들지 않는다.
- 실패 시 보장: 외부 상태 변화가 없다.
- 호출자 책임: HTTP 오류를 worker의 응답으로 변환한다.

## 호출 정의

```python
def redirect_request(
    self, req: urllib.request.Request, fp: IO[bytes],
    code: int, msg: str, headers: email.message.Message, newurl: str,
) -> None:
    ...
```

self는 NoRedirect 인스턴스다.

## 매개변수

### 필수 매개변수

- `req: urllib.request.Request`: 원래 요청.
- `fp: IO[bytes]`: 원래 응답 스트림.
- `code: int`: HTTP 상태.
- `msg: str`: HTTP 상태 메시지.
- `headers: email.message.Message`: 응답 헤더.
- `newurl: str`: 제안된 후속 URL.

모두 위치 또는 이름으로 받으며 순서는 선언과 같다. 이 메서드는 값에 따라 예외적으로 이동을 허용하지 않는다.

## 반환값

항상 None. 리다이렉트 요청을 생성하지 않는다는 urllib 계약이다.

## 상세 동작

1. 전달받은 값·스트림을 변경하지 않고 None을 반환한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| RR-01 반환 | 리다이렉트 호출 인자 | None·새 요청 없음 | 반환값·입력 스트림 불변 대조 |
