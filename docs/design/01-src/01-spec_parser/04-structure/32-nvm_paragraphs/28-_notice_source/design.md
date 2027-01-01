# spec_parser.structure.nvm_paragraphs._notice_source 설계

상위 문서는 [../design.md](../design.md)이다.

## 요약

- 종류는 일반 함수이다.
- 이름은 `spec_parser.structure.nvm_paragraphs._notice_source`이고 구현 위치는 [../../../../../../../src/spec_parser/structure/nvm_paragraphs.py](../../../../../../../src/spec_parser/structure/nvm_paragraphs.py)이다.
- 공지면의 실제 줄·글자와 밑줄·꼬리선의 원래 인쇄를 대조한다.
- 수신 객체 없이 동기적으로 호출한다. 중간 값을 산출하지 않는다.

## 범위·전제·실행 환경

Python 3.12 가상환경에서 [../design.md](../design.md)의 경계를 따른다.

## 참조 계약

- [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md)에서 한 페이지의 배치 분석 결과 계약을 따른다.
- [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md)에서 배치 분석의 줄 계약을 따른다.
- [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md)에서 원래 글자의 위치·서체·회전과 원문 ID 계약을 따른다.
- [../../../01-types/18-textmap/design.md](../../../01-types/18-textmap/design.md)에서 출력 문자와 원문의 대응 계약을 따른다.
- [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md)에서 출력과 연결하는 원문 조각 계약을 따른다.
- [../../../01-types/17-excluded/design.md](../../../01-types/17-excluded/design.md)에서 쪽의 머리글 등 본문에서 제외한 원문과 위치 계약을 따른다.
- [../../../01-types/08-tablecandidate/design.md](../../../01-types/08-tablecandidate/design.md)에서 해석 전의 표·셀 후보 계약을 따른다.
- [../../../01-types/07-imagebox/design.md](../../../01-types/07-imagebox/design.md)에서 픽셀을 담지 않는 이미지 위치 계약을 따른다.
- [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md)에서 선·도형의 선 조각 계약을 따른다.
- [../27-_notice_key/design.md](../27-_notice_key/design.md)에서 개정판 공지와 기능 종료 예고의 원문 인쇄 및 획 지문을 구한다. 계약을 따른다.

## 사용 조건과 보장

대상 쪽의 배치와 기존에 본문 처리에서 제외한 글자 번호를 받는다. 계약을 지킨 입력의 판정 근거가 부족하면 보류한다. 입력 계약 위반 등에 따른 예기치 않은 오류는 전파한다.

## 호출 정의

```python
def _notice_source(version: str, page: LayoutPage, excluded_ids: set[str]) -> bool:
    ...
```

암묵적으로 전달하는 인자와 가변 인자는 없다.

## 매개변수

### 필수 매개변수

| 이름 | 타입 | 전달 방식 | 의미·제약 |
| --- | --- | --- | --- |
| `version` | `str` | 위치 또는 이름 | NVM 명령 집합의 판본 |
| `page` | `LayoutPage` | 위치 또는 이름 | 원래 한 쪽의 배치 |
| `excluded_ids` | `set[str]` | 위치 또는 이름 | 조립 중 다른 목적으로 이미 사용한 원문 문자 번호 |

## 반환값

반환 타입은 `bool`이다. 공지의 원문 전체와 선 후보, 글자 표시와 원문 대응 및 인쇄 번호가 맞아야 참이다.

## 상태·외부 변화

입력과 문자·표시·위치·근거를 수정하지 않는다. 외부 자료를 열지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md) | 한 페이지의 배치 분석 결과 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md) | 배치 분석의 줄 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md) | 원래 글자의 위치·서체·회전과 원문 ID | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/18-textmap/design.md](../../../01-types/18-textmap/design.md) | 출력 문자와 원문의 대응 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md) | 출력과 연결하는 원문 조각 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/17-excluded/design.md](../../../01-types/17-excluded/design.md) | 쪽의 머리글 등 본문에서 제외한 원문과 위치 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/08-tablecandidate/design.md](../../../01-types/08-tablecandidate/design.md) | 해석 전의 표·셀 후보 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/07-imagebox/design.md](../../../01-types/07-imagebox/design.md) | 픽셀을 담지 않는 이미지 위치 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md) | 선·도형의 선 조각 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../27-_notice_key/design.md](../27-_notice_key/design.md) | 개정판 공지와 기능 종료 예고의 원문 인쇄 및 획 지문을 구한다. | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |

## 상세 동작

1. 정상적인 612×792포인트 원본 쪽이어야 한다. 인쇄 번호·물리 번호가 같고 여백 번호·표·이미지가 없어야 한다. 각 원문 줄은 수평이며 글자 하나마다 같은 위치에 원문 대응이 있어야 한다. 사용한 글자 번호의 중복·별도 제외·다른 조각을 허용하지 않는다.
2. 공백 줄과 등록상표·위첨자를 포함해 원래 줄 순서에 따라 ID·굵기·표제 후보·크기와 각 문자의 번호·유니코드 값·서체·크기·상자·행렬을 대조한다. 실제 획은 방향·좌표를 중복을 보존해 정렬한다. 소수 다섯째 자리까지의 문자열을 줄바꿈으로 이은 UTF-8 자료의 SHA-256 지문 두 개가 모두 같아야 한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| 01 인쇄 | 주소, 머리말, 표제, 꼬리선 아래의 별개 공백과 네 변 | 참 | 약호, URL과 주소의 실제 철자, 마지막 줄도 포함한다. |
| 02 보류 | 다른 판, 선·글자나 ID 누락, 변형·회전·표시·대응 이상, 표와 그림 | 거짓 | 내용과 다른 곳의 원문 번호를 재사용하는 경우도 본다. |
