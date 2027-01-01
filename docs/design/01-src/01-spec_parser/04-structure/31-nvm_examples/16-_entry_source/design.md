# spec_parser.structure.nvm_examples._entry_source 설계

상위 문서는 [../design.md](../design.md)이다.

## 요약

- 종류는 일반 함수이다.
- 이름은 `spec_parser.structure.nvm_examples._entry_source`이고 구현 위치는 [../../../../../../../src/spec_parser/structure/nvm_examples.py](../../../../../../../src/spec_parser/structure/nvm_examples.py)이다.
- 두 쪽으로 갈린 55:40 안표의 머리 또는 본문에서 모든 칸의 조각과 원문을 대조한다.
- 수신 객체 없이 동기적으로 호출한다. 중간 값을 산출하지 않는다.

## 범위·전제·실행 환경

Python 3.12 가상환경에서 [../design.md](../design.md)의 경계를 따른다.

## 참조 계약

- [../../../01-types/25-element/design.md](../../../01-types/25-element/design.md)에서 파싱한 문단·그림·표 등 요소 계약을 따른다.
- [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md)에서 한 페이지의 배치 분석 결과 계약을 따른다.
- [../../../01-types/22-tablecontent/design.md](../../../01-types/22-tablecontent/design.md)에서 표의 의미 구조 계약을 따른다.
- [../../../01-types/21-cell/design.md](../../../01-types/21-cell/design.md)에서 병합·중첩을 표현하는 표 셀 계약을 따른다.
- [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md)에서 출력과 연결하는 원문 조각 계약을 따른다.
- [../../../01-types/18-textmap/design.md](../../../01-types/18-textmap/design.md)에서 출력 문자와 원문의 대응 계약을 따른다.
- [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md)에서 PDF에서 직접 추출한 문자 계약을 따른다.
- [../02-_entry_words/design.md](../02-_entry_words/design.md)에서 시작·길이 및 각 칸의 예상 문자와 작은 표의 머리·생략 행을 정 계약을 따른다.
- [../13-_grid_letters/design.md](../13-_grid_letters/design.md)에서 표제 다음의 첫 글자부터 격자 끝 공백까지 중복·누락 없이 이어지는 원문을 고른다. 계약을 따른다.

## 사용 조건과 보장

1.1의 55:40 안쪽에 세 열로 인식된 표와 해당 쪽을 넘긴다. 이 함수에서 병합하지 않는다. 계약을 지킨 입력의 판정 근거가 부족하면 보류한다. 입력 계약 위반 등에 따른 예기치 않은 오류는 전파한다.

## 호출 정의

```python
def _entry_source(item: Element, page: LayoutPage, head: bool) -> bool:
    ...
```

암묵적으로 전달하는 인자와 가변 인자는 없다.

## 매개변수

### 필수 매개변수

| 이름 | 타입 | 전달 방식 | 의미·제약 |
| --- | --- | --- | --- |
| `item` | `Element` | 위치 또는 이름 | 확인할 표의 조립 결과 |
| `page` | `LayoutPage` | 위치 또는 이름 | 원래 표가 있는 물리 쪽 |
| `head` | `bool` | 위치 또는 이름 | 117쪽의 첫 머리 세 칸을 확인하면 참, 118쪽의 본문이면 거짓 |

## 반환값

반환 타입은 `bool`이다. 위쪽 제목 세 칸 또는 아래 세 행 값과 글자·매핑이 모두 일치할 때 참이다.

## 상태·외부 변화

입력과 문자·표시·위치·근거를 수정하지 않는다. 외부 자료를 열지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/25-element/design.md](../../../01-types/25-element/design.md) | 파싱한 문단·그림·표 등 요소 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md) | 한 페이지의 배치 분석 결과 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/22-tablecontent/design.md](../../../01-types/22-tablecontent/design.md) | 표의 의미 구조 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/21-cell/design.md](../../../01-types/21-cell/design.md) | 병합·중첩을 표현하는 표 셀 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md) | 출력과 연결하는 원문 조각 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/18-textmap/design.md](../../../01-types/18-textmap/design.md) | 출력 문자와 원문의 대응 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md) | PDF에서 직접 추출한 문자 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../02-_entry_words/design.md](../02-_entry_words/design.md) | 시작·길이 및 각 칸의 예상 문자와 작은 표의 머리·생략 행을 정 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../13-_grid_letters/design.md](../13-_grid_letters/design.md) | 표제 다음의 첫 글자부터 격자 끝 공백까지 중복·누락 없이 이어지는 원문을 고른다. | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |

## 상세 동작

1. 독립된 대상 절 안의 표이며 관련 요소·기존 병합·안표·표제·매핑·미확정이 없다. 한 쪽에 빈 격자 근거 한 조각뿐이다. 앞은 117쪽의 머리 한 행이고 뒤는 118쪽의 본문 세 행에 머리가 없다. 격자 범위는 앞뒤 각각 1×3과 3×3이다.
2. 원래 55:40 값의 세 열을 대조한다. 앞은 Bytes·Description·Value이고 뒤는 07:00과 1,000, 11:08과 10, 생략 부호 세 개를 포함한다. 마지막 공백 하나가 첫 생략 칸의 두 번째 공백으로 인쇄된다. 해당 문자 위치만 마지막으로 돌려 원래 인쇄 순서를 확인한다.
3. 칸마다 병합 없이 정방향 원문 조각이 있고, 표시와 직접 매핑이 매 원문 글자와 일치해야 한다. 격자 전체의 원문 ID와 문자 수가 같고 빠지거나 중복된 ID가 없어야 한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| 01 분할된 값 | 앞 24자와 뒤 본문·생략 구분 | 참 | 끝 공백이 마지막 번호이고 실제로 어떤 칸에 속하는지 대조한다. |
| 02 다른 값 | 다른 시작·길이·글자의 위치·연결 경로 | 거짓 | 표의 원문 ID·매핑·직접 글자·구성 칸을 개별 변경한다. |
