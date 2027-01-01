# spec_parser.structure.nvm_boundaries.column_headers 설계

상위 문서는 [../design.md](../design.md)이다.

## 요약

- 종류는 일반 함수이다.
- 이름은 `spec_parser.structure.nvm_boundaries.column_headers`이고 구현 위치는 [../../../../../../../src/spec_parser/structure/nvm_boundaries.py](../../../../../../../src/spec_parser/structure/nvm_boundaries.py)이다.
- 한 쪽에서 완결된 목록과 예약 표의 열 이름에서 뒤따르는 분류 행을 구분한다.
- 수신 객체 없이 동기적으로 호출한다. 중간 값을 산출하지 않는다.

## 범위·전제·실행 환경

Python 3.12 가상환경에서 [../design.md](../design.md)의 경계를 따른다.

## 참조 계약

- [../../../01-types/19-textcontent/design.md](../../../01-types/19-textcontent/design.md)에서 원래 표제 표시 계약을 따른다.
- [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md)에서 한 줄의 원문과 표시 및 위치 계약을 따른다.
- [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md)에서 쪽 크기·번호와 실패 상태 계약을 따른다.
- [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md)에서 문자별 글꼴·좌표·방향과 원문 ID 계약을 따른다.
- [../../../01-types/17-excluded/design.md](../../../01-types/17-excluded/design.md)에서 쪽에서 제외한 원래 영역 계약을 따른다.
- [../../../01-types/25-element/design.md](../../../01-types/25-element/design.md)에서 원래 표의 요소와 소속 및 참조 계약을 따른다.
- [../../../01-types/22-tablecontent/design.md](../../../01-types/22-tablecontent/design.md)에서 표의 열과 머리글 계약을 따른다.
- [../../../01-types/21-cell/design.md](../../../01-types/21-cell/design.md)에서 칸의 표시·대응과 안표 번호 계약을 따른다.
- [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md)에서 원문 시각 영역과 글자 번호 계약을 따른다.
- [../09-_title_source/design.md](../09-_title_source/design.md)에서 한 줄 표제와 첫 머리칸 원문 대응 계약을 따른다.

## 사용 조건과 보장

호출자는 NVM Command 전체 범위에서 원래 표와 표제를 확정하고 첫 행부터 두 행 이상을 머리로 추정했다. 계약을 지킨 입력의 판정 근거가 부족하면 보류한다. 입력 계약 위반 등에 따른 예기치 않은 오류는 전파한다.

## 호출 정의

```python
def column_headers(item: Element, page: LayoutPage, version: str) -> tuple[int, ...] | None:
    ...
```

암묵적으로 전달하는 인자와 가변 인자는 없다.

## 매개변수

### 필수 매개변수

| 이름 | 타입 | 전달 방식 | 의미·제약 |
| --- | --- | --- | --- |
| `item` | `Element` | 위치 또는 이름 | 현재 쪽의 머리글을 추정한 바깥 표 |
| `page` | `LayoutPage` | 위치 또는 이름 | 원본 줄과 표 배치 |
| `version` | `str` | 위치 또는 이름 | 판본 1.1, 1.2 또는 1.3 |

## 반환값

반환 타입은 `tuple[int, ...] | None`이다. 2열 목록은 `(0,)`, 9열 예약 표는 `(0, 1)`이고 확인하지 못한 위치는 None이다.

## 상태·외부 변화

입력과 문자·표시·위치·근거를 수정하지 않는다. 외부 자료를 열지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/19-textcontent/design.md](../../../01-types/19-textcontent/design.md) | 원래 표제 표시 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md) | 한 줄의 원문과 표시 및 위치 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md) | 쪽 크기·번호와 실패 상태 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md) | 문자별 글꼴·좌표·방향과 원문 ID | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/17-excluded/design.md](../../../01-types/17-excluded/design.md) | 쪽에서 제외한 원래 영역 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/25-element/design.md](../../../01-types/25-element/design.md) | 원래 표의 요소와 소속 및 참조 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/22-tablecontent/design.md](../../../01-types/22-tablecontent/design.md) | 표의 열과 머리글 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/21-cell/design.md](../../../01-types/21-cell/design.md) | 칸의 표시·대응과 안표 번호 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md) | 원문 시각 영역과 글자 번호 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../09-_title_source/design.md](../09-_title_source/design.md) | 한 줄 표제와 첫 머리칸 원문 대응 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |

## 상세 동작

1. 전체 범위의 정상 쪽에서 확정된 절의 대상 표를 받는다. 제목과 격자로 두 조각인 표 중 1.1의 77·104·113·155쪽, 1.2의 78·105·156쪽, 1.3의 78·80·108·173쪽만 대조한다. 병합했거나 다른 요소와 연결된 표와 113~114쪽 또는 116~117쪽의 두 쪽 목록은 대상에 넣지 않는다.
2. 열이 둘이면 Bytes와 Description 바로 아래의 Header, 아홉 열이면 명령과 예약 네 묶음 및 세로로 쓴 등록 구분 아래의 Read Command Group이 전체 폭 한 칸이다. 추정 머리의 마지막 줄이다. 제목이 한 번만 나오고 첫 머리칸까지 문자가 이어져야 한다.
3. 표제와 원래 조각 목록 및 변경 전 표 내용의 자료형 필드를 차례로 배열에 넣는다. 키를 정렬하고 구분자 주변에 공백을 넣지 않으며 유니코드 이스케이프 없이 유한수만 허용한 JSON의 UTF-8 바이트 지문을 쪽별 SHA-256과 대조한다. 표제와 위치, 열 이름과 줄·열 묶음, 안표 참조와 칸의 글자 및 표시 대응을 포함한다. 각 칸의 문자 ID와 쪽 전체의 ID 중복 및 제외 조각과의 충돌이 없어야 한다. 칸의 원문을 쪽의 실제 글자 순서로 다시 읽는다.
4. 열 이름을 나타내는 행 번호만 반환한다. 첫 분류명과 그 뒤의 목록·쓰기 분류명 및 본문은 그 자리에 남긴다. 다른 쪽에서 같은 말이나 같은 폭의 굵은 칸이 나와도 순서와 위치가 다르면 보류한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| 01 실제 원표 | 세 판의 목록 8개와 예약 표 3개 | 각 한 행 또는 두 행 | 11곳의 표시·칸·제목·내용 불변과 검토 후보의 머리행만 변경됐는지 확인한다. |
| 02 구분이 불명확한 위치 | 다른 쪽, 첫 분류가 없는 표, 표제·겹침·문자·매핑이 다른 표 | None | 머리·뒤쪽 구분 줄과 안표 번호를 바꾼다. 초기 여섯 판 및 다음 쪽에 이어진 목록은 기존대로 처리한다. |
