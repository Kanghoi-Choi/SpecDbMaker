# spec_parser.structure.base_figures.storage_hierarchy 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.base_figures.storage_hierarchy`
- 구현 위치: [../../../../../../../src/spec_parser/structure/base_figures.py](../../../../../../../src/spec_parser/structure/base_figures.py)
- 동작: 여러 회수 그룹을 나타내는 저장 계층의 겹선과 모든 이름이 맞으면 도해의 원문을 구한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출. 제너레이터가 아니다.

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md#범위전제실행-환경)의 Python 3.12 가상환경과 도구 버전을 적용한다.

## 참조 계약

- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)의 `Box` 원문 좌표 네 개로 나타낸 영역
- [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md)의 `Char` PDF에서 직접 읽은 문자와 배치
- [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md)의 `Edge` 선 조각과 방향
- [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md)의 `Fragment` 원문 조각과 문자 ID
- [../19-_storage_boxes/design.md](../19-_storage_boxes/design.md)의 여덟 상자의 겹선과 역할 대조
- [../21-_storage_names/design.md](../21-_storage_names/design.md)의 이름 및 문자 근거 대조

## 사용 조건과 보장

- 사용 전 조건: 모든 원문 자료는 한 문서에서 읽은 가시 좌표와 식별자를 유지한다.
- 정상 완료 시 보장: 저장 계층에 해당하는 글자를 번호 순서로 반환한다.
- 실패 시 보장: 전체가 대응하지 않으면 빈 튜플이다. 예기치 않은 내부 예외는 호출자에게 전달한다.
- 호출자 책임: 원문 번호 연속성, 해당 쪽 및 제목과의 간섭, 타 영역의 부재를 확인한다.

## 호출 정의

```python
def storage_hierarchy(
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
  - 의미·제약: 텍스트 표의 두 행을 왼쪽부터 읽은 원문 여덟 줄

## 반환값

- 정확한 타입: `tuple[Char, ...]`
- 저장 계층에 해당하는 글자를 번호 순서로 반환한다.
- 전체가 대응하지 않으면 빈 튜플이다.

## 상태·외부 변화

입력과 그 내부 자료를 변경하지 않는다. 파일이나 네트워크에 접근하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md) | `Box` 원문 좌표 네 개로 나타낸 영역 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md) | `Char` PDF에서 직접 읽은 문자와 배치 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md) | `Edge` 선 조각과 방향 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md) | `Fragment` 원문 조각과 문자 ID | 계약 확정·선언 준비 | 구현 착수 전 |
| [../19-_storage_boxes/design.md](../19-_storage_boxes/design.md) | 여덟 상자의 겹선과 역할 대조 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../19-_storage_boxes/design.md](../19-_storage_boxes/design.md) | 여덟 상자의 겹선과 역할 대조 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../21-_storage_names/design.md](../21-_storage_names/design.md) | 이름 및 문자 근거 대조 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../21-_storage_names/design.md](../21-_storage_names/design.md) | 이름 및 문자 근거 대조 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. 그림 번호는 0으로 시작하지 않는 네 자리 이하의 ASCII 십진수이며 Figure와 번호, Simple NVM Storage Hierarchy with Multiple Reclaim Groups 전체 표제와 끝 공백이 같아야 한다.
2. 원래 그림 안에 모두 들어오는 획을 모아 [../19-_storage_boxes/design.md](../19-_storage_boxes/design.md)에 외곽과 함께 주어 겹선을 확인한다.
3. 그림 안에 중심이 놓인 모든 글자를 식별자 길이와 사전 순서에 맞추어 모은다. [../21-_storage_names/design.md](../21-_storage_names/design.md)에 찾아낸 상자, 정렬한 문자, 표 근거를 전달하고 모두 맞을 때만 글자들을 돌려준다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| storage-hierarchy | 겹선 안에 표로 추정한 회수 그룹이 있는 그림 | 이름공간을 포함한 그림의 모든 글자 | 같은 쪽의 다른 표제와 글자, 회수 그룹 하나의 누락과 실제 사례를 대조한다. |
