# spec_parser.structure.compose._code_headings 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose._code_headings`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: 두 형식의 SPDM 소제목을 원문과 책갈피, 목차, 둥근 코드 배경으로 확인한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출. 제너레이터가 아니다.

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md#범위전제실행-환경)의 Python 3.12 가상환경과 도구 버전을 적용한다.

## 참조 계약

- [../../../01-types/31-layout/design.md](../../../01-types/31-layout/design.md)의 `Layout` 구조 구성에 전달하는 배치 자료
- [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md)의 `LayoutPage` 한 페이지의 배치 분석 결과
- [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md)의 `Line` 배치 분석의 줄
- [../../../01-types/28-hint/design.md](../../../01-types/28-hint/design.md)의 `Hint` 배치 분석의 제목 단서
- [../../../01-types/09-headinghint/design.md](../../../01-types/09-headinghint/design.md)의 `HeadingHint` 북마크의 섹션 단서
- [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md)의 `Fragment` 출력과 연결하는 원문 조각
- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)의 `Box` 가시 페이지 위치의 네 좌표
- [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md)의 `Edge` 선·도형의 선 조각
- [../../../01-types/04-issue/design.md](../../../01-types/04-issue/design.md)의 `Issue` 확인이 필요한 항목
- [../336-_heading_parts/design.md](../336-_heading_parts/design.md)의 코드가 들어간 SPDM 소제목의 각 조각을 대조해 제목의 실제 글자만 묶는다.
- [../334-_code_contents/design.md](../334-_code_contents/design.md)의 SPDM 소제목의 한두 줄 목차에서 코드와 일반 문구의 인쇄 순서 및 쪽을 확인한다.
- [../335-_heading_backgrounds/design.md](../335-_heading_backgrounds/design.md)의 첫 행의 고정폭 식별자와 둥근 배경을 대조하고 다른 도형의 간섭을 확인한다.

## 사용 조건과 보장

- 사용 전 조건: 배치 자료의 쪽과 줄 순서가 확인돼 있다. 규격 종류와 여백 번호 탐지 설정은 호출자가 확인한다.
- 정상 완료 시 보장: 첫 배치 줄에 연결할 전체 제목의 책갈피 단서, 원문 조각, 배경별 원래 획의 세 값이다.
- 실패 시 보장: 하나라도 불일치하면 None이다. 예상하지 않은 내부 예외는 전달한다.
- 호출자 책임: 입력 계약을 지키고 결과와 입력의 내부 자료를 불변으로 취급한다.

## 호출 정의

```python
def _code_headings(
    layout: Layout, page: LayoutPage,
) -> tuple[Hint, Fragment, dict[Box, tuple[Edge, ...]]] | None:
    ...
```

암묵적인 수신 객체와 기본값·가변 인자가 없다. 모든 인자는 위치 또는 이름으로 제공한다.

## 매개변수

### 필수 매개변수

- `layout`
  - 타입: `Layout`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 전체 원문 배치와 책갈피 및 오류
- `page`
  - 타입: `LayoutPage`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 첫 줄에서 소제목을 찾을 본문 쪽

## 반환값

- 정확한 타입: `tuple[Hint, Fragment, dict[Box, tuple[Edge, ...]]] | None`
- 첫 배치 줄에 연결할 전체 제목의 책갈피 단서, 원문 조각, 배경별 원래 획의 세 값이다.
- 하나라도 불일치하면 None이다. 예상하지 않은 내부 예외는 전달한다.

## 상태·외부 변화

입력의 내부 값까지 보존하고 지역 자료만 만든다. 파일·네트워크와 전역 상태에 영향을 주지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/31-layout/design.md](../../../01-types/31-layout/design.md) | `Layout` 구조 구성에 전달하는 배치 자료 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md) | `LayoutPage` 한 페이지의 배치 분석 결과 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md) | `Line` 배치 분석의 줄 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/28-hint/design.md](../../../01-types/28-hint/design.md) | `Hint` 배치 분석의 제목 단서 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/09-headinghint/design.md](../../../01-types/09-headinghint/design.md) | `HeadingHint` 북마크의 섹션 단서 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md) | `Fragment` 출력과 연결하는 원문 조각 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md) | `Box` 가시 페이지 위치의 네 좌표 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md) | `Edge` 선·도형의 선 조각 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/04-issue/design.md](../../../01-types/04-issue/design.md) | `Issue` 확인이 필요한 항목 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../336-_heading_parts/design.md](../336-_heading_parts/design.md) | 코드가 들어간 SPDM 소제목의 각 조각을 대조해 제목의 실제 글자만 묶는다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../336-_heading_parts/design.md](../336-_heading_parts/design.md) | 원문 전체의 연속성과 서체·배치 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../334-_code_contents/design.md](../334-_code_contents/design.md) | SPDM 소제목의 한두 줄 목차에서 코드와 일반 문구의 인쇄 순서 및 쪽을 확인한다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../334-_code_contents/design.md](../334-_code_contents/design.md) | 제목 원문 및 인쇄 쪽 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../335-_heading_backgrounds/design.md](../335-_heading_backgrounds/design.md) | 첫 행의 고정폭 식별자와 둥근 배경을 대조하고 다른 도형의 간섭을 확인한다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../335-_heading_backgrounds/design.md](../335-_heading_backgrounds/design.md) | 본문 배경 획 및 간섭 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. 실패하지 않은 612×792pt 쪽에 여백 번호와 본문 줄이 있어야 한다. 첫 줄은 1~2자리 양의 정수 세 개를 마침표로 이은 번호 또는 이 번호와 공백 한 칸 및 Triggering으로 구성된다.
2. 번호만 있으면 긴 형식이다. 위 좌표 125pt 미만의 다섯 조각을 왼쪽부터 모으고 125~141.6pt의 한 조각을 덧붙인다. 짧은 형식은 125pt 미만의 두 조각만 왼쪽부터 모으고 125~127.82pt의 조각이 없어야 한다. 첫 줄은 정렬 전과 같다. 긴 형식의 셋째·다섯째·여섯째는 and, defined by DMTF, specifications다.
3. 같은 번호 책갈피가 이 쪽에 하나뿐이고 같은 번호나 해당 조각 ID를 가진 다른 단서는 전권에 없어야 한다. 짧은 형식만 원래 첫 줄에 Triggering 본문 단서 하나가 있다. 표 후보 추출 실패가 있는 쪽은 다루지 않는다.
4. 표시 문자열을 공백으로 이은 뒤 번호와 공백을 뺀다. 긴 형식은 같은 영문자 접두어를 쓴 ReqPayload와 RespPayload에 앞서 대조한 일반 문구가 결합한다. 짧은 형식은 Triggering과 대문자로 시작하는 두 자 이상의 영문 대문자·숫자·밑줄 식별자다. 책갈피 제목과 정확히 일치해야 한다.
5. _heading_parts로 원문 조각을 얻고 _code_contents로 한두 줄 목차와 인쇄 쪽을 확인한다. _heading_backgrounds에 두 번째와 존재하는 경우 네 번째 조각을 넘긴다. 배경도 확인되면 첫 줄의 실제 ID에 전체 제목의 outline 단서를 연결한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| _code_headings-01 heading | SPDM의 코드와 일반 글자가 섞인 절 | 전체 제목 단서와 원문 및 배경 | 인쇄·목차·책갈피 및 배경과 소속을 비교한다. |
| _code_headings-02 hold | 중복 번호·다른 제목·표 후보 실패·엇갈린 단서·누락된 배경 | None | 원본과 한 조건씩 차이가 있는 자료로 확인한다. |
