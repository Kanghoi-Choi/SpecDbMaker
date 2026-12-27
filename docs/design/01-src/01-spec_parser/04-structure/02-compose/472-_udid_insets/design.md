# spec_parser.structure.compose._udid_insets 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose._udid_insets`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: SMBus UDID의 표제와 앞·뒷부분의 후보 및 인쇄 원문을 대조해 하위 표를 구한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출. 제너레이터가 아니다.

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md#범위전제실행-환경)의 Python 3.12 가상환경과 도구 버전을 적용한다.

## 참조 계약

- [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md)의 `LayoutPage` 쪽의 배치와 원문 후보
- [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md)의 `Line` 원문 문자와 줄의 배치
- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)의 `Box` 원문 좌표 네 개로 나타낸 영역
- [../../../01-types/08-tablecandidate/design.md](../../../01-types/08-tablecandidate/design.md)의 `TableCandidate` 원문 격자와 표의 칸 후보
- [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md)의 `Char` PDF에서 직접 읽은 문자와 배치
- [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md)의 `Edge` 선 조각과 방향
- [../473-_mi_table_source/design.md](../473-_mi_table_source/design.md)의 관리 인터페이스 표의 출처와 인쇄 범위 대조
- [../../14-mi_tables/08-udid_bits/design.md](../../14-mi_tables/08-udid_bits/design.md)의 UDID 앞부분과 세 비트 표 판독
- [../../14-mi_tables/11-udid_vendor/design.md](../../14-mi_tables/11-udid_vendor/design.md)의 업체별 ID의 비트 표와 값 표 판독

## 사용 조건과 보장

- 사용 전 조건: 모든 원문 자료는 한 문서에서 읽은 가시 좌표와 식별자를 유지한다.
- 정상 완료 시 보장: 바깥 표와 그 안에 든 비트 표 및 값 표의 행 우선 칸을 돌려준다.
- 실패 시 보장: 일부라도 불확실하면 빈 튜플이다. 예기치 않은 내부 예외는 호출자에게 전달한다.
- 호출자 책임: 현재 쪽의 인접 요소·절·그림 및 표제 중복과 표 후보의 종류를 확인하고 기존 근거를 유지한다.

## 호출 정의

```python
def _udid_insets(
    page: LayoutPage, title: Line, tables: tuple[TableCandidate, ...], chars: dict[str, Char], blocked: set[str],
) -> tuple[tuple[Box, ...], ...]:
    ...
```

모듈 함수이므로 암묵적인 수신 객체가 없다. 모든 인자는 선언 순서를 따르며 생략할 수 없다.

## 매개변수

### 필수 매개변수

- `page`
  - 타입: `LayoutPage`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 현재 규격 쪽의 원래 배치
- `title`
  - 타입: `Line`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 연결할 한 줄 번호 표제
- `tables`
  - 타입: `tuple[TableCandidate, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 바깥 표를 담은 후보부터 배치한 원래 표 후보들
- `chars`
  - 타입: `dict[str, Char]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 현재 쪽의 문자 식별자와 원문 대응
- `blocked`
  - 타입: `set[str]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 제외된 영역의 문자 번호

## 반환값

- 정확한 타입: `tuple[tuple[Box, ...], ...]`
- 바깥 표와 그 안에 든 비트 표 및 값 표의 행 우선 칸을 돌려준다.
- 일부라도 불확실하면 빈 튜플이다.

## 상태·외부 변화

입력과 그 내부 자료를 변경하지 않는다. 파일이나 네트워크에 접근하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md) | `LayoutPage` 쪽의 배치와 원문 후보 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md) | `Line` 원문 문자와 줄의 배치 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md) | `Box` 원문 좌표 네 개로 나타낸 영역 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/08-tablecandidate/design.md](../../../01-types/08-tablecandidate/design.md) | `TableCandidate` 원문 격자와 표의 칸 후보 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md) | `Char` PDF에서 직접 읽은 문자와 배치 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md) | `Edge` 선 조각과 방향 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../473-_mi_table_source/design.md](../473-_mi_table_source/design.md) | 관리 인터페이스 표의 출처와 인쇄 범위 대조 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../473-_mi_table_source/design.md](../473-_mi_table_source/design.md) | 관리 인터페이스 표의 출처와 인쇄 범위 대조 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../../14-mi_tables/08-udid_bits/design.md](../../14-mi_tables/08-udid_bits/design.md) | UDID의 두 격자 후보에서 일곱 필드의 상위 표와 세 비트 표를 구한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../../14-mi_tables/08-udid_bits/design.md](../../14-mi_tables/08-udid_bits/design.md) | UDID의 두 격자 후보에서 일곱 필드의 상위 표와 세 비트 표를 구한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../../14-mi_tables/11-udid_vendor/design.md](../../14-mi_tables/11-udid_vendor/design.md) | 업체별 ID의 비트 표와 값 표 판독 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../../14-mi_tables/11-udid_vendor/design.md](../../14-mi_tables/11-udid_vendor/design.md) | 업체별 ID의 비트 표와 값 표 판독 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. 46칸과 8칸 두 후보 또는 22칸 한 후보에 대해 `Figure 17: SMBus/I2C Element UDID ` 표제와 문자가 있어야 한다. 22칸은 `Figure 17: SMBus UDID `도 허용한다.
2. 표제 첫 글자 크기와 10.2의 차이가 0.001 미만이면 크기 10.2, 반두께 0.30을 사용하고 나머지는 크기 9.96, 반두께 0.36을 사용한다. `Arial-BoldMT`와 해당 크기를 지정해 표제, 인쇄 사각형과 원문을 확인한다.
3. 22칸은 반두께 0.36일 때만 `udid_vendor`에 단일 후보·사각형·문자를 전달한다. 두 후보는 `udid_bits`에 후보들·사각형·문자·반두께를 전달한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| udid-insets | 번호 표제와 겹친 두 후보 | 근거가 충분한 격자만 복원 | 표제·서체·후보 수·원문 번호, 제외 문자와 인접 여백의 선을 바꿔 대조한다. |
| udid-vendor | 업체별 ID가 있는 두 종류의 표제와 22칸 한 후보 | 세 격자 복원 | 다른 표제나 후보·이미지가 간섭하는 경우와 비교한다. |
