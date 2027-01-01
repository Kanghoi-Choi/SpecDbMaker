# spec_parser.structure.nvm_figures._pi_entry 설계

상위 문서는 [../design.md](../design.md)이다.

## 요약

- 종류는 일반 함수이다.
- 이름은 `spec_parser.structure.nvm_figures._pi_entry`이고 구현 위치는 [../../../../../../../src/spec_parser/structure/nvm_figures.py](../../../../../../../src/spec_parser/structure/nvm_figures.py)이다.
- 복사 쓰기 도입 한 문단이나 목록 한 항목이 원래 줄을 그대로 나타내는지 확인한다.
- 수신 객체 없이 동기적으로 호출한다. 중간 값을 산출하지 않는다.

## 범위·전제·실행 환경

Python 3.12 가상환경에서 [../design.md](../design.md)의 경계를 따른다.

## 참조 계약

- [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md)에서 한 페이지의 배치 분석 결과 계약을 따른다.
- [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md)에서 배치 분석의 줄 계약을 따른다.
- [../../../01-types/25-element/design.md](../../../01-types/25-element/design.md)에서 파싱한 문단·그림·표 등 요소 계약을 따른다.
- [../../../01-types/19-textcontent/design.md](../../../01-types/19-textcontent/design.md)에서 출력 텍스트 계약을 따른다.
- [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md)에서 출력과 연결하는 원문 조각 계약을 따른다.
- [../../../01-types/18-textmap/design.md](../../../01-types/18-textmap/design.md)에서 출력 문자와 원문의 대응 계약을 따른다.

## 사용 조건과 보장

앞쪽의 원래 인쇄 줄과 그에 대응하는 대상 문단 또는 항목 하나를 받는다. 계약을 지킨 입력의 판정 근거가 부족하면 보류한다. 입력 계약 위반 등에 따른 예기치 않은 오류는 전파한다.

## 호출 정의

```python
def _pi_entry(page: LayoutPage, item: Element, lines: tuple[Line, ...], marker: str | None) -> bool:
    ...
```

암묵적으로 전달하는 인자와 가변 인자는 없다.

## 매개변수

### 필수 매개변수

| 이름 | 타입 | 전달 방식 | 의미·제약 |
| --- | --- | --- | --- |
| `page` | `LayoutPage` | 위치 또는 이름 | 원래 한 쪽의 배치 |
| `item` | `Element` | 위치 또는 이름 | 도입 문단 또는 글머리표 한 항목 |
| `lines` | `tuple[Line, ...]` | 위치 또는 이름 | 해당 구간의 원문 글자 번호순 인쇄 줄 |
| `marker` | `str | None` | 위치 또는 이름 | 도입에는 None, 각 항목에는 인쇄된 글머리표 |

## 반환값

반환 타입은 `bool`이다. 항목의 종류와 글머리표·근거 조각 및 표시의 모든 글자가 원문 줄과 일치할 때만 참이다.

## 상태·외부 변화

입력과 문자·표시·위치·근거를 수정하지 않는다. 외부 자료를 열지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md) | 한 페이지의 배치 분석 결과 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md) | 배치 분석의 줄 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/25-element/design.md](../../../01-types/25-element/design.md) | 파싱한 문단·그림·표 등 요소 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/19-textcontent/design.md](../../../01-types/19-textcontent/design.md) | 출력 텍스트 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md) | 출력과 연결하는 원문 조각 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/18-textmap/design.md](../../../01-types/18-textmap/design.md) | 출력 문자와 원문의 대응 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |

## 상세 동작

1. 도입에는 글머리표가 없고 항목에는 • 표식이 있다. 소속과 종류가 확인된 대상 요소이고 표제·병합이 없으며 원래 줄과 각 내용 조각이 그대로 대응한다.
2. 출력의 문자는 원래 줄을 순서대로 붙인 결과다. 매핑은 문자 단위의 직접 대응이며 합성 문자가 없다. 모든 줄이 해당 쪽에서 유일하다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| 01 직접 대응 | 도입과 항목의 원문 조각과 매핑 | 참 | 도입·단행·두 줄 항목을 원래 줄에 대조한다. |
| 02 불일치 | 다른 종류·표식, 줄·문자 누락·매핑 변화 | 거짓 | 표시가 같을 때도 원본 지시가 다른 경우를 확인한다. |
