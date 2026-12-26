# spec_parser.structure.nvm_figures.atomic_region 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.nvm_figures.atomic_region`
- 구현 위치: [../../../../../../../src/spec_parser/structure/nvm_figures.py](../../../../../../../src/spec_parser/structure/nvm_figures.py)
- 동작: 원자성 예시의 단독 표제와 여섯 이름을 대조하여 쓰기 영역과 모든 경계 문구의 범위를 구한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출. 제너레이터가 아니다.

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md#범위전제실행-환경)의 Python 3.12 가상환경과 도구 버전을 적용한다.

## 참조 계약

- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)의 `Box` 원문 좌표 네 개로 나타낸 영역
- [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md)의 `LayoutPage` 쪽의 배치와 원문 후보
- [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md)의 `Line` 원문 문자와 줄의 배치
- [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md)의 `Fragment` 원문 조각과 문자 ID
- [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md)의 `Edge` 선 조각과 방향
- [../../../01-types/08-tablecandidate/design.md](../../../01-types/08-tablecandidate/design.md)의 `TableCandidate` 원문 격자와 표의 칸 후보
- [../../../01-types/07-imagebox/design.md](../../../01-types/07-imagebox/design.md)의 `ImageBox` 쪽에 있는 이미지의 범위
- [../01-_printed_block/design.md](../01-_printed_block/design.md)의 표제와 도해 각각의 원문 연속성
- [../06-_atomic_strokes/design.md](../06-_atomic_strokes/design.md)의 세로선과 막대·괄호 및 문구 배치

## 사용 조건과 보장

- 사용 전 조건: 모든 원문 자료는 한 문서에서 읽은 가시 좌표와 식별자를 유지한다.
- 정상 완료 시 보장: 세로 경계와 글자 전체 주위에 여백이 있는 가시 범위를 돌려준다.
- 실패 시 보장: 배치가 실패하거나 근거가 모자라면 None이다. 예기치 않은 내부 예외는 호출자에게 전달한다.
- 호출자 책임: 통합하려는 두 후보와 표제의 유일성, 절과 주변 영역의 간섭을 확인한다. 원문 근거를 유지한다.

## 호출 정의

```python
def atomic_region(
    page: LayoutPage, title: Line, frame: Box, labels: tuple[Fragment, ...], excluded: set[str],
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
  - 의미·제약: 같은 쪽의 원래 표제 한 줄
- `frame`
  - 타입: `Box`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 세로선과 여섯 칸이 겹친 후보의 바깥 범위
- `labels`
  - 타입: `tuple[Fragment, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 텍스트 표가 만들어질 때 사용한 원래 여섯 줄 조각
- `excluded`
  - 타입: `set[str]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 절 제목 등 다른 용도로 배정된 문자 번호

## 반환값

- 정확한 타입: `Box | None`
- 세로 경계와 글자 전체 주위에 여백이 있는 가시 범위를 돌려준다.
- 배치가 실패하거나 근거가 모자라면 None이다.

## 상태·외부 변화

입력과 그 내부 자료를 변경하지 않는다. 파일이나 네트워크에 접근하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md) | `Box` 원문 좌표 네 개로 나타낸 영역 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md) | `LayoutPage` 쪽의 배치와 원문 후보 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md) | `Line` 원문 문자와 줄의 배치 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md) | `Fragment` 원문 조각과 문자 ID | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md) | `Edge` 선 조각과 방향 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/08-tablecandidate/design.md](../../../01-types/08-tablecandidate/design.md) | `TableCandidate` 원문 격자와 표의 칸 후보 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/07-imagebox/design.md](../../../01-types/07-imagebox/design.md) | `ImageBox` 쪽에 있는 이미지의 범위 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../01-_printed_block/design.md](../01-_printed_block/design.md) | 표제와 도해 각각의 원문 연속성 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../01-_printed_block/design.md](../01-_printed_block/design.md) | 표제와 도해 각각의 원문 연속성 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../06-_atomic_strokes/design.md](../06-_atomic_strokes/design.md) | 세로선과 막대·괄호 및 문구 배치 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../06-_atomic_strokes/design.md](../06-_atomic_strokes/design.md) | 세로선과 막대·괄호 및 문구 배치 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. 그림 표제는 상자 폭 안에 굵은 한 줄로 인쇄돼야 한다. 0으로 시작하지 않는 1~4자리 번호와 끝 공백을 가진 Figure 번호: Multiple Atomicity Example 형태다. 세로선 위끝에서 표제 밑까지 거리는 40보다 크고 45보다 작다. [../01-_printed_block/design.md](../01-_printed_block/design.md)로 정상 쪽에서 그 줄과 원문을 확인한다.
2. 표제 직후부터 세로선 아래 26포인트까지의 모든 비공백 줄과 획을 읽는다. 다른 이미지나 원문 표가 없어야 한다. 29줄 전체의 연속된 번호도 같은 함수로 대조한다. Atomic LBA와 Subrange 각각 세 줄의 원문 조각은 화면 순서대로 텍스트 표 후보의 여섯 줄과 같아야 한다.
3. [../06-_atomic_strokes/design.md](../06-_atomic_strokes/design.md)에 원래 영역과 선, 줄을 준다. 확인 뒤 모든 문구의 네 방향을 2포인트씩 넓힌다. 이 범위가 세로선 바깥이고 쪽과 표제 아래에 있으며 앞서 확인한 밑변 이내여야 한다. 공백만 따로 찍은 줄과도 겹치지 않아야 한다.
4. 위의 수치 허용 범위에서 계산 차이가 10억분의 1포인트 이내이면 허용 구간의 해당 경곗값으로 본다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| atomic-region | 원자성 그림과 여섯 칸의 텍스트 표 겹침 | 표제와 이웃 문장을 제외하고 그림의 모든 문자를 포함하는 한 영역 | 다른 위치의 세 판본에서 원래 색 막대·문구·밑의 절 번호·실제 비트 표와의 거리를 확인한다. |
| atomic-region-hold | 추가 표·그림, 다른 표제·여섯 줄·도중 본문이나 잘린 영역 | None | 원래 후보와 글자·선·범위가 변하지 않는지도 확인한다. |
