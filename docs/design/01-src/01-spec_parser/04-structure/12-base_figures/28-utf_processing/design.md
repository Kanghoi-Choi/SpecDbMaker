# spec_parser.structure.base_figures.utf_processing 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.base_figures.utf_processing`
- 구현 위치: [../../../../../../../src/spec_parser/structure/base_figures.py](../../../../../../../src/spec_parser/structure/base_figures.py)
- 동작: UTF-8 입력 처리에서 표로 잡힌 두 설명과 내부 표기가 실제 인쇄한 그림에 속하면 글자를 돌려준다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출. 제너레이터가 아니다.

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md#범위전제실행-환경)의 Python 3.12 가상환경과 도구 버전을 적용한다.

## 참조 계약

- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)의 `Box` 원문 좌표 네 개로 나타낸 영역
- [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md)의 `Char` PDF에서 직접 읽은 문자와 배치
- [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md)의 `Edge` 선 조각과 방향
- [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md)의 `Fragment` 원문 조각과 문자 ID
- [../26-_utf_shapes/design.md](../26-_utf_shapes/design.md)의 겹선과 화살표 및 윤곽 확인
- [../27-_utf_names/design.md](../27-_utf_names/design.md)의 그림의 번호와 내부 이름·안내 위치 확인

## 사용 조건과 보장

- 사용 전 조건: 모든 원문 자료는 한 문서에서 읽은 가시 좌표와 식별자를 유지한다.
- 정상 완료 시 보장: 원래 문자를 순서대로 반환한다.
- 실패 시 보장: 전체가 일치하지 않으면 빈 튜플이다. 예기치 않은 내부 예외는 호출자에게 전달한다.
- 호출자 책임: 원문 번호 연속성, 해당 쪽 및 제목과의 간섭, 타 영역의 부재를 확인한다.

## 호출 정의

```python
def utf_processing(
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
  - 의미·제약: 두 텍스트 표의 여덟 줄을 읽기 순서로 이어 붙인 원문 근거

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
| [../26-_utf_shapes/design.md](../26-_utf_shapes/design.md) | 겹선과 화살표 및 윤곽 확인 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../26-_utf_shapes/design.md](../26-_utf_shapes/design.md) | 겹선과 화살표 및 윤곽 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../27-_utf_names/design.md](../27-_utf_names/design.md) | 그림의 번호와 내부 이름·안내 위치 확인 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../27-_utf_names/design.md](../27-_utf_names/design.md) | 그림의 번호와 내부 이름·안내 위치 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. Figure 뒤 양의 네 자리 이내 ASCII 번호와 UTF-8 Input Processing 표제가 끝 공백까지 일치해야 한다.
2. 원래 외곽에 들어온 쪽의 모든 획을 [../26-_utf_shapes/design.md](../26-_utf_shapes/design.md)에 해당 외곽과 함께 보낸다. 정규화한 위치와 두 축의 배율을 모두 얻어야 한다.
3. 도해 안에 중심점이 있는 모든 문자를 식별자 길이와 사전 순서로 정렬해 [../27-_utf_names/design.md](../27-_utf_names/design.md)에 원점·배율과 해당 문자와 두 표의 원문 근거를 주어 대조한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| utf-processing | 도해에 정렬된 두 문단이 텍스트 표로 추정된 경우 | 인쇄한 표제·표기·도형을 확인하고 원문 글자를 돌려준다. | 표제와 번호, 원래 도형 및 내부 문구, 표로 추정한 줄 순서를 바꿔 대조한다. |
