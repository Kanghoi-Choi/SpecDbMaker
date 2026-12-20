# spec_parser.structure.layout._operation_steps 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.layout._operation_steps`
- 구현 위치: [../../../../../../../src/spec_parser/structure/layout.py](../../../../../../../src/spec_parser/structure/layout.py)
- 동작: NVMe Base에서 두 쪽에 걸친 재설정 다섯 단계와 실제 절 제목을 구분한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출. 제너레이터가 아니다.

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md#범위전제실행-환경)의 Python 3.12 가상환경과 도구 버전을 적용한다.

## 참조 계약

- [../../../01-types/10-page/design.md](../../../01-types/10-page/design.md)의 `Page` 한 페이지의 추출 결과
- [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md)의 `Line` 배치 분석의 줄
- [../../../01-types/09-headinghint/design.md](../../../01-types/09-headinghint/design.md)의 `HeadingHint` 북마크의 섹션 단서
- [../75-_step_rows/design.md](../75-_step_rows/design.md)의 NVMe 재설정 절차 한 쪽에서 번호 순서와 앞 동작의 끝을 원문으로 확인한다.

## 사용 조건과 보장

- 사용 전 조건: 두 쪽 모두 표 판독과 배치를 마쳤고 목차 쪽이 아니다.
- 정상 완료 시 보장: 책갈피와 절차 문구, 배치가 모두 맞을 때 단계 제목 다섯 줄과 첫 단계의 다음 한 줄의 ID를 반환한다.
- 실패 시 보장: 근거를 갖추지 못하면 빈 집합이다. 예상하지 않은 내부 예외는 전달한다.
- 호출자 책임: 입력 계약을 지키고 결과와 입력의 내부 자료를 불변으로 취급한다.

## 호출 정의

```python
def _operation_steps(
    first: Page, second: Page, upper: tuple[Line, ...], lower: tuple[Line, ...],
    outline: tuple[HeadingHint, ...], contents: set[str],
) -> set[str]:
    ...
```

암묵적인 수신 객체와 기본값·가변 인자가 없다. 모든 인자는 위치 또는 이름으로 제공한다.

## 매개변수

### 필수 매개변수

- `first`
  - 타입: `Page`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 첫 원문 쪽
- `second`
  - 타입: `Page`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 다음 원문 쪽
- `upper`
  - 타입: `tuple[Line, ...]`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 첫 쪽의 남은 전체 줄
- `lower`
  - 타입: `tuple[Line, ...]`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 다음 쪽의 남은 전체 줄
- `outline`
  - 타입: `tuple[HeadingHint, ...]`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 문서의 책갈피
- `contents`
  - 타입: `set[str]`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 보호할 목차 제목과 문구

## 반환값

- 정확한 타입: `set[str]`
- 책갈피와 절차 문구, 배치가 모두 맞을 때 단계 제목 다섯 줄과 첫 단계의 다음 한 줄의 ID를 반환한다.
- 근거를 갖추지 못하면 빈 집합이다. 예상하지 않은 내부 예외는 전달한다.

## 상태·외부 변화

입력의 내부 값까지 보존하고 지역 자료만 만든다. 파일·네트워크와 전역 상태에 영향을 주지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/10-page/design.md](../../../01-types/10-page/design.md) | `Page` 한 페이지의 추출 결과 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md) | `Line` 배치 분석의 줄 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/09-headinghint/design.md](../../../01-types/09-headinghint/design.md) | `HeadingHint` 북마크의 섹션 단서 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../75-_step_rows/design.md](../75-_step_rows/design.md) | NVMe 재설정 절차 한 쪽에서 번호 순서와 앞 동작의 끝을 원문으로 확인한다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../75-_step_rows/design.md](../75-_step_rows/design.md) | 두 쪽의 순서·인쇄 및 직전 절차 문구 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. 연속된 정상 쪽이며 전체 책갈피 중 두 쪽 안의 유일한 항목이 첫 쪽의 Cross-Controller Reset Operation Processing이다. 이 번호는 0으로 시작하지 않는 양의 정수 네 개를 점으로 이은 값으로 문서에서 한 번만 나오고 실제 제목 문구도 두 쪽에 한 번만 나온다.
2. 두 쪽에서 각각 여섯 줄 중 세 줄씩 확인한다. 1번은 Determine whether the NVM subsystem is able to validate 뒤에 목적어가 오고 and 뒤에서 다음 줄로 넘어가 마침표로 끝난다. 3번의 Validate 뒤 목적어와 정확히 같다.
3. 2번은 작업 권한을 묻고 4번은 Controller Level Reset (CLR) 시작, 5번은 Cross-Controller Reset operation 완료 문구다. 세 단계의 설명은 각각 Determine whether the operation is authorized., Initiate a Controller Level Reset (CLR). 및 Complete the Cross-Controller Reset operation.이다. 실제 끝 공백은 한 칸이다. 여섯 줄 ID는 모두 다르고 크기 차이는 첫 단계와 0.01pt에 반올림 오차 1e-9pt를 더한 값 이내다.
4. 각 줄 공백을 정리하고 번호 뒤 점과 마지막 점의 유무를 조합한 문구 중 하나라도 목차에 있으면 모든 결정을 보류한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| _operation_steps-01 연결 | 한 절 안에서 두 쪽으로 넘어간 다섯 처리 단계 | 단계와 첫 줄 이음의 ID 여섯 개를 반환한다. | 2.3·2.4의 실제 순서 및 목차·책갈피를 대조한다. |
| _operation_steps-02 보류 | 제목과 같은 목차·겹치는 책갈피·누락·다른 목적어·다른 쪽 | 빈 집합이다. | 증거를 하나씩 달리하여 모든 항목이 보류되는지 확인한다. |
