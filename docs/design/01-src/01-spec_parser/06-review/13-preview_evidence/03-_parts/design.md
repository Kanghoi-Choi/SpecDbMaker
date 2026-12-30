# spec_parser.review.preview_evidence._parts 설계

상위 [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.review.preview_evidence._parts`
- 구현 위치: [../../../../../../../src/spec_parser/review/preview_evidence.py](../../../../../../../src/spec_parser/review/preview_evidence.py)
- 동작: 변경 대상 한 개가 실제로 보유한 원문 위치를 모은다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출

## 범위·전제·실행 환경

[../design.md](../design.md)의 실행 환경을 따른다. 호출할 때 필요한 값은 아래 매개변수로 받는다.

## 참조 계약

- [../design.md](../design.md) · 수정 전 원문 조각과 지적별 근거 대조
- [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md) · 원문 쪽·위치·문자 ID·전사·역할·회전
- [../../../01-types/27-documentdata/design.md](../../../01-types/27-documentdata/design.md) · 판독 문서가 가진 객체와 원문 조각

## 사용 조건과 보장

- 사용 전 조건: 아래 매개변수에 지정한 값과 참조 계약을 따른다.
- 정상 완료 시 보장: 쪽 여백·제외 조각, 섹션 기준 조각, 요소와 하위 셀 조각 또는 자료 영역을 원래 순서로 반환한다.
- 실패 시 보장: 저장·렌더링을 하지 않는다. 계약에 맞지 않는 입력의 오류를 호출자에게 전달한다.
- 호출자 책임: 검사에 실패한 중간 값을 결과에 포함하지 않는다.

## 호출 정의

```python
def _parts(item: PageData | Section | Element | RegionRequest | None) -> tuple[Fragment, ...]:
```

암묵적으로 전달되는 인자는 없다.

## 매개변수

### 필수 매개변수

| 이름 | 타입 | 전달 방식 | 의미·제약 |
| --- | --- | --- | --- |
| `item` | `PageData \| Section \| Element \| RegionRequest \| None` | 위치 또는 이름 | 삭제 후 또는 추가 전 대상은 None이다. |

## 반환값

`tuple[Fragment, ...]` · 쪽 여백·제외 조각, 섹션 기준 조각, 요소와 하위 셀 조각 또는 자료 영역을 원래 순서로 반환한다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md) | 원문 쪽·위치·문자 ID·전사·역할·회전 | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |
| [../../../01-types/27-documentdata/design.md](../../../01-types/27-documentdata/design.md) | 판독 문서가 가진 객체와 원문 조각 | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |

## 상세 동작

1. 쪽이면 여백 번호와 제외 조각을 결합한다. 섹션이면 anchor 한 개, 영역이면 해당 쪽·사각형만 있는 evidence를 한 개 쓴다.
2. 요소면 자체 조각 뒤에 표의 각 셀 조각을 순서대로 잇는다. 대상이 없으면 빈 튜플이다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| _parts-1 문자 없는 영역 | PDF·PNG 요청 | 문자 ID와 전사를 만들지 않는다. | 반환 조각의 위치와 빈 필드를 대조한다. |
