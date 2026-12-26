# spec_parser.structure.nvm_figures.namespace_region 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.nvm_figures.namespace_region`
- 구현 위치: [../../../../../../../src/spec_parser/structure/nvm_figures.py](../../../../../../../src/spec_parser/structure/nvm_figures.py)
- 동작: 이름공간 정렬 예시에서 읽기·쓰기 표제, 본체와 범례를 함께 저장할 범위를 확인한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출. 제너레이터가 아니다.

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md#범위전제실행-환경)의 Python 3.12 가상환경과 도구 버전을 적용한다.

## 참조 계약

- [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md)의 `LayoutPage` 쪽의 배치와 원문 후보
- [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md)의 `Line` 원문 문자와 줄의 배치
- [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md)의 `Char` PDF에서 직접 읽은 문자와 배치
- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)의 `Box` 원문 좌표 네 개로 나타낸 영역
- [../../../01-types/08-tablecandidate/design.md](../../../01-types/08-tablecandidate/design.md)의 `TableCandidate` 원문 격자와 표의 칸 후보
- [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md)의 `Edge` 선 조각과 방향
- [../../../01-types/07-imagebox/design.md](../../../01-types/07-imagebox/design.md)의 `ImageBox` 쪽에 있는 이미지의 범위
- [../01-_printed_block/design.md](../01-_printed_block/design.md)의 표제와 본체 및 범례의 원문 대응
- [../12-_settings_body/design.md](../12-_settings_body/design.md)의 설정 예시의 본체와 이미지·선 및 약어 확인
- [../11-_settings_legend/design.md](../11-_settings_legend/design.md)의 범례의 격자와 표식·약어 확인

## 사용 조건과 보장

- 사용 전 조건: 모든 원문 자료는 한 문서에서 읽은 가시 좌표와 식별자를 유지한다.
- 정상 완료 시 보장: 그림의 실제 이름부터 범례까지 원문 영역과 네 방향 여백을 한 번씩 포함하는 범위다.
- 실패 시 보장: 후보가 충돌하거나 일치하지 않으면 None이다. 예기치 않은 내부 예외는 호출자에게 전달한다.
- 호출자 책임: 표제와 두 부분의 유일성 및 다른 절·캡션·후보와의 간섭을 확인한다. 확인한 범례 표기만 내부 문구로 쓰고 원래 두 범위와 검토 근거를 유지한다.

## 호출 정의

```python
def namespace_region(
    page: LayoutPage, title: Line, body: Box, legend: Box, excluded: set[str],
) -> Box | None:
    ...
```

모듈 함수이므로 암묵적인 수신 객체가 없다. 모든 인자는 선언 순서를 따르며 생략할 수 없다.

## 매개변수

### 필수 매개변수

- `page`
  - 타입: `LayoutPage`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 도해를 찾을 현재 쪽의 배치
- `title`
  - 타입: `Line`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 해당 쪽 위에 인쇄된 원래 그림 표제 한 줄
- `body`
  - 타입: `Box`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 고립된 범례를 제외한 본체 후보의 외곽
- `legend`
  - 타입: `Box`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 설정 그림 아래에 인쇄된 범례 후보의 외곽
- `excluded`
  - 타입: `set[str]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 절 제목 등 다른 용도로 배정된 문자 번호

## 반환값

- 정확한 타입: `Box | None`
- 그림의 실제 이름부터 범례까지 원문 영역과 네 방향 여백을 한 번씩 포함하는 범위다.
- 후보가 충돌하거나 일치하지 않으면 None이다.

## 상태·외부 변화

입력과 그 내부 자료를 변경하지 않는다. 파일이나 네트워크에 접근하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md) | `LayoutPage` 쪽의 배치와 원문 후보 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md) | `Line` 원문 문자와 줄의 배치 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md) | `Char` PDF에서 직접 읽은 문자와 배치 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md) | `Box` 원문 좌표 네 개로 나타낸 영역 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/08-tablecandidate/design.md](../../../01-types/08-tablecandidate/design.md) | `TableCandidate` 원문 격자와 표의 칸 후보 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md) | `Edge` 선 조각과 방향 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/07-imagebox/design.md](../../../01-types/07-imagebox/design.md) | `ImageBox` 쪽에 있는 이미지의 범위 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../01-_printed_block/design.md](../01-_printed_block/design.md) | 표제와 본체 및 범례의 원문 대응 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../01-_printed_block/design.md](../01-_printed_block/design.md) | 표제와 본체 및 범례의 원문 대응 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../12-_settings_body/design.md](../12-_settings_body/design.md) | 설정 예시의 본체와 이미지·선 및 약어 확인 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../12-_settings_body/design.md](../12-_settings_body/design.md) | 설정 예시의 본체와 이미지·선 및 약어 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../11-_settings_legend/design.md](../11-_settings_legend/design.md) | 범례의 격자와 표식·약어 확인 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../11-_settings_legend/design.md](../11-_settings_legend/design.md) | 범례의 격자와 표식·약어 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. 같은 쪽의 굵은 한 줄짜리 그림 표제와 본체 및 그 폭 안의 범례를 받는다. 표제 밑에서 본체 위까지는 12에서 4포인트 이내, 본체 아래부터 범례 위까지는 41.45에서 0.1포인트 이내다. 포인트 단위의 허용 오차는 계산 차이 10억분의 1포인트까지 경곗값과 같게 본다. 제목은 아래 형식으로 R과 W 중 하나를 결정한다.

```text
Figure [1-9][0-9]{0,3}: Example namespace broken down to illustrate potential NP([RW])A and NP\1G settings[ ]
```
2. 표제 다음부터 범례 밑 1.5포인트까지 겹치는 모든 이미지·표와 선 524개, 비공백 줄 열 개를 읽는다. [../01-_printed_block/design.md](../01-_printed_block/design.md)에 표제까지 포함해 한 묶음으로 대조하며 표제가 첫 번호를 가져야 한다.
3. [../12-_settings_body/design.md](../12-_settings_body/design.md)에 본체 밑변 이내에서 끝나는 405획·위 다섯 줄, 겹치는 전체 표 및 이미지와 제목 약어의 R 또는 W를 준다. [../11-_settings_legend/design.md](../11-_settings_legend/design.md)에 범례 윗변부터 시작하는 119획·아래 다섯 줄 및 같은 약어를 준다. 각 묶음 내부의 원래 인쇄 순서는 유지한다.
4. 왼끝은 열 줄과 본체의 최솟값, 오른쪽은 본체 끝, 높이는 본체 위부터 범례 밑까지다. 네 방향에 1.5포인트를 더한다. 원래 외곽 안에 모든 줄이 있고 확대 후에도 쪽 및 표제 아래 범위 안에서 별도 공백과 겹치지 않아야 한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| namespace-complete | 두 종류 표제와 본문 열 줄 및 범례 | 중간 약어부터 끝 이름, 왼쪽 이름의 첫 글자까지 포함한 범위 | 읽기·쓰기 약어와 원본 획·이미지·오른쪽 별도 공백, 표제와 아래 문장을 비교한다. |
| namespace-hold | 다른 표제·범례·추가 도형이나 문구·잘린 쪽 | None | 대체·누락·겹침·기울기 변이 및 원래 좌표와 번호 보존을 확인한다. |
