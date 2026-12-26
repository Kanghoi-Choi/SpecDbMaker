# spec_parser.structure.spdm_figures._certificate_models 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.spdm_figures._certificate_models`
- 구현 위치: [../../../../../../../src/spec_parser/structure/spdm_figures.py](../../../../../../../src/spec_parser/structure/spdm_figures.py)
- 동작: 서로 다른 세 인증서 모델의 상자와 이름, 화살표의 순서를 확인한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출. 제너레이터가 아니다.

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md#범위전제실행-환경)의 Python 3.12 가상환경과 도구 버전을 적용한다.

## 참조 계약

- [../01-diagram/design.md](../01-diagram/design.md)의 `Diagram` 보존할 영역과 표제 및 원문 근거
- [../02-_rectangles/design.md](../02-_rectangles/design.md)의 도해 안 상자 확인
- [../03-_chain_arrows/design.md](../03-_chain_arrows/design.md)의 상자 사이의 연결 확인

## 사용 조건과 보장

- 사용 전 조건: 모든 원문 자료는 한 문서에서 읽은 가시 좌표와 식별자를 유지한다.
- 정상 완료 시 보장: 지정한 모든 조건을 만족할 때에만 참이다.
- 실패 시 보장: 근거가 모자라거나 충돌하면 거짓이다. 예기치 않은 내부 예외는 호출자에게 전달한다.
- 호출자 책임: 입력 자료를 보존하고 보류 시 기존 후보를 사용한다.

## 호출 정의

```python
def _certificate_models(diagram: Diagram) -> bool:
    ...
```

모듈 함수이므로 암묵적인 수신 객체가 없다. 모든 인자는 선언 순서를 따르며 생략할 수 없다.

## 매개변수

### 필수 매개변수

- `diagram`
  - 타입: `Diagram`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 해당 쪽과 표제의 위치 및 간섭을 확인한 그림 후보

## 반환값

- 정확한 타입: `bool`
- 지정한 모든 조건을 만족할 때에만 참이다.
- 근거가 모자라거나 충돌하면 거짓이다.

## 상태·외부 변화

입력과 그 내부 자료를 변경하지 않는다. 파일이나 네트워크에 접근하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../01-diagram/design.md](../01-diagram/design.md) | `Diagram` 보존할 영역과 표제 및 원문 근거 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../02-_rectangles/design.md](../02-_rectangles/design.md) | 도해 안 상자 확인 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../02-_rectangles/design.md](../02-_rectangles/design.md) | 도해 안 상자 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../03-_chain_arrows/design.md](../03-_chain_arrows/design.md) | 상자 사이의 연결 확인 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../03-_chain_arrows/design.md](../03-_chain_arrows/design.md) | 상자 사이의 연결 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. 실제 표 후보가 없고 127획과 31줄이어야 한다. [../02-_rectangles/design.md](../02-_rectangles/design.md)에 도해의 모든 선을 주어 전체 외곽을 뺀 상자 18개를 모은다. 위에서 처음 세 개를 가로 순서로 정렬한다. 가로 범위가 겹치거나 맞닿으면 안 되며 상단 높이 차이는 1포인트 이하다.
2. 왼쪽부터 DeviceCert, AliasCert, GenericCert에 Model을 붙인 제목을 사용한다. 각 제목과 가로 중심 차이가 0.05포인트 미만인 상자를 열로 모은다. 맨 위는 제목이고 다음은 Root CA, Intermediate CA, 말줄임표 세 점이다. 첫 열은 Device Certificate, 가운데는 Device Certificate CA, Alias Intermediate CA, 말줄임표 세 점, Alias Certificate, 마지막 열은 Generic Leaf Certificate로 끝나야 한다.
3. 각 열은 예상한 이름 수만큼의 상자를 가지며 위아래가 맞닿거나 겹치지 않아야 한다. 열과 도해의 전체 획을 [../03-_chain_arrows/design.md](../03-_chain_arrows/design.md)에 넘겨 참이어야 한다.
4. 각 상자 안에 좌우 끝과 세로 중심이 경계를 제외하고 들어오는 줄의 원문 양끝 공백을 제거한 후 위에서 아래로 한 칸씩 띄어 잇는다. 기대한 이름과 정확히 같아야 한다. 제목 상자의 줄만 굵어야 하며 모든 줄 ID를 한 번씩만 사용한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| models-chain | 세 종류의 모델과 열마다 다른 하단 상자 | 원래 도해만 참 | 합자·말줄임표·열 이름과 그림 안 문자의 누락과 중복을 비교한다. |
| models-table | 같은 단어를 포함한 격자 후보 | 거짓 | 실제 표 후보를 추가하거나 도형·상자 수를 변경한다. |
