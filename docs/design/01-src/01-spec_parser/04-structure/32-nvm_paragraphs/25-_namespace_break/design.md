# spec_parser.structure.nvm_paragraphs._namespace_break 설계

상위 문서는 [../design.md](../design.md)이다.

## 요약

- 종류는 일반 함수이다.
- 이름은 `spec_parser.structure.nvm_paragraphs._namespace_break`이고 구현 위치는 [../../../../../../../src/spec_parser/structure/nvm_paragraphs.py](../../../../../../../src/spec_parser/structure/nvm_paragraphs.py)이다.
- 이름공간 관리의 두 문단 경계에서 실제 글자와 꼬리선의 위치를 확인한다.
- 수신 객체 없이 동기적으로 호출한다. 중간 값을 산출하지 않는다.

## 범위·전제·실행 환경

Python 3.12 가상환경에서 [../design.md](../design.md)의 경계를 따른다.

## 참조 계약

- [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md)에서 한 페이지의 배치 분석 결과 계약을 따른다.
- [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md)에서 배치 분석의 줄 계약을 따른다.
- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)에서 가시 페이지 위치의 네 좌표 계약을 따른다.
- [../24-footer_space/design.md](../24-footer_space/design.md)에서 꼬리선 아래에서 끝줄과 분리할 원문 공백 계약을 따른다.
- [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md)에서 본문 문자별 원래 순번과 배치 계약을 따른다.
- [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md)에서 쪽 위쪽 선·도형의 선 조각 계약을 따른다.
- [../../../01-types/07-imagebox/design.md](../../../01-types/07-imagebox/design.md)에서 픽셀을 담지 않는 이미지 위치 계약을 따른다.
- [../../../01-types/08-tablecandidate/design.md](../../../01-types/08-tablecandidate/design.md)에서 해석 전의 표·셀 후보 계약을 따른다.

## 사용 조건과 보장

두 쪽의 일반 본문·글자 매핑과 반복 구분선을 확인한 뒤 호출한다. 계약을 지킨 입력의 판정 근거가 부족하면 보류한다. 입력 계약 위반 등에 따른 예기치 않은 오류는 전파한다.

## 호출 정의

```python
def _namespace_break(version: str, previous: LayoutPage, following: LayoutPage, before: tuple[Line, ...], after: tuple[Line, ...], rules: set[tuple[int, Box]]) -> bool:
    ...
```

암묵적으로 전달하는 인자와 가변 인자는 없다.

## 매개변수

### 필수 매개변수

| 이름 | 타입 | 전달 방식 | 의미·제약 |
| --- | --- | --- | --- |
| `version` | `str` | 위치 또는 이름 | 원본 NVM Command 판본 |
| `previous` | `LayoutPage` | 위치 또는 이름 | 앞쪽의 전체 배치 |
| `following` | `LayoutPage` | 위치 또는 이름 | 다음 쪽의 전체 배치 |
| `before` | `tuple[Line, ...]` | 위치 또는 이름 | 앞쪽 끝의 문단을 이룬 원래 줄 |
| `after` | `tuple[Line, ...]` | 위치 또는 이름 | 뒤쪽 처음의 문단을 이룬 원래 줄 |
| `rules` | `set[tuple[int, Box]]` | 위치 또는 이름 | 전체 문서에서 반복을 확인한 쪽 번호와 꼬리 구분선 외곽의 쌍 |

## 반환값

반환 타입은 `bool`이다. 1.0a 93~94쪽에서 원문 끝줄과 아래 공백에 대한 별도 근거가 있는 경우만 참이다.

## 상태·외부 변화

입력과 문자·표시·위치·근거를 수정하지 않는다. 외부 자료를 열지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md) | 한 페이지의 배치 분석 결과 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md) | 배치 분석의 줄 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md) | 가시 페이지 위치의 네 좌표 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../24-footer_space/design.md](../24-footer_space/design.md) | 꼬리선 아래에서 끝줄과 분리할 원문 공백 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md) | 본문 문자별 원래 순번과 배치 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md) | 쪽 위쪽 선·도형의 선 조각 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/07-imagebox/design.md](../../../01-types/07-imagebox/design.md) | 픽셀을 담지 않는 이미지 위치 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/08-tablecandidate/design.md](../../../01-types/08-tablecandidate/design.md) | 해석 전의 표·셀 후보 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |

## 상세 동작

1. 앞 두 줄과 다음 세 줄의 이름공간 관리 설명을 대조한다. 꼬리선 아래 공백 판독에서 본문 끝과 공백·꼬리선의 위치를 다시 확인한다. 94쪽 첫 줄은 p94:c63부터 시작하고 셋째 줄 p94:c315의 공백으로 끝난다. 94쪽의 첫 줄과 93쪽 마지막 줄의 시작점 차이는 0.15포인트 이내이고 다음 첫 줄 윗변은 74.58~74.61포인트다. 세 줄은 각각 p94:c63·155·254에서 시작하며 본문 문맥과 글자 순서는 앞서 판정한다.
2. 다음 쪽 y=70부터 첫 줄 아랫변까지 첫 줄 이외의 비공백 글자·획·표·그림이 없어야 한다. 이 판독은 꼬리선과 글자 아래쪽이 약간 겹친 물리 경계만 보완한다. 두 문장이 독립되고 다음 첫 단어가 들어갈 수 있는지와 미상 방향 및 소속은 호출자가 확인한다. 양옆 쪽의 원래 반복선과 93쪽의 겹친 선 네 변을 직접 대조한다.
3. 세 줄의 뒤 문단은 각 줄 끝의 공백을 두고 줄 사이에 LF 하나를 넣어 UTF-8로 변환한 SHA-256 지문으로 원문과 대조한다. 모든 본문 글자의 행렬은 앞 네 성분이 (10.02, 0, 0, 10.02)에서 1e-9 이내다. 길이의 허용차에는 1e-9포인트를 더한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| 01 실제 경계 | 1.0a판 끝줄과 약간 겹치는 구분선, 다음 쪽 문단 | 참 | 1.0b의 대응 문단 두 쪽과 원래 글자·공백 표시를 비교한다. |
| 02 다른 장애물 | 잘못된 뒤 문구·끼어든 본문·그림 또는 사라진 구분선 | 거짓 | 범위·판본·다른 겹침·원문 변화에 대한 기존 후속 판정을 확인한다. |
