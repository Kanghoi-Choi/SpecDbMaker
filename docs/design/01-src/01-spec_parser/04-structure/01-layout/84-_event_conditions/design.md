# spec_parser.structure.layout._event_conditions 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.layout._event_conditions`
- 구현 위치: [../../../../../../../src/spec_parser/structure/layout.py](../../../../../../../src/spec_parser/structure/layout.py)
- 동작: NVMe Base의 장치 설정 변경 조건 두 개와 하위 항목을 실제 절 번호와 구분한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출. 제너레이터가 아니다.

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md#범위전제실행-환경)의 Python 3.12 가상환경과 도구 버전을 적용한다.

## 참조 계약

- [../../../01-types/10-page/design.md](../../../01-types/10-page/design.md)의 `Page` 한 쪽의 추출 결과
- [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md)의 `Line` 원문 문자와 줄의 배치
- [../../../01-types/09-headinghint/design.md](../../../01-types/09-headinghint/design.md)의 `HeadingHint` 북마크의 절 번호·제목·위치
- [../83-_condition_rows/design.md](../83-_condition_rows/design.md)의 각 쪽의 목록 구간 대조
- [../85-_condition_boundary/design.md](../85-_condition_boundary/design.md)의 원래 절 제목과 다음 문단 사이의 문자·영역 경계 확인

## 사용 조건과 보장

- 사용 전 조건: 모든 원문 자료는 한 문서에서 읽은 가시 좌표와 식별자를 유지한다.
- 정상 완료 시 보장: 같은 절 아래에서 이어진 두 상위 조건의 원문 줄 ID만 반환한다.
- 실패 시 보장: 조건을 모두 확인할 수 없으면 빈 집합을 반환한다. 예기치 않은 내부 예외는 호출자에게 전달한다.
- 호출자 책임: NVMe Base의 표 추출에 성공한 연속 두 본문 쪽에서만 호출한다. 제목 후보에서만 구분하고 원문 줄은 내용으로 남긴다.

## 호출 정의

```python
def _event_conditions(
    first: Page, second: Page, upper: tuple[Line, ...], lower: tuple[Line, ...],
    outline: tuple[HeadingHint, ...], contents: set[str],
) -> set[str]:
    ...
```

모듈 함수이므로 암묵적인 수신 객체가 없다. 모든 인자는 선언 순서를 따르며 생략할 수 없다.

## 매개변수

### 필수 매개변수

- `first`
  - 타입: `Page`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 절의 제목과 목록 첫 항목이 있는 원문 쪽
- `second`
  - 타입: `Page`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 바로 다음 쪽 원문
- `upper`
  - 타입: `tuple[Line, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 첫 쪽에서 머리말·꼬리말 등을 분리하고 남은 줄
- `lower`
  - 타입: `tuple[Line, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 다음 쪽에서 같은 처리를 거친 줄
- `outline`
  - 타입: `tuple[HeadingHint, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 문서 전체의 원본 책갈피
- `contents`
  - 타입: `set[str]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 목차에서 보존할 정규화된 제목들

## 반환값

- 정확한 타입: `set[str]`
- 같은 절 아래에서 이어진 두 상위 조건의 원문 줄 ID만 반환한다.
- 조건을 모두 확인할 수 없으면 빈 집합을 반환한다.

## 상태·외부 변화

입력과 그 내부 자료를 변경하지 않는다. 파일이나 네트워크에 접근하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/10-page/design.md](../../../01-types/10-page/design.md) | `Page` 한 쪽의 추출 결과 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md) | `Line` 원문 문자와 줄의 배치 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/09-headinghint/design.md](../../../01-types/09-headinghint/design.md) | `HeadingHint` 북마크의 절 번호·제목·위치 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../83-_condition_rows/design.md](../83-_condition_rows/design.md) | 각 쪽의 목록 구간 대조 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../83-_condition_rows/design.md](../83-_condition_rows/design.md) | 각 쪽의 목록 구간 대조 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../85-_condition_boundary/design.md](../85-_condition_boundary/design.md) | 원래 절 제목과 다음 문단 사이의 문자·영역 경계 확인 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../85-_condition_boundary/design.md](../85-_condition_boundary/design.md) | 원래 절 제목과 다음 문단 사이의 문자·영역 경계 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. 두 쪽에서 내용이 있는 줄을 위에서 아래, 왼쪽에서 오른쪽으로 정렬한다. `Configurable Device Personality Change Event (Event Type 0Fh)` 책갈피가 문서에 하나이고 첫 쪽과 대응하며 그 번호는 유일한 7단계 양의 정수 절 번호여야 한다. 두 쪽이 연속하지 않거나 `1` 또는 `2`의 책갈피 위치가 없거나 첫 쪽 이후인 경우는 보류한다.
2. 첫 쪽 끝에서 일곱 줄 이상, 다음 쪽 시작에서 다섯 줄 이상을 요구한다. 그중 첫 쪽의 끝 다섯 줄과 다음 쪽의 첫 네 줄을 각각 원문 쪽과 구분 값으로 [../83-_condition_rows/design.md](../83-_condition_rows/design.md)에 전달하여 모두 일치해야 한다. 제목 두 줄과 후속 문단의 첫 줄까지 포함한 묶음은 [../85-_condition_boundary/design.md](../85-_condition_boundary/design.md)에 같은 방식으로 전달해 각 경계를 확인한다.
3. 첫 쪽 끝 일곱 줄은 같은 높이에 떨어져 있는 굵은 번호와 제목, 세 줄의 도입 문장과 `1.` 및 하위 `a)` 항목이다. 번호와 제목은 책갈피와 같고 위쪽 좌표 차이는 0.1포인트 이하다. 변경 이벤트의 도입과 참조의 줄바꿈, `) and:`와 이어진 첫 조건의 도입·구두점 및 하위 선택 문구를 확인한다. 위치와 간격의 경계 비교는 부동소수점 표현 오차 0.000000001포인트를 허용한다.
4. 다음 쪽은 `b)`의 끝과 연결어 `or`, `2.`의 보안 설정 조건과 마지막 참조를 확인한다. 그 다음 줄은 왼쪽 72포인트에서 0.05포인트 이내로 돌아온다.
5. 두 조건의 공백을 정리한 번호·문구와 점을 뺀 형태, 마지막 쌍점을 뺀 형태가 목차와 하나라도 맞으면 모두 보류한다. 일치한 목록은 상위 조건 둘의 줄 ID만 반환한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| condition-list | NVMe Base의 두 쪽에 걸친 두 조건과 하위 a·b | 상위 두 줄 ID만 반환한다. | Base 2.3의 해당 책갈피·번호·문단을 연결하고 반환된 줄의 원문을 확인한다. |
| condition-title | 모양이 다른 판본·목차 또는 책갈피 충돌, 부정확한 조건 순서 | 빈 집합 | 2.4의 달라진 문단과 실패·누락·목차·쪽 경계·접속어 반례를 대조한다. |
