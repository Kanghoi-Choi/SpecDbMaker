# spec_parser.structure.base_figures.exported_subsystem 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.base_figures.exported_subsystem`
- 구현 위치: [../../../../../../../src/spec_parser/structure/base_figures.py](../../../../../../../src/spec_parser/structure/base_figures.py)
- 동작: 내보낸 하위 시스템의 컨트롤러 방식과 이름공간, 세로 설정 이름과 선이 맞는 경우 그림 문자를 반환한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출. 제너레이터가 아니다.

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md#범위전제실행-환경)의 Python 3.12 가상환경과 도구 버전을 적용한다.

## 참조 계약

- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)의 `Box` 원문 좌표 네 개로 나타낸 영역
- [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md)의 `Edge` 선 조각과 방향
- [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md)의 `Char` PDF에서 직접 읽은 문자와 배치
- [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md)의 `Fragment` 원문 조각과 문자 ID
- [../55-_export_frames/design.md](../55-_export_frames/design.md)의 메모리와 메시지 방식의 배치
- [../57-_export_ink/design.md](../57-_export_ink/design.md)의 두 하위 시스템과 호스트, 연결 순서
- [../59-_export_names/design.md](../59-_export_names/design.md)의 원래 표기와 방향·표의 원문 대조

## 사용 조건과 보장

- 사용 전 조건: 모든 원문 자료는 한 문서에서 읽은 가시 좌표와 식별자를 유지한다.
- 정상 완료 시 보장: 전체 조건과 일치하면 그림의 모든 원문 문자를 원래 순서로 반환한다.
- 실패 시 보장: 하나라도 어긋나면 빈 튜플이다. 예기치 않은 내부 예외는 호출자에게 전달한다.
- 호출자 책임: 같은 쪽에서 번호와 원문 순서의 연속성 및 주변 표·도형·캡션의 간섭을 검사한다.

## 호출 정의

```python
def exported_subsystem(
    box: Box, title: str, chars: tuple[Char, ...], edges: tuple[Edge, ...], labels: tuple[Fragment, ...],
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
- `labels`
  - 타입: `tuple[Fragment, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 텍스트 표에 들어간 세 이름공간의 여섯 줄

## 반환값

- 정확한 타입: `tuple[Char, ...]`
- 전체 조건과 일치하면 그림의 모든 원문 문자를 원래 순서로 반환한다.
- 하나라도 어긋나면 빈 튜플이다.

## 상태·외부 변화

입력과 그 내부 자료를 변경하지 않는다. 파일이나 네트워크에 접근하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md) | `Box` 원문 좌표 네 개로 나타낸 영역 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md) | `Edge` 선 조각과 방향 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md) | `Char` PDF에서 직접 읽은 문자와 배치 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md) | `Fragment` 원문 조각과 문자 ID | 계약 확정·선언 준비 | 구현 착수 전 |
| [../55-_export_frames/design.md](../55-_export_frames/design.md) | 메모리와 메시지 방식의 배치 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../55-_export_frames/design.md](../55-_export_frames/design.md) | 메모리와 메시지 방식의 배치 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../57-_export_ink/design.md](../57-_export_ink/design.md) | 두 하위 시스템과 호스트, 연결 순서 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../57-_export_ink/design.md](../57-_export_ink/design.md) | 두 하위 시스템과 호스트, 연결 순서 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../59-_export_names/design.md](../59-_export_names/design.md) | 원래 표기와 방향·표의 원문 대조 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../59-_export_names/design.md](../59-_export_names/design.md) | 원래 표기와 방향·표의 원문 대조 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. 1~4자리 ASCII 양수 Figure 번호에 이어 `Exported NVM Subsystem that utilizes `, `memory` 또는 `message`, `-based controllers `가 끝 공백까지 맞는지 확인한다.
2. 중심이 그림 안에 있는 원문 문자를 식별자 길이와 사전 순서로 정렬하고 사방 1.25포인트까지 겹치는 원래 선을 모은다.
3. 메모리 방식 246자 또는 메시지 방식 236자에 [../55-_export_frames/design.md](../55-_export_frames/design.md)에서 구한 방식별 상자를 쓴다. [../57-_export_ink/design.md](../57-_export_ink/design.md)에 전체 외곽과 획, 상자 및 방식을 전달한다. [../59-_export_names/design.md](../59-_export_names/design.md)에 외곽과 상자·글자·여섯 조각 및 방식을 주어 인쇄 문구와 원문을 모두 대조한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| exported-subsystem | 설정 표기만 세로이고 세 이름공간이 같은 높이에 있는 그림 | 역할과 원본 상자·선·텍스트 표의 근거가 모두 일치해야 반환 | 두 형식의 표제와 역할을 서로 바꾸거나 상자의 방향, 이름공간 한 줄의 근거, 본문의 문자 손실과 선 추가를 대조한다. |
