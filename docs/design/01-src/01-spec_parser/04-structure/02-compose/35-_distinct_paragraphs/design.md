# _distinct_paragraphs 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose._distinct_paragraphs`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: 저작권 고지 앞뒤와 문서 안에 동일하게 나뉜 문단이 반복되는지 확인한다.
- 호출 형태: 모듈 내부 일반 함수
- 실행 형태: 동기 일반 호출

## 범위·전제·실행 환경

[../design.md](../design.md)의 Python 3.12 가상환경을 사용한다.

## 참조 계약

- [../../../01-types/25-element/design.md](../../../01-types/25-element/design.md)의 소속과 상태·문단 계약을 따른다.
- [../../../01-types/19-textcontent/design.md](../../../01-types/19-textcontent/design.md)의 본문 표기 계약을 따른다.
- [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md)의 내용 조각의 쪽과 방향 계약을 따른다.

## 사용 조건과 보장

- 사용 전 조건: 쪽 경계에 있는 두 일반 문단의 병합 판정이 끝났으며 같은 문서의 자료만 받는다.
- 정상 완료 시 보장: 두 부분이 독립임을 확인한 경우에만 참이다. 입력을 변경하지 않는다.
- 실패 시 보장: 입력을 수정하지 않는다. 계약 위반 등 예기치 않은 예외는 호출자에게 전달한다.
- 호출자 책임: 참이면 두 문단과 다른 모든 확인 지적을 유지하며 해당 쌍의 연결 여부만 검토 대상에서 제외한다.

## 호출 정의

```python
def _distinct_paragraphs(left: Element, right: Element, breaks: dict[str, set[str]]) -> bool:
    ...
```

## 매개변수

### 필수 매개변수

- `left`
  - 타입: `Element`
  - 전달 방식: 위치 또는 이름
  - 의미: 앞쪽 마지막 문단
  - 제약: 부모 소속과 섹션 ID가 뒤 문단과 같다.
- `right`
  - 타입: `Element`
  - 전달 방식: 위치 또는 이름
  - 의미: 뒤쪽 첫 문단
  - 제약: 쪽 경계에서 합쳐지지 않은 일반 문단이다.
- `breaks`
  - 타입: `dict[str, set[str]]`
  - 전달 방식: 위치 또는 이름
  - 의미: 같은 문서 안에서 문단 간격이 확인된 문구 쌍
  - 제약: 공백 정규화 후 뒤 문단 전체가 키이고 앞 문단 전체의 집합을 값으로 쓴다.

## 반환값

독립된 문단이면 `True`, 근거가 충분하지 않으면 `False`다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/25-element/design.md](../../../01-types/25-element/design.md) | 소속과 상태·문단 | 계약·선언 | 구현 착수 전 |
| [../../../01-types/19-textcontent/design.md](../../../01-types/19-textcontent/design.md) | 본문 표기 | 계약·선언 | 구현 착수 전 |
| [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md) | 내용 조각의 쪽과 방향 | 계약·선언 | 구현 착수 전 |

## 상세 동작

1. 미확정 또는 캡션이 있는 문단, 내용 조각 중 방향이 수평 0도가 아닌 조각이 있는 문단은 거짓이다. 두 본문의 앞뒤 공백은 빼고 내부 연속 공백을 한 칸으로 바꾼다.
2. 양쪽이 보조 자료이며 앞부분이고 섹션이 없으면 다음 세 경우만 판정한다. 저작권 고지문은 Copyright ©와 공백, 1900~2099년의 네 자리 ASCII 연도, 공백, Trusted Computing Group, Incorporated. Disclaimers, Notices, and License Terms와 한 칸으로 시작하고 마침표로 끝난다.
3. 첫 쪽의 발행 표기 PUBLISHED Copyright © TCG와 공백 뒤에 고지문과 같은 연도가 있으면 그 표기와 다음 쪽의 고지문은 별개다. 둘째 쪽의 고지문과 다음 쪽의 한 조각 제목 Change History 또는 Revision History도 별개다. 전체 표기와 대소문자를 대조한다.
4. 앞부분의 첫 쪽에서 한 조각인 `Please send comments to info@nvmexpress.org`가 끝나고 둘째 쪽이 `NVM Express®`와 공백 한 칸으로 시작할 수 있다. 다음에 `Management Interface revision <버전> specification`, `Base Specification revision <버전> is`, `NVM Command Set Specification is` 중 하나와 `available for download at http://nvmexpress.org.`가 한 칸 간격으로 이어지고 그 뒤에 공백이 오거나 문단이 끝나면 독립이다. 버전은 ASCII 십진수 두 개를 마침표로 연결한 표기다.
5. 그 밖에는 확정된 섹션에 속하고 두 문단이 모두 40자 이상이며 앞 문단은 마침표·느낌표·물음표 중 하나로 끝나고 뒤 문단은 대문자로 시작해야 한다. 아래 예외를 먼저 확인하고, 그 밖에는 뒤 문단 전체가 같은 쌍을 breaks에서 찾는다. 그중 앞 문단 끝 40자가 같은 쌍이 있으면 참이다. 두 앞 문단이 각각 80자 이상이며 여덟 낱말 이상일 때는 첫 40자와 마지막 네 낱말이 모두 같아도 참이다.
   - 뒤 문단이 ASCII 대문자와 영숫자 및 공백 50자 이상, 공백 한 칸 및 Write Counter for RPMB target 0과 마침표, 공백, ASCII 대문자로 시작하는 경우다. 마침표까지 80자 이상이고 같은 첫 문장과 그 뒤 공백까지 일치하는 키가 있으며 그 키의 앞 문단 중 하나의 끝 40자가 일치하면 뒤 문단의 나머지가 달라도 독립이다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| separate-notice | 같은 해의 표지와 고지문, 고지문과 다음 이력 제목 및 유사한 문단 | 위치·종결·표기·판본 연도 조건이 맞은 경우에만 참이다. | Opal·Core 앞 세 쪽과 연도·고지·제목·소속이 다른 경우를 대조한다. |
| separate-cover | NVM Express의 수신 주소에 이어지는 공개 안내와 변형 | 같은 위치·주소와 규격명·버전·배포처를 확인한 경우만 참이다. | Base·MI·NVM Command의 첫 두 쪽과 비슷한 서문·본문을 비교한다. |
| separate-cache | 문단 경계가 같은 별도 절, 끝이나 시작 부분만 유사한 문단 | 뒤 문단 전체와 앞 문단 끝 또는 처음과 끝의 반복 근거가 모두 필요하다. | 길이 경계와 한 글자 차이, 대소문자·공백·방향 및 미확정 문단을 비교한다. |
| separate-target | 첫 문장은 같고 그 뒤 설명은 다른 RPMB 문단 | 긴 첫 문장과 앞 문단 끝의 반복이 확인되면 참이다. | Base 418~420쪽에서 문장·대상 번호·문단 간격 및 반복 근거를 대조한다. |
