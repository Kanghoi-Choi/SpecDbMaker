# spec_parser.structure.nvm_figures.vector_buffer_region 설계

상위 문서는 [../design.md](../design.md)이다.

## 요약

- 종류는 일반 함수이다.
- 이름은 `spec_parser.structure.nvm_figures.vector_buffer_region`이고 구현 위치는 [../../../../../../../src/spec_parser/structure/nvm_figures.py](../../../../../../../src/spec_parser/structure/nvm_figures.py)이다.
- 격자 없이 선으로만 그려진 두 종류의 메타데이터 버퍼와 표제 전체를 원문에 대조한다.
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
- [../32-_metadata_text/design.md](../32-_metadata_text/design.md)에서 버퍼 칸에 반복 인쇄된 문자열과 칸 밖의 명칭을 원래 글자 순서대로 구별 계약을 따른다.
- [../33-_metadata_print/design.md](../33-_metadata_print/design.md)에서 메타데이터 버퍼 도해의 한 칸 공백과 따로 그린 문자들의 인쇄 행렬 및 원문 순번을 확인 계약을 따른다.
- [../34-_metadata_labels/design.md](../34-_metadata_labels/design.md)에서 호스트 표시와 버퍼 이름, 생략부호 및 그림 바깥 공백의 원문 위치를 확인 계약을 따른다.
- [../46-_buffer_vectors/design.md](../46-_buffer_vectors/design.md)에서 미세하게 기울어진 도해에서 칸과 호스트에 이어진 양방향 화살표 및 남은 선까지 대조 계약을 따른다.
- [../47-_buffer_groups/design.md](../47-_buffer_groups/design.md)에서 기울어진 그림에서 버퍼 줄과 호스트의 각 원문 획이 독립 후보와 같은지 대조 계약을 따른다.

## 사용 조건과 보장

호출자는 NVM Command 1.0b~1.0e와 1.1~1.3 전체 범위에서 유일한 번호 표제와 무번호 호스트, 각 그림 후보와 선을 대조 순서대로 넘긴다. 계약을 지킨 입력의 판정 근거가 부족하면 보류한다. 입력 계약 위반 등에 따른 예기치 않은 오류는 전파한다.

## 호출 정의

```python
def vector_buffer_region(page: LayoutPage, title: Line, host: Line, boxes: tuple[Box, ...], groups: tuple[tuple[Edge, ...], ...], excluded: set[str]) -> Box | None:
    ...
```

암묵적으로 전달하는 인자와 가변 인자는 없다.

## 매개변수

### 필수 매개변수

| 이름 | 타입 | 전달 방식 | 의미·제약 |
| --- | --- | --- | --- |
| `page` | `LayoutPage` | 위치 또는 이름 | 도해가 있는 원문 쪽 |
| `title` | `Line` | 위치 또는 이름 | 번호가 있는 한 줄 표제 |
| `host` | `Line` | 위치 또는 이름 | 내부의 무번호 표제 후보 |
| `boxes` | `tuple[Box, ...]` | 위치 또는 이름 | 위쪽부터 본 버퍼와 마지막 호스트의 독립 후보 범위 |
| `groups` | `tuple[tuple[Edge, ...], ...]` | 위치 또는 이름 | 각 독립 후보에 보존한 원문 획 |
| `excluded` | `set[str]` | 위치 또는 이름 | 제외한 원문 문자 ID |

## 반환값

반환 타입은 `Box | None`이다. 버퍼와 화살표·호스트를 함께 포함하는 원래 그림의 외곽이다. 불분명하면 None을 반환한다.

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
| [../32-_metadata_text/design.md](../32-_metadata_text/design.md) | 버퍼 칸에 반복 인쇄된 문자열과 칸 밖의 명칭을 원래 글자 순서대로 구별 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../33-_metadata_print/design.md](../33-_metadata_print/design.md) | 메타데이터 버퍼 도해의 한 칸 공백과 따로 그린 문자들의 인쇄 행렬 및 원문 순번을 확인 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../34-_metadata_labels/design.md](../34-_metadata_labels/design.md) | 호스트 표시와 버퍼 이름, 생략부호 및 그림 바깥 공백의 원문 위치를 확인 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../46-_buffer_vectors/design.md](../46-_buffer_vectors/design.md) | 미세하게 기울어진 도해에서 칸과 호스트에 이어진 양방향 화살표 및 남은 선까지 대조 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../47-_buffer_groups/design.md](../47-_buffer_groups/design.md) | 기울어진 그림에서 버퍼 줄과 호스트의 각 원문 획이 독립 후보와 같은지 대조 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |

## 상세 동작

1. 여백 번호가 없고 정상인 612×792포인트 쪽의 원문에서 한 줄의 굵은 번호 표제와 내부의 무번호 호스트를 대조한다. `Figure ` 다음에 0으로 시작하지 않는 ASCII 숫자 1~4자리, `: Metadata – `와 `Contiguous with LBA Data, Forming Extended LBA ` 또는 `Transferred as Separate Buffer `이다. 뒤쪽이 분리형이다.
2. 번호 표제 아래 연속형 72, 분리형 115포인트의 열린 영역을 본다. 이미지와 격자 후보가 없어야 한다. 호스트 후보는 연속형이면 표제 아래 7.72~9.51, 분리형은 18.52~20.29포인트다. 두 간격의 닫힌 구간 양끝에 부동소수점 오차 10⁻⁹포인트를 허용한다. 가로 양끝과 높이는 각각 (402.476,522.558,51.929), (409.196,539.047,55.168)이며 0.002포인트와 10⁻⁹포인트의 합 이내 차이를 허용한다.
3. 전체 선의 원래 순서와 각 후보 근거가 맞는지 확인한 후 축·테두리·화살표의 각 획에서 실제 칸의 위치를 확인한다. 모든 원문 문자를 ID의 길이와 문자열 순으로 수집해 순번·회전·행렬·글꼴, 칸별 원문과 행별 위치, 호스트·화살표 주변 이름·마지막 공백까지 대조한다. 이때 격자 후보 없는 선 그림의 검사 방식과 호스트 윗변 기준으로 대조한다.
4. 모두 맞으면 각 후보 범위와 모든 문자의 원래 외곽을 합치고 왼쪽과 위쪽 테두리의 선 너비를 포함하도록 그 두 변에만 각각 1포인트를 더한다. 실제 선이나 문자 위치는 바꾸지 않는다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| 01 두 형식 | 두세 개의 독립 후보와 한 줄 표제 및 Host | 해당 원문의 전체 외곽 | 서로 다른 쪽과 한 쪽에 같이 있는 경우를 모두 비교한다. 표제와 호스트 사이의 상·하한과 한도 밖도 비교한다. |
| 02 보류 | 다른 그림이나 표, 옮긴 호스트, 누락한 선, 잘못된 후보·들어온 본문 | None | 기울기와 크기·위치·원문 분배가 불확실한 입력을 보류하는지 확인한다. |
