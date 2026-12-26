# spec_parser.structure.nvm_figures._settings_body 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.nvm_figures._settings_body`
- 구현 위치: [../../../../../../../src/spec_parser/structure/nvm_figures.py](../../../../../../../src/spec_parser/structure/nvm_figures.py)
- 동작: 네임스페이스 설정 그림의 본체에서 이름과 읽기·쓰기 약어 및 블록 확대 구성을 확인한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출. 제너레이터가 아니다.

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md#범위전제실행-환경)의 Python 3.12 가상환경과 도구 버전을 적용한다.

## 참조 계약

- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)의 `Box` 원문 좌표 네 개로 나타낸 영역
- [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md)의 `Edge` 선 조각과 방향
- [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md)의 `Line` 원문 문자와 줄의 배치
- [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md)의 `Char` PDF에서 직접 읽은 문자와 배치
- [../../../01-types/08-tablecandidate/design.md](../../../01-types/08-tablecandidate/design.md)의 `TableCandidate` 원문 격자와 표의 칸 후보
- [../../../01-types/07-imagebox/design.md](../../../01-types/07-imagebox/design.md)의 `ImageBox` 쪽에 있는 이미지의 범위
- [../08-_logical_blocks/design.md](../08-_logical_blocks/design.md)의 여덟 논리 블록과 표 후보
- [../09-_namespace_scale/design.md](../09-_namespace_scale/design.md)의 상자·확대선과 눈금 연결
- [../15-_settings_ink/design.md](../15-_settings_ink/design.md)의 상자와 실선·점선의 실제 획 확인
- [../10-_setting_braces/design.md](../10-_setting_braces/design.md)의 각 괄호의 이미지와 이름

## 사용 조건과 보장

- 사용 전 조건: 모든 원문 자료는 한 문서에서 읽은 가시 좌표와 식별자를 유지한다.
- 정상 완료 시 보장: 지정한 모든 조건을 만족할 때에만 참이다.
- 실패 시 보장: 근거가 모자라거나 충돌하면 거짓이다. 예기치 않은 내부 예외는 호출자에게 전달한다.
- 호출자 책임: 입력 자료를 보존하고 보류 시 기존 후보를 사용한다.

## 호출 정의

```python
def _settings_body(
    body: Box, edges: tuple[Edge, ...], tables: tuple[TableCandidate, ...],
    images: tuple[ImageBox, ...], lines: tuple[Line, ...], code: str,
) -> bool:
    ...
```

모듈 함수이므로 암묵적인 수신 객체가 없다. 모든 인자는 선언 순서를 따르며 생략할 수 없다.

## 매개변수

### 필수 매개변수

- `body`
  - 타입: `Box`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 고립된 범례를 제외한 본체 후보의 외곽
- `edges`
  - 타입: `tuple[Edge, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 외곽 안에 있는 모든 원문 획. 중복과 방향을 유지한다.
- `tables`
  - 타입: `tuple[TableCandidate, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 도해 안에 모두 포함된 표 후보의 원래 순서와 위치
- `images`
  - 타입: `tuple[ImageBox, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 본체와 범례가 포함된 영역에서 찾은 이미지
- `lines`
  - 타입: `tuple[Line, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 외곽 안 원문 줄. 각 줄의 문자와 위치를 유지한다.
- `code`
  - 타입: `str`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 읽기이면 R, 쓰기이면 W

## 반환값

- 정확한 타입: `bool`
- 지정한 모든 조건을 만족할 때에만 참이다.
- 근거가 모자라거나 충돌하면 거짓이다.

## 상태·외부 변화

입력과 그 내부 자료를 변경하지 않는다. 파일이나 네트워크에 접근하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md) | `Box` 원문 좌표 네 개로 나타낸 영역 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md) | `Edge` 선 조각과 방향 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md) | `Line` 원문 문자와 줄의 배치 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md) | `Char` PDF에서 직접 읽은 문자와 배치 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/08-tablecandidate/design.md](../../../01-types/08-tablecandidate/design.md) | `TableCandidate` 원문 격자와 표의 칸 후보 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/07-imagebox/design.md](../../../01-types/07-imagebox/design.md) | `ImageBox` 쪽에 있는 이미지의 범위 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../08-_logical_blocks/design.md](../08-_logical_blocks/design.md) | 여덟 논리 블록과 표 후보 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../08-_logical_blocks/design.md](../08-_logical_blocks/design.md) | 여덟 논리 블록과 표 후보 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../09-_namespace_scale/design.md](../09-_namespace_scale/design.md) | 상자·확대선과 눈금 연결 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../09-_namespace_scale/design.md](../09-_namespace_scale/design.md) | 상자·확대선과 눈금 연결 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../15-_settings_ink/design.md](../15-_settings_ink/design.md) | 상자와 실선·점선의 실제 획 확인 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../15-_settings_ink/design.md](../15-_settings_ink/design.md) | 상자와 실선·점선의 실제 획 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../10-_setting_braces/design.md](../10-_setting_braces/design.md) | 각 괄호의 이미지와 이름 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../10-_setting_braces/design.md](../10-_setting_braces/design.md) | 각 괄호의 이미지와 이름 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. 다섯 줄은 Namespace 다음에 읽기 또는 쓰기에 대응하는 NPRA 또는 NPWA, NPRG 또는 NPWG, logical block, 앞의 G로 끝나는 같은 약어가 온다. 캡션과 굵은 줄이 없고 부분 글꼴 접두어가 있을 수 있는 Calibri이며 크기는 논리 블록의 이름만 12.24, 나머지는 15.47에서 0.03 이내다.
2. [../08-_logical_blocks/design.md](../08-_logical_blocks/design.md)에서 아래 여덟 블록을 확인한 뒤 [../09-_namespace_scale/design.md](../09-_namespace_scale/design.md)에서 눈금과 확대선을 대조한다. [../15-_settings_ink/design.md](../15-_settings_ink/design.md)에서 내부 테두리와 여섯 표식을 확인한다. [../10-_setting_braces/design.md](../10-_setting_braces/design.md)로 네 이미지와 괄호에 하나씩 이름이 맞는지 확인한다.
3. 본체 범위는 모든 획과 이미지의 합집합 외곽과 같다. Namespace 이름이 위 상자의 높이 안에서 가운데 정렬 차이가 0.5포인트 이내이고, 좌우 끝은 아래 블록보다 바깥이다. 본체 하단은 블록 밑이며 마지막 설명 글자가 그 아래로 더 뻗어야 한다. 포인트 단위의 허용 오차는 계산 차이 10억분의 1포인트까지 경곗값과 같게 본다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| settings-body | 읽기·쓰기 설정 예시의 다섯 이름과 네 이미지 | 이름과 인쇄된 본체가 맞을 때 참 | 본문 그림 외곽·위 상자·끝 이름과 인쇄 방향을 비교한다. |
| settings-body-mixed | 누락된 이미지나 반대 약어, 이름·정렬 변화 | 거짓 | 본문 전체 원문과 표 후보를 보존하는지도 확인한다. |
