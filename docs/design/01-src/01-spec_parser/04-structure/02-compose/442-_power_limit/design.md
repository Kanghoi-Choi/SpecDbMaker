# spec_parser.structure.compose._power_limit 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose._power_limit`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: 전력 제한 표에 속하는 한 쪽의 표제·원문과 전체 격자를 확인해 칸과 화살표의 근거를 함께 돌려준다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출. 제너레이터가 아니다.

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md#범위전제실행-환경)의 Python 3.12 가상환경과 도구 버전을 적용한다.

## 참조 계약

- [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md)의 `LayoutPage` 쪽의 배치와 원문 후보
- [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md)의 `Line` 원문 문자와 줄의 배치
- [../../../01-types/08-tablecandidate/design.md](../../../01-types/08-tablecandidate/design.md)의 `TableCandidate` 원문 격자와 표의 칸 후보
- [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md)의 `Char` PDF에서 직접 읽은 문자와 배치
- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)의 `Box` 원문 좌표 네 개로 나타낸 영역
- [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md)의 `Edge` 선 조각과 방향
- [../14-_source_sequence/design.md](../14-_source_sequence/design.md)의 원본 쪽의 연속된 번호
- [../436-_aligned_title/design.md](../436-_aligned_title/design.md)의 한 줄 그림 표제의 원문 확인
- [../439-_limit_grid/design.md](../439-_limit_grid/design.md)의 같은 쪽에 인쇄된 전체 칸의 위치
- [../440-_limit_arrow/design.md](../440-_limit_arrow/design.md)의 변경 전력과 결과 열 사이의 일곱 획
- [../441-_limit_values/design.md](../441-_limit_values/design.md)의 상태별 값과 인쇄 순서 및 빈 자리

## 사용 조건과 보장

- 사용 전 조건: 모든 원문 자료는 한 문서에서 읽은 가시 좌표와 식별자를 유지한다.
- 정상 완료 시 보장: 원래 표 범위에서 행·열 순으로 보존할 41칸과 그림 판단을 위해 남길 화살표 일곱 획이다.
- 실패 시 보장: 표제·위치·원문·격자나 화살표가 다르면 None이다. 예기치 않은 내부 예외는 호출자에게 전달한다.
- 호출자 책임: 대상 규격과 범위, 후보의 단독성·간섭·소속을 확인하고, 복원 후에도 종류 확인과 표제 및 획의 근거를 남긴다.

## 호출 정의

```python
def _power_limit(
    page: LayoutPage, title: Line, table: TableCandidate, chars: dict[str, Char], excluded: set[str],
) -> tuple[tuple[Box, ...], tuple[Edge, ...]] | None:
    ...
```

모듈 함수이므로 암묵적인 수신 객체가 없다. 모든 인자는 선언 순서를 따르며 생략할 수 없다.

## 매개변수

### 필수 매개변수

- `page`
  - 타입: `LayoutPage`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 실패하지 않은 원본 쪽의 문자·선과 표 후보
- `title`
  - 타입: `Line`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 표 위에 놓인 고유한 한 줄 그림 표제
- `table`
  - 타입: `TableCandidate`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 연결할 표의 원래 후보
- `chars`
  - 타입: `dict[str, Char]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 구성에서 사용할 수 있는 문자 번호별 원문
- `excluded`
  - 타입: `set[str]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 머리말 등 이미 제외한 문자 번호

## 반환값

- 정확한 타입: `tuple[tuple[Box, ...], tuple[Edge, ...]] | None`
- 원래 표 범위에서 행·열 순으로 보존할 41칸과 그림 판단을 위해 남길 화살표 일곱 획이다.
- 표제·위치·원문·격자나 화살표가 다르면 None이다.

## 상태·외부 변화

입력과 그 내부 자료를 변경하지 않는다. 파일이나 네트워크에 접근하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md) | `LayoutPage` 쪽의 배치와 원문 후보 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md) | `Line` 원문 문자와 줄의 배치 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/08-tablecandidate/design.md](../../../01-types/08-tablecandidate/design.md) | `TableCandidate` 원문 격자와 표의 칸 후보 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md) | `Char` PDF에서 직접 읽은 문자와 배치 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md) | `Box` 원문 좌표 네 개로 나타낸 영역 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md) | `Edge` 선 조각과 방향 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../14-_source_sequence/design.md](../14-_source_sequence/design.md) | 원본 쪽의 연속된 번호 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../14-_source_sequence/design.md](../14-_source_sequence/design.md) | 원본 쪽의 연속된 번호 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../436-_aligned_title/design.md](../436-_aligned_title/design.md) | 한 줄 그림 표제의 원문 확인 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../436-_aligned_title/design.md](../436-_aligned_title/design.md) | 한 줄 그림 표제의 원문 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../439-_limit_grid/design.md](../439-_limit_grid/design.md) | 같은 쪽에 인쇄된 전체 칸의 위치 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../439-_limit_grid/design.md](../439-_limit_grid/design.md) | 같은 쪽에 인쇄된 전체 칸의 위치 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../440-_limit_arrow/design.md](../440-_limit_arrow/design.md) | 변경 전력과 결과 열 사이의 일곱 획 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../440-_limit_arrow/design.md](../440-_limit_arrow/design.md) | 변경 전력과 결과 열 사이의 일곱 획 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../441-_limit_values/design.md](../441-_limit_values/design.md) | 상태별 값과 인쇄 순서 및 빈 자리 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../441-_limit_values/design.md](../441-_limit_values/design.md) | 상태별 값과 인쇄 순서 및 빈 자리 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. 번호가 붙은 세 전력 제한 예시의 한 줄 표제와 실제 쪽의 제목 근거가 같아야 한다. 굵은 Arial 표제가 표 안쪽 가로 범위에 있고 간격은 7.9~9.3포인트이다. 양 끝에 10억분의 1포인트 산술 오차를 허용한다. 한 번만 나온 원본 표의 외곽이 쪽 안에 있어야 한다.
2. 예시 순서로 사례 번호를 정한다. [../439-_limit_grid/design.md](../439-_limit_grid/design.md)로 40칸과 가운데 병합 칸을 확인한다.
3. 쪽의 모든 줄에서 표제 아래부터 표 아래 경계까지 표 좌우 범위에 중심이 있는 글자를 원문 번호순으로 모은다. 제목과 번호가 이어져야 하며, 제외 문자·사라진 번호·위치가 달라진 문자 없이 [../441-_limit_values/design.md](../441-_limit_values/design.md)의 형태를 만족해야 한다. 이때 전체 획을 함께 전달해 설명의 줄 배경과 원문 위치도 확인한다.
4. 같은 구간에 일부라도 닿는 비축 방향 획은 빠짐없이 모은다. [../440-_limit_arrow/design.md](../440-_limit_arrow/design.md)에 사례 번호, 결과 열 왼쪽과 첫 번째 상태 행의 위 좌표, 획을 주어 확인한다. 격자와 일곱 획 모두 돌려준다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| power-limit | 판본별 한 줄 표제, 완전한 사례와 쪽을 넘어간 형태 | 같은 쪽에 후보와 전체 사례 및 화살표가 있는 경우에만 결과 반환 | 표제의 숫자와 후속 글자 순번, 제외된 글자, 추가 획과 간격 변화 및 끝이 잘린 예시를 대조한다. |
