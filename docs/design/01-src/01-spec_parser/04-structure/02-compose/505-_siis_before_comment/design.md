# spec_parser.structure.compose._siis_before_comment 설계

상위 문서는 [../design.md](../design.md)이다.

## 요약

- 종류는 일반 함수이다.
- 이름은 `spec_parser.structure.compose._siis_before_comment`이고 구현 위치는 [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)이다.
- 출처 주소 다음의 굵은 설명 시작 줄이 별도 배경에 인쇄된 경우만 주소 밑줄을 분리한다.
- 수신 객체 없이 동기적으로 호출한다. 중간 값을 산출하지 않는다.

## 범위·전제·실행 환경

Python 3.12 가상환경에서 [../design.md](../design.md)의 경계를 따른다.

## 참조 계약

- [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md)에서 원문 쪽의 선·표·이미지 계약을 따른다.
- [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md)에서 문헌 주소와 주석 시작 줄 계약을 따른다.
- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)에서 밑줄과 주석 띠 영역 계약을 따른다.
- [../14-_source_sequence/design.md](../14-_source_sequence/design.md)에서 원래 문자 번호 순서 계약을 따른다.
- [../343-_comment_marker/design.md](../343-_comment_marker/design.md)에서 설명 표식의 문구·글꼴·시작 위치 계약을 따른다.
- [../344-_comment_row/design.md](../344-_comment_row/design.md)에서 설명 표식의 원래 줄과 배경 계약을 따른다.
- [../504-_siis_link_position/design.md](../504-_siis_link_position/design.md)에서 문헌의 절 번호에 맞는 밑줄 위치 계약을 따른다.
- [../506-_siis_comment_strip/design.md](../506-_siis_comment_strip/design.md)에서 문헌과 주석 사이의 빈 간격·닫힌 외곽 계약을 따른다.

## 사용 조건과 보장

- 사용 전 호출자는 표 후보를 정상적으로 확인한 SIIS 쪽의 원본 배치와 제외 범위를 준비한다.
- 설명 시작 줄 자체의 출처와 배경이 분명하고 주소 바로 뒤에 있을 때만 True다.
- 근거가 부족하면 추가 판독을 적용하지 않는다. 입력 계약을 벗어난 오류는 전파한다.
- 일반 밑줄 판정과 별도로 독립 사각형에만 추가 규칙을 적용하고 원문과 위치를 보존한다.

## 호출 정의

```python
def _siis_before_comment(
    page: LayoutPage, marker: Line, links: dict[str, str], underline: tuple[Box, set[str]], excluded_ids: set[str],
) -> bool:
    ...
```

암묵적으로 전달하는 인자와 가변 인자는 없다.

## 매개변수

### 필수 매개변수

| 이름 | 타입 | 전달 방식 | 의미·제약 |
| --- | --- | --- | --- |
| `page` | `LayoutPage` | 위치 또는 이름 | 원래 크기와 선·줄·표가 있는 현재 쪽 |
| `marker` | `Line` | 위치 또는 이름 | 근처에 유일하게 남은 번호 없는 한 줄 표제 후보 |
| `links` | `dict[str, str]` | 위치 또는 이름 | 문헌 번호·원문·범위를 확인한 주소 줄별 절 번호 |
| `underline` | `tuple[Box, set[str]]` | 위치 또는 이름 | 네 변과 주소를 대조한 밑줄 위치와 비공백 문자 ID |
| `excluded_ids` | `set[str]` | 위치 또는 이름 | 쪽의 제외 문자 ID 집합 |

## 반환값

반환 타입은 `bool`이다. 설명 시작 줄 자체의 출처와 배경이 분명하고 주소 바로 뒤에 있을 때만 True다.

## 상태·외부 변화

인자의 내용과 기존 소속·원문·도형을 수정하지 않는다. 파일 접근과 외부 호출이 없다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md) | 원문 쪽의 선·표·이미지 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md) | 문헌 주소와 주석 시작 줄 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md) | 밑줄과 주석 띠 영역 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../14-_source_sequence/design.md](../14-_source_sequence/design.md) | 원래 문자 번호 순서 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../343-_comment_marker/design.md](../343-_comment_marker/design.md) | 설명 표식의 문구·글꼴·시작 위치 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../344-_comment_row/design.md](../344-_comment_row/design.md) | 설명 표식의 원래 줄과 배경 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../504-_siis_link_position/design.md](../504-_siis_link_position/design.md) | 문헌의 절 번호에 맞는 밑줄 위치 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../506-_siis_comment_strip/design.md](../506-_siis_comment_strip/design.md) | 첫 배경의 외곽과 사이 공간 대조 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |

## 상세 동작

1. 다른 표나 이미지와 겹치지 않는 일반적인 612×792pt 쪽을 대상으로 한다. 문헌 절 2.4.2에서 주소 글자에 해당하는 줄이 하나여야 한다. 모든 주소 글자와 밑줄을 다시 맞추고 끝 공백과 다음 설명 시작 줄 사이의 문자 번호가 연속해야 한다.
2. 굵은 Start of Informative Comment 한 줄이 다른 배경의 첫 띠 안에 있어야 한다. 첫 띠의 위치·간섭·다음 띠와의 경계 공유는 [../506-_siis_comment_strip/design.md](../506-_siis_comment_strip/design.md)에서 확인한다. 원래 줄과 표식의 글꼴·크기·방향·제외 여부를 대조한다. 문헌 줄 아래와 띠 윗변 사이가 비어 있어야 한다.
3. 이 확인은 밑줄만 문헌에 연결한다. 쪽을 넘는 설명의 끝이나 소속, 별도 그림·표제의 판정과 지적은 바꾸지 않는다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| 01 설명 바로 앞의 주소 | 주소 줄과 이어진 굵은 설명 표식과 별도 띠 | 주소 위치만 본문에 연결할 수 있다. | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
| 02 간섭 | 번호가 끊긴 문자, 다른 표식, 띠가 열린 상태, 표·이미지·선 간섭 | False다. | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
| 03 다른 줄 | 문헌을 확인하지 않은 줄이나 주소의 일부 밑줄 | False다. | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
