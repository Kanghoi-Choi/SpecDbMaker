# is_table_object 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `is_table_object`
- 구현 위치: [../../../../../../../src/spec_parser/pdf_source/read.py](../../../../../../../src/spec_parser/pdf_source/read.py)
- 역할: 표 후보 탐지에 사용할 선·테두리 객체를 선택한다.

- 호출 형태: 일반 함수; 암묵적 수신 객체는 없다.
- 실행 형태: 동기 호출; 제너레이터가 아니다.

## 참조 계약

- [../02-read_source/design.md](../02-read_source/design.md): 표 후보 탐지·예외 기록.

## 사용 조건과 보장

- 사용 전 조건: 아래 매개변수와 참조 자료형의 제약을 만족한다.
- 정상 완료 시 보장: 표 후보 탐지에 사용할 선·테두리 객체를 선택한다.
- 실패 시 보장: 입력을 바꾸지 않고 ValueError를 전달한다. read_source가 이를 표 후보 추출 실패 지적으로 변환한다.
- 호출자 책임: 반환값을 후속 처리에 전달하고 구현 계약 오류를 정상 결과로 취급하지 않는다.

## 호출 정의

```python
def is_table_object(obj: dict[str, object]) -> bool:
    ...
```

모든 인자는 선언 순서의 위치 또는 이름으로 전달한다. 기본값·가변 인자는 없고 None 허용도 생략 허용이 아니다.

## 매개변수

### 필수 매개변수

- `obj`: `dict[str, object]`. pdfplumber Page.filter가 전달하는 원문 객체 사전.

## 반환값

- 정확한 타입: `bool`.
- 상세 동작에서 정한 순서·값을 반환하며 파일이나 열린 자원을 포함하지 않는다.

## 상태·외부 변화

호출 지역 값만 생성한다. 파일·네트워크·시각·난수·전역 캐시를 사용하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../02-read_source/design.md](../02-read_source/design.md) | 표 후보 탐지·예외 기록 | 계약 확정·선언 준비 | 구현 착수 전 |

## 상세 동작

1. obj는 사전이고 object_type은 문자열이어야 한다. 위반은 ValueError("TABLE_OBJECT")다.
2. object_type이 "rect"가 아니면 true를 반환한다. 문자·선·곡선 등 기존 객체를 유지한다.
3. rect의 stroke·fill은 bool, width·height는 bool이 아닌 유한한 0 이상 숫자여야 한다. 누락·위반은 ValueError("TABLE_OBJECT")다.
4. stroke=true이면 true다. fill=true이고 0<min(width,height)≤1포인트이며 max(width,height)≥3포인트인 얇은 채움 막대도 true다. 그 밖의 rect는 false다. 색상·스펙 종류로 경계를 추측하지 않는다.
5. 입력은 수정하지 않는다. false는 표 탐지용 뷰에서만 제외한다는 뜻이며 원문·페이지 렌더링·문자·도형 증거를 삭제하지 않는다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| is_table_object-01 | 넓은 채움 배경 사각형; stroke=false | false; 배경 경계를 셀 경계로 사용하지 않음 | 고정값·고정 하위 반환·오류를 주입해 대조한다. |
| is_table_object-02 | 0.48×83포인트 채움 테두리 또는 stroke=true 사각형 | true; 테두리 유지 | 고정값·고정 하위 반환·오류를 주입해 대조한다. |
| is_table_object-03 | 일반 문자·선·곡선 | true | 고정값·고정 하위 반환·오류를 주입해 대조한다. |
| is_table_object-04 | rect 크기 비유한수·필수 필드 누락 | ValueError; read_source에서 TABLE_CANDIDATE_FAILED로 기록 | 고정값·고정 하위 반환·오류를 주입해 대조한다. |
| table-border-threshold | 두께 1/1.01, 길이 3/2.99인 stroke=false 채움 막대 | (1,3)만 통과; 원문 데이터는 불변 | 고정 자료·실패 주입으로 값·순서·입력 불변을 대조한다. |
