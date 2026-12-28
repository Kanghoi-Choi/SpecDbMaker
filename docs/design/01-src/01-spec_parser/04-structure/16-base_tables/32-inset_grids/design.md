# spec_parser.structure.base_tables.inset_grids 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.base_tables.inset_grids`
- 구현 위치: [../../../../../../../src/spec_parser/structure/base_tables.py](../../../../../../../src/spec_parser/structure/base_tables.py)
- 동작: 겹쳐 검출된 설명 칸과 그 안의 표를 인쇄 격자와 원문으로 분리한다.
- 분해 검토: 표제에서 한 후보 묶음을 고르고 인쇄 격자와 각 형식별 판정을 거쳐 원래 순서에 넣는 한 흐름이다. 형식의 열과 원문 대조는 별도 함수에 두고 제외 문자와 원래 후보를 전달하는 반복은 함께 유지한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출

## 범위·전제·실행 환경

[../design.md](../design.md)의 Python 3.12 가상환경을 사용한다. 가시 쪽의 좌표와 거리는 포인트 단위다.

## 참조 계약

- [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md)의 `LayoutPage` 계약을 따른다.
- [../24-framed_tables/design.md](../24-framed_tables/design.md)에 따라 같은 외곽선에서 이어지는 행을 모아 안쪽 격자와 바깥 격자를 분리한다.
- [../25-framed_chars/design.md](../25-framed_chars/design.md)에 따라 표제와 인쇄 본체의 수평 원문과 쪽 내 문자 ID 순서를 대조한다.
- [../26-framed_values/design.md](../26-framed_values/design.md)에 따라 안쪽 원문까지 포함해 각 격자의 행·열 순서로 칸별 문자열을 대조한다.
- [../28-_inset_shape/design.md](../28-_inset_shape/design.md)에 따라 검출 격자와 인쇄 격자 사이의 개수·위치 및 설명 칸의 포함 관계를 대조한다.
- [../30-_inset_columns/design.md](../30-_inset_columns/design.md)에 따라 바깥 필드와 그 안의 비트·값 열이 원문에서 기대하는 순서인지 확인한다.
- [../31-_inset_spaces/design.md](../31-_inset_spaces/design.md)에 따라 안표 주변의 작은 공백이 올바른 바깥 칸에 남는지 확인한다.
- [../34-_ana_shape/design.md](../34-_ana_shape/design.md)에 따라 구판에서 비트 양옆에 검출된 조각과 전체 번호·설명 칸, 안쪽 세 열의 위치를 확인한다.
- [../35-_ana_columns/design.md](../35-_ana_columns/design.md)에 따라 ANA의 바이트 16과 비트 03:00, 값 및 참조 열과 끝 공백의 순서를 대조한다.
- [../36-_ana_sections/design.md](../36-_ana_sections/design.md)에 따라 전폭 구획이 있는 ANA 표에서 두 설명의 하위 격자와 끝 공백의 경계를 확인한다.
- [../37-_resource_grid/design.md](../37-_resource_grid/design.md)에 따라 자원 종류 비트가 끝난 뒤의 작은 공백을 바이트 04의 설명에 남긴다.
- [../41-_log_columns/design.md](../41-_log_columns/design.md)에 따라 세 단계 로그의 인쇄선과 필드별 문자 및 끝 공백의 소속을 확인한다.
- [../42-_sdlp_columns/design.md](../42-_sdlp_columns/design.md)에 따라 요청한 로그의 10b와 11b 사이 인쇄선 및 상위 비트 설명의 범위를 확인한다.
- [../44-_event_columns/design.md](../44-_event_columns/design.md)에 따라 전압 사건과 예측 지연 로그에서 안표에 닿는 경계와 설명 끝의 공백을 확인한다.
- [../45-_wide_fabrics/design.md](../45-_wide_fabrics/design.md)에 따라 제출 큐의 04 설명 안에서 굵은 인쇄선의 비트 세 행과 값 다섯 행을 복원한다.
- [../47-_fabrics_columns/design.md](../47-_fabrics_columns/design.md)에 따라 다른 열이나 행에 들어간 Fabrics 명령의 설명 끝 공백을 원문 격자와 대조한다.

## 사용 조건과 보장

