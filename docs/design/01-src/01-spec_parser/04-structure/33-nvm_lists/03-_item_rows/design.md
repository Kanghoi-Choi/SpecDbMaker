# spec_parser.structure.nvm_lists._item_rows 설계

상위 문서는 [../design.md](../design.md)이다.

## 요약

- 종류는 일반 함수이다.
- 이름은 `spec_parser.structure.nvm_lists._item_rows`이고 구현 위치는 [../../../../../../../src/spec_parser/structure/nvm_lists.py](../../../../../../../src/spec_parser/structure/nvm_lists.py)이다.
- 원문 구간의 모든 글자를 번호순으로 모으고 주변의 다른 인쇄와 겹치지 않는지 확인한다.
- 수신 객체 없이 동기적으로 호출한다. 중간 값을 산출하지 않는다.

## 범위·전제·실행 환경

Python 3.12 가상환경에서 [../design.md](../design.md)의 경계를 따른다.

## 참조 계약

- [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md)에서 한 페이지의 배치 분석 결과 계약을 따른다.
- [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md)에서 배치 분석의 줄 계약을 따른다.
- [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md)에서 원래 글자의 위치·서체·회전과 원문 ID 계약을 따른다.
- [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md)에서 출력과 연결하는 원문 조각 계약을 따른다.
- [../../../01-types/17-excluded/design.md](../../../01-types/17-excluded/design.md)에서 쪽의 머리글 등 본문에서 제외한 원문과 위치 계약을 따른다.
- [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md)에서 선·도형의 선 조각 계약을 따른다.
- [../../../01-types/07-imagebox/design.md](../../../01-types/07-imagebox/design.md)에서 픽셀을 담지 않는 이미지 위치 계약을 따른다.
- [../../../01-types/08-tablecandidate/design.md](../../../01-types/08-tablecandidate/design.md)에서 해석 전의 표·셀 후보 계약을 따른다.
- [../01-_item_line/design.md](../01-_item_line/design.md)에서 원래 줄의 글자와 표시 및 대응 계약을 따른다.
- [../02-_item_imprint/design.md](../02-_item_imprint/design.md)에서 판별 원문의 인쇄 지문 계약을 따른다.

## 사용 조건과 보장

호출자는 실제 판에서 읽은 유효한 문자 순번의 닫힌 구간과 지문을 전달한다. 계약을 지킨 입력의 판정 근거가 부족하면 보류한다. 입력 계약 위반 등에 따른 예기치 않은 오류는 전파한다.

## 호출 정의

```python
def _item_rows(page: LayoutPage, first: int, last: int, expected: str) -> tuple[Line, ...]:
    ...
```

암묵적으로 전달하는 인자와 가변 인자는 없다.

## 매개변수

### 필수 매개변수

| 이름 | 타입 | 전달 방식 | 의미·제약 |
| --- | --- | --- | --- |
| `page` | `LayoutPage` | 위치 또는 이름 | 원래 한 쪽의 배치 |
| `first` | `int` | 위치 또는 이름 | 같은 쪽의 원문 첫 글자 번호 |
| `last` | `int` | 위치 또는 이름 | 같은 쪽의 마지막 원문 글자 번호 |
| `expected` | `str` | 위치 또는 이름 | 해당 판과 구간의 원본 인쇄 지문 |

## 반환값

반환 타입은 `tuple[Line, ...]`이다. 구간 전체가 원래 줄 및 문자에 대응하면 원문 번호순 원래 줄을 돌려준다. 그 외에는 빈 튜플이다.

## 상태·외부 변화

입력과 문자·표시·위치·근거를 수정하지 않는다. 외부 자료를 열지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md) | 한 페이지의 배치 분석 결과 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md) | 배치 분석의 줄 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md) | 원래 글자의 위치·서체·회전과 원문 ID | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md) | 출력과 연결하는 원문 조각 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/17-excluded/design.md](../../../01-types/17-excluded/design.md) | 쪽의 머리글 등 본문에서 제외한 원문과 위치 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md) | 선·도형의 선 조각 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/07-imagebox/design.md](../../../01-types/07-imagebox/design.md) | 픽셀을 담지 않는 이미지 위치 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/08-tablecandidate/design.md](../../../01-types/08-tablecandidate/design.md) | 해석 전의 표·셀 후보 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../01-_item_line/design.md](../01-_item_line/design.md) | 원래 줄의 글자와 표시 및 대응 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../02-_item_imprint/design.md](../02-_item_imprint/design.md) | 판별 원문의 인쇄 지문 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |

## 상세 동작

1. 닫힌 구간의 실제 글자 ID 집합과 한 글자라도 겹치는 줄을 사용한다. 원문 조각에는 해당 ID가 있고 실물에 없거나 그 반대인 줄도 검사한다. 같은 구간에 다른 줄이 섞일 수 없다. 각 줄과 조각의 직접 대응을 대조한 뒤 첫 글자 번호순으로 정렬한다.
2. 전체 ID가 해당 쪽의 원래 순번을 빠짐없이 한 번씩 써야 한다. 같은 ID의 줄이 여럿이거나 지정 인쇄 지문과 맞지 않으면 보류한다. 글머리표 한 글자가 본문 줄보다 약간 아래에 있는 경우에도 원문 번호와 인쇄 위치를 모두 확인한다.
3. 전체 외곽에 다른 줄·표 후보·이미지·선분 또는 본문에서 제외된 조각의 외곽이 닿으면 보류한다. 제외한 조각에 같은 글자 번호가 있으면 위치와 무관하게 보류한다. 줄의 사각형과 실제 인쇄된 글자들을 별도로 대조한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| 01 원문 순서 | 기호가 설명보다 늦은 줄로 추출된 1.0a의 온전한 인쇄 구간 | 기호부터 시작하는 인쇄 줄 | 실제 번호와 바깥 글자를 대조한다. |
| 02 장애물 | 중복 원문·경계 침범·다른 선과 표·그림·누락·번호 손상 | 빈 튜플 | 구간 양 끝과 각 줄의 안팎에 별개 요소를 두고 제외한 조각의 외곽과 원문 번호도 각각 바꾼다. |
