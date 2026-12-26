# spec_parser.structure.base_figures.admin_controller 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.base_figures.admin_controller`
- 구현 위치: [../../../../../../../src/spec_parser/structure/base_figures.py](../../../../../../../src/spec_parser/structure/base_figures.py)
- 동작: 단일 관리 컨트롤러 표제와 연결선에 맞는 원문 글자를 포트부터 모은다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출. 제너레이터가 아니다.

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md#범위전제실행-환경)의 Python 3.12 가상환경과 도구 버전을 적용한다.

## 참조 계약

- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)의 `Box` 원문 좌표 네 개로 나타낸 영역
- [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md)의 `Char` PDF에서 직접 읽은 문자와 배치
- [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md)의 `Edge` 선 조각과 방향
- [../16-_admin_links/design.md](../16-_admin_links/design.md)의 둥근 상자와 포트 연결선 확인
- [../17-_admin_names/design.md](../17-_admin_names/design.md)의 포트와 내부 이름의 배치 확인

## 사용 조건과 보장

- 사용 전 조건: 모든 원문 자료는 한 문서에서 읽은 가시 좌표와 식별자를 유지한다.
- 정상 완료 시 보장: 그림과 표제 및 네 줄의 글자가 모두 맞으면 포트 이름부터 전체 원문 문자를 반환한다.
- 실패 시 보장: 다른 경우 빈 튜플을 반환한다. 예기치 않은 내부 예외는 호출자에게 전달한다.
- 호출자 책임: 실제 문자 번호와 같은 쪽의 연속성, 다른 장애물과 표제 및 내부 제목의 충돌을 확인한다.

## 호출 정의

```python
def admin_controller(
    box: Box, title: str, chars: tuple[Char, ...], edges: tuple[Edge, ...],
) -> tuple[Char, ...]:
    ...
```

모듈 함수이므로 암묵적인 수신 객체가 없다. 모든 인자는 선언 순서를 따르며 생략할 수 없다.

## 매개변수

### 필수 매개변수

- `box`
  - 타입: `Box`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 현재 쪽의 닫힌 도해 외곽
- `title`
  - 타입: `str`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 도해 위에 인쇄한 그림 번호와 제목 전체
- `chars`
  - 타입: `tuple[Char, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 제외한 머리말·꼬리말 등을 뺀 쪽의 원문 문자
- `edges`
  - 타입: `tuple[Edge, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 현재 쪽의 모든 원문 선

## 반환값

- 정확한 타입: `tuple[Char, ...]`
- 그림과 표제 및 네 줄의 글자가 모두 맞으면 포트 이름부터 전체 원문 문자를 반환한다.
- 다른 경우 빈 튜플을 반환한다.

## 상태·외부 변화

입력과 그 내부 자료를 변경하지 않는다. 파일이나 네트워크에 접근하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md) | `Box` 원문 좌표 네 개로 나타낸 영역 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md) | `Char` PDF에서 직접 읽은 문자와 배치 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md) | `Edge` 선 조각과 방향 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../16-_admin_links/design.md](../16-_admin_links/design.md) | 둥근 상자와 포트 연결선 확인 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../16-_admin_links/design.md](../16-_admin_links/design.md) | 둥근 상자와 포트 연결선 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../17-_admin_names/design.md](../17-_admin_names/design.md) | 포트와 내부 이름의 배치 확인 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../17-_admin_names/design.md](../17-_admin_names/design.md) | 포트와 내부 이름의 배치 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. Figure 뒤 양의 네 자리 이내 번호 및 NVM Subsystem with One Administrative Controller 한 줄이 끝 공백까지 일치해야 한다.
2. 포트 이름을 포함하도록 위로 14포인트 확장한 위치에 온전히 들어오는 실제 선을 [../16-_admin_links/design.md](../16-_admin_links/design.md)에 원래 외곽과 함께 보내 연결과 방향을 확인한다.
3. 확장 영역에 중심점이 들어오는 모든 원문 문자를 식별자 길이와 사전 순서로 정렬한다. [../17-_admin_names/design.md](../17-_admin_names/design.md)에 외곽·정렬한 문자와 두 번째 선의 수평 여부를 넘겨 확인한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| admin-controller | 제목이 한 관리 컨트롤러를 명시하고 포트가 그림 위에 있는 경우 | 확장 범위의 모든 글자를 순서대로 반환 | 다른 컨트롤러 구성도와 숫자·선·이름이 빠지거나 섞인 사례를 대조한다. |
