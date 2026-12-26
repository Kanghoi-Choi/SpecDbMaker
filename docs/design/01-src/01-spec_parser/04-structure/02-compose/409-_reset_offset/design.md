# spec_parser.structure.compose._reset_offset 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose._reset_offset`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: 초기화 설명의 세 코드 배경 중 null 마지막 글자에 걸친 오른쪽 칸 경계를 대조한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출. 제너레이터가 아니다.

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md#범위전제실행-환경)의 Python 3.12 가상환경과 도구 버전을 적용한다.

## 참조 계약

- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)의 `Box` 원문 좌표 네 개로 나타낸 영역
- [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md)의 `Edge` 선 조각과 방향
- [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md)의 `Char` PDF에서 직접 읽은 문자와 배치
- [../187-_monospace_frame/design.md](../187-_monospace_frame/design.md)의 각 배경과 고정폭 이름 대조
- [../408-_reset_lines/design.md](../408-_reset_lines/design.md)의 초기화 설명과 코드의 실제 순서 대조

## 사용 조건과 보장

- 사용 전 조건: 모든 원문 자료는 한 문서에서 읽은 가시 좌표와 식별자를 유지한다.
- 정상 완료 시 보장: null의 마지막 글자 위에 오른쪽이 걸친 칸과 코드 배경의 대응 한 쌍을 제공한다.
- 실패 시 보장: 근거가 부족하면 빈 사전이다. 예기치 않은 내부 예외는 호출자에게 전달한다.
- 호출자 책임: 추가된 배경 대응에도 다른 칸의 선과 상위 표 전체, 문자 귀속 충돌 검사를 적용한다.

## 호출 정의

```python
def _reset_offset(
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
- null의 마지막 글자 위에 오른쪽이 걸친 칸과 코드 배경의 대응 한 쌍을 제공한다.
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
| [../408-_reset_lines/design.md](../408-_reset_lines/design.md) | 초기화 설명과 코드의 실제 순서 대조 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../408-_reset_lines/design.md](../408-_reset_lines/design.md) | 초기화 설명과 코드의 실제 순서 대조 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. 하위 세 칸은 위에서 아래로 맞닿고 첫 두 칸의 왼쪽이 마지막 칸 오른쪽과 같아야 한다. 한 상위 칸 안에 엄격히 들어오는 코드 배경을 위에서부터 정렬해 세 개만 있어야 한다.
2. 첫 칸 왼쪽은 배경보다 오른쪽으로 2~2.5포인트, 다음 두 칸의 왼쪽 차이는 1포인트 이내다. 첫 두 칸 오른쪽은 배경에서 0.001포인트 이내, 마지막 칸의 오른쪽은 배경 오른쪽보다 3포인트 초과 4포인트 이내로 왼쪽에 있어야 한다. 세 칸 위와 아래 위치의 차이는 1포인트 이내다. 경계에서 10억분의 1포인트까지는 경계와 같은 값으로 본다.
3. [../187-_monospace_frame/design.md](../187-_monospace_frame/design.md)로 각 배경의 획과 내부에 중심이 있는 글자를 확인한다. 각 배경의 원문은 왼쪽부터 읽어 위에서부터 NEGOTIATE_ALGORITHMS, CHALLENGE_AUTH, null이어야 한다.
4. 마지막 칸 오른쪽은 마지막 l의 중심보다 오른쪽이며 글자 끝보다 왼쪽이어야 한다. [../408-_reset_lines/design.md](../408-_reset_lines/design.md)에 세 원문과 상위 칸·전체 문자를 전달한다. 네 줄의 원문까지 맞으면 맨 아래 한 쌍을 반환한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| reset-offset | 세 칸의 공통 위치와 l의 오른쪽이 걸친 경우 | 네 줄과 실제 배경이 맞으면 한 쌍 | 상위 칸과 하위 칸 및 코드 영역을 대조하고 쉼표의 소속도 확인한다. |
| reset-offset-hold | 걸친 위치가 글자 중심을 지나거나 배경·글꼴·이름이 다름 | 빈 사전 | 가로 차이 3~4포인트와 중심 안팎, 중복한 선 및 다른 코드의 순서를 대조한다. |