- 사용 전 조건: 같은 원문에서 얻은 자료를 원래 순서와 좌표로 전달한다.
- 정상 완료 시 보장: 표제와 인쇄선 및 원문이 모두 맞으면 해당 후보만 분리한 새 쪽을 반환한다.
- 실패 시 보장: 다른 유형, 충돌 또는 근거 부족이면 원래 쪽을 반환한다. 예기치 않은 내부 예외는 호출자에게 전달한다.
- 호출자 책임: 근거가 부족하면 원래 자료와 지적을 유지한다.

## 호출 정의

```python
def inset_grids(page: LayoutPage, excluded: set[str]) -> LayoutPage:
    ...
```

암묵적인 수신 객체는 없다. 매개변수는 선언 순서대로 사용하며 생략할 수 없다.

## 매개변수

### 필수 매개변수

- `page`
  - 타입: `LayoutPage`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 가시 쪽의 표제·글자·인쇄선과 검출 후보를 함께 둔다.
- `excluded`
  - 타입: `set[str]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 머리말과 표 밖 제목 등에 이미 쓰인 원문 문자 ID다.

## 반환값

- 정확한 타입: `LayoutPage`
- 표제와 인쇄선 및 원문이 모두 맞으면 해당 후보만 분리한 새 쪽을 반환한다.
- 다른 유형, 충돌 또는 근거 부족이면 원래 쪽을 반환한다.

## 상태·외부 변화

입력과 하위 객체를 변경하지 않는다. 호출별 지역 자료만 사용하고 외부에 저장하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../24-framed_tables/design.md](../24-framed_tables/design.md) | 같은 외곽선에서 이어지는 행을 모아 안쪽 격자와 바깥 격자를 분리한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../24-framed_tables/design.md](../24-framed_tables/design.md) | 같은 외곽선에서 이어지는 행을 모아 안쪽 격자와 바깥 격자를 분리한다. | 구현 완료·필수 검증 통과 | 연결 검증 전 |
| [../25-framed_chars/design.md](../25-framed_chars/design.md) | 표제와 인쇄 본체의 수평 원문과 쪽 내 문자 ID 순서를 대조한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../25-framed_chars/design.md](../25-framed_chars/design.md) | 표제와 인쇄 본체의 수평 원문과 쪽 내 문자 ID 순서를 대조한다. | 구현 완료·필수 검증 통과 | 연결 검증 전 |
| [../26-framed_values/design.md](../26-framed_values/design.md) | 안쪽 원문까지 포함해 각 격자의 행·열 순서로 칸별 문자열을 대조한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../26-framed_values/design.md](../26-framed_values/design.md) | 안쪽 원문까지 포함해 각 격자의 행·열 순서로 칸별 문자열을 대조한다. | 구현 완료·필수 검증 통과 | 연결 검증 전 |
| [../28-_inset_shape/design.md](../28-_inset_shape/design.md) | 검출 격자와 인쇄 격자 사이의 개수·위치 및 설명 칸의 포함 관계를 대조한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../28-_inset_shape/design.md](../28-_inset_shape/design.md) | 검출 격자와 인쇄 격자 사이의 개수·위치 및 설명 칸의 포함 관계를 대조한다. | 구현 완료·필수 검증 통과 | 연결 검증 전 |
| [../30-_inset_columns/design.md](../30-_inset_columns/design.md) | 바깥 필드와 그 안의 비트·값 열이 원문에서 기대하는 순서인지 확인한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../30-_inset_columns/design.md](../30-_inset_columns/design.md) | 바깥 필드와 그 안의 비트·값 열이 원문에서 기대하는 순서인지 확인한다. | 구현 완료·필수 검증 통과 | 연결 검증 전 |
| [../31-_inset_spaces/design.md](../31-_inset_spaces/design.md) | 안표 주변의 작은 공백이 올바른 바깥 칸에 남는지 확인한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../31-_inset_spaces/design.md](../31-_inset_spaces/design.md) | 안표 주변의 작은 공백이 올바른 바깥 칸에 남는지 확인한다. | 구현 완료·필수 검증 통과 | 연결 검증 전 |
| [../34-_ana_shape/design.md](../34-_ana_shape/design.md) | 구판에서 비트 양옆에 검출된 조각과 전체 번호·설명 칸, 안쪽 세 열의 위치를 확인한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../34-_ana_shape/design.md](../34-_ana_shape/design.md) | 구판에서 비트 양옆에 검출된 조각과 전체 번호·설명 칸, 안쪽 세 열의 위치를 확인한다. | 구현 완료·필수 검증 통과 | 연결 검증 전 |
| [../35-_ana_columns/design.md](../35-_ana_columns/design.md) | ANA의 바이트 16과 비트 03:00, 값 및 참조 열과 끝 공백의 순서를 대조한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../35-_ana_columns/design.md](../35-_ana_columns/design.md) | ANA의 바이트 16과 비트 03:00, 값 및 참조 열과 끝 공백의 순서를 대조한다. | 구현 완료·필수 검증 통과 | 연결 검증 전 |
| [../36-_ana_sections/design.md](../36-_ana_sections/design.md) | 전폭 구획이 있는 ANA 표에서 두 설명의 하위 격자와 끝 공백의 경계를 확인한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../36-_ana_sections/design.md](../36-_ana_sections/design.md) | 전폭 구획이 있는 ANA 표에서 두 설명의 하위 격자와 끝 공백의 경계를 확인한다. | 구현 완료·필수 검증 통과 | 연결 검증 전 |
| [../37-_resource_grid/design.md](../37-_resource_grid/design.md) | 자원 종류 비트가 끝난 뒤의 작은 공백을 바이트 04의 설명에 남긴다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../37-_resource_grid/design.md](../37-_resource_grid/design.md) | 자원 종류 비트가 끝난 뒤의 작은 공백을 바이트 04의 설명에 남긴다. | 구현 완료·필수 검증 통과 | 연결 검증 전 |
| [../41-_log_columns/design.md](../41-_log_columns/design.md) | 세 단계 로그의 인쇄선과 필드별 문자 및 끝 공백의 소속을 확인한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../41-_log_columns/design.md](../41-_log_columns/design.md) | 세 단계 로그의 인쇄선과 필드별 문자 및 끝 공백의 소속을 확인한다. | 구현 완료·필수 검증 통과 | 연결 검증 전 |
| [../42-_sdlp_columns/design.md](../42-_sdlp_columns/design.md) | 요청한 로그의 10b와 11b 사이 인쇄선 및 상위 비트 설명의 범위를 확인한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../42-_sdlp_columns/design.md](../42-_sdlp_columns/design.md) | 세 단계 로그의 인쇄선과 필드별 문자 및 끝 공백의 소속을 확인한다. | 구현 완료·필수 검증 통과 | 연결 검증 전 |
| [../44-_event_columns/design.md](../44-_event_columns/design.md) | 전압 사건과 예측 지연 로그에서 안표에 닿는 경계와 설명 끝의 공백을 확인한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../44-_event_columns/design.md](../44-_event_columns/design.md) | 전압 사건과 예측 지연 로그에서 안표에 닿는 경계와 설명 끝의 공백을 확인한다. | 구현 완료·필수 검증 통과 | 연결 검증 전 |
| [../45-_wide_fabrics/design.md](../45-_wide_fabrics/design.md) | 제출 큐의 04 설명 안에서 굵은 인쇄선의 비트 세 행과 값 다섯 행을 복원한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../45-_wide_fabrics/design.md](../45-_wide_fabrics/design.md) | 제출 큐의 04 설명 안에서 굵은 인쇄선의 비트 세 행과 값 다섯 행을 복원한다. | 구현 완료·필수 검증 통과 | 연결 검증 전 |
| [../47-_fabrics_columns/design.md](../47-_fabrics_columns/design.md) | 다른 열이나 행에 들어간 Fabrics 명령의 설명 끝 공백을 원문 격자와 대조한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../47-_fabrics_columns/design.md](../47-_fabrics_columns/design.md) | 다른 열이나 행에 들어간 Fabrics 명령의 설명 끝 공백을 원문 격자와 대조한다. | 구현 완료·필수 검증 통과 | 연결 검증 전 |

## 상세 동작

1. 선택 대상의 굵은 번호 표제 아래에 7 초과 9 미만 간격으로 나온 격자 하나를 찾는다. ANA Group Descriptor format에 한해 구판의 4.55 초과 4.67 미만 또는 6.27 초과 6.33 미만 간격도 대조한다.
   - ANA 표에서 검출된 격자가 세 개이면 [../36-_ana_sections/design.md](../36-_ana_sections/design.md)에서 전폭 분류와 두 설명의 끝 공백을 대조한다. 원래 격자 수와 같은 인쇄 격자를 채택하여 표와 안표의 바깥 칸을 두 차례 각각 구분한다.
2. 인접한 검출 조각을 모으고 인쇄선에서 분리한 격자와 대응하는지 확인한다.
   - Get Log Page – Command and Feature Lockdown Log의 검출 간격은 6.62 초과 6.64 미만도 허용한다. 비트 열만 검출되어 x 순서 12·4·14·10칸이 된 구판은 오른쪽을 1만큼 넓혀 인쇄선을 찾는다.
3. 문자 ID와 판독 순서, 필드 및 하위 표 열 이름, 주변의 작은 공백을 대조한다.
   - 자원 종류의 비트 0 번호에 0.48포인트 공백까지 들어간 24칸과 8칸에서는 [../37-_resource_grid/design.md](../37-_resource_grid/design.md)로 인쇄선과 실제 바깥 설명의 끝을 대조한다.
   - Lockdown과 Discovery의 바이트·비트·값이 겹칠 때는 [../41-_log_columns/design.md](../41-_log_columns/design.md)의 열과 끝 공백을 확인한 인쇄 격자만 사용한다. 비어 있는 구판 바이트에 번호를 덧붙이지 않는다.
   - Send Discovery Log Page 명령 Dword 10은 [../42-_sdlp_columns/design.md](../42-_sdlp_columns/design.md)로 상태 10b의 밑줄이 닿는 인쇄선을 확인한다.
   - Voltage Threshold Event의 Event Specific Parameter 및 Predictable Latency Per NVM Set Log Page는 [../44-_event_columns/design.md](../44-_event_columns/design.md)에서 17:16의 두 줄 인용, 00 또는 03:02의 설명과 안표 끝을 확인한다.
   - Fabrics Command의 제출 큐와 Dword 0은 [../47-_fabrics_columns/design.md](../47-_fabrics_columns/design.md)에서 값 표의 마지막 공백을 검사한다. 처음 검출된 후보가 셋이고 가는 인쇄선으로 얻은 격자가 하나뿐이면 [../45-_wide_fabrics/design.md](../45-_wide_fabrics/design.md)에서 04 안쪽 두 격자를 먼저 얻는다.
4. 근거가 모두 맞은 첫 묶음만 교체하며 이웃 표와 나머지 원문은 건드리지 않는다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| inset-grids-01 정상 | CDP 값 표와 비트 열이 한 후보로 검출됨 | 바깥 표·비트 표·값 표 세 후보 | 셀의 값 및 원문 소속을 확인한다. |
| inset-grids-02 경계·실패 | 다른 표제, 인쇄선 누락 또는 제외 ID | 원래 쪽 | 이웃 표와 미판독 근거가 보존되는지 확인한다. |
| inset-grids-03 ANA | 본문 및 비트가 섞인 두 열과 별도 참조 열 | 16 설명 아래 비트 표, 03:00 설명 아래 상태 표가 놓인다. | 한 쪽 전체와 두 배치의 반복 머리 및 다음 바이트, 원문 ID·구판 열 판·신판 네 판의 마지막 열과 공백을 대조한다. |
| inset-grids-04 CRT | 자원 종류 설명의 비트 표 왼쪽 아래에서 인쇄선과 검출선이 다름 | 공백은 바깥 04에만 남긴다. | 2.4의 428쪽과 이웃, 2.1~2.3의 대응 위치에서 원문 ID·단어·셀 소속과 다른 표를 대조한다. |
| inset-grids-05 로그 | 비트 열만 있는 구판과 세 단계 안표의 마지막 공백 또는 11b를 잘못 배정한 신판 | 인쇄된 원래의 각 열과 끝 문자를 보존한다. | 표제 간격·실제 인쇄선·행 수와 다음 바이트로 넘어간 공백을 대조한다. |
| inset-grids-06 송신 | 10b 밑줄이 검출선 아래에 있음 | 실제 10b 영역에 귀속한다. | 31:30의 네 상태와 그 뒤 29:28 및 다음 쪽 경계를 확인한다. |
