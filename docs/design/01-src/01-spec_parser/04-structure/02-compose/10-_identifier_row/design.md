# _identifier_row 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose._identifier_row`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: 다른 줄과 섞이지 않는 한 행의 본문·식별자·공백 조각을 모은다.
- 호출 형태: 모듈 내부 일반 함수
- 실행 형태: 동기 일반 호출
- 분해 검토: 후보와 맞닿는 줄 집합이 어느 조각에서 출발해도 동일한지 확인한다. 낱말과 실제 문자 순서는 별도 함수에서 검사한다.

## 범위·전제·실행 환경

[../design.md](../design.md)의 Python 3.12 가상환경을 사용한다. 한 페이지 안의 PDF 포인트 좌표를 기준으로 한다. 거리와 겹침의 경계에서 부동소수 계산 오차 1e-9포인트를 허용한다.

## 참조 계약

- [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md)의 줄과 [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md)의 원문 문자·글꼴·위치를 사용한다.
- [../09-_identifier_sequence/design.md](../09-_identifier_sequence/design.md)의 _identifier_sequence 계약을 따른다.
- [../11-_identifier_spacing/design.md](../11-_identifier_spacing/design.md)의 _identifier_spacing 계약을 따른다.

## 사용 조건과 보장

- 사용 전 조건: 같은 물리 페이지에서 제목·표·그림 등으로 소비한 문자를 제외한 줄을 준비한다.
- 정상 완료 시 보장: 독립된 한 행에서 모든 원문 조각의 순서가 맞을 때만 원래 줄을 반환한다.
- 실패 시 보장: 근거가 모자란 연결은 보류한다. 입력과 외부 자료는 변경하지 않는다.
- 호출자 책임: 원래 줄인지, 한 확정 섹션에 속하는지, 다른 제목·표·그림·기존 복원 영역과 충돌하지 않는지 확인한다. 원문 글자 순으로 재조립하는 책임은 호출자에게 있다.

## 호출 정의

```python
def _identifier_row(token: Line, lines: tuple[Line, ...]) -> tuple[Line, ...]:
    ...
```

## 매개변수

### 필수 매개변수

- `token`
  - 타입: `Line`
  - 전달 방식: 위치 또는 이름
  - 의미: 식별자를 담을 수 있는 원래 줄
  - 제약: 같은 페이지의 lines에 있는 원래 객체를 전달한다.
- `lines`
  - 타입: `tuple[Line, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미: 한 페이지에서 현재까지 소비되지 않은 모든 줄
  - 제약: 공백 줄과 다른 방향도 유지하고 줄을 한 번씩만 포함한다.

## 반환값

`tuple[Line, ...]`이다. 성공하면 lines에 있던 순서로 두 개 이상의 원래 줄을 반환한다. 충분한 근거가 없으면 빈 튜플이다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md) | 줄 순서와 조각 | 계약·선언 | 구현 착수 전 |
| [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md) | 문자 위치·내용·글꼴 | 계약·선언 | 구현 착수 전 |
| [../09-_identifier_sequence/design.md](../09-_identifier_sequence/design.md) | 가로순 문자 ID와 글꼴·간격이 같은 행의 식별자 순서를 지지하는지 확인한다. | 계약·선언 | 구현 착수 전 |
| [../09-_identifier_sequence/design.md](../09-_identifier_sequence/design.md) | 실제 반환값 대조 | 구현 완료·개별 검증 | 연결 검증 전 |
| [../11-_identifier_spacing/design.md](../11-_identifier_spacing/design.md) | 양쪽 맞춤의 반복 간격과 실제 공백이 긴 단 경계를 이루는지 대조한다. | 계약·선언 | 구현 착수 전 |
| [../11-_identifier_spacing/design.md](../11-_identifier_spacing/design.md) | 실제 반환값 대조 | 구현 완료·개별 검증 | 연결 검증 전 |

## 상세 동작

1. 후보에 비공백 문자가 있어야 하고, 각 문자가 공백이거나 대소문자 무관하게 courier·mono·consolas 중 한 이름을 포함한 글꼴이어야 한다.
2. 후보와 수직으로 겹치는 높이가 두 줄 중 작은 높이의 60% 이상인 모든 줄을 모은다. 공백 줄도 포함한다. 원문 문자가 있는 0° 비캡션 줄만 두 개 이상으로 구성돼야 한다.
3. 그중 어느 줄에서 같은 검사를 해도 겹치는 줄 ID의 집합이 같아야 한다. 높이가 조금씩 달라 이웃 행까지 걸치거나 일부 조각만 포함하면 거짓으로 본다.
4. 모든 문자를 왼쪽, 위쪽, ID 순으로 정렬한다. _identifier_sequence가 전체 문자열의 순서를 확인하지 못하면 보류한다.
5. _identifier_spacing으로 연속 공백의 폭, 양쪽 맞춤과 이웃 단어의 경계까지 확인한 경우에만 모은 줄을 반환한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| identifier-row | 양끝의 단어, 두 공백 사이의 분리된 여러 식별자, 공백 줄과 기호 | 같은 행의 모든 줄만 반환 | 순서를 뒤섞어도 같은 줄 집합을 선택하는지 확인한다. |
| identifier-neighbor | 세로 위치가 어긋난 추가 줄, 낮은 겹침, 회전·캡션·불연속 문자 | 빈 결과 | 60%와 양방향 겹침 및 배열 순서를 대조한다. |
| identifier-spacing | 한 곳만 25% 초과, 양쪽 맞춤이 있는 행과 글꼴·거리 차이 | 일반 어절의 같은 간격 세 곳 이상에서만 확장 허용 | 25%와 80%, 0.25포인트 경계와 양옆, 일반 어절 수를 바꿔 비교한다. |
