# spec_parser.structure.base_drawings.printed_drawings 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.base_drawings.printed_drawings`
- 구현 위치: [../../../../../../../src/spec_parser/structure/base_drawings.py](../../../../../../../src/spec_parser/structure/base_drawings.py)
- 동작: 표제와 원문, 격자와 선이 일치하는 그림의 조합 근거를 쪽 안에서 모은다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출

## 범위·전제·실행 환경

[../design.md](../design.md)의 Python 3.12 가상환경을 사용한다. 가시 쪽의 좌표와 거리는 포인트 단위다.

## 참조 계약

- [../../10-spdm_figures/01-diagram/design.md](../../10-spdm_figures/01-diagram/design.md)의 `Diagram`에 한 그림의 원문 근거를 보관한다.
- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)의 `Box` 계약을 따른다.
- [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md)의 `Edge` 계약을 따른다.
- [../../../01-types/08-tablecandidate/design.md](../../../01-types/08-tablecandidate/design.md)의 `TableCandidate` 계약을 따른다.
- [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md)의 `Line` 계약을 따른다.
- [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md)의 `LayoutPage` 계약을 따른다.
- [../02-_scale_labels/design.md](../02-_scale_labels/design.md)에 따라 각 칸 위의 번호와 오른쪽 단위, 아래쪽의 워드·바이트 번호를 확인한다.
- [../06-_panel_positions/design.md](../06-_panel_positions/design.md)에 따라 도해 표식의 전체 순서와 주요 표식의 상대 위치를 대조한다.
- [../07-_print_frame/design.md](../07-_print_frame/design.md)에 따라 표제 아래 선 묶음과 내부 격자의 인쇄 양식을 확인한다.
- [../08-_print_lines/design.md](../08-_print_lines/design.md)에 따라 도해의 원문 줄과 비교용 비공백 문자를 분리한다.
- [../09-_print_crop/design.md](../09-_print_crop/design.md)에 따라 표식과 획을 빠짐없이 포함하며 외부와 겹치지 않는 그림 범위를 정한다.

## 사용 조건과 보장

- 사용 전 조건: NVMe Base 전체 범위에서 표 후보 추출에 성공하고 여백 메모가 없는 쪽을 전달한다.
- 정상 완료 시 보장: 원래 표제를 가지는 그림별 좌표·표제·줄·선·후보를 위에서 아래로 반환한다.
- 실패 시 보장: 실패 쪽 또는 서로 겹친 결과는 빈 튜플이다. 근거 부족인 개별 그림은 결과에서 제외한다. 예기치 않은 내부 예외는 호출자에게 전달한다.
- 호출자 책임: 근거가 부족하면 원래 자료와 지적을 유지한다.

## 호출 정의

```python
def printed_drawings(
    page: LayoutPage, excluded: set[str],
) -> tuple[Diagram, ...]:
    ...
```

암묵적인 수신 객체는 없다. 매개변수는 선언 순서대로 사용하며 생략할 수 없다.

## 매개변수

### 필수 매개변수

- `page`
  - 타입: `LayoutPage`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 후보와 선을 유지한 원문 배치다.
- `excluded`
  - 타입: `set[str]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 사용을 제외하는 문자 ID 집합이다.

## 반환값

- 정확한 타입: `tuple[Diagram, ...]`
- 원래 표제를 가지는 그림별 좌표·표제·줄·선·후보를 위에서 아래로 반환한다.
- 실패 쪽 또는 서로 겹친 결과는 빈 튜플이다. 근거 부족인 개별 그림은 결과에서 제외한다.

## 상태·외부 변화

입력과 하위 객체를 변경하지 않는다. 호출별 지역 자료만 사용하고 외부에 저장하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../02-_scale_labels/design.md](../02-_scale_labels/design.md) | 각 칸 위의 번호와 오른쪽 단위, 아래쪽의 워드·바이트 번호를 확인한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../02-_scale_labels/design.md](../02-_scale_labels/design.md) | 각 칸 위의 번호와 오른쪽 단위, 아래쪽의 워드·바이트 번호를 확인한다. | 구현 완료·필수 검증 통과 | 연결 검증 전 |
| [../06-_panel_positions/design.md](../06-_panel_positions/design.md) | 도해 표식의 전체 순서와 주요 표식의 상대 위치를 대조한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../06-_panel_positions/design.md](../06-_panel_positions/design.md) | 도해 표식의 전체 순서와 주요 표식의 상대 위치를 대조한다. | 구현 완료·필수 검증 통과 | 연결 검증 전 |
| [../07-_print_frame/design.md](../07-_print_frame/design.md) | 표제 아래 선 묶음과 내부 격자의 인쇄 양식을 확인한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../07-_print_frame/design.md](../07-_print_frame/design.md) | 표제 아래 선 묶음과 내부 격자의 인쇄 양식을 확인한다. | 구현 완료·필수 검증 통과 | 연결 검증 전 |
| [../08-_print_lines/design.md](../08-_print_lines/design.md) | 도해의 원문 줄과 비교용 비공백 문자를 분리한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../08-_print_lines/design.md](../08-_print_lines/design.md) | 도해의 원문 줄과 비교용 비공백 문자를 분리한다. | 구현 완료·필수 검증 통과 | 연결 검증 전 |
| [../09-_print_crop/design.md](../09-_print_crop/design.md) | 표식과 획을 빠짐없이 포함하며 외부와 겹치지 않는 그림 범위를 정한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../09-_print_crop/design.md](../09-_print_crop/design.md) | 표식과 획을 빠짐없이 포함하며 외부와 겹치지 않는 그림 범위를 정한다. | 구현 완료·필수 검증 통과 | 연결 검증 전 |
| [../../10-spdm_figures/01-diagram/design.md](../../10-spdm_figures/01-diagram/design.md) | 같은 쪽 도해의 다섯 필드 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../../10-spdm_figures/01-diagram/design.md](../../10-spdm_figures/01-diagram/design.md) | 원문 근거를 한 그림으로 구성한다. | 구현 완료·필수 검증 통과 | 연결 검증 전 |

## 상세 동작

1. 유일하고 수평인 굵은 Figure 표제의 원문과 ID를 대조한다.
2. 인쇄 범위, 표 후보, 줄과 실제 문자를 확인한다. 눈금 그림은 칸과 표시 순서를, 그 밖의 도해는 이름 및 블록 위치를 대조한다.
3. 겹치지 않는 범위를 원래 근거와 묶어 반환한다. 인접한 두 그림의 표제와 범위가 겹치면 둘 다 사용하지 않는다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| printed-drawings-01 정상 | 같은 쪽의 큐 그림 두 개 | 각자 원래의 번호 표제와 한 개의 그림 | 두 원문과 중간 공백을 확인한다. |
| printed-drawings-02 경계·실패 | 번호 표제가 중복되거나 외부 글자가 겹침 | 해당 그림을 선택하지 않는다. | 번호·위치와 원문 ID를 바꿔 확인한다. |
