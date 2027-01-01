# spec_parser.structure.nvm_paragraphs._page_end 설계

상위 문서는 [../design.md](../design.md)이다.

## 요약

- 종류는 일반 함수이다.
- 이름은 `spec_parser.structure.nvm_paragraphs._page_end`이고 구현 위치는 [../../../../../../../src/spec_parser/structure/nvm_paragraphs.py](../../../../../../../src/spec_parser/structure/nvm_paragraphs.py)이다.
- 문단 끝의 물리 영역에 남은 원문과 방해물이 없는지 확인한다.
- 수신 객체 없이 동기적으로 호출한다. 중간 값을 산출하지 않는다.

## 범위·전제·실행 환경

Python 3.12 가상환경에서 [../design.md](../design.md)의 경계를 따른다.

## 참조 계약

- [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md)에서 한 페이지의 배치 분석 결과 계약을 따른다.
- [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md)에서 배치 분석의 줄 계약을 따른다.
- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)에서 가시 페이지 위치의 네 좌표 계약을 따른다.
- [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md)에서 PDF에서 직접 추출한 문자 계약을 따른다.
- [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md)에서 선·도형의 선 조각 계약을 따른다.
- [../../../01-types/07-imagebox/design.md](../../../01-types/07-imagebox/design.md)에서 픽셀을 담지 않는 이미지 위치 계약을 따른다.
- [../../../01-types/08-tablecandidate/design.md](../../../01-types/08-tablecandidate/design.md)에서 해석 전의 표·셀 후보 계약을 따른다.

## 사용 조건과 보장

원문에 일치하는 양쪽의 끝줄·첫 줄과 앞쪽의 꼬리선을 전달한다. 계약을 지킨 입력의 판정 근거가 부족하면 보류한다. 입력 계약 위반 등에 따른 예기치 않은 오류는 전파한다.

## 호출 정의

```python
def _page_end(previous: LayoutPage, following: LayoutPage, last: Line, first: Line, footer: Box) -> bool:
    ...
```

암묵적으로 전달하는 인자와 가변 인자는 없다.

## 매개변수

### 필수 매개변수

| 이름 | 타입 | 전달 방식 | 의미·제약 |
| --- | --- | --- | --- |
| `previous` | `LayoutPage` | 위치 또는 이름 | 앞쪽의 전체 배치 |
| `following` | `LayoutPage` | 위치 또는 이름 | 다음 쪽의 전체 배치 |
| `last` | `Line` | 위치 또는 이름 | 이전 쪽 문단의 마지막 줄 |
| `first` | `Line` | 위치 또는 이름 | 다음 쪽 문단의 첫 줄 |
| `footer` | `Box` | 위치 또는 이름 | 쪽마다 확인한 꼬리선의 외곽 |

## 반환값

반환 타입은 `bool`이다. 두 줄이 본문의 끝과 처음이고 같은 높이의 오른쪽에 다른 영역이 없으면 참이다.

## 상태·외부 변화

입력과 문자·표시·위치·근거를 수정하지 않는다. 외부 자료를 열지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md) | 한 페이지의 배치 분석 결과 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md) | 배치 분석의 줄 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md) | 가시 페이지 위치의 네 좌표 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md) | PDF에서 직접 추출한 문자 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md) | 선·도형의 선 조각 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/07-imagebox/design.md](../../../01-types/07-imagebox/design.md) | 픽셀을 담지 않는 이미지 위치 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/08-tablecandidate/design.md](../../../01-types/08-tablecandidate/design.md) | 해석 전의 표·셀 후보 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |

## 상세 동작

1. 앞쪽 마지막 줄은 위에서 본문 영역과 꼬리선 사이에 놓이고 뒤쪽 첫 줄은 본문 시작 높이에 있다. 해당 줄 왼쪽의 정렬을 비교한다.
2. 앞쪽 끝줄 오른쪽과 그 끝에서 꼬리선까지, 다음 쪽 머리말 아래와 첫 줄 사이에 다른 본문 글자가 없어야 한다. 정렬된 본문 폭을 넘는 글자와 겹치는 다른 비공백 글자도 확인한다. 같은 높이에 겹치는 다른 글자·표 후보·선·이미지의 방해가 있으면 보류한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| 01 본문 끝 | 출력 외의 공백과 쪽 여백 | 참 | 정상적인 앞뒤 본문을 확인한다. |
| 02 다른 영역 | 빈 공간의 글자·표·획·그림 | 거짓 | 끝줄과 같은 높이 및 실제 빈 곳에 다른 원문을 놓는다. |
