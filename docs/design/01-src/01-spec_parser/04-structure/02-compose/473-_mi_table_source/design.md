# spec_parser.structure.compose._mi_table_source 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose._mi_table_source`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: 관리 인터페이스 표의 표제·인접 후보·문자 번호와 인쇄 사각형을 함께 확인한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md)의 Python 3.12 가상환경을 사용한다. 길이와 좌표의 단위는 포인트이다.

## 참조 계약

- [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md)의 `LayoutPage` 한 쪽의 원문 배치
- [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md)의 `Line` 문자와 원문 조각이 연결된 한 줄
- [../../../01-types/08-tablecandidate/design.md](../../../01-types/08-tablecandidate/design.md)의 `TableCandidate` 원래 검출된 외곽과 칸
- [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md)의 `Char` PDF에서 읽은 문자와 배치
- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)의 `Box` 원문 좌표 네 개로 나타낸 영역
- [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md)의 `Edge` 인쇄 획의 경계와 방향
- [../436-_aligned_title/design.md](../436-_aligned_title/design.md)의 한 줄 표제의 문자와 위치 판정
- [../352-_inset_source/design.md](../352-_inset_source/design.md)의 한 후보의 표제와 원문 문자
- [../14-_source_sequence/design.md](../14-_source_sequence/design.md)의 한 쪽 원문 번호의 연속성
- [../471-_mi_frames/design.md](../471-_mi_frames/design.md)의 인쇄 사각형 묶음

## 사용 조건과 보장

- 사용 전 조건: 모든 원문 자료는 한 문서의 한 쪽에서 읽은 가시 좌표와 식별자를 유지한다.
- 정상 완료 시 보장: 표제부터 후보 아래까지 걸친 모든 인쇄 사각형과 표제 다음의 원문 전체를 각각 인쇄 순서와 문자 번호 순으로 돌려준다.
- 실패 시 보장: 후보나 원문이 맞지 않으면 두 빈 튜플을 돌려준다. 인쇄 사각형을 묶지 못한 때는 첫 튜플이 빈다. 예기치 않은 내부 예외는 호출자에게 전달한다.
- 호출자 책임: 표제 문구와 원본 후보 수, 다른 표제·그림·절 및 인접 영역의 충돌을 확인한다. 빈 사각형이나 원문을 판독 근거로 사용하지 않는다.

## 호출 정의

```python
def _mi_table_source(
    page: LayoutPage, title: Line, tables: tuple[TableCandidate, ...], chars: dict[str, Char], blocked: set[str],
    size: float, bold: str,
) -> tuple[tuple[Box, ...], tuple[Char, ...]]:
    ...
```

암묵적인 수신 객체가 없다. 모든 인자는 선언 순서를 따르며 생략할 수 없다.

## 매개변수

### 필수 매개변수

- `page`
  - 타입: `LayoutPage`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 대상 후보와 원문이 있는 쪽
- `title`
  - 타입: `Line`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 후보 바로 위의 한 줄 그림 표제
- `tables`
  - 타입: `tuple[TableCandidate, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 바깥 후보부터 순서대로 둔 원래 후보 한 개 또는 두 개
- `chars`
  - 타입: `dict[str, Char]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 현재 쪽의 문자 식별자와 원문 대응
- `blocked`
  - 타입: `set[str]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 제외된 영역의 문자 번호. 없으면 빈 집합이다.
- `size`
  - 타입: `float`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 해당 표제에서 요구하는 문자 크기
- `bold`
  - 타입: `str`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 표제 전체에 요구하는 굵은 글꼴의 원문 이름

## 반환값

- 정확한 타입: `tuple[tuple[Box, ...], tuple[Char, ...]]`
- 표제부터 후보 아래까지 걸친 모든 인쇄 사각형과 표제 다음의 원문 전체를 각각 인쇄 순서와 문자 번호 순으로 돌려준다.
- 후보나 원문이 맞지 않으면 두 빈 튜플을 돌려준다. 인쇄 사각형을 묶지 못한 때는 첫 튜플이 빈다.

## 상태·외부 변화

입력과 그 내부 자료를 변경하지 않는다. 파일이나 네트워크에 접근하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md) | `LayoutPage` 한 쪽의 원문 배치 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md) | `Line` 문자와 원문 조각이 연결된 한 줄 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/08-tablecandidate/design.md](../../../01-types/08-tablecandidate/design.md) | `TableCandidate` 원래 검출된 외곽과 칸 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md) | `Char` PDF에서 읽은 문자와 배치 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md) | `Box` 원문 좌표 네 개로 나타낸 영역 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md) | `Edge` 인쇄 획의 경계와 방향 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../436-_aligned_title/design.md](../436-_aligned_title/design.md) | 한 줄 표제의 문자와 위치 판정 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../436-_aligned_title/design.md](../436-_aligned_title/design.md) | 한 줄 표제의 문자와 위치 판정 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../352-_inset_source/design.md](../352-_inset_source/design.md) | 한 후보의 표제와 원문 문자 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../352-_inset_source/design.md](../352-_inset_source/design.md) | 한 후보의 표제와 원문 문자 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../14-_source_sequence/design.md](../14-_source_sequence/design.md) | 한 쪽 원문 번호의 연속성 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../14-_source_sequence/design.md](../14-_source_sequence/design.md) | 한 쪽 원문 번호의 연속성 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../471-_mi_frames/design.md](../471-_mi_frames/design.md) | 인쇄 사각형 묶음 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../471-_mi_frames/design.md](../471-_mi_frames/design.md) | 인쇄 사각형 묶음 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. 후보가 있고 한 줄 표제의 원문과 출처가 확인되어야 한다. 첫 후보의 왼쪽 1, 오른쪽 및 아래쪽 4만큼 여유를 두고 위로는 표제의 윗변까지 본다.
2. 표제가 바깥 표의 좌우 경계 안에 있고 표제 아래와 표 위 사이가 5.9 초과 6.7 미만이어야 한다. 양 끝에서 10억분의 1보다 더 안쪽이어야 한다. 해당 범위에 걸친 원래 표는 지정된 후보들만 하나씩 있어야 한다. 표제의 크기 오차는 0.001 이내이다. 각 글자는 지정한 굵은 글꼴이어야 한다. `BCDFEE+Arial-BoldMT`가 지정된 경우 대시 `–`(U+2013)만 `BCDJEE+Arial-BoldMT`여야 한다.
3. 이웃 후보 검사가 끝나면 첫 후보만 둔 배치 사본에서 원문을 읽는다. 표제부터 본문 끝까지 원문 번호가 연속되고 제외·불일치·추가 글자가 없어야 한다.
4. 같은 범위에 걸치는 모든 획을 사각형으로 묶어 원문과 함께 반환한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| mi-source 출처 | UDID와 사건 표의 단일 또는 이중 후보 | 출처가 맞을 때만 격자와 문자 반환 | 제외 번호, 이웃 후보, 겹친 이미지와 글꼴·표제 위치를 변경해 비교한다. |
| mi-source 대시 | 대시만 별도 글꼴로 인쇄한 응답 표제 | 지정한 두 종류의 부분 포함 글꼴이 해당 문자에만 있어야 통과 | 대시의 글꼴을 다른 문자와 바꾸고 크기·원문 번호도 대조한다. |
