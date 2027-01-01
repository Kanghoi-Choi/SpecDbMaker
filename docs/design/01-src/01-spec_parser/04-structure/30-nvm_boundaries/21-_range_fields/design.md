# spec_parser.structure.nvm_boundaries._range_fields 설계

상위 문서는 [../design.md](../design.md)이다.

## 요약

- 종류는 일반 함수이다.
- 이름은 `spec_parser.structure.nvm_boundaries._range_fields`이고 구현 위치는 [../../../../../../../src/spec_parser/structure/nvm_boundaries.py](../../../../../../../src/spec_parser/structure/nvm_boundaries.py)이다.
- 상태 로그의 이름공간 원소 목록과 새로 정의하는 단일 LBA 범위 기술자를 구분한다.
- 수신 객체 없이 동기적으로 호출한다. 중간 값을 산출하지 않는다.

## 범위·전제·실행 환경

Python 3.12 가상환경에서 [../design.md](../design.md)의 경계를 따른다.

## 참조 계약

- [../../../01-types/22-tablecontent/design.md](../../../01-types/22-tablecontent/design.md)에서 머리행 및 표 칸의 순서 계약을 따른다.
- [../../../01-types/21-cell/design.md](../../../01-types/21-cell/design.md)에서 칸의 위치·범위·상태와 안표 계약을 따른다.

## 사용 조건과 보장

1.2판에서 원래 칸의 순서와 글자를 대조한 두 개의 표를 넘긴다. 계약을 지킨 입력의 판정 근거가 부족하면 보류한다. 입력 계약 위반 등에 따른 예기치 않은 오류는 전파한다.

## 호출 정의

```python
def _range_fields(left: TableContent, right: TableContent) -> bool:
    ...
```

암묵적으로 전달하는 인자와 가변 인자는 없다.

## 매개변수

### 필수 매개변수

| 이름 | 타입 | 전달 방식 | 의미·제약 |
| --- | --- | --- | --- |
| `left` | `TableContent` | 위치 또는 이름 | 앞 표의 칸과 머리행 |
| `right` | `TableContent` | 위치 또는 이름 | 뒤 표의 칸과 머리행 |

## 반환값

반환 타입은 `bool`이다. NLRD로 끝나는 목록과 그 안에서 인용한 단일 범위의 바이트가 각각 별도 정의이면 참이다.

## 상태·외부 변화

입력과 문자·표시·위치·근거를 수정하지 않는다. 외부 자료를 열지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/22-tablecontent/design.md](../../../01-types/22-tablecontent/design.md) | 머리행 및 표 칸의 순서 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/21-cell/design.md](../../../01-types/21-cell/design.md) | 칸의 위치·범위·상태와 안표 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |

## 상세 동작

1. 두 표의 첫 행은 `Bytes `와 `Description `이다. 앞은 11행 2열, 첫 한 행이 머리다. 분류 행을 구분하기 전의 두 행 추정도 받는다. 두 열을 합친 Header와 LBA Range Descriptor List가 행 1과 6에 있다. 나머지는 한 칸씩이다. 바이트와 제목·예약 행 끝에는 공백 하나가 있다.
2. 앞 표는 03:00, 07:04, 08, 15:09에 각각 NEID, NLRD, RATYPE의 전체 이름과 Reserved가 있다. NLRD 설명은 괄호 전체를 포함한 ` (refer to Figure 111) `이 정확히 한 번 있고 다른 그림 인용이 없다. 앞뒤의 공백도 일치한다. 목록은 31:16, 47:32, …, `(NLRD*16+31): (NLRD*16+16)` 순으로 진행하며 `LBA Range Descriptor `의 0·1·생략·`N LRD-1`이다. 생략은 양쪽이 `… `다. 각 설명은 콜론·공백으로 시작과 구분되며 끝은 마침표와 공백이다.
3. 뒤 표는 4행 2열이고 첫 행만 머리로 삼는다. 07:00의 Range Starting LBA (RSLBA), 11:08의 Range Number of Logical Blocks (RNLB), 15:12의 Reserved 순으로 끝나야 한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| 01 실제 정의 | NLRD의 인용과 16바이트 범위 설명 | 참 | 머리와 목록, 목록 끝의 양쪽 식 및 단일 정의의 새 시작을 확인한다. |
| 02 부분 유사 | 목록 누락이나 인용·범위·행 병합 변경 | 거짓 | 행과 열 및 필드 하나씩의 시작·끝·빈칸을 바꾼다. |
| 03 인용 번호의 끝 | 111 뒤에 숫자나 영문자가 붙거나 같은 인용의 중복 | 거짓 | 110·1110·1111·111a와 중복 인용, 닫는 괄호가 없는 경우를 확인한다. |
