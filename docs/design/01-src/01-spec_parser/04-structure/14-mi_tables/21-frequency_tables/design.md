# spec_parser.structure.mi_tables.frequency_tables 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.mi_tables.frequency_tables`
- 구현 위치: [../../../../../../../src/spec_parser/structure/mi_tables.py](../../../../../../../src/spec_parser/structure/mi_tables.py)
- 동작: 2-Wire 주파수 응답의 서로 다른 선 두께와 열 경계를 대조해 본표와 값 표를 복원한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md)의 Python 3.12 가상환경을 사용한다. 길이와 좌표의 단위는 포인트이다.

## 참조 계약

- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)의 `Box` 원문 좌표 네 개로 나타낸 영역
- [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md)의 `Char` PDF에서 읽은 문자와 배치
- [../../../01-types/08-tablecandidate/design.md](../../../01-types/08-tablecandidate/design.md)의 `TableCandidate` 원래 검출된 외곽과 칸
- [../12-_ruled_cells/design.md](../12-_ruled_cells/design.md)의 모서리와 선만으로 확인한 인쇄 칸
- [../02-_inset_fills/design.md](../02-_inset_fills/design.md)의 열 이름 배경과 상하 여백 판정
- [../14-_response_projection/design.md](../14-_response_projection/design.md)의 격자와 원래 검출 칸의 대응
- [../20-_frequency_fields/design.md](../20-_frequency_fields/design.md)의 주파수 값·단위와 끝 공백의 소속 확인

## 사용 조건과 보장

- 사용 전 조건: 한 쪽의 주파수 응답 표제, 인접 영역과 원문 번호를 먼저 확인한다. 후보의 인쇄 범위와 쪽 전체를 구분해 전달한다.
- 정상 완료 시 보장: 바깥은 3행 2열, 안쪽은 6행 2열로 각 칸의 가시 좌표를 행 우선 순서로 돌려준다.
- 실패 시 보장: 겹친 경계나 문자 소속이 불확실하면 빈 튜플이다. 예기치 않은 내부 예외는 호출자에게 전달한다.
- 호출자 책임: 입력 자료를 보존하고 판독을 보류하면 기존 후보를 사용한다.

## 호출 정의

```python
def frequency_tables(
    table: TableCandidate, frames: tuple[Box, ...], chars: tuple[Char, ...], page_frames: tuple[Box, ...], subset: bool,
) -> tuple[tuple[Box, ...], ...]:
    ...
```

암묵적인 수신 객체가 없다. 모든 인자는 선언 순서를 따르며 생략할 수 없다.

## 매개변수

### 필수 매개변수

- `table`
  - 타입: `TableCandidate`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 분리 전의 원래 검출 후보 하나
- `frames`
  - 타입: `tuple[Box, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 배경과 반복된 모서리를 포함한 모든 사각형을 인쇄 순서대로 담은 튜플
- `chars`
  - 타입: `tuple[Char, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 작은 공백까지 포함한 원문 문자 전체를 식별자 순으로 나열한 튜플
- `page_frames`
  - 타입: `tuple[Box, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 이웃 표를 포함한 쪽 전체의 인쇄 사각형. 획의 중복을 유지한다.
- `subset`
  - 타입: `bool`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 표제와 본문의 Arial 글꼴이 부분 포함 글꼴인지 표시한다.

## 반환값

- 정확한 타입: `tuple[tuple[Box, ...], ...]`
- 바깥은 3행 2열, 안쪽은 6행 2열로 각 칸의 가시 좌표를 행 우선 순서로 돌려준다.
- 겹친 경계나 문자 소속이 불확실하면 빈 튜플이다.

## 상태·외부 변화

입력과 그 내부 자료를 변경하지 않는다. 파일이나 네트워크에 접근하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md) | `Box` 원문 좌표 네 개로 나타낸 영역 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md) | `Char` PDF에서 읽은 문자와 배치 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/08-tablecandidate/design.md](../../../01-types/08-tablecandidate/design.md) | `TableCandidate` 원래 검출된 외곽과 칸 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../12-_ruled_cells/design.md](../12-_ruled_cells/design.md) | 모서리와 선만으로 확인한 인쇄 칸 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../12-_ruled_cells/design.md](../12-_ruled_cells/design.md) | 모서리와 선만으로 확인한 인쇄 칸 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../02-_inset_fills/design.md](../02-_inset_fills/design.md) | 열 이름 배경과 상하 여백 판정 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../02-_inset_fills/design.md](../02-_inset_fills/design.md) | 열 이름 배경과 상하 여백 판정 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../14-_response_projection/design.md](../14-_response_projection/design.md) | 격자와 원래 검출 칸의 대응 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../14-_response_projection/design.md](../14-_response_projection/design.md) | 격자와 원래 검출 칸의 대응 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../20-_frequency_fields/design.md](../20-_frequency_fields/design.md) | 주파수 값·단위와 끝 공백의 소속 확인 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../20-_frequency_fields/design.md](../20-_frequency_fields/design.md) | 주파수 값·단위와 끝 공백의 소속 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. 한 후보 18칸과 사각형 98개를 요구한다. 다음 구간은 0부터 시작하며 끝 번호는 제외한다.
2. 바깥은 `[4:22]`와 `[83:]`의 획을 합쳐 3행 2열에 반두께 0.24인 바깥 격자로 읽는다. 안쪽은 `[26:83]`의 획을 6행 2열에 반두께 0.36인 안쪽 격자로 읽는다.
3. 머리행 배경은 각각 `[:4]`와 `[22:26]`이다. 안쪽 배경은 윗변을 추가로 0.12 내린다. 두 격자의 머리 배경·쪽 전체의 열과 후보 칸·칸별 문자와 끝 공백을 차례로 확인한다. 하나라도 다르면 보류한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| frequency-grids 두께와 밑변 | 이웃 표와 열이 합쳐진 18칸 후보 | 안팎 표의 6·12칸을 별도 반환 | 서로 다른 선 두께, 안쪽 머리 윗변과 밑변, 이웃 표의 세로선을 하나씩 바꾼 반례와 대조한다. |
