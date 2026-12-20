# spec_parser.structure.compose._comment_row 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose._comment_row`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: 배경 한 행의 실제 설명 글자와 고정폭 코드를 원문 위치로 읽는다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출. 제너레이터가 아니다.

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md#범위전제실행-환경)의 Python 3.12 가상환경과 도구 버전을 적용한다.

## 참조 계약

- [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md)의 `LayoutPage` 한 페이지의 배치 분석 결과
- [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md)의 `Line` 배치 분석의 줄
- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)의 `Box` 가시 페이지 위치의 네 좌표
- [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md)의 `Char` PDF에서 직접 추출한 문자
- [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md)의 `Fragment` 출력과 연결하는 원문 조각
- [../04-_restore_row/design.md](../04-_restore_row/design.md)의 같은 행의 원문 조각들을 가로 위치로 다시 묶는다.

## 사용 조건과 보장

- 사용 전 조건: 배경은 원래 선 조각으로 검증한 직사각형이다.
- 정상 완료 시 보장: 준비된 단일 원문 행이다. 여러 줄로 분리됐으면 다시 묶은 행을 돌려준다.
- 실패 시 보장: 확인하지 못하면 None이다. 예상하지 않은 내부 예외는 전달한다.
- 호출자 책임: 입력 계약을 지키고 결과와 입력의 내부 자료를 불변으로 취급한다.

## 호출 정의

```python
def _comment_row(page: LayoutPage, strip: Box, blocked: set[str], marker: bool) -> Line | None:
    ...
```

암묵적인 수신 객체와 기본값·가변 인자가 없다. 모든 인자는 위치 또는 이름으로 제공한다.

## 매개변수

### 필수 매개변수

- `page`
  - 타입: `LayoutPage`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 원래 배치의 본문 쪽
- `strip`
  - 타입: `Box`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 한 행의 실제 배경
- `blocked`
  - 타입: `set[str]`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 제목과 여백 등 이미 제외한 원문 ID
- `marker`
  - 타입: `bool`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 시작·종료 표식일 때 참

## 반환값

- 정확한 타입: `Line | None`
- 준비된 단일 원문 행이다. 여러 줄로 분리됐으면 다시 묶은 행을 돌려준다.
- 확인하지 못하면 None이다. 예상하지 않은 내부 예외는 전달한다.

## 상태·외부 변화

입력의 내부 값까지 보존하고 지역 자료만 만든다. 파일·네트워크와 전역 상태에 영향을 주지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md) | `LayoutPage` 한 페이지의 배치 분석 결과 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md) | `Line` 배치 분석의 줄 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md) | `Box` 가시 페이지 위치의 네 좌표 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md) | `Char` PDF에서 직접 추출한 문자 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md) | `Fragment` 출력과 연결하는 원문 조각 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../04-_restore_row/design.md](../04-_restore_row/design.md) | 같은 행의 원문 조각들을 가로 위치로 다시 묶는다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../04-_restore_row/design.md](../04-_restore_row/design.md) | 호출 결과와 보류 조건 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. 줄의 세로 중심이 배경 위 이상, 아래 미만인 원문 줄을 모은다. 한 줄 이상이며 표식이면 한 줄만 허용한다. 설명 본문은 표제 후보가 없어야 한다.
2. 쪽·방향·content 역할과 문자별 ID·텍스트가 일치하는지 확인한다. 차단한 문자는 포함하지 않는다. 여러 조각이면 _restore_row로 가로 정렬해 한 줄을 만든다. 빈 문구, 회전·여러 글자·중심점이 배경 밖인 문자, 왼쪽이 늘지 않는 문자는 보류한다. 단 왼쪽 34.56pt 형식에서 행 맨 끝 실제 공백의 왼쪽이 배경 안이고 중심이 오른쪽으로 0.03pt 이내에 걸치면 함께 읽는다.
3. 표식이면 해당 줄을 돌려준다. 그 외에는 여섯 대문자와 더하기표 접두어를 제거한 ArialMT, Arial-BoldMT, CourierNewPSMT, SymbolMT만 허용한다. 두 Arial 중 하나가 필요하며 여러 줄일 때는 CourierNewPSMT도 필요하다.
4. 왼쪽 좌표가 34.56pt이면 10.56pt, 나머지는 10.5pt다. 오차 0.001pt와 반올림 여유 1e-9pt를 허용한다. 오른쪽이 577.56pt일 때 고정폭 9pt도 반올림 여유만 적용해 허용한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| _comment_row-01 restore | 설명 한 행에 고정폭 코드와 별도 공백이 있음 | 원문 행 하나 | 네 종류의 글꼴·너비·원문자·행 조각과 매핑 확인 |
| _comment_row-02 hold | 다른 영역·회전·표제·제외 문자·다른 서체 또는 빈 문자 행 | None | 배경 밖의 문자와 손상된 조각을 넣는다. |
