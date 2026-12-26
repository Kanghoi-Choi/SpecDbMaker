# spec_parser.structure.compose._objective_header 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose._objective_header`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: 다섯 열의 첫 칸과 마지막 칸 아래에 같은 세로 병합 두 개가 있을 때 끝 머리의 누락을 확인한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출. 제너레이터가 아니다.

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md#범위전제실행-환경)의 Python 3.12 가상환경과 도구 버전을 적용한다.

## 참조 계약

- [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md)의 `LayoutPage` 쪽의 배치와 원문 후보
- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)의 `Box` 원문 좌표 네 개로 나타낸 영역
- [../436-_aligned_title/design.md](../436-_aligned_title/design.md)의 표제의 문구와 출처 확인
- [../14-_source_sequence/design.md](../14-_source_sequence/design.md)의 표제 및 다섯 칸 문자 번호 대조
- [../467-_objective_ink/design.md](../467-_objective_ink/design.md)의 오른쪽 끝의 실제 머리 음영과 획 확인

## 사용 조건과 보장

- 사용 전 조건: 다른 영역과 겹치지 않으며 모든 격자 위치 가운데 오른쪽 위 한 칸만 빠진 22행 5열의 원래 표다. 나머지 자리 중복과 오류, 표제 문자와의 간섭은 호출자가 확인한다.
- 정상 완료 시 보장: 지정한 모든 조건을 만족할 때에만 참이다.
- 실패 시 보장: 근거가 모자라거나 충돌하면 거짓이다. 예기치 않은 내부 예외는 호출자에게 전달한다.
- 호출자 책임: 입력 자료를 보존하고 보류 시 기존 후보를 사용한다.

## 호출 정의

```python
def _objective_header(
    page: LayoutPage, box: Box, cells: tuple[Box | None, ...], gap: Box, blocked: set[str],
) -> bool:
    ...
```

모듈 함수이므로 암묵적인 수신 객체가 없다. 모든 인자는 선언 순서를 따르며 생략할 수 없다.

## 매개변수

### 필수 매개변수

- `page`
  - 타입: `LayoutPage`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 도해를 찾을 현재 쪽의 배치
- `box`
  - 타입: `Box`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 한 표의 전체 격자 외곽
- `cells`
  - 타입: `tuple[Box | None, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 검출한 원래 칸의 위치
- `gap`
  - 타입: `Box`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 첫 행의 비어 있는 마지막 격자
- `blocked`
  - 타입: `set[str]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 표제 후보와 제외 영역이 이미 소유한 모든 문자 번호

## 반환값

- 정확한 타입: `bool`
- 지정한 모든 조건을 만족할 때에만 참이다.
- 근거가 모자라거나 충돌하면 거짓이다.

## 상태·외부 변화

입력과 그 내부 자료를 변경하지 않는다. 파일이나 네트워크에 접근하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md) | `LayoutPage` 쪽의 배치와 원문 후보 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md) | `Box` 원문 좌표 네 개로 나타낸 영역 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../436-_aligned_title/design.md](../436-_aligned_title/design.md) | 표제의 문구와 출처 확인 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../436-_aligned_title/design.md](../436-_aligned_title/design.md) | 표제의 문구와 출처 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../14-_source_sequence/design.md](../14-_source_sequence/design.md) | 표제 및 다섯 칸 문자 번호 대조 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../14-_source_sequence/design.md](../14-_source_sequence/design.md) | 표제 및 다섯 칸 문자 번호 대조 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../467-_objective_ink/design.md](../467-_objective_ink/design.md) | 오른쪽 끝의 실제 머리 음영과 획 확인 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../467-_objective_ink/design.md](../467-_objective_ink/design.md) | 오른쪽 끝의 실제 머리 음영과 획 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. 한 칸만 빠진 표 후보에 57칸이 모두 있고 오른쪽 위가 누락된 곳이어야 한다. 8포인트 초과 8.4포인트 미만 위에 Figure와 공백, 0으로 시작하지 않는 1~4자리 번호, 콜론과 공백 및 Derived HMAC Key Programming Flow와 공백이 있는 단일 표제다. 쪽이 정상이고 표제와 표에 겹치는 이미지가 없어야 한다.
2. 머리는 높이가 같고 차례로 이어진 다섯 칸이다. 첫 열과 마지막 열은 그 아래의 모든 행을 같은 위치에서 두 묶음으로 합쳐야 한다. [../436-_aligned_title/design.md](../436-_aligned_title/design.md)와 [../14-_source_sequence/design.md](../14-_source_sequence/design.md)로 표제 출처와 머리 전체의 원문 연속성을 대조한다.
3. 왼쪽부터 Command, Bytes in Command, Field Name, Value, Objective 뒤에 각각 공백 한 자가 있다. 모든 문자는 해당 칸 안에 완전히 들어오고 다른 표제나 제외 영역에 속하지 않는 회전 없는 Arial-BoldMT 한 글자다. 9포인트에서 0.001포인트 및 계산 오차 10억분의 1포인트를 허용한다.
4. [../467-_objective_ink/design.md](../467-_objective_ink/design.md)로 마지막 칸의 원문 글자와 두 겹 배경 및 테두리를 대조한다. 본문 병합 위치와 원문 값은 변경하지 않는다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| objective-header | 스물두 행 다섯 열에서 맨 오른쪽 머리가 비어 있고 첫 열과 마지막 열이 각각 세로 병합된 표 | 겹친 배경과 한 줄 머리가 맞을 때만 참 | 두 판본에서 세로 병합의 처음·중간·끝과 제목·숫자·글자 소유 및 다른 표를 대조한다. |
