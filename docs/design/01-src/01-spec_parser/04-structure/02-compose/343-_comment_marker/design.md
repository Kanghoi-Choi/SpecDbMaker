# spec_parser.structure.compose._comment_marker 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose._comment_marker`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: 설명의 시작과 종료 문구를 같은 계열의 기울임 또는 굵은 인쇄 표식으로 대조한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출. 제너레이터가 아니다.

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md#범위전제실행-환경)의 Python 3.12 가상환경과 도구 버전을 적용한다.

## 참조 계약

- [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md)의 `Line` 배치 분석의 줄
- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)의 `Box` 가시 페이지 위치의 네 좌표
- [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md)의 `Fragment` 출력과 연결하는 원문 조각
- [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md)의 `Char` PDF에서 직접 추출한 문자

## 사용 조건과 보장

- 사용 전 조건: 입력은 글자별 수평 원문과 인쇄 위치를 대조한 한 행이다.
- 정상 완료 시 보장: 문구·서체·크기·행의 인쇄 위치가 모두 같을 때 참이다.
- 실패 시 보장: 근거가 하나라도 맞지 않으면 거짓이다. 예상하지 않은 내부 예외는 전달한다.
- 호출자 책임: 입력 계약을 지키고 결과와 입력의 내부 자료를 불변으로 취급한다.

## 호출 정의

```python
def _comment_marker(line: Line, strip: Box, opening: str, start: bool) -> bool:
    ...
```

암묵적인 수신 객체와 기본값·가변 인자가 없다. 모든 인자는 위치 또는 이름으로 제공한다.

## 매개변수

### 필수 매개변수

- `line`
  - 타입: `Line`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 해당 행의 원문과 표시 줄
- `strip`
  - 타입: `Box`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 해당 한 행의 색 배경 위치
- `opening`
  - 타입: `str`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 시작 문구 양끝의 공백을 제거한 값
- `start`
  - 타입: `bool`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 시작 줄이면 참이고 종료 줄이면 거짓이다.

## 반환값

- 정확한 타입: `bool`
- 문구·서체·크기·행의 인쇄 위치가 모두 같을 때 참이다.
- 근거가 하나라도 맞지 않으면 거짓이다. 예상하지 않은 내부 예외는 전달한다.

## 상태·외부 변화

입력의 내부 값까지 보존하고 지역 자료만 만든다. 파일·네트워크와 전역 상태에 영향을 주지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md) | `Line` 배치 분석의 줄 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md) | `Box` 가시 페이지 위치의 네 좌표 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md) | `Fragment` 출력과 연결하는 원문 조각 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md) | `Char` PDF에서 직접 추출한 문자 | 계약 확정·선언 준비 | 구현 착수 전 |

## 상세 동작

1. Begin Informative Comment는 End Informative Comment로, Start of Informative Comment는 End of Informative Comment로 닫는다. 각 표식은 끝 공백 한 칸까지 표시·원문·문자 값이 모두 같고 x=36pt에서 시작한다.
2. 가로 34.5~577.56pt의 표식은 표제 표시 없고 Arial-ItalicMT로 배경 위에서 1.5~1.56pt 내려온다. 다른 두 배경은 Start of 형식이다.
3. 34.5~577.5pt는 표제 표시가 있는 Arial-BoldMT이고 2.7525 또는 3.288pt 아래다. 34.56~577.54pt는 대문자 여섯 자와 더하기표가 붙은 Arial-BoldMT에 표제 표시가 있거나 같은 접두 형식의 Arial-ItalicMT에 표제 표시가 없고 1.46~1.54pt 아래다.
4. 마지막 형식의 크기는 10.56pt, 앞 두 형식은 10.5pt다. 크기와 고정된 오프셋은 0.001pt 및 반올림 여유 1e-9pt를 둔다. 오프셋의 상한·하한 범위에도 1e-9pt의 반올림 여유를 둔다. 모두 같은 서체를 쓰되 끝의 공백은 ArialMT 또는 Arial-ItalicMT도 가능하며 그 공백의 대문자 여섯 자와 더하기표 접두어는 선택이다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| _comment_marker-01 match | 짝이 맞는 표식과 끝 공백 서체 차이 | 참 | 각 배경의 실제 시작·끝 문구와 위치 대조 |
| _comment_marker-02 hold | 문구·글꼴·표제 표시·행 위치·끝 공백이 다름 | 거짓 | 한 글자와 좌표·높이를 각각 바꾼다. |
