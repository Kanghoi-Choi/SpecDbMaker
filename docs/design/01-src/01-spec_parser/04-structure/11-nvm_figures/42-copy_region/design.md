# spec_parser.structure.nvm_figures.copy_region 설계

상위 문서는 [../design.md](../design.md)이다.

## 요약

- 종류는 일반 함수이다.
- 이름은 `spec_parser.structure.nvm_figures.copy_region`이고 구현 위치는 [../../../../../../../src/spec_parser/structure/nvm_figures.py](../../../../../../../src/spec_parser/structure/nvm_figures.py)이다.
- 복사 범위·보호 정보 처리 도해의 원문 제목과 선·글자를 대조해 그림 전체 위치를 구한다.
- 수신 객체 없이 동기적으로 호출한다. 중간 값을 산출하지 않는다.

## 범위·전제·실행 환경

Python 3.12 가상환경에서 [../design.md](../design.md)의 경계를 따른다.

## 참조 계약

- [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md)에서 한 줄의 원문과 표시 및 위치 계약을 따른다.
- [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md)에서 쪽 크기·번호와 실패 상태 계약을 따른다.
- [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md)에서 문자별 글꼴·좌표·방향과 원문 ID 계약을 따른다.
- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)에서 가시 좌표의 바깥 위치 계약을 따른다.
- [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md)에서 획의 축과 양끝 범위 계약을 따른다.
- [../../../01-types/07-imagebox/design.md](../../../01-types/07-imagebox/design.md)에서 배경 이미지의 원문 ID와 위치 계약을 따른다.
- [../../../01-types/08-tablecandidate/design.md](../../../01-types/08-tablecandidate/design.md)에서 인쇄 격자와 각 칸 계약을 따른다.
- [../01-_printed_block/design.md](../01-_printed_block/design.md)에서 그림 표제와 호스트의 원본 줄 계약을 따른다.
- [../36-_copy_panels/design.md](../36-_copy_panels/design.md)에서 복사 도해에서 두 겹으로 인쇄한 둥근 상자의 모서리와 획 순서 및 위치를 확인 계약을 따른다.
- [../37-_range_arrows/design.md](../37-_range_arrows/design.md)에서 원본 범위 네 칸에서 목적 칸으로 이어진 네 화살표의 줄기와 화살촉을 대조 계약을 따른다.
- [../38-_transfer_arrows/design.md](../38-_transfer_arrows/design.md)에서 복사 처리 그림의 세 가로 화살표와 짧은 가로선 및 두 연결 띠를 대조 계약을 따른다.
- [../39-_transfer_braces/design.md](../39-_transfer_braces/design.md)에서 복사 처리 그림의 두 설명 상자를 양쪽에서 감싼 네 괄호를 대조 계약을 따른다.
- [../40-_copy_words/design.md](../40-_copy_words/design.md)에서 복사 그림의 각 이름·범위·설명을 원래 문구와 인쇄 위치에 맞춰 확인 계약을 따른다.
- [../41-_copy_print/design.md](../41-_copy_print/design.md)에서 복사 도해의 줄에 쓰인 원문 문자의 방향·순번과 글꼴 및 인쇄 행렬을 대조 계약을 따른다.
- [../62-_revised_copy/design.md](../62-_revised_copy/design.md)에서 개정판 복사 그림의 전체 획과 문자 및 원문 대응 계약을 따른다.

## 사용 조건과 보장

호출자는 NVM Command 1.0~1.3 전체 범위에서 유일한 번호 표제와 전용 선 그림 후보의 원래 외곽, 내부 이름을 넘긴다. 계약을 지킨 입력의 판정 근거가 부족하면 보류한다. 입력 계약 위반 등에 따른 예기치 않은 오류는 전파한다.

## 호출 정의

```python
def copy_region(page: LayoutPage, title: Line, labels: tuple[Line, ...], frame: Box, strokes: tuple[Edge, ...], excluded: set[str], *, version: str = "1.0") -> Box | None:
    ...
```

암묵적으로 전달하는 인자와 가변 인자는 없다.

## 매개변수

### 필수 매개변수

| 이름 | 타입 | 전달 방식 | 의미·제약 |
| --- | --- | --- | --- |
| `page` | `LayoutPage` | 위치 또는 이름 | 도해가 있는 원문 쪽 |
| `title` | `Line` | 위치 또는 이름 | 번호가 있는 한 줄 표제 |
| `labels` | `tuple[Line, ...]` | 위치 또는 이름 | 원문 순번 순서의 내부 표제 후보 |
| `frame` | `Box` | 위치 또는 이름 | 선 후보의 원래 외곽 |
| `strokes` | `tuple[Edge, ...]` | 위치 또는 이름 | 원래 그림 후보의 획 |
| `excluded` | `set[str]` | 위치 또는 이름 | 기존 제외 문자 ID |

### 선택 매개변수

| 이름 | 타입 | 전달 방식 | 기본값 | 의미·제약 |
| --- | --- | --- | --- | --- |
| `version` | `str` | 이름만 | `"1.0"` | 복사 그림의 NVM 명령 집합 판 |

