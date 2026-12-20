# spec_parser.structure.layout._appendix_contents 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.layout._appendix_contents`
- 구현 위치: [../../../../../../../src/spec_parser/structure/layout.py](../../../../../../../src/spec_parser/structure/layout.py)
- 동작: 앞쪽 목차 맨 끝 두 부록에서 다음 쪽의 독립된 부록 제목 전체가 이어지는지 대조한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출. 제너레이터가 아니다.

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md#범위전제실행-환경)의 Python 3.12 가상환경과 도구 버전을 적용한다.

## 참조 계약

- [../../../01-types/10-page/design.md](../../../01-types/10-page/design.md)의 `Page` 한 페이지의 추출 결과
- [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md)의 `Line` 배치 분석의 줄
- [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md)의 `Char` PDF에서 직접 추출한 문자
- [../../../01-types/09-headinghint/design.md](../../../01-types/09-headinghint/design.md)의 `HeadingHint` 북마크의 섹션 단서
- [../39-_contents_rows/design.md](../39-_contents_rows/design.md)의 두 쪽의 물리 행·원문 문자·오른쪽 정렬 확인
- [../40-_contents_match/design.md](../40-_contents_match/design.md)의 부록 번호·제목·점선과 쪽별 북마크 일치 확인

## 사용 조건과 보장

- 사용 전 조건: 바로 앞쪽은 절 목차이고 두 쪽에서 표 추출이 성공했다.
- 정상 완료 시 보장: 앞 목차의 A와 B에 이어 부록의 대문자 번호와 제목, 쪽 번호가 모든 행에서 이어질 때만 참이다.
- 실패 시 보장: 근거가 하나라도 맞지 않으면 거짓이다. 예상하지 않은 내부 예외는 전달한다.
- 호출자 책임: 입력 계약을 지키고 결과와 입력의 내부 자료를 불변으로 취급한다.

## 호출 정의

```python
def _appendix_contents(
    before: Page, previous: tuple[Line, ...], page: Page, lines: tuple[Line, ...],
    outline: tuple[HeadingHint, ...], labels: dict[str, list[int]],
) -> bool:
    ...
```

암묵적인 수신 객체와 기본값·가변 인자가 없다. 모든 인자는 위치 또는 이름으로 제공한다.

## 매개변수

### 필수 매개변수

- `before`
  - 타입: `Page`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 바로 앞 절 목차의 원문 쪽
- `previous`
  - 타입: `tuple[Line, ...]`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 앞쪽에서 절 목차로 분류하기 직전의 모든 남은 줄
- `page`
  - 타입: `Page`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 목차가 이어질 수 있는 현재 쪽
- `lines`
  - 타입: `tuple[Line, ...]`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 현재 쪽의 남은 줄 전체
- `outline`
  - 타입: `tuple[HeadingHint, ...]`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 원래 북마크 순서와 목적지
- `labels`
  - 타입: `dict[str, list[int]]`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 인쇄 값별 물리 쪽 목록

## 반환값

- 정확한 타입: `bool`
- 앞 목차의 A와 B에 이어 부록의 대문자 번호와 제목, 쪽 번호가 모든 행에서 이어질 때만 참이다.
- 근거가 하나라도 맞지 않으면 거짓이다. 예상하지 않은 내부 예외는 전달한다.

## 상태·외부 변화

입력의 내부 값까지 보존하고 지역 자료만 만든다. 파일·네트워크와 전역 상태에 영향을 주지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/10-page/design.md](../../../01-types/10-page/design.md) | `Page` 한 페이지의 추출 결과 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md) | `Line` 배치 분석의 줄 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md) | `Char` PDF에서 직접 추출한 문자 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/09-headinghint/design.md](../../../01-types/09-headinghint/design.md) | `HeadingHint` 북마크의 섹션 단서 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../39-_contents_rows/design.md](../39-_contents_rows/design.md) | 두 쪽의 물리 행·원문 문자·오른쪽 정렬 확인 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../39-_contents_rows/design.md](../39-_contents_rows/design.md) | 호출 결과와 보류 조건 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../40-_contents_match/design.md](../40-_contents_match/design.md) | 부록 번호·제목·점선과 쪽별 북마크 일치 확인 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../40-_contents_match/design.md](../40-_contents_match/design.md) | 호출 결과와 보류 조건 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. 같은 크기의 연속 두 쪽이어야 한다. 물리 쪽 번호와 각각 같고 유일한 아라비아 숫자 인쇄 번호가 있어야 한다. 앞쪽에는 이미지가 둘 이상이고 다음 쪽에는 없다.
2. 두 쪽의 실제 행을 문자 순서와 위치에 따라 복원한다. 현재 쪽은 3~24행이다. 앞쪽 마지막 두 행과 현재 쪽 전부를 한 번씩 차례로 본다.
3. APPENDIX와 한 글자 대문자, 원문 제목이 일반 공백을 사이에 두며, 세 점 이상의 점선 뒤 공백과 0으로 시작하지 않는 ASCII 십진수 쪽 번호가 있어야 한다. 대문자는 A부터 하나씩 증가해야 한다. 첫 글자 왼쪽과 마지막 글자 오른쪽이 각각 현재 첫 행과 0.5pt 이내로 맞아야 한다. 계산 오차는 1e-9pt다.
4. 문서 전체에 해당 부록 번호가 유일한 북마크가 있어야 한다. 첫 대상은 현재 쪽보다 뒤이며 각 대상 쪽과 북마크 순서는 엄격히 증가한다. 해당 인쇄 번호는 이 대상 쪽에서만 읽히고 번호와 전체 제목을 이미지 없이 원문 행과 대조할 수 있어야 한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| _appendix_contents-01 같은 목차 | 앞쪽의 부록 A, B와 다음 쪽의 부록 C, D, E | 목적지와 제목이 모두 맞으면 참이다. | MI 2.2의 6~7쪽과 실제 198·203·205·210·214쪽 인쇄 값과 북마크를 대조한다. |
| _appendix_contents-02 보류 | 미완성 제목·중복 번호·끊긴 글자·다른 위치·이미지·표·본문 줄 | 거짓이다. | 앞뒤 두 쪽의 경계와 행별 누락·중복·목적지 충돌을 비교한다. |
