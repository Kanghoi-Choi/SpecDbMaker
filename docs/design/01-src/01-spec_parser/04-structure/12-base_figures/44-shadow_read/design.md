# spec_parser.structure.base_figures.shadow_read 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.base_figures.shadow_read`
- 구현 위치: [../../../../../../../src/spec_parser/structure/base_figures.py](../../../../../../../src/spec_parser/structure/base_figures.py)
- 동작: 그림자 35개가 겹친 SGL 읽기 예시에서 상자와 화살표, 필드 및 설명의 원문을 구한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출. 제너레이터가 아니다.

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md#범위전제실행-환경)의 Python 3.12 가상환경과 도구 버전을 적용한다.

## 참조 계약

- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)의 `Box` 원문 좌표 네 개로 나타낸 영역
- [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md)의 `Char` PDF에서 직접 읽은 문자와 배치
- [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md)의 `Edge` 선 조각과 방향
- [../40-_sgl_shadows/design.md](../40-_sgl_shadows/design.md)의 이미지와 상자 확인
- [../42-_shadow_links/design.md](../42-_shadow_links/design.md)의 연결선과 화살촉 확인
- [../43-_shadow_notes/design.md](../43-_shadow_notes/design.md)의 그림의 원문과 위치 확인

## 사용 조건과 보장

- 사용 전 조건: 모든 원문 자료는 한 문서에서 읽은 가시 좌표와 식별자를 유지한다.
- 정상 완료 시 보장: 상자와 도형의 설명을 포함한 원문 709자를 원래 순서로 돌려준다.
- 실패 시 보장: 모두 맞지 않으면 빈 튜플이다. 예기치 않은 내부 예외는 호출자에게 전달한다.
- 호출자 책임: 표제 원문과 글자의 연속성, 쪽과 이미지의 소속, 인접 영역의 간섭을 확인한다.

## 호출 정의

```python
def shadow_read(
    box: Box, title: str, chars: tuple[Char, ...], edges: tuple[Edge, ...], images: tuple[Box, ...],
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
- `images`
  - 타입: `tuple[Box, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 현재 도해에 속하는 원문 순서의 그림자 이미지 외곽 35개

## 반환값

- 정확한 타입: `tuple[Char, ...]`
- 상자와 도형의 설명을 포함한 원문 709자를 원래 순서로 돌려준다.
- 모두 맞지 않으면 빈 튜플이다.

## 상태·외부 변화

입력과 그 내부 자료를 변경하지 않는다. 파일이나 네트워크에 접근하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md) | `Box` 원문 좌표 네 개로 나타낸 영역 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md) | `Char` PDF에서 직접 읽은 문자와 배치 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md) | `Edge` 선 조각과 방향 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../40-_sgl_shadows/design.md](../40-_sgl_shadows/design.md) | 이미지와 상자 확인 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../40-_sgl_shadows/design.md](../40-_sgl_shadows/design.md) | 이미지와 상자 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../42-_shadow_links/design.md](../42-_shadow_links/design.md) | 연결선과 화살촉 확인 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../42-_shadow_links/design.md](../42-_shadow_links/design.md) | 연결선과 화살촉 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../43-_shadow_notes/design.md](../43-_shadow_notes/design.md) | 그림의 원문과 위치 확인 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../43-_shadow_notes/design.md](../43-_shadow_notes/design.md) | 그림의 원문과 위치 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. 한 줄 SGL Read Example 그림 표제에 1~4자리 ASCII 양수 번호가 있어야 하며 마지막 공백까지 확인한다. 이미지 35개에 폭 436.6~438.4, 높이 482.2~484.1포인트의 그림만 검사한다. 폭과 높이의 허용 구간에는 양 끝에 10억분의 1포인트의 계산 오차를 더 허용한다.
2. 왼쪽 7, 오른쪽 18, 위쪽 15, 아래쪽 2포인트까지 겹치는 획을 모은다. 가로 436.67과 세로 484.09를 기준으로 획과 이미지의 위치를 바꾼다.
3. 362획에서는 0부터 센 64·95·111, 642획에서는 120·183·199를 위쪽 화살촉, 중간 연결선과 필드의 시작으로 삼는다. 첫 8획과 위쪽 화살촉 3획, 중간 16획 및 끝의 59획은 [../42-_shadow_links/design.md](../42-_shadow_links/design.md)에 전달한다. 나머지와 이미지를 [../40-_sgl_shadows/design.md](../40-_sgl_shadows/design.md)에 먼저 전달한다.
4. 좌우 및 위쪽을 같은 만큼 넓히고 아래쪽은 그대로 둔다. 이 안에 중심이 포함된 글자를 식별자의 길이와 사전 순서로 정렬한다. [../43-_shadow_notes/design.md](../43-_shadow_notes/design.md)에서 모든 글자와 위치를 대조한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| shadow-read | 그림자 위에 겹선이나 모서리를 인쇄한 SGL 예시와 논리 블록이 다른 그림 | 각 인쇄 형태의 모든 조건과 일치한 경우에만 원문 반환 | 제목과 주소·선·그림자·이미지 순서 및 전체 크기를 바꾸고 위쪽과 좌우의 실제 글자를 확인한다. |
