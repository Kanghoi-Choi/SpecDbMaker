# spec_parser.structure.compose._namespace_inset 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose._namespace_inset`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: NSID 유형 그림에서 안쪽 막대와 상태도를 대조하고 원래 겹선 안 표기를 확인한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출. 제너레이터가 아니다.

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md#범위전제실행-환경)의 Python 3.12 가상환경과 도구 버전을 적용한다.

## 참조 계약

- [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md)의 `LayoutPage` 쪽의 배치와 원문 후보
- [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md)의 `Line` 원문 문자와 줄의 배치
- [../../../01-types/08-tablecandidate/design.md](../../../01-types/08-tablecandidate/design.md)의 `TableCandidate` 원문 격자와 표의 칸 후보
- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)의 `Box` 원문 좌표 네 개로 나타낸 영역
- [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md)의 `Char` PDF에서 직접 읽은 문자와 배치
- [../436-_aligned_title/design.md](../436-_aligned_title/design.md)의 표제의 출처와 원문 글자 대조
- [../464-_framed_namespace/design.md](../464-_framed_namespace/design.md)의 겹선과 두 칸에서 도형 분리
- [../14-_source_sequence/design.md](../14-_source_sequence/design.md)의 번호 연속성 대조
- [../108-_namespace_bounds/design.md](../108-_namespace_bounds/design.md)의 원래 세 도형의 인쇄 위치와 내부 표기 확인
- [../139-_drawing_extent/design.md](../139-_drawing_extent/design.md)의 겹선 주위 글자와 획 확인

## 사용 조건과 보장

- 사용 전 조건: 모든 원문 자료는 한 문서에서 읽은 가시 좌표와 식별자를 유지한다.
- 정상 완료 시 보장: 겹선 안의 모든 글자를 원문 번호순으로 반환한다.
- 실패 시 보장: 확인하지 못하면 빈 튜플이다. 예기치 않은 내부 예외는 호출자에게 전달한다.
- 호출자 책임: 입력 자료를 보존하고 보류 시 기존 후보를 사용한다.

## 호출 정의

```python
def _namespace_inset(
    page: LayoutPage, title: Line, table: TableCandidate | None, box: Box, chars: dict[str, Char],
) -> tuple[Char, ...]:
    ...
```

모듈 함수이므로 암묵적인 수신 객체가 없다. 모든 인자는 선언 순서를 따르며 생략할 수 없다.

## 매개변수

### 필수 매개변수

- `page`
  - 타입: `LayoutPage`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 도해를 찾을 현재 쪽의 배치
- `title`
  - 타입: `Line`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 쪽에 인쇄된 번호 그림 표제 한 줄
- `table`
  - 타입: `TableCandidate | None`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 화살표 사이의 두 칸이 있는 원문 후보. 표가 없으면 None이다.
- `box`
  - 타입: `Box`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 현재 쪽의 닫힌 도해 외곽
- `chars`
  - 타입: `dict[str, Char]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 현재 쪽에서 사용할 수 있는 문자와 원문 번호

## 반환값

- 정확한 타입: `tuple[Char, ...]`
- 겹선 안의 모든 글자를 원문 번호순으로 반환한다.
- 확인하지 못하면 빈 튜플이다.

## 상태·외부 변화

입력과 그 내부 자료를 변경하지 않는다. 파일이나 네트워크에 접근하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md) | `LayoutPage` 쪽의 배치와 원문 후보 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md) | `Line` 원문 문자와 줄의 배치 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/08-tablecandidate/design.md](../../../01-types/08-tablecandidate/design.md) | `TableCandidate` 원문 격자와 표의 칸 후보 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md) | `Box` 원문 좌표 네 개로 나타낸 영역 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md) | `Char` PDF에서 직접 읽은 문자와 배치 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../436-_aligned_title/design.md](../436-_aligned_title/design.md) | 표제의 출처와 원문 글자 대조 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../436-_aligned_title/design.md](../436-_aligned_title/design.md) | 표제의 출처와 원문 글자 대조 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../464-_framed_namespace/design.md](../464-_framed_namespace/design.md) | 겹선과 두 칸에서 도형 분리 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../464-_framed_namespace/design.md](../464-_framed_namespace/design.md) | 겹선과 두 칸에서 도형 분리 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../14-_source_sequence/design.md](../14-_source_sequence/design.md) | 번호 연속성 대조 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../14-_source_sequence/design.md](../14-_source_sequence/design.md) | 번호 연속성 대조 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../108-_namespace_bounds/design.md](../108-_namespace_bounds/design.md) | 원래 세 도형의 인쇄 위치와 내부 표기 확인 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../108-_namespace_bounds/design.md](../108-_namespace_bounds/design.md) | 원래 세 도형의 인쇄 위치와 내부 표기 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../139-_drawing_extent/design.md](../139-_drawing_extent/design.md) | 겹선 주위 글자와 획 확인 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../139-_drawing_extent/design.md](../139-_drawing_extent/design.md) | 겹선 주위 글자와 획 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. [../436-_aligned_title/design.md](../436-_aligned_title/design.md)로 확인한 번호 그림 표제는 Figure와 공백, 0으로 시작하지 않는 1~4자리 숫자와 콜론 뒤 공백, NSID Types 뒤 공백이다. 겹선 윗변까지는 7.7포인트 초과 7.8포인트 미만이며 양 끝에서 10억분의 1포인트보다 더 안쪽이다. 표가 있는 경우 후보에 두 칸이 있고 외곽 양 끝이 첫 칸과 끝 칸에 맞아야 한다.
2. 표제 아래에서 겹선 아래 1포인트까지, 좌우로 1포인트 늘린 구간의 모든 획을 [../464-_framed_namespace/design.md](../464-_framed_namespace/design.md)로 대조한다. 겹선 안에 중심이 있는 110자를 식별자 길이와 번호순으로 모아 [../14-_source_sequence/design.md](../14-_source_sequence/design.md)에서 표제와 이어지는지 확인한다. 모두 가로와 세로가 양수여야 한다.
3. 두 겹선 여덟 획을 제외한 모든 내부 획으로 [../108-_namespace_bounds/design.md](../108-_namespace_bounds/design.md)에서 세 도형의 관계와 표기를 확인한다. 여유 공간까지 겹선 안에 있어야 한다. [../139-_drawing_extent/design.md](../139-_drawing_extent/design.md)로 0.5포인트 넓힌 전체 외곽에도 다른 글자가 끼지 않고 원문 선을 자르지 않는지 확인하고 겹선 안의 원문 문자만 반환한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| namespace-inset | 상태도 사이가 두 칸으로 검출된 그림 | 원래 겹선 안에서 110자와 화살표·막대·괄호를 대조한다. | 엉뚱한 열·기존 겹선 없는 세 도형·선이 잘리는 경우, 그림 밖 공백과 다음 절 제목을 비교한다. |
