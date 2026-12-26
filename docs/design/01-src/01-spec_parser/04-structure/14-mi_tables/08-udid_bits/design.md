# spec_parser.structure.mi_tables.udid_bits 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.mi_tables.udid_bits`
- 구현 위치: [../../../../../../../src/spec_parser/structure/mi_tables.py](../../../../../../../src/spec_parser/structure/mi_tables.py)
- 동작: UDID의 두 격자 후보에서 일곱 필드의 상위 표와 세 비트 표를 구한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출. 제너레이터가 아니다.

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md#범위전제실행-환경)의 Python 3.12 가상환경과 도구 버전을 적용한다.

## 참조 계약

- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)의 `Box` 원문 좌표 네 개로 나타낸 영역
- [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md)의 `Char` PDF에서 직접 읽은 문자와 배치
- [../../../01-types/08-tablecandidate/design.md](../../../01-types/08-tablecandidate/design.md)의 `TableCandidate` 원문 격자와 표의 칸 후보
- [../03-_inset_cells/design.md](../03-_inset_cells/design.md)의 따로 그려진 표의 인쇄 경계 판독
- [../05-_projected_tables/design.md](../05-_projected_tables/design.md)의 검출 후보와 격자의 대응
- [../07-_udid_labels/design.md](../07-_udid_labels/design.md)의 UDID 비트 범위와 이름 판정

## 사용 조건과 보장

- 사용 전 조건: 현재 쪽의 번호 표제와 글자·획 출처를 확인하고 인쇄 순서대로 모든 사각형을 공급한다.
- 정상 완료 시 보장: 바깥 표와 첫째·둘째·다섯째 설명의 하위 표까지 행 우선 칸을 돌려준다.
- 실패 시 보장: 하나라도 확인하지 못하면 빈 튜플이다. 예기치 않은 내부 예외는 호출자에게 전달한다.
- 호출자 책임: 입력 자료를 보존하고 보류 시 기존 후보를 사용한다.

## 호출 정의

```python
def udid_bits(
    tables: tuple[TableCandidate, ...], frames: tuple[Box, ...], chars: tuple[Char, ...], half: float,
) -> tuple[tuple[Box, ...], ...]:
    ...
```

모듈 함수이므로 암묵적인 수신 객체가 없다. 모든 인자는 선언 순서를 따르며 생략할 수 없다.

## 매개변수

### 필수 매개변수

- `tables`
  - 타입: `tuple[TableCandidate, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 바깥 표를 담은 후보부터 배치한 원래 표 후보들
- `frames`
  - 타입: `tuple[Box, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 인쇄 순서로 나열한 직사각형. 배경과 중복된 모서리도 그대로 둔다.
- `chars`
  - 타입: `tuple[Char, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 상위 표 안쪽의 모든 원문 문자. 번호 순이며 작은 공백까지 포함한다.
- `half`
  - 타입: `float`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 인쇄 테두리 두께의 절반. 단위는 포인트이다.

## 반환값

- 정확한 타입: `tuple[tuple[Box, ...], ...]`
- 바깥 표와 첫째·둘째·다섯째 설명의 하위 표까지 행 우선 칸을 돌려준다.
- 하나라도 확인하지 못하면 빈 튜플이다.

## 상태·외부 변화

입력과 그 내부 자료를 변경하지 않는다. 파일이나 네트워크에 접근하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md) | `Box` 원문 좌표 네 개로 나타낸 영역 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md) | `Char` PDF에서 직접 읽은 문자와 배치 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/08-tablecandidate/design.md](../../../01-types/08-tablecandidate/design.md) | `TableCandidate` 원문 격자와 표의 칸 후보 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../03-_inset_cells/design.md](../03-_inset_cells/design.md) | 따로 그려진 표의 인쇄 경계 판독 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../03-_inset_cells/design.md](../03-_inset_cells/design.md) | 따로 그려진 표의 인쇄 경계 판독 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../05-_projected_tables/design.md](../05-_projected_tables/design.md) | 검출 후보와 격자의 대응 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../05-_projected_tables/design.md](../05-_projected_tables/design.md) | 검출 후보와 격자의 대응 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../07-_udid_labels/design.md](../07-_udid_labels/design.md) | UDID 비트 범위와 이름 판정 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../07-_udid_labels/design.md](../07-_udid_labels/design.md) | UDID 비트 범위와 이름 판정 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. 각각 46칸과 8칸으로 검출되고 해당 외곽의 인쇄 조각이 264개인 경우만 대상으로 한다.
2. 세 열짜리 첫 행은 배경 6개, 모서리와 가로선 9개, 세로선 4개다. 이후 상위 표의 행마다 11개가 붙고 하위 표는 해당 행의 가로선 앞에 인쇄된다. 두 열 하위 표는 행당 8개에 배경과 양 끝 처리를 포함한 13개가 더 있다. 4·4·7행 하위 표 사이에 상위 표의 한 행과 세 행이 있다.
3. 분리한 사각형으로 각 표의 모든 칸을 복구한다. 다시 합친 검출 상태와 인쇄 순서, 원문에서 해당 비트 표와 설명이 맞는지 확인한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| udid-bits | 세 설명에 각기 다른 하위 표를 담은 UDID 앞부분 | 한 주표와 세 하위 표의 행 우선 칸 | 세 판에서 뒤 두 판의 독립 판독과 대조하고 칸·배경·교점·문자 순서와 이웃 절의 간섭을 점검한다. |
