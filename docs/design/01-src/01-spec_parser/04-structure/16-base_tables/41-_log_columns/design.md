# spec_parser.structure.base_tables._log_columns 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.base_tables._log_columns`
- 구현 위치: [../../../../../../../src/spec_parser/structure/base_tables.py](../../../../../../../src/spec_parser/structure/base_tables.py)
- 동작: 세 단계 로그의 인쇄선과 필드별 문자 및 끝 공백의 소속을 확인한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출

## 범위·전제·실행 환경

[../design.md](../design.md)의 Python 3.12 가상환경을 사용한다. 가시 쪽의 좌표와 거리는 포인트 단위다.

## 참조 계약

- [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md)의 `Char` 계약을 따른다.
- [../../../01-types/08-tablecandidate/design.md](../../../01-types/08-tablecandidate/design.md)의 `TableCandidate` 계약을 따른다.
- [../26-framed_values/design.md](../26-framed_values/design.md)에 따라 안쪽 원문까지 포함해 각 격자의 행·열 순서로 칸별 문자열을 대조한다.
- [../38-_lockdown_values/design.md](../38-_lockdown_values/design.md)에 따라 명령 및 기능 잠금 로그의 비트·값·설명과 바이트의 위치를 확인한다.
- [../39-_discovery_values/design.md](../39-_discovery_values/design.md)에 따라 Discovery 항목의 02·03 안표와 05:04의 시작을 구별한다.
- [../40-_log_spaces/design.md](../40-_log_spaces/design.md)에 따라 각 비트·값 표 바로 뒤의 작은 공백을 상위 설명별로 확인한다.

## 사용 조건과 보장

- 사용 전 조건: 같은 원문에서 얻은 자료를 원래 순서와 좌표로 전달한다.
- 정상 완료 시 보장: 실제 인쇄선의 열·글자·값과 작은 공백이 한 형식에서 모두 맞으면 참이다.
- 실패 시 보장: 형식 또는 소속이 다르면 거짓이다. 예기치 않은 내부 예외는 호출자에게 전달한다.
- 호출자 책임: 근거가 부족하면 원래 자료와 지적을 유지한다.

## 호출 정의

```python
def _log_columns(
    name: str, original: tuple[TableCandidate, ...], grids: tuple[TableCandidate, ...], chars: tuple[Char, ...],
) -> bool:
    ...
```

암묵적인 수신 객체는 없다. 매개변수는 선언 순서대로 사용하며 생략할 수 없다.

## 매개변수

### 필수 매개변수

- `name`
  - 타입: `str`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: Figure 번호를 제외하고 양끝 공백을 뺀 원래 제목이다.
- `original`
  - 타입: `tuple[TableCandidate, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 검출 당시의 겹친 후보들이다.
- `grids`
  - 타입: `tuple[TableCandidate, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 인쇄선에서 얻은 새 후보들이다.
- `chars`
  - 타입: `tuple[Char, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 제목 뒤의 연속된 원문이다.

## 반환값

- 정확한 타입: `bool`
- 실제 인쇄선의 열·글자·값과 작은 공백이 한 형식에서 모두 맞으면 참이다.
- 형식 또는 소속이 다르면 거짓이다.

## 상태·외부 변화

입력과 하위 객체를 변경하지 않는다. 호출별 지역 자료만 사용하고 외부에 저장하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../26-framed_values/design.md](../26-framed_values/design.md) | 안쪽 원문까지 포함해 각 격자의 행·열 순서로 칸별 문자열을 대조한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../26-framed_values/design.md](../26-framed_values/design.md) | 안쪽 원문까지 포함해 각 격자의 행·열 순서로 칸별 문자열을 대조한다. | 구현 완료·필수 검증 통과 | 연결 검증 전 |
| [../38-_lockdown_values/design.md](../38-_lockdown_values/design.md) | 명령 및 기능 잠금 로그의 비트·값·설명과 바이트의 위치를 확인한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../38-_lockdown_values/design.md](../38-_lockdown_values/design.md) | 명령 및 기능 잠금 로그의 비트·값·설명과 바이트의 위치를 확인한다. | 구현 완료·필수 검증 통과 | 연결 검증 전 |
| [../39-_discovery_values/design.md](../39-_discovery_values/design.md) | Discovery 항목의 02·03 안표와 05:04의 시작을 구별한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../39-_discovery_values/design.md](../39-_discovery_values/design.md) | Discovery 항목의 02·03 안표와 05:04의 시작을 구별한다. | 구현 완료·필수 검증 통과 | 연결 검증 전 |
| [../40-_log_spaces/design.md](../40-_log_spaces/design.md) | 각 비트·값 표 바로 뒤의 작은 공백을 상위 설명별로 확인한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../40-_log_spaces/design.md](../40-_log_spaces/design.md) | 각 비트·값 표 바로 뒤의 작은 공백을 상위 설명별로 확인한다. | 구현 완료·필수 검증 통과 | 연결 검증 전 |

## 상세 동작

수치 허용 구간의 끝에서 10억분의 1 이내인 값은 끝값으로 본다.

1. 위에서 아래로 원래 격자와 인쇄 격자를 정렬한다. 구판에서 검출된 4칸은 비트 열에만 맞춘다. Discovery에서 아래 값 표의 끝 행을 잃은 경우 앞 8칸까지만 위치를 대조하되 인쇄한 10칸 전체를 판독한다.
2. 경계 변동은 1.16 이내다. 확장형 두 값 표는 1.76, 바깥 오른쪽 선까지 놓친 구판은 2.31, 전송 요구 사항의 마지막 11b를 놓친 바깥 격자는 3.3까지다. 중복 칸을 거절한다.
3. 각 격자에서 문자 순서를 검증하고 작은 공백과 열 이름을 확인한다. 구판의 Get Log Page 표제는 0이 있고, 이후 같은 배치의 제목에서는 직접 공백 한 자뿐인 셀을 원문대로 둔다.
4. 두 로그 형식 중 해당하는 열과 값의 대조를 통과해야 한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| log-columns-01 정상 | Lockdown 또는 Discovery의 세 단계 격자 | 제목과 각 칸의 내용이 일치할 때 참이다. | 기본·확장 형식, 직접 공백의 양쪽 글자 및 인접한 제목을 확인한다. |
| log-columns-02 경계·실패 | 부분 검출된 열을 다른 필드와 바꾸거나 후속 값 하나를 생략함 | 거짓이다. | 중복 칸, 다른 제목, 빠진 마지막 예약 행을 대조한다. |
