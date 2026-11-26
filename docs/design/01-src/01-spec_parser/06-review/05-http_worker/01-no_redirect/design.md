# NoRedirect 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 클래스
- 이름: `NoRedirect`
- 구현 위치: [../../../../../../../src/spec_parser/review/http_worker.py](../../../../../../../src/spec_parser/review/http_worker.py)
- 역할: HTTP 리다이렉트 거부
- 직접 구현하는 범위: HTTPRedirectHandler 상속.
- 하위가 담당하는 범위: redirect_request 재정의.

## 사용 조건과 보장

- 사용 전 조건: HTTP worker가 urllib opener에 인스턴스를 등록한다.
- 정상 완료 시 보장: 리다이렉트 대상 요청을 생성하지 않는다.
- 실패 시 보장: HTTPError 처리는 main의 HTTP 실패 계약을 따른다.
- 사용자 책임: 한 endpoint로만 검수 요청을 전송한다.

## 선언·상속

```python
class NoRedirect(urllib.request.HTTPRedirectHandler):
    ...
```

생성자와 나머지 handler 동작은 표준 라이브러리에서 상속하고 직접 생성자를 작성하지 않는다.

## 생성·사용·종료

- NoRedirect()를 opener 생성 시 등록한다. 인스턴스 추가 상태·자원이 없다.
- HTTPRedirectHandler가 리다이렉트 처리 중 아래 메서드를 호출한다.

## 공개 인터페이스

| 이름 | 형태 | 역할·사용법 요약 | 계약을 정의한 설계서 |
| --- | --- | --- | --- |
| redirect_request | 인스턴스 메서드 | None으로 후속 요청 거부 | [01-redirect_request/design.md](01-redirect_request/design.md) |

## 하위 설계

| 번호·이름 | 종류 | 담당 범위 | 설계서 | 구현 위치 |
| --- | --- | --- | --- | --- |
| 01 `NoRedirect.redirect_request` | 메서드 | 후속 URL 요청을 만들지 않는다. | [01-redirect_request/design.md](01-redirect_request/design.md) | [../../../../../../../src/spec_parser/review/http_worker.py](../../../../../../../src/spec_parser/review/http_worker.py) |

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| REDIRECT-01 연결 계약 | 302·다른 Location | 후속 요청 0회 | 고정 로컬 응답 서버 호출 수 비교 |
