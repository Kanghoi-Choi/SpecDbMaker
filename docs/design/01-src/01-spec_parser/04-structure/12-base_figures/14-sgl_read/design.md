# spec_parser.structure.base_figures.sgl_read 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.base_figures.sgl_read`
- 구현 위치: [../../../../../../../src/spec_parser/structure/base_figures.py](../../../../../../../src/spec_parser/structure/base_figures.py)
- 동작: SGL 읽기 예시의 인쇄 표제와 모든 상자·주변 이름·연결선이 대응하면 원문 문자를 돌려준다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출. 제너레이터가 아니다.

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md#범위전제실행-환경)의 Python 3.12 가상환경과 도구 버전을 적용한다.

## 참조 계약

- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)의 `Box` 원문 좌표 네 개로 나타낸 영역
- [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md)의 `Char` PDF에서 직접 읽은 문자와 배치
- [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md)의 `Edge` 선 조각과 방향
- [../10-_sgl_frames/design.md](../10-_sgl_frames/design.md)의 이중 인쇄한 각 상자의 외곽
- [../11-_sgl_fields/design.md](../11-_sgl_fields/design.md)의 주소·길이 및 구간 순서
- [../12-_sgl_labels/design.md](../12-_sgl_labels/design.md)의 상자 바깥의 설명과 인쇄 위치
- [../13-_sgl_arrows/design.md](../13-_sgl_arrows/design.md)의 연결선과 화살촉 형상

## 사용 조건과 보장

- 사용 전 조건: 모든 원문 자료는 한 문서에서 읽은 가시 좌표와 식별자를 유지한다.
- 정상 완료 시 보장: 표제와 도해가 하나의 예시를 이루면 그림 안팎의 원래 글자를 인쇄한 순서로 반환한다.
- 실패 시 보장: 근거가 불충분하면 빈 튜플을 반환한다. 예기치 않은 내부 예외는 호출자에게 전달한다.
- 호출자 책임: 쪽별로 원문의 연속성·그림 외곽·표제와의 충돌을 확인하고 원래 표기와 위치를 그대로 보존한다.

## 호출 정의

```python
def sgl_read(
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
  - 의미·제약: 위쪽 화살표를 포함한 모든 선의 직사각형 외곽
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
- 표제와 도해가 하나의 예시를 이루면 그림 안팎의 원래 글자를 인쇄한 순서로 반환한다.
- 근거가 불충분하면 빈 튜플을 반환한다.

## 상태·외부 변화

입력과 그 내부 자료를 변경하지 않는다. 파일이나 네트워크에 접근하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md) | `Box` 원문 좌표 네 개로 나타낸 영역 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md) | `Char` PDF에서 직접 읽은 문자와 배치 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md) | `Edge` 선 조각과 방향 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../10-_sgl_frames/design.md](../10-_sgl_frames/design.md) | 이중 인쇄한 각 상자의 외곽 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../10-_sgl_frames/design.md](../10-_sgl_frames/design.md) | 이중 인쇄한 각 상자의 외곽 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../11-_sgl_fields/design.md](../11-_sgl_fields/design.md) | 주소·길이 및 구간 순서 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../11-_sgl_fields/design.md](../11-_sgl_fields/design.md) | 주소·길이 및 구간 순서 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../12-_sgl_labels/design.md](../12-_sgl_labels/design.md) | 상자 바깥의 설명과 인쇄 위치 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../12-_sgl_labels/design.md](../12-_sgl_labels/design.md) | 상자 바깥의 설명과 인쇄 위치 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../13-_sgl_arrows/design.md](../13-_sgl_arrows/design.md) | 연결선과 화살촉 형상 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../13-_sgl_arrows/design.md](../13-_sgl_arrows/design.md) | 연결선과 화살촉 형상 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. 표제는 한 자리 이상 네 자리 이하인 양수 번호가 붙은 Figure의 SGL Read Example 한 줄이다. 선 외곽은 폭 442.35, 높이 493.695포인트이다. 위치·크기 비교에는 0.03포인트와 실수 오차 10억분의 1포인트를 허용한다.
2. 외곽 안 전체 364획과 여기에 왼쪽 6포인트, 위쪽 12포인트, 오른쪽 20포인트를 더한 영역 안에 중심이 있는 글자 743개를 사용한다. 문자는 ID의 길이·사전 순으로 정렬한다. 회전이 없고 ArialMT 낱글자이며 폭은 양수다. 글자 크기는 10.532 또는 8.777포인트이고 높이도 같아야 한다. 이 비교에는 0.001포인트와 실수 오차 10억분의 1포인트를 허용한다.
3. 앞 아홉 획 뒤 280획으로 [../10-_sgl_frames/design.md](../10-_sgl_frames/design.md)에서 상자 35개를 찾는다. 메모리 외곽 좌우와 마지막 구간 밑변이 전체 외곽이며 첫 논리 블록은 맨 위에서 31.607포인트 아래에 있다.
4. [../11-_sgl_fields/design.md](../11-_sgl_fields/design.md)와 [../12-_sgl_labels/design.md](../12-_sgl_labels/design.md)에 각 상자와 전체 글자, [../13-_sgl_arrows/design.md](../13-_sgl_arrows/design.md)에 각 상자와 나머지 연결선을 전달한다. 모두 일치하는 경우에만 그 문자를 반환한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| sgl-read | 위쪽 화살표가 별도 영역이거나 본체와 이어진 그림 | 내부와 외곽 설명에 해당하는 원문 문자 전체 | 여러 판본에서 두 원본 위치와 모든 글자 및 획을 확인하고 다른 그림과 겹치거나 표시가 빠지면 보류함을 대조한다. |
