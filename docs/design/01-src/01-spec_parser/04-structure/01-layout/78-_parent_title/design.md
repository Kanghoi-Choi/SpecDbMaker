# spec_parser.structure.layout._parent_title 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.layout._parent_title`
- 구현 위치: [../../../../../../../src/spec_parser/structure/layout.py](../../../../../../../src/spec_parser/structure/layout.py)
- 동작: 동명 절의 상위 책갈피와 번호가 인쇄되거나 이미지인 제목 줄을 하나씩 대응한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출. 제너레이터가 아니다.

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md#범위전제실행-환경)의 Python 3.12 가상환경과 도구 버전을 적용한다.

## 참조 계약

- [../../../01-types/09-headinghint/design.md](../../../01-types/09-headinghint/design.md)의 `HeadingHint` 북마크의 섹션 단서
- [../../../01-types/10-page/design.md](../../../01-types/10-page/design.md)의 `Page` 한 페이지의 추출 결과
- [../../../01-types/28-hint/design.md](../../../01-types/28-hint/design.md)의 `Hint` 배치 분석의 제목 단서
- [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md)의 `Line` 배치 분석의 줄
- [../../../01-types/08-tablecandidate/design.md](../../../01-types/08-tablecandidate/design.md)의 `TableCandidate` 해석 전의 표·셀 후보
- [../../../01-types/07-imagebox/design.md](../../../01-types/07-imagebox/design.md)의 `ImageBox` 픽셀을 담지 않는 이미지 위치
- [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md)의 `Edge` 선·도형의 선 조각
- [../../08-headings/01-number_image/design.md](../../08-headings/01-number_image/design.md)의 중간 제목 앞의 고립된 번호 이미지 대조

## 사용 조건과 보장

- 사용 전 조건: 두 하위 절과 양쪽 상위 절의 번호 및 순서가 확인됐다.
- 정상 완료 시 보장: 해당 상위 절을 가리키는 원래 줄 하나를 반환한다.
- 실패 시 보장: 맞지 않으면 None이다. 예상하지 않은 내부 예외는 전달한다.
- 호출자 책임: 입력 계약을 지키고 결과와 입력의 내부 자료를 불변으로 취급한다.

## 호출 정의

```python
def _parent_title(
    mark: HeadingHint, page: Page, hints: list[Hint], lines: tuple[Line, ...], images: bool,
) -> Line | None:
    ...
```

암묵적인 수신 객체와 기본값·가변 인자가 없다. 모든 인자는 위치 또는 이름으로 제공한다.

## 매개변수

### 필수 매개변수

- `mark`
  - 타입: `HeadingHint`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 상위 절의 유일한 책갈피
- `page`
  - 타입: `Page`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 검사 쪽
- `hints`
  - 타입: `list[Hint]`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 목차를 대조하기 전의 현재 단서
- `lines`
  - 타입: `tuple[Line, ...]`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 모든 방향의 원문 줄
- `images`
  - 타입: `bool`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 중간 상위 번호에 이미지 근거도 허용하는지 여부

## 반환값

- 정확한 타입: `Line | None`
- 해당 상위 절을 가리키는 원래 줄 하나를 반환한다.
- 맞지 않으면 None이다. 예상하지 않은 내부 예외는 전달한다.

## 상태·외부 변화

입력의 내부 값까지 보존하고 지역 자료만 만든다. 파일·네트워크와 전역 상태에 영향을 주지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/09-headinghint/design.md](../../../01-types/09-headinghint/design.md) | `HeadingHint` 북마크의 섹션 단서 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/10-page/design.md](../../../01-types/10-page/design.md) | `Page` 한 페이지의 추출 결과 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/28-hint/design.md](../../../01-types/28-hint/design.md) | `Hint` 배치 분석의 제목 단서 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md) | `Line` 배치 분석의 줄 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/08-tablecandidate/design.md](../../../01-types/08-tablecandidate/design.md) | `TableCandidate` 해석 전의 표·셀 후보 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/07-imagebox/design.md](../../../01-types/07-imagebox/design.md) | `ImageBox` 픽셀을 담지 않는 이미지 위치 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md) | `Edge` 선·도형의 선 조각 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../08-headings/01-number_image/design.md](../../08-headings/01-number_image/design.md) | 중간 제목 앞의 고립된 번호 이미지 대조 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../08-headings/01-number_image/design.md](../../08-headings/01-number_image/design.md) | 상위 번호용 이미지와 인접 그림·선·표의 위치 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. 정상 쪽의 비어 있지 않은 번호와 제목을 가진 책갈피다. 같은 번호의 근거는 그 쪽 한 줄에만 있고 모두 같은 제목이다. 다른 번호가 같은 줄에 없으며 줄은 굵은 수평이다.
2. body와 outline이 하나씩 있으면 공백을 한 칸으로 정돈한 인쇄 줄에 번호, 공백, 제목 순으로 있어야 한다. 이미지와 표가 양의 면적으로 겹치지 않는다.
3. images가 참이고 outline만 하나 있으면 5장 아래의 선행 0 없는 양의 십진수 두 묶음인 명령 번호여야 한다. 제목은 공백과 command로 끝나며 인쇄 제목과 양끝 공백을 제외하고 같다. 원래 쪽의 그림·표·선 및 전체 줄로 번호 자리 이미지를 대조한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| _parent_title-01 정상 | 일치하는 인쇄 번호 또는 고립된 번호 그림과 상위 제목 | 해당 원문 줄이다. | 두 종류의 실제 명령 표제와 같은 쪽 상위 제목을 대조한다. |
| _parent_title-02 보류 | 상위 절 중복·다른 제목·근거 누락·범위 충돌 | None이다. | 같은 쪽의 다른 번호와 원래 그림 또는 제목을 바꾼다. |
