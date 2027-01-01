# spec_parser.structure.compose._nvm_notice_marks 설계

상위 문서는 [../design.md](../design.md)이다.

## 요약

- 종류는 일반 함수이다.
- 이름은 `spec_parser.structure.compose._nvm_notice_marks`이고 구현 위치는 [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)이다.
- 공지면의 링크 두 곳과 소제목 네 곳을 밑줄의 네 변과 원문 순서로 판별한다.
- 수신 객체 없이 동기적으로 호출한다. 중간 값을 산출하지 않는다.

## 범위·전제·실행 환경

Python 3.12 가상환경에서 [../design.md](../design.md)의 경계를 따른다.

## 참조 계약

- [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md)에서 한 줄의 원문과 표시 및 위치 계약을 따른다.
- [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md)에서 쪽 크기·번호와 실패 상태 계약을 따른다.
- [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md)에서 문자별 글꼴·좌표·방향과 원문 ID 계약을 따른다.
- [../14-_source_sequence/design.md](../14-_source_sequence/design.md)에서 같은 쪽의 끊김 없는 원문 순번 계약을 따른다.
- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)에서 네 변의 위치 계약을 따른다.
- [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md)에서 획의 방향과 상자 계약을 따른다.

## 사용 조건과 보장

호출자가 NVM Command 1.0 전 범위에서 쪽·표·그림·절·표제 충돌 여부를 먼저 가린다. 원문 순번 및 배정을 검사한 밑줄만 한 번에 돌려준다. 계약을 지킨 입력의 판정 근거가 부족하면 보류한다. 입력 계약 위반 등에 따른 예기치 않은 오류는 전파한다.

## 호출 정의

```python
def _nvm_notice_marks(page: LayoutPage, marks: tuple[tuple[Box, tuple[Edge, ...]], ...], excluded_ids: set[str]) -> tuple[tuple[Box, set[str]], ...]:
    ...
```

암묵적으로 전달하는 인자와 가변 인자는 없다.

## 매개변수

### 필수 매개변수

| 이름 | 타입 | 전달 방식 | 의미·제약 |
| --- | --- | --- | --- |
| `page` | `LayoutPage` | 위치 또는 이름 | 판별할 쪽과 글자·획 |
| `marks` | `tuple[tuple[Box, tuple[Edge, ...]], ...]` | 위치 또는 이름 | 각 도형 영역과 실제로 분리된 원문 획 |
| `excluded_ids` | `set[str]` | 위치 또는 이름 | 본문에서 제외한 문자 ID |

## 반환값

반환 타입은 `tuple[tuple[Box, set[str]], ...]`이다. 모두 확인한 경우에만 위에서 아래로 각 밑줄의 상자와 해당 문자 ID 집합을 반환한다. 그 밖에는 빈 튜플이다.

## 상태·외부 변화

입력과 문자·표시·위치·근거를 수정하지 않는다. 외부 자료를 열지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md) | 한 줄의 원문과 표시 및 위치 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md) | 쪽 크기·번호와 실패 상태 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md) | 문자별 글꼴·좌표·방향과 원문 ID | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../14-_source_sequence/design.md](../14-_source_sequence/design.md) | 같은 쪽의 끊김 없는 원문 순번 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md) | 네 변의 위치 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md) | 획의 방향과 상자 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |

## 상세 동작

1. 도형이 여섯 개여야 한다. 위에서 아래로 `http://nvmexpress.org`, `https://nvmexpress.org/changes-in-nvme-revision-2-0`, `LEGAL NOTICE:`, `NOTICE TO USERS WHO ARE NVM EXPRESS, INC. MEMBERS`, `NOTICE TO NON-MEMBERS OF NVM EXPRESS, INC.`, `LEGAL DISCLAIMER`에 해당한다. 이 문자열은 원문 대조에만 쓴다.
2. 각 상자는 위아래 수평선과 좌우 수직선으로 닫힌 네 변이어야 하며 두께는 링크 0.72, 제목 1.08포인트다. 위쪽과 겹치며 가로 중앙이 상자 안에 드는 모든 문자가 오직 한 줄에 있어야 한다. 회전이 없고 제외 문자가 없는 줄에서 표시와 원문이 해당 문자열과 일치해야 한다. ID는 해당 쪽에서 끊기지 않아야 한다.
3. 문자마다 0도·단위 선형 성분·10.02포인트를 확인한다. 링크는 ArialMT, 제목은 Arial-BoldMT다. 문자 아래에서 상자 아래를 뺀 차이는 각각 0.304와 −0.056포인트다. 두께·크기·이 차이는 0.01포인트 오차를 허용한다. 양끝의 글자와 상자 경계는 각 0.15포인트 이내, 이웃 글자의 가로 간격 절댓값은 0.52포인트 이내다. 길이 경계에 10⁻⁹포인트를 더 허용한다.
4. 각 밑줄의 문자 ID는 겹치지 않는다. 하나라도 근거가 부족하면 전체를 보류한다. 성공 시 해당 문자 ID 집합과 위치를 쌍으로 보존한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| 01 여섯 밑줄 | 공지 원문과 링크·소제목에 밀착한 여섯 사각형 | 위치와 글자 ID 여섯 쌍 | 원문 대조 및 순서를 바꾼 입력의 결과를 비교한다. |
| 02 보류 | 위치·수량·변 방향·대상 글자·회전·소속·순번·서식 중 한 가지의 손상 | 빈 튜플 | 제약별 반례와 변경 전후 입력을 확인한다. |
