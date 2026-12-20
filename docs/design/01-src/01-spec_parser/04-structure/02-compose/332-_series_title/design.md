# spec_parser.structure.compose._series_title 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose._series_title`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: 번호 표제와 가까운 공유 도형에서 마지막 인용의 두 표시만으로도 표제 직전의 본문인지 확인한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출. 제너레이터가 아니다.

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md#범위전제실행-환경)의 Python 3.12 가상환경과 도구 버전을 적용한다.

## 참조 계약

- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)의 `Box` 가시 페이지 위치의 네 좌표
- [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md)의 `Edge` 선·도형의 선 조각
- [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md)의 `Line` 배치 분석의 줄
- [../323-_marks_before_title/design.md](../323-_marks_before_title/design.md)의 마지막 인용의 두 외곽과 직전 줄·다음 번호 표제 사이의 문자를 대조한다.

## 사용 조건과 보장

- 사용 전 조건: 공유 도형의 전체 획과 모든 표시를 대조한 뒤 전달한다.
- 정상 완료 시 보장: 표제 직전의 마지막 반복 인용이 한 줄 안에서 모두 확인되어야 참이다.
- 실패 시 보장: 근거가 하나라도 맞지 않으면 거짓이다. 예상하지 않은 내부 예외는 전달한다.
- 호출자 책임: 입력 계약을 지키고 결과와 입력의 내부 자료를 불변으로 취급한다.

## 호출 정의

```python
def _series_title(
    marks: tuple[tuple[Box, set[str]], ...], edges: tuple[Edge, ...], lines: tuple[Line, ...],
    title: tuple[Line, ...], excluded: set[str],
) -> bool:
    ...
```

암묵적인 수신 객체와 기본값·가변 인자가 없다. 모든 인자는 위치 또는 이름으로 제공한다.

## 매개변수

### 필수 매개변수

- `marks`
  - 타입: `tuple[tuple[Box, set[str]], ...]`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 연달아 확인한 표시와 원문 문자 ID 순서
- `edges`
  - 타입: `tuple[Edge, ...]`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 해당 도형에 속한 획 전체
- `lines`
  - 타입: `tuple[Line, ...]`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 해당 쪽의 원래 줄 순서
- `title`
  - 타입: `tuple[Line, ...]`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 가까운 번호 표제 블록
- `excluded`
  - 타입: `set[str]`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 제외 문자 ID

## 반환값

- 정확한 타입: `bool`
- 표제 직전의 마지막 반복 인용이 한 줄 안에서 모두 확인되어야 참이다.
- 근거가 하나라도 맞지 않으면 거짓이다. 예상하지 않은 내부 예외는 전달한다.

## 상태·외부 변화

입력의 내부 값까지 보존하고 지역 자료만 만든다. 파일·네트워크와 전역 상태에 영향을 주지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md) | `Box` 가시 페이지 위치의 네 좌표 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md) | `Edge` 선·도형의 선 조각 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md) | `Line` 배치 분석의 줄 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../323-_marks_before_title/design.md](../323-_marks_before_title/design.md) | 마지막 인용의 두 외곽과 직전 줄·다음 번호 표제 사이의 문자를 대조한다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../323-_marks_before_title/design.md](../323-_marks_before_title/design.md) | 호출 결과와 보류 조건 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. 표시가 4~6개면 끝의 두 외곽 안에 들어오는 선을 순서대로 추린다.
2. _marks_before_title에 해당 선과 전체 줄, 표제 및 제외 문자를 주어 확인한 두 표시가 원래 마지막 두 표시와 같아야 한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| _series_title-01 close | 실제 표제와 가까운 16·24획 묶음 | 마지막 인용이 확인되면 참 | 단독 두 외곽의 위치·순번·간격·제목 검사를 대조한다. |
