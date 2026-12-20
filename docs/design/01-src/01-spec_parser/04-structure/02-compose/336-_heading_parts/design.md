# spec_parser.structure.compose._heading_parts 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose._heading_parts`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: 코드가 들어간 SPDM 소제목의 각 조각을 대조해 제목의 실제 글자만 묶는다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출. 제너레이터가 아니다.

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md#범위전제실행-환경)의 Python 3.12 가상환경과 도구 버전을 적용한다.

## 참조 계약

- [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md)의 `LayoutPage` 한 페이지의 배치 분석 결과
- [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md)의 `Line` 배치 분석의 줄
- [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md)의 `Fragment` 출력과 연결하는 원문 조각
- [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md)의 `Char` PDF에서 직접 추출한 문자
- [../14-_source_sequence/design.md](../14-_source_sequence/design.md)의 제목의 실제 원문 순서 확인
- [../286-_heading_mark/design.md](../286-_heading_mark/design.md)의 앞쪽 실제 인쇄 행 번호 확인

## 사용 조건과 보장

- 사용 전 조건: 후보의 언어 형식·책갈피·목차와 배경 확인은 호출자가 담당한다.
- 정상 완료 시 보장: 인쇄된 순서의 전체 ID와 글자, 바깥 경계를 담은 content 조각이다. 공백을 추가하지 않는다.
- 실패 시 보장: 조건에 맞지 않으면 None이다. 예상하지 않은 내부 예외는 전달한다.
- 호출자 책임: 입력 계약을 지키고 결과와 입력의 내부 자료를 불변으로 취급한다.

## 호출 정의

```python
def _heading_parts(page: LayoutPage, rows: tuple[Line, ...], number: str) -> Fragment | None:
    ...
```

암묵적인 수신 객체와 기본값·가변 인자가 없다. 모든 인자는 위치 또는 이름으로 제공한다.

## 매개변수

### 필수 매개변수

- `page`
  - 타입: `LayoutPage`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 해당 본문 쪽
- `rows`
  - 타입: `tuple[Line, ...]`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 한 줄의 두 조각 또는 첫 줄 다섯 조각과 다음 줄 한 조각을 읽는 순서로 모은 값
- `number`
  - 타입: `str`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 절 번호

## 반환값

- 정확한 타입: `Fragment | None`
- 인쇄된 순서의 전체 ID와 글자, 바깥 경계를 담은 content 조각이다. 공백을 추가하지 않는다.
- 조건에 맞지 않으면 None이다. 예상하지 않은 내부 예외는 전달한다.

## 상태·외부 변화

입력의 내부 값까지 보존하고 지역 자료만 만든다. 파일·네트워크와 전역 상태에 영향을 주지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md) | `LayoutPage` 한 페이지의 배치 분석 결과 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md) | `Line` 배치 분석의 줄 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md) | `Fragment` 출력과 연결하는 원문 조각 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md) | `Char` PDF에서 직접 추출한 문자 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../14-_source_sequence/design.md](../14-_source_sequence/design.md) | 제목의 실제 원문 순서 확인 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../14-_source_sequence/design.md](../14-_source_sequence/design.md) | 호출 결과와 보류 조건 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../286-_heading_mark/design.md](../286-_heading_mark/design.md) | 앞쪽 실제 인쇄 행 번호 확인 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../286-_heading_mark/design.md](../286-_heading_mark/design.md) | 호출 결과와 보류 조건 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. 두 조각 또는 여섯 조각에서 _heading_mark로 첫 조각의 여백 번호를 확인하고 _source_sequence로 해당 쪽의 제목 전체 ID가 이어지는지 확인한다. 첫 조각 표시 문구는 여섯 조각이면 번호, 두 조각이면 번호와 공백 한 칸 및 Triggering이다. 원문은 번호로 시작한다. 시작점은 (72.75, 112.002)pt, 첫 줄 조각 사이 간격은 6.9~7.2pt에 반올림 여유 1e-9pt를 허용한다. 거리와 크기의 등호 비교에는 0.01pt와 반올림 여유 1e-9pt를 허용한다.
2. 두 번째와 네 번째는 Consolas-Bold 9.5625pt로 첫 조각 윗변보다 1.33256pt 낮다. 나머지는 SegoeUI-Bold 11.25pt로 첫 조각과 같은 높이지만 여섯 번째만 15.3454pt 아래에 왼쪽을 맞춘다. 각 조각의 오른쪽은 539.25pt 미만이다.
3. 굵은 수평 글자와 조각의 서체·높이·순서·원문·좌표 및 쪽과 content 역할을 대조한다. 첫 글자와 마지막 글자의 양끝 및 문자 상하단은 조각과 일치하고 글자는 한 자씩 오른쪽으로 진행한다. 한 줄 형식의 첫 조각만 본문 단서로서 표제 표시가 없고 절 번호와 Triggering 사이의 표시 공백이 없다. 나머지는 표제 표시가 있고 표시 문자열과 원문이 같다.
4. 첫 조각 왼쪽 위부터 최대 오른쪽과 아래쪽까지의 영역, 인쇄 문자 ID 및 원문을 한 조각으로 돌려준다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| _heading_parts-01 anchor | 굵은 식별자와 절 번호를 섞은 한두 줄 | 원문 조각 한 개 | ID와 글자별 크기 및 위치 비교 |
| _heading_parts-02 mismatch | 줄 수·진행 방향·글꼴·여백 번호·원문 ID 불일치 | None | 누락·경계와 다른 쪽 순번도 대조한다. |
