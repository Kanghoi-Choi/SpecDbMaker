# spec_parser.structure.compose._encapsulated_offset 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose._encapsulated_offset`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: 상호 인증 지원 설명의 네 코드 배경에 세 칸이 겹친 경우 마지막 배경의 대응을 구한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출. 제너레이터가 아니다.

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md#범위전제실행-환경)의 Python 3.12 가상환경과 도구 버전을 적용한다.

## 참조 계약

- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)의 `Box` 원문 좌표 네 개로 나타낸 영역
- [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md)의 `Edge` 선 조각과 방향
- [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md)의 `Char` PDF에서 직접 읽은 문자와 배치
- [../187-_monospace_frame/design.md](../187-_monospace_frame/design.md)의 각 배경과 고정폭 이름 대조
- [../399-_encapsulated_lines/design.md](../399-_encapsulated_lines/design.md)의 요청·응답 사이의 문장과 위치 확인

## 사용 조건과 보장

- 사용 전 조건: 모든 원문 자료는 한 문서에서 읽은 가시 좌표와 식별자를 유지한다.
- 정상 완료 시 보장: 오른쪽 아래 칸에서 왼쪽 경계가 첫 글자에 걸친 배경 한 쌍을 제공한다.
- 실패 시 보장: 근거가 부족하면 빈 사전이다. 예기치 않은 내부 예외는 호출자에게 전달한다.
- 호출자 책임: 추가된 배경 대응에도 다른 칸의 선과 상위 표 전체, 문자 귀속 충돌 검사를 적용한다.

## 호출 정의

```python
def _encapsulated_offset(
    cells: tuple[Box, ...], owner: Box, frames: dict[Box, tuple[Edge, ...]], chars: tuple[Char, ...],
) -> dict[Box, Box]:
    ...
```

모듈 함수이므로 암묵적인 수신 객체가 없다. 모든 인자는 선언 순서를 따르며 생략할 수 없다.

## 매개변수

### 필수 매개변수

- `cells`
  - 타입: `tuple[Box, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 위치가 모두 있는 하위 칸 후보
- `owner`
  - 타입: `Box`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 겹쳐 검출된 작은 후보가 속하는 상위 칸
- `frames`
  - 타입: `dict[Box, tuple[Edge, ...]]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 코드 배경별 원래 선 묶음
- `chars`
  - 타입: `tuple[Char, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 제외 번호를 뺀 쪽의 낱글자와 원래 위치

## 반환값

- 정확한 타입: `dict[Box, Box]`
- 오른쪽 아래 칸에서 왼쪽 경계가 첫 글자에 걸친 배경 한 쌍을 제공한다.
- 근거가 부족하면 빈 사전이다.

## 상태·외부 변화

입력과 그 내부 자료를 변경하지 않는다. 파일이나 네트워크에 접근하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md) | `Box` 원문 좌표 네 개로 나타낸 영역 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md) | `Edge` 선 조각과 방향 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md) | `Char` PDF에서 직접 읽은 문자와 배치 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../187-_monospace_frame/design.md](../187-_monospace_frame/design.md) | 각 배경과 고정폭 이름 대조 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../187-_monospace_frame/design.md](../187-_monospace_frame/design.md) | 각 배경과 고정폭 이름 대조 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../399-_encapsulated_lines/design.md](../399-_encapsulated_lines/design.md) | 요청·응답 사이의 문장과 위치 확인 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../399-_encapsulated_lines/design.md](../399-_encapsulated_lines/design.md) | 요청·응답 사이의 문장과 위치 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. 하위 세 칸과 상위 칸 안의 실제 코드 배경 네 개를 위에서 아래로, 왼쪽부터 정렬한다. 위 한 칸의 밑변은 아랫줄 두 칸의 윗변과 같고 아랫줄 두 칸은 밑변도 같다. 아래 왼쪽 칸의 오른쪽은 위 칸의 왼쪽과 같고 아래 오른쪽 칸은 위 칸의 오른끝과 맞아야 한다. 아래 두 칸 사이에는 간격이 있어야 한다.
2. 세 칸과 뒤 세 배경의 각 경계는 1포인트 이내로 맞춰야 한다. 마지막 칸의 왼끝만 3포인트 초과 4포인트 이하로 배경 안쪽에 있어야 한다. 허용 거리의 경곗값과 10억분의 1포인트 이내인 차이는 그 경곗값으로 본다.
3. 각 배경 안에 중심이 든 모든 문자와 여덟 획을 [../187-_monospace_frame/design.md](../187-_monospace_frame/design.md)로 대조한다. 순서대로 GET_ENCAPSULATED_REQUEST, DELIVER_ENCAPSULATED_RESPONSE, ENCAPSULATED_REQUEST, ENCAPSULATED_RESPONSE_ACK여야 한다.
4. 마지막 칸 왼쪽이 첫 글자 E의 왼쪽 변과 중심 사이에만 걸친 경우 [../399-_encapsulated_lines/design.md](../399-_encapsulated_lines/design.md)에서 두 줄의 실제 문장·순서를 확인한다. 모두 일치하면 마지막 칸과 배경 한 쌍을 돌려준다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| encapsulated-shift | 네 배경과 두 행 안의 하위 세 칸 | 마지막 칸과 실제 배경 한 쌍 | 두 판에서 여덟 획, 첫 문자의 왼끝과 중심 및 배경 차이를 대조한다. |
| encapsulated-stop | 다른 응답명·배치·기울기·일반 문구나 추가 배경 | 빈 사전 | 각 이름의 글자·여백·경계·배경 수와 중심을 바꾸어 확인한다. |
