# spec_parser.structure.base_drawings.panel_boundary 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.base_drawings.panel_boundary`
- 구현 위치: [../../../../../../../src/spec_parser/structure/base_drawings.py](../../../../../../../src/spec_parser/structure/base_drawings.py)
- 동작: 도해 인접 문단과 기호로 새로 시작하는 목록 항목의 경계를 구별한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출

## 범위·전제·실행 환경

[../design.md](../design.md)의 Python 3.12 가상환경을 사용한다. 가시 쪽의 좌표와 거리는 포인트 단위다.

## 참조 계약

- [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md)의 `LayoutPage` 계약을 따른다.
- [../../../01-types/25-element/design.md](../../../01-types/25-element/design.md)의 `Element` 계약을 따른다.

## 사용 조건과 보장

- 사용 전 조건: NVMe Base 전체 범위의 실제 경계 요소와 각자의 원문 쪽을 전달한다.
- 정상 완료 시 보장: 표제와 본문, 순서가 맞는 독립 문단·항목이면 참이다.
- 실패 시 보장: 한 문장 또는 같은 항목이 이어질 여지가 있으면 거짓이다. 예기치 않은 내부 예외는 호출자에게 전달한다.
- 호출자 책임: 근거가 부족하면 원래 자료와 지적을 유지한다.

## 호출 정의

```python
def panel_boundary(left: Element, right: Element, previous: LayoutPage, following: LayoutPage) -> bool:
    ...
```

암묵적인 수신 객체는 없다. 매개변수는 선언 순서대로 사용하며 생략할 수 없다.

## 매개변수

### 필수 매개변수

- `left`
  - 타입: `Element`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 앞쪽의 끝 요소다.
- `right`
  - 타입: `Element`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 뒤쪽의 첫 요소다.
- `previous`
  - 타입: `LayoutPage`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 끝 요소가 놓인 원문 쪽이다.
- `following`
  - 타입: `LayoutPage`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 첫 요소가 놓인 원문 쪽이다.

## 반환값

- 정확한 타입: `bool`
- 표제와 본문, 순서가 맞는 독립 문단·항목이면 참이다.
- 한 문장 또는 같은 항목이 이어질 여지가 있으면 거짓이다.

## 상태·외부 변화

입력과 하위 객체를 변경하지 않는다. 호출별 지역 자료만 사용하고 외부에 저장하지 않는다.

## 상세 동작

1. 같은 크기의 인접 쪽과 같은 절의 수평 원문에서 확실한 문단·목록 한 쌍만 허용한다. 앞 끝은 높이 85% 이후, 뒤 시작은 12% 이내다.
2. 각각 기호로 시작한 별도 메타데이터와 PRP·SGL 목록 항목은 앞쪽의 공유 큐 그림과 함께 대조한다.
3. 명령 집합 문단과 독립된 큐 생성 문단은 다음 쪽 두 도해의 대응을, 매체 단위 문단과 할당 목록 소개는 다음 쪽의 첫 항목과 서브시스템 그림을 대조한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| panel-boundary-01 정상 | 독립 문단과 그 아래 두 큐 그림 | 참 | 쪽 경계의 주제와 표제를 확인한다. |
| panel-boundary-02 경계·실패 | 목록 기호나 대응 표제가 없는 경우 | 거짓 | 연결 후보 판정이 그대로인지 확인한다. |
