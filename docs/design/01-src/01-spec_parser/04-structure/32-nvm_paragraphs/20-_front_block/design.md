# spec_parser.structure.nvm_paragraphs._front_block 설계

상위 문서는 [../design.md](../design.md)이다.

## 요약

- 종류는 일반 함수이다.
- 이름은 `spec_parser.structure.nvm_paragraphs._front_block`이고 구현 위치는 [../../../../../../../src/spec_parser/structure/nvm_paragraphs.py](../../../../../../../src/spec_parser/structure/nvm_paragraphs.py)이다.
- 보조 문단의 모든 줄과 원문 조각·출력 글자의 직접 대응을 확인한다.
- 수신 객체 없이 동기적으로 호출한다. 중간 값을 산출하지 않는다.

## 범위·전제·실행 환경

Python 3.12 가상환경에서 [../design.md](../design.md)의 경계를 따른다.

## 참조 계약

- [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md)에서 한 페이지의 배치 분석 결과 계약을 따른다.
- [../../../01-types/25-element/design.md](../../../01-types/25-element/design.md)에서 파싱한 문단·그림·표 등 요소 계약을 따른다.
- [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md)에서 배치 분석의 줄 계약을 따른다.
- [../../../01-types/19-textcontent/design.md](../../../01-types/19-textcontent/design.md)에서 출력 텍스트 계약을 따른다.
- [../../../01-types/18-textmap/design.md](../../../01-types/18-textmap/design.md)에서 출력 문자와 원문의 대응 계약을 따른다.
- [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md)에서 출력과 연결하는 원문 조각 계약을 따른다.
- [../19-_front_line/design.md](../19-_front_line/design.md)에서 앞부분에 인쇄된 한 줄의 글자와 계보 계약을 따른다.

## 사용 조건과 보장

한쪽에 인쇄된 앞부분의 문단을 전달한다. 계약을 지킨 입력의 판정 근거가 부족하면 보류한다. 입력 계약 위반 등에 따른 예기치 않은 오류는 전파한다.

## 호출 정의

```python
def _front_block(version: str, page: LayoutPage, item: Element, lines: tuple[Line, ...]) -> bool:
    ...
```

암묵적으로 전달하는 인자와 가변 인자는 없다.

## 매개변수

### 필수 매개변수

| 이름 | 타입 | 전달 방식 | 의미·제약 |
| --- | --- | --- | --- |
| `version` | `str` | 위치 또는 이름 | 원본 NVM Command 판본 |
| `page` | `LayoutPage` | 위치 또는 이름 | 원래 문단이 있는 쪽 |
| `item` | `Element` | 위치 또는 이름 | 해당 쪽의 독립된 보조 문단 |
| `lines` | `tuple[Line, ...]` | 위치 또는 이름 | 한 문단의 인쇄 순서대로 놓인 원문 줄 |

## 반환값

반환 타입은 `bool`이다. 앞부분에 속한 확정된 단일 문단의 표시가 원문과 일치하면 참이다.

## 상태·외부 변화

입력과 문자·표시·위치·근거를 수정하지 않는다. 외부 자료를 열지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md) | 한 페이지의 배치 분석 결과 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/25-element/design.md](../../../01-types/25-element/design.md) | 파싱한 문단·그림·표 등 요소 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md) | 배치 분석의 줄 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/19-textcontent/design.md](../../../01-types/19-textcontent/design.md) | 출력 텍스트 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/18-textmap/design.md](../../../01-types/18-textmap/design.md) | 출력 문자와 원문의 대응 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md) | 출력과 연결하는 원문 조각 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../19-_front_line/design.md](../19-_front_line/design.md) | 앞부분에 인쇄된 한 줄의 글자와 계보 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |

## 상세 동작

1. 절 번호가 없는 앞부분 보조 문단이다. 미확정·병합·캡션·목록은 제외한다. 한 쪽의 원문을 조립한 문자와 표시·내용이 같고 지정한 순서 및 줄 수가 일치한다. 오른쪽 543포인트 안에 인쇄되어야 한다. 표지의 연락처는 198.4, 2쪽 단체 주소의 모든 줄은 360.1, 그 밖의 줄은 72에서 0.15포인트 이내에 시작한다.
2. 연속된 원문 번호·줄 사이의 간격을 확인한다. 1.3의 3쪽 NOTICE: 뒤의 두 줄은 각각 윗변 차이가 19.20과 12.48포인트로 0.05포인트 이내다. 그 밖에 1.0a~1.0e는 13.1~14.4포인트, 1.1~1.3은 11.1~12.2포인트다.
3. 앞의 원문 조각은 줄과 일치하고 뒤에 추가된 근거는 동일 쪽에서 글자와 원문이 비어 있는 증거 조각에 한한다. 삽입된 공백이나 한 글자라도 다른 줄을 가리킨 표시 대응을 허용하지 않는다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| 01 판본 대조 | 표지와 규격 소개·우편 주소·다음 쪽의 굵은 제목 및 설명 | 참 | 원문 맞춤·실제 공백과 추가 근거를 비교한다. |
| 02 다른 소속 | 판독 보류·병합·절·다른 쪽·중복 또는 삽입 | 거짓 | 각 줄, 원문 순서와 출력 매핑·번호를 바꾼다. |
