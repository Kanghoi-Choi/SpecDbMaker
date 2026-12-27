# spec_parser.structure.compose._mi_response_insets 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose._mi_response_insets`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: 쪽 전체의 열이 합쳐진 관리 인터페이스 응답 표를 인쇄 원문과 대조한다.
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
- [../473-_mi_table_source/design.md](../473-_mi_table_source/design.md)의 관리 인터페이스 표의 출처와 인쇄 범위 대조
- [../471-_mi_frames/design.md](../471-_mi_frames/design.md)의 인쇄 사각형 묶음
- [../../14-mi_tables/19-event_tables/design.md](../../14-mi_tables/19-event_tables/design.md)의 비동기 사건 정보 표와 하위 표의 인쇄 칸 판독
- [../../14-mi_tables/21-frequency_tables/design.md](../../14-mi_tables/21-frequency_tables/design.md)의 주파수 응답의 비트 설명과 값 표 판독

## 사용 조건과 보장

- 사용 전 조건: 모든 원문 자료는 한 문서의 한 쪽에서 읽은 가시 좌표와 식별자를 유지한다.
- 정상 완료 시 보장: 바깥 표와 각 하위 표의 칸을 격자마다 행 우선 순서로 돌려준다.
- 실패 시 보장: 어느 근거라도 불확실하면 빈 튜플을 돌려준다. 예기치 않은 내부 예외는 호출자에게 전달한다.
- 호출자 책임: 대상 규격과 다른 표제·그림·절·후보의 간섭을 먼저 살피고 판독하지 못하면 기존 영역을 유지한다.

## 호출 정의

```python
def _mi_response_insets(
    page: LayoutPage, title: Line, table: TableCandidate, chars: dict[str, Char], blocked: set[str],
) -> tuple[tuple[Box, ...], ...]:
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
- `table`
  - 타입: `TableCandidate`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 분리 전의 원래 검출 후보 하나
- `chars`
  - 타입: `dict[str, Char]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 현재 쪽의 문자 식별자와 원문 대응
- `blocked`
  - 타입: `set[str]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 제외된 영역의 문자 번호. 없으면 빈 집합이다.

## 반환값

- 정확한 타입: `tuple[tuple[Box, ...], ...]`
- 바깥 표와 각 하위 표의 칸을 격자마다 행 우선 순서로 돌려준다.
- 어느 근거라도 불확실하면 빈 튜플을 돌려준다.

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
| [../473-_mi_table_source/design.md](../473-_mi_table_source/design.md) | 관리 인터페이스 표의 출처와 인쇄 범위 대조 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../473-_mi_table_source/design.md](../473-_mi_table_source/design.md) | 관리 인터페이스 표의 출처와 인쇄 범위 대조 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../471-_mi_frames/design.md](../471-_mi_frames/design.md) | 인쇄 사각형 묶음 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../471-_mi_frames/design.md](../471-_mi_frames/design.md) | 인쇄 사각형 묶음 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../../14-mi_tables/19-event_tables/design.md](../../14-mi_tables/19-event_tables/design.md) | 비동기 사건 정보 표와 하위 표의 인쇄 칸 판독 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../../14-mi_tables/19-event_tables/design.md](../../14-mi_tables/19-event_tables/design.md) | 비동기 사건 정보 표와 하위 표의 인쇄 칸 판독 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../../14-mi_tables/21-frequency_tables/design.md](../../14-mi_tables/21-frequency_tables/design.md) | 주파수 응답의 비트 설명과 값 표 판독 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../../14-mi_tables/21-frequency_tables/design.md](../../14-mi_tables/21-frequency_tables/design.md) | 주파수 응답의 비트 설명과 값 표 판독 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. 표제에 문자가 있어야 한다. `Figure 65: AE Occurrence Specific Info Data Structure `는 7칸 또는 54칸, `Figure 77: 2-Wire Frequency – NVMe Management Response `는 18칸이어야 한다.
2. 표제의 첫 글꼴이 `BCDFEE+Arial-BoldMT`이면 부분 포함, 그 외에는 일반 `Arial-BoldMT`를 사용한다. 한 후보와 해당 글꼴, 크기 9.96으로 표제·후보·원문을 대조한다. 사각형이 비면 보류한다.
3. 후보, 표의 사각형, 문자, 쪽 전체의 모든 획을 묶은 사각형, 부분 포함 여부를 사건 정보이면 `event_tables`, 주파수 응답이면 `frequency_tables`에 보내 결과를 돌려준다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| mi-response 인접 표 | 한 쪽의 다른 표와 세로선이 합쳐짐 | 판독된 격자만 반환 | 올바른 제목·글꼴과 잘못된 인접 인쇄선·번호를 비교한다. |
| mi-response 주파수 | 응답 18칸과 별도 요청 표가 함께 있음 | 응답 한 후보에서 본표와 값 표의 경계 판독 | 앞뒤 표의 표제나 다른 번호가 들어가면 보류하는지 확인한다. |
