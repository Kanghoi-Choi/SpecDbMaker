# spec_parser.review.preview_evidence.change_pairs 설계

상위 [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.review.preview_evidence.change_pairs`
- 구현 위치: [../../../../../../../src/spec_parser/review/preview_evidence.py](../../../../../../../src/spec_parser/review/preview_evidence.py)
- 동작: 변경을 요청한 객체의 수정 전후 값을 순서대로 연결한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출

## 범위·전제·실행 환경

[../design.md](../design.md)의 실행 환경을 따른다. 호출할 때 필요한 값은 아래 매개변수로 받는다.

## 참조 계약

- [../design.md](../design.md) · 수정 전 원문 조각과 지적별 근거 대조
- [../../../01-types/27-documentdata/design.md](../../../01-types/27-documentdata/design.md) · 판독 문서가 가진 객체와 원문 조각
- [../../../01-types/40-change/design.md](../../../01-types/40-change/design.md) · 컬렉션·키별 전체 값과 변경 방식

## 사용 조건과 보장

- 사용 전 조건: 저장 묶음의 검증된 현재 값과 아래 입력을 준비한다.
- 정상 완료 시 보장: 각 요청에 대해 같은 컬렉션·키의 기존 값을 앞에, 요청 값을 뒤에 둔다. 없던 값은 delete와 None으로 나타낸다.
- 실패 시 보장: 검증된 수정안이 전제다. 잘못된 인자의 오류를 호출자에게 전달하며 외부 상태를 변경하지 않는다.
- 호출자 책임: 반환된 정보를 원문과 대조하며 근거 선택만으로 처리 기록을 변경하지 않는다.

## 호출 정의

```python
def change_pairs(document: DocumentData, corrections: CorrectionSet) -> tuple[tuple[Change, Change], ...]:
```

암묵적으로 전달되는 인자는 없다.

## 매개변수

### 필수 매개변수

| 이름 | 타입 | 전달 방식 | 의미·제약 |
| --- | --- | --- | --- |
| `document` | `DocumentData` | 위치 또는 이름 | 수정 전 또는 후보의 검증된 문서 |
| `corrections` | `CorrectionSet` | 위치 또는 이름 | 검사한 수정안 전체 |

## 반환값

`tuple[tuple[Change, Change], ...]` · 각 요청에 대해 같은 컬렉션·키의 기존 값을 앞에, 요청 값을 뒤에 둔다. 없던 값은 delete와 None으로 나타낸다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/27-documentdata/design.md](../../../01-types/27-documentdata/design.md) | 판독 문서가 가진 객체와 원문 조각 | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |
| [../../../01-types/40-change/design.md](../../../01-types/40-change/design.md) | 컬렉션·키별 전체 값과 변경 방식 | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |

## 상세 동작

1. 네 컬렉션의 객체를 페이지 번호·섹션 ID·요소 ID·영역 ID로 각각 색인한다.
2. 변경 요청 순서대로 해당 위치의 이전 값을 찾는다. 존재하면 put과 기존 값, 없으면 delete와 None을 지정한 Change를 만들어 요청과 짝짓는다. 같은 값의 명시적 put도 생략하지 않는다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| change_pairs-1 추가와 삭제 | 두 종류의 변경과 재생성 | 빈 쪽의 None과 명시적 put을 모두 보존한다. | 생성한 쌍과 원본을 대조한다. |
