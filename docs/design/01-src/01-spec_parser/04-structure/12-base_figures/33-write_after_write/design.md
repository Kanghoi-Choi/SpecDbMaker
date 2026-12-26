# spec_parser.structure.base_figures.write_after_write 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.base_figures.write_after_write`
- 구현 위치: [../../../../../../../src/spec_parser/structure/base_figures.py](../../../../../../../src/spec_parser/structure/base_figures.py)
- 동작: 연속 쓰기 그림의 이름과 장치 사이의 명령 순서, 텍스트 표의 줄을 대조해 그림 문자를 구한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출. 제너레이터가 아니다.

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md#범위전제실행-환경)의 Python 3.12 가상환경과 도구 버전을 적용한다.

## 참조 계약

- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)의 `Box` 원문 좌표 네 개로 나타낸 영역
- [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md)의 `Char` PDF에서 직접 읽은 문자와 배치
- [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md)의 `Edge` 선 조각과 방향
- [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md)의 `Fragment` 원문 조각과 문자 ID
- [../29-_write_images/design.md](../29-_write_images/design.md)의 배경 이미지의 위치 대조
- [../31-_write_strokes/design.md](../31-_write_strokes/design.md)의 선과 경로 전체의 중복 및 방향 확인
- [../32-_write_notes/design.md](../32-_write_notes/design.md)의 문장과 이미지 안의 원문 확인

## 사용 조건과 보장

- 사용 전 조건: 모든 원문 자료는 한 문서에서 읽은 가시 좌표와 식별자를 유지한다.
- 정상 완료 시 보장: 원래 문자를 순서대로 반환한다.
- 실패 시 보장: 전체가 일치하지 않으면 빈 튜플이다. 예기치 않은 내부 예외는 호출자에게 전달한다.
- 호출자 책임: 원문 번호 연속성과 쪽, 이미지 출처와 간섭 및 다른 영역의 부재를 확인한다.

## 호출 정의

```python
def write_after_write(
    box: Box, title: str, chars: tuple[Char, ...], edges: tuple[Edge, ...],
    labels: tuple[Fragment, ...], images: tuple[Box, ...],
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
  - 의미·제약: 텍스트 표의 왼쪽과 오른쪽 순으로 읽은 두 줄씩의 원문 조각
- `images`
  - 타입: `tuple[Box, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 원문 순서의 글자 배경 열일곱 영역

## 반환값

- 정확한 타입: `tuple[Char, ...]`
- 원래 문자를 순서대로 반환한다.
- 전체가 일치하지 않으면 빈 튜플이다.

## 상태·외부 변화

입력과 그 내부 자료를 변경하지 않는다. 파일이나 네트워크에 접근하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md) | `Box` 원문 좌표 네 개로 나타낸 영역 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md) | `Char` PDF에서 직접 읽은 문자와 배치 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md) | `Edge` 선 조각과 방향 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md) | `Fragment` 원문 조각과 문자 ID | 계약 확정·선언 준비 | 구현 착수 전 |
| [../29-_write_images/design.md](../29-_write_images/design.md) | 배경 이미지의 위치 대조 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../29-_write_images/design.md](../29-_write_images/design.md) | 배경 이미지의 위치 대조 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../31-_write_strokes/design.md](../31-_write_strokes/design.md) | 선과 경로 전체의 중복 및 방향 확인 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../31-_write_strokes/design.md](../31-_write_strokes/design.md) | 선과 경로 전체의 중복 및 방향 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../32-_write_notes/design.md](../32-_write_notes/design.md) | 문장과 이미지 안의 원문 확인 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../32-_write_notes/design.md](../32-_write_notes/design.md) | 문장과 이미지 안의 원문 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. Write after Write 한 줄 표제와 양의 네 자리 이내 ASCII Figure 번호를 끝 공백까지 대조한다. [../29-_write_images/design.md](../29-_write_images/design.md)에 원래 영역과 그 안에 쓰인 이미지 열일곱 장의 위치를 전달한다.
2. 그림 안에 모두 들어오는 실제 획을 [../31-_write_strokes/design.md](../31-_write_strokes/design.md)에 영역과 함께 전달한다.
3. 그림 안에 중심이 놓인 모든 글자를 원문 식별자 길이와 사전 순서로 모아 [../32-_write_notes/design.md](../32-_write_notes/design.md)에 이미지 영역과 해당 글자 및 표 근거를 전달한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| write-after-write | 두 단락이 네 칸처럼 보이는 연속 쓰기 그림 | 온전한 그림의 문자 458개를 원문 순서로 보존 | 이웃한 다른 쓰기 예시·번호 및 선, 배경과 문자 위치, 표로 검출된 조각을 대조한다. |
