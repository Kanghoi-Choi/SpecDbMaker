# _distinct_algorithms 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose._distinct_algorithms`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: 표제와 첫 필드가 서로 다른 알고리즘을 나타내는 구조 표를 구분한다.
- 호출 형태: 모듈 내부 일반 함수
- 실행 형태: 동기 일반 호출

## 범위·전제·실행 환경

[../design.md](../design.md)의 Python 3.12 가상환경을 사용한다.

## 참조 계약

- [../../../01-types/22-tablecontent/design.md](../../../01-types/22-tablecontent/design.md)의 행·열과 셀 계약을 따른다.
- [../../../01-types/21-cell/design.md](../../../01-types/21-cell/design.md)의 셀 위치와 판독값·중첩 여부 계약을 따른다.

## 사용 조건과 보장

- 사용 전 조건: 두 표 모두 같은 열 배치·반복 머리행이 있고 앞쪽 데이터 끝과 뒤쪽 데이터 시작이 닫혀 있다.
- 정상 완료 시 보장: 표제가 각각 구조명과 일치하고 알고리즘 코드와 이름이 서로 다를 때에만 참이다.
- 실패 시 보장: 입력을 수정하지 않는다. 계약 위반 등 예기치 않은 예외는 호출자에게 전달한다.
- 호출자 책임: 참인 경우 표를 별개로 유지하고 두 표의 연속성 확인만 생략한다.

## 호출 정의

```python
def _distinct_algorithms(
    left: TableContent, right: TableContent, left_title: str | None, right_title: str | None,
) -> bool:
    ...
```

## 매개변수

### 필수 매개변수

- `left`
  - 타입: `TableContent`
  - 전달 방식: 위치 또는 이름
  - 의미: 앞쪽 표
  - 제약: 확정한 표 내용이다.
- `right`
  - 타입: `TableContent`
  - 전달 방식: 위치 또는 이름
  - 의미: 뒤쪽 표
  - 제약: 앞 표와 같은 절에서 이어진 후보 표다.
- `left_title`
  - 타입: `str | None`
  - 전달 방식: 위치 또는 이름
  - 의미: 앞 표의 정규화한 표제
  - 제약: 없으면 None이다.
- `right_title`
  - 타입: `str | None`
  - 전달 방식: 위치 또는 이름
  - 의미: 뒤 표의 정규화한 표제
  - 제약: 없으면 None이다.

## 반환값

독립된 구조 표인지 나타내는 `bool`이다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/22-tablecontent/design.md](../../../01-types/22-tablecontent/design.md) | 행·열과 셀 | 계약·선언 | 구현 착수 전 |
| [../../../01-types/21-cell/design.md](../../../01-types/21-cell/design.md) | 셀 위치와 판독값·중첩 여부 | 계약·선언 | 구현 착수 전 |

## 상세 동작

1. 서로 다른 두 표제가 있어야 한다. 각각 영문자로 시작하고 영문·숫자·밑줄로 이어지는 이름 뒤에 한 칸과 structure가 있어야 한다.
2. 양쪽 모두 네 열·세 행 이상이다. 첫 두 행의 여덟 칸 전체가 단일 행·열을 차지하고 중첩 없이 값이 있어야 한다.
3. 칸 공백을 정리한 뒤 Offset, Field, Size (bytes), Value 네 열과 데이터 첫 행의 0, AlgType, 1을 확인한다. 마지막 값은 0x와 한두 자리 16진수, 등호와 표제의 이름이어야 한다. 등호 양옆 공백은 허용한다.
4. 16진수를 정수로 읽어 서로 다른지 확인한다. 앞자리 0이나 대소문자만 다른 코드는 같은 코드로 유지한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| alg-distinct | 두 쪽의 닫힌 구조 표와 첫 데이터 행의 서로 다른 구조 이름 및 종류 번호 | 두 표를 분리하여 유지한다. | SPDM 49~50쪽의 AEAD와 ReqBaseAsymAlg 표를 대조한다. |
| alg-ambiguous | 같은 번호·제목 불일치·빈 칸·판독 실패·다른 머리행 | 별개로 단정하지 않는다. | 한 조건씩 변경하여 기존 지적과 표 병합 결과를 비교한다. |