## 반환값

반환 타입은 `Box | None`이다. 표제 아래의 같은 그림에서 선 전체와 바깥 글자까지 확인한 범위다. 불분명하면 None이다.

## 상태·외부 변화

입력과 문자·표시·위치·근거를 수정하지 않는다. 외부 자료를 열지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md) | 한 줄의 원문과 표시 및 위치 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md) | 쪽 크기·번호와 실패 상태 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md) | 문자별 글꼴·좌표·방향과 원문 ID | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md) | 가시 좌표의 바깥 위치 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md) | 획의 축과 양끝 범위 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/07-imagebox/design.md](../../../01-types/07-imagebox/design.md) | 배경 이미지의 원문 ID와 위치 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/08-tablecandidate/design.md](../../../01-types/08-tablecandidate/design.md) | 인쇄 격자와 각 칸 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../01-_printed_block/design.md](../01-_printed_block/design.md) | 그림 표제와 호스트의 원본 줄 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../36-_copy_panels/design.md](../36-_copy_panels/design.md) | 복사 도해에서 두 겹으로 인쇄한 둥근 상자의 모서리와 획 순서 및 위치를 확인 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../37-_range_arrows/design.md](../37-_range_arrows/design.md) | 원본 범위 네 칸에서 목적 칸으로 이어진 네 화살표의 줄기와 화살촉을 대조 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../38-_transfer_arrows/design.md](../38-_transfer_arrows/design.md) | 복사 처리 그림의 세 가로 화살표와 짧은 가로선 및 두 연결 띠를 대조 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../39-_transfer_braces/design.md](../39-_transfer_braces/design.md) | 복사 처리 그림의 두 설명 상자를 양쪽에서 감싼 네 괄호를 대조 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../40-_copy_words/design.md](../40-_copy_words/design.md) | 복사 그림의 각 이름·범위·설명을 원래 문구와 인쇄 위치에 맞춰 확인 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../41-_copy_print/design.md](../41-_copy_print/design.md) | 복사 도해의 줄에 쓰인 원문 문자의 방향·순번과 글꼴 및 인쇄 행렬을 대조 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../62-_revised_copy/design.md](../62-_revised_copy/design.md) | 개정판 복사 그림의 전체 획과 문자 및 원문 대응 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |

## 상세 동작

1. 정상인 612×792포인트 여백 번호 없는 쪽에서 원문과 같은 굵은 단일 표제를 확인한다. `Figure ` 뒤의 0으로 시작하지 않는 ASCII 숫자 1~4자리, `: ` 다음은 `Source LBA and Destination LBA Relationship Example ` 또는 `Protection Information Processing for Copy ` 전체와 일치한다. 두 번째가 보호 정보 그림이다.
2. 표제 아래 관계 그림 205, 보호 정보 그림 216포인트까지 열린 세로 구간에서 표·이미지가 없고 그 안의 원문 획이 후보와 방향·위치·중복 수까지 같아야 한다. 모든 선의 외곽은 원래 그림 후보와 일치한다. 1.0은 원문 순서로 두 겹의 둥근 상자들과 각각의 화살표, 보호 정보 그림은 두 띠와 네 괄호까지 대조한다. 1.0a~1.3은 판별 원본에 맞춰 모든 선분과 그 횟수, 표제·글자의 인쇄 지문을 확인한다.
3. 구간의 글자를 ID 길이와 사전순으로 모아 원문 인쇄 순서와 문구를 확인한다. 1.0은 원래 서체와 비율·배치를, 개정판은 판별 인쇄와 줄의 표시·원문·위치·대응을 확인한다. 관계 그림에는 내부 제목이 없다. 보호 정보 그림의 두 내부 표제는 굵은 `NVM`과 `CTLR`이며 원문 0 기준 [12,15)·[80,84)의 글자와 대응하고 인쇄한 한 줄의 근거와 모두 같아야 한다.
4. 모든 확인이 끝나면 원래 선 후보와 모든 글자의 최솟값·최댓값으로 범위를 정한다. 원래 자료의 겹침과 공백 및 방향은 변경하지 않고 인쇄상의 기호를 추정하지 않는다.

분해 검토에서 판별 글자와 획 대조는 분리했다. 표제와 내부 이름이 결정하는 같은 구간에서 다른 그림을 배제하고 원래 후보와 새 외곽을 결정하는 흐름은 함께 유지한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| 01 두 도해 | 왼쪽 범위명 또는 아래 설명과 두 내부 이름 | 각 단일 외곽 | 원래 선·문자·표제·마지막 공백 및 인쇄 위치를 대조한다. |
| 02 보류 | 제목 누락·입력 글꼴·표제 순서·획 또는 표 이미지 충돌 | None | 불일치 상황마다 외곽이 반환되지 않는지 본다. |
| 03 개정판 | 개정판 여덟 관계와 다섯 보호 그림 | 각 열세 곳의 외곽 | 명칭과 65자 아래 설명의 원문 차이, 처리 순서와 양쪽 구분 공백을 확인한다. |
