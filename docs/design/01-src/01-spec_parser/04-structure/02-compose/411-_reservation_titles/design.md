# spec_parser.structure.compose._reservation_titles 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose._reservation_titles`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: 예약별 명령 처리 표의 다섯 머리글이 인쇄한 순서와 일치하는지 대조한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출. 제너레이터가 아니다.

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md#범위전제실행-환경)의 Python 3.12 가상환경과 도구 버전을 적용한다.

## 사용 조건과 보장

- 사용 전 조건: 글자를 원문 순서대로 모아 각 칸의 문자열을 준비했다.
- 정상 완료 시 보장: 지정한 모든 조건을 만족할 때에만 참이다.
- 실패 시 보장: 근거가 모자라거나 충돌하면 거짓이다. 예기치 않은 내부 예외는 호출자에게 전달한다.
- 호출자 책임: 실제 머리글의 셀 병합 범위와 방향은 따로 검사한다.

## 호출 정의

```python
def _reservation_titles(titles: tuple[str, ...]) -> bool:
    ...
```

모듈 함수이므로 암묵적인 수신 객체가 없다. 모든 인자는 선언 순서를 따르며 생략할 수 없다.

## 매개변수

### 필수 매개변수

- `titles`
  - 타입: `tuple[str, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 왼쪽부터 첫 행 각 칸의 전체 문구

## 반환값

- 정확한 타입: `bool`
- 지정한 모든 조건을 만족할 때에만 참이다.
- 근거가 모자라거나 충돌하면 거짓이다.

## 상태·외부 변화

입력과 그 내부 자료를 변경하지 않는다. 파일이나 네트워크에 접근하지 않는다.

## 상세 동작

1. 각 칸의 연속 공백을 한 칸으로 정리하고 양끝 공백을 제외한다. 대소문자와 단어 순서는 유지한다.
2. NVMe Command 다음에 Write Exclusive Reservation과 Exclusive Access Reservation이 따른다. 나머지 두 칸은 Write Exclusive와 Exclusive Access 순서로 각 이름 뒤에 Registrants Only or, 같은 이름 및 All Registrants Reservation이 이어져야 한다. 정확히 다섯 칸인 경우만 일치한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| reservation-titles | 수평 머리글 다섯 개 | 같은 순서의 원문에 참 | 한 줄 또는 줄바꿈한 제목을 공백·순서·문자 변경 사례와 비교한다. |
