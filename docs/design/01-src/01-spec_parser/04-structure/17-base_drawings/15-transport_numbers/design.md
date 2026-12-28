# spec_parser.structure.base_drawings.transport_numbers 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.base_drawings.transport_numbers`
- 구현 위치: [../../../../../../../src/spec_parser/structure/base_drawings.py](../../../../../../../src/spec_parser/structure/base_drawings.py)
- 동작: Identify 명령 아래의 PCIe·Fabrics 두 절에 대응하는 번호 이미지를 함께 찾는다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출

## 범위·전제·실행 환경

[../design.md](../design.md)의 Python 3.12 가상환경을 사용한다. 가시 쪽의 좌표와 거리는 포인트 단위다.

## 참조 계약

- [../../../01-types/24-section/design.md](../../../01-types/24-section/design.md)의 `Section` 계약을 따른다.
- [../../../01-types/31-layout/design.md](../../../01-types/31-layout/design.md)의 `Layout` 계약을 따른다.
- [../../../01-types/07-imagebox/design.md](../../../01-types/07-imagebox/design.md)의 `ImageBox` 계약을 따른다.

## 사용 조건과 보장

- 사용 전 조건: 대상 절을 제한하지 않은 NVMe Base에서 일반 번호 그림 대조와 같은 배치와 절 목록을 전달한다.
- 정상 완료 시 보장: 두 절 ID를 원래 이미지에 대응시킨 새 사전을 돌려준다.
- 실패 시 보장: 하나라도 확인되지 않으면 빈 사전을 돌려준다. 예기치 않은 내부 예외는 호출자에게 전달한다.
- 호출자 책임: 근거가 부족하면 원래 자료와 지적을 유지한다.

## 호출 정의

```python
def transport_numbers(layout: Layout, sections: list[Section]) -> dict[str, ImageBox]:
    ...
```

암묵적인 수신 객체는 없다. 매개변수는 선언 순서대로 사용하며 생략할 수 없다.

## 매개변수

### 필수 매개변수

- `layout`
  - 타입: `Layout`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 원문 순서로 쪽을 보관하고 쪽별 제목 후보와 PDF 책갈피를 가진 배치다.
- `sections`
  - 타입: `list[Section]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 절별 상위 경로가 만들어진 원문 순서의 절 목록이다.

## 반환값

- 정확한 타입: `dict[str, ImageBox]`
- 두 절 ID를 원래 이미지에 대응시킨 새 사전을 돌려준다.
- 하나라도 확인되지 않으면 빈 사전을 돌려준다.

## 상태·외부 변화

입력과 하위 객체를 변경하지 않는다. 호출별 지역 자료만 사용하고 외부에 저장하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../14-_transport_image/design.md](../14-_transport_image/design.md) | 전송 방식 제목 왼쪽의 번호 이미지와 본문의 상대 위치 및 주변의 여백을 확인한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../14-_transport_image/design.md](../14-_transport_image/design.md) | 전송 방식 제목 왼쪽의 번호 이미지와 본문의 상대 위치 및 주변의 여백을 확인한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. Memory-Based Transport Identify Data Structures (PCIe)와 Message-Based Transport Identify Data Structures (Fabrics)가 앞뒤 공백을 포함해 한 번씩 이 순서로 있는지 확인한다.
2. 공통 상위 번호는 5로 시작하고 한 자리와 두 자리 번호가 이어진다. 그 아래 3번과 4번 절은 한 쪽을 사이에 두고 나타난다. 관련 쪽의 표 후보 추출 실패가 있으면 제외한다.
3. 공통 상위 세 단계에서 확정한 번호와 ID 경로가 맞고 바로 위 제목이 Identify command인지 확인한다. 두 절 모두 별도의 유일한 ID·번호·책갈피, 공통 상위 절 ID와 일치하는 경로가 필요하다.
4. 두 쪽의 절 번호 이미지가 각각 확인될 때만 둘을 함께 반환한다. 다섯째 깊이에서 같은 번호가 다시 인쇄되더라도 그 하위 절의 소속이나 표의 경계는 바꾸지 않는다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| transport-numbers-01 정상 | 신판 네 판의 확정된 Identify 절 경로와 PCIe·Fabrics 두 제목 | 사전에 두 항목이 있다. | 번호 위치, 머리의 글자 ID와 두 도입 문장, 앞뒤 표와 하위 절 지적을 대조한다. |
| transport-numbers-02 경계·실패 | 상위 절 미확정, 두 제목 중 하나의 중복 또는 절단, 구판의 직접 인쇄된 CNS 14h·15h | 빈 사전이다. | 한쪽만 판정되지 않는지, 다른 번호 그림은 그대로인지 확인한다. |
