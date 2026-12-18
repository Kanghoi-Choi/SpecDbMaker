# _transfer_caption 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose._transfer_caption`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: 미연결 번호 표제의 인용과 분할 전송 흐름도 사이의 대응을 확인한다.
- 호출 형태: 모듈 내부 일반 함수
- 실행 형태: 동기 일반 호출

## 범위·전제·실행 환경

[../design.md](../design.md)의 Python 3.12 가상환경을 사용한다.

## 참조 계약

- [../../../01-types/25-element/design.md](../../../01-types/25-element/design.md)의 문단·그림·소속 및 원문 조각 계약을 따른다.
- [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md)의 번호 표제와 원문 글자 계약을 따른다.
- [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md)의 쪽 크기와 여백 번호 계약을 따른다.
- [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md)의 위치와 원문 ID 계약을 따른다.

## 사용 조건과 보장

- 사용 전 조건: 그림 번호 표제가 하나만 미연결이고 실제 요소 순서에서 직전 설명과 직후 흐름도가 확인됐다. 두 쪽의 표 추출 실패와 별도의 참조가 없다.
- 정상 완료 시 보장: 같은 절의 응답 또는 요청에 관한 인용·표제·화살표 주제와 위치가 맞는 경우만 참이다.
- 실패 시 보장: 입력을 수정하지 않는다. 계약 위반 등 예기치 않은 예외는 호출자에게 전달한다.
- 호출자 책임: 그림의 기존 근거를 그대로 두고 표제를 연결한다. 이 연결만을 위한 전면 참조와 중복된 본문 표제를 함께 없앤다.

## 호출 정의

```python
def _transfer_caption(
    intro: Element, label: Element, drawing: Element, line: Line,
    first: LayoutPage, last: LayoutPage, topic: str,
) -> bool:
    ...
```

## 매개변수

### 필수 매개변수

- `intro`
  - 타입: `Element`
  - 전달 방식: 위치 또는 이름
  - 의미: 그림을 먼저 인용한 문단
  - 제약: 번호 표제 바로 앞
- `label`
  - 타입: `Element`
  - 전달 방식: 위치 또는 이름
  - 의미: 따로 인쇄된 한 행의 표제
  - 제약: 미연결 일반 문단
- `drawing`
  - 타입: `Element`
  - 전달 방식: 위치 또는 이름
  - 의미: 그림 후보
  - 제약: 분할 전송 확인 완료
- `line`
  - 타입: `Line`
  - 전달 방식: 위치 또는 이름
  - 의미: 표제 행
  - 제약: 원문 순서
- `first`
  - 타입: `LayoutPage`
  - 전달 방식: 위치 또는 이름
  - 의미: 표제 쪽
  - 제약: 성공한 배치
- `last`
  - 타입: `LayoutPage`
  - 전달 방식: 위치 또는 이름
  - 의미: 그림 쪽
  - 제약: 성공한 배치
- `topic`
  - 타입: `str`
  - 전달 방식: 위치 또는 이름
  - 의미: 도해 속 메시지의 주제
  - 제약: SET_CERTIFICATE 또는 MEASUREMENT

## 반환값

표제와 그림의 주제·번호 및 인쇄 위치를 확인한 경우 True이며 그 밖에는 False다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/25-element/design.md](../../../01-types/25-element/design.md) | 문단·그림·소속 및 원문 조각 | 계약·선언 | 구현 착수 전 |
| [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md) | 번호 표제와 원문 글자 | 계약·선언 | 구현 착수 전 |
| [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md) | 쪽 크기와 여백 번호 | 계약·선언 | 구현 착수 전 |
| [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md) | 위치와 원문 ID | 계약·선언 | 구현 착수 전 |
| [../14-_source_sequence/design.md](../14-_source_sequence/design.md) | 같은 쪽의 표제 글자 순서 | 계약·선언 | 호출부 작성 전 |
| [../14-_source_sequence/design.md](../14-_source_sequence/design.md) | 같은 쪽의 표제 글자 순서 | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |

## 상세 동작

1. 앞 두 문단은 확실하고 두 문단과 그림은 같은 절이며 별도 캡션은 없다. 표제와 도해는 별도 참조가 있어서는 안 된다. 표제는 회전 없는 굵은 한 줄이며 원문 글자가 이어지고 일반 문단의 글자와 같다. 원문과 행의 ASCII 공백을 뺀 내용이 같다.
2. Figure 번호, 줄표, Large, 메시지 주제와 example을 확인한다. 설명은 이 문구를 그대로 인용하고 illustrates the sending으로 이어진다.
3. 여백 번호의 끝 글자가 표제 첫 글자 직전이고 왼쪽에 인쇄된다. 위쪽 차이는 표제 크기의 15% 이하다. 번호와 표제 쪽은 같다.
4. 그림과 표제 왼쪽이 0.01포인트 이내이고 그림 오른쪽이 더 멀다. 높이는 쪽의 30% 이상, 너비는 70% 이상이다. 앞 문단 마지막 조각은 표제보다 위에 있다. 같은 쪽 간격은 표제 크기의 1.5배 초과 1.6배 이하다. 다음 쪽이면 위에서 15% 안에 시작하고 쪽 크기가 같다. 좌표와 간격 상한에는 10⁻⁹포인트의 표현 오차를 허용한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| transfer-title | 같은 쪽의 조금 먼 표제, 앞쪽의 마지막 표제, 다른 메시지·별도 번호·참조 | 대응하는 한 쌍일 때만 참 | SPDM 1.2.0의 150·152~153쪽, 1.2.2의 166~169쪽과 문구·간격·대상을 바꾼 자료를 비교한다. |
