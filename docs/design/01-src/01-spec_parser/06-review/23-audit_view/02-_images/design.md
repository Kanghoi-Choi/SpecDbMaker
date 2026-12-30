# spec_parser.review.audit_view._images 설계

상위 문서는 [../design.md](../design.md)이다.

## 요약

- 종류는 일반 함수이다.
- 이름은 `spec_parser.review.audit_view._images`이고 구현 위치는 [../../../../../../../src/spec_parser/review/audit_view.py](../../../../../../../src/spec_parser/review/audit_view.py)이다.
- 같은 원문임을 먼저 확인한 다음 표본 위치의 그림만 만든다.
- 수신 객체 없이 동기적으로 호출한다. 중간 값을 산출하지 않는다.

## 범위·전제·실행 환경

Python 3.12 가상환경에서 [../design.md](../design.md)의 경계를 따른다.

## 참조 계약

- [../../22-audit/04-reviewaudit/design.md](../../22-audit/04-reviewaudit/design.md)에서 예외 및 표본 계약을 따른다.
- [../../../03-pdf_source/03-__init__/02-render_regions/design.md](../../../03-pdf_source/03-__init__/02-render_regions/design.md)에서 원문 그림 생성 계약을 따른다.
- [../../../01-types/12-regionrequest/design.md](../../../01-types/12-regionrequest/design.md)에서 위치·형식·식별자 계약을 따른다.
- [../12-_png/design.md](../12-_png/design.md)에서 원문 영역의 실제 PNG 확인과 인코딩 계약을 따른다.
- [../../../01-types/13-assetresult/design.md](../../../01-types/13-assetresult/design.md)에서 영역 결과와 성공·실패 구분 계약을 따른다.

## 사용 조건과 보장

- 사용 전 review_audit에서 얻은 현재 결과를 사용한다. 원문을 함께 표시할 때는 동일한 판본의 PDF 전체 바이트가 필요하다.
- 원문 쪽과 영역별 PNG의 Base64 문자열이다. 그림이 없는 영역의 실패는 빈 문자열로 구분한다.
- 원문 지문이나 반환한 영역의 연결이 다르면 ValueError로 보고서 생성을 중단한다. 외부에 게시하거나 검수 결과를 변경하지 않는다.
- 원문과 검사 사유가 포함될 수 있으므로 보관과 공유는 사용자가 결정한다. 현재 평가가 바뀌면 다시 만든다.

## 호출 정의

```python
def _images(report: ReviewAudit, source_bytes: bytes | None) -> dict[tuple[int, Box], str]:
    ...
```

암묵적으로 전달하는 인자와 가변 인자는 없다.

## 매개변수

### 필수 매개변수

| 이름 | 타입 | 전달 방식 | 의미·제약 |
| --- | --- | --- | --- |
| `report` | `ReviewAudit` | 위치 또는 이름 | 한 번 계산한 검수 목록 |
| `source_bytes` | `bytes \| None` | 위치 또는 이름 | 원문 영역도 함께 표시할 때만 동일한 PDF 바이트 |

## 반환값

반환 타입은 `dict[tuple[int, Box], str]`이다. 원문 쪽과 영역별 PNG의 Base64 문자열이다. 그림이 없는 영역의 실패는 빈 문자열로 구분한다.

## 상태·외부 변화

메모리에서 문자열을 생성한다. 추가 검수, 저장·승인·수정 또는 원문 전송을 실행하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../22-audit/04-reviewaudit/design.md](../../22-audit/04-reviewaudit/design.md) | 예외 및 표본 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../03-pdf_source/03-__init__/02-render_regions/design.md](../../../03-pdf_source/03-__init__/02-render_regions/design.md) | 원문 그림 생성 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/12-regionrequest/design.md](../../../01-types/12-regionrequest/design.md) | 위치·형식·식별자 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../12-_png/design.md](../12-_png/design.md) | 원문 영역의 실제 PNG 확인과 인코딩 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/13-assetresult/design.md](../../../01-types/13-assetresult/design.md) | 영역 결과와 성공·실패 구분 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |

## 상세 동작

1. PDF가 없으면 빈 색인이다. 주어지면 원문 지문이 맞아야 한다. 표본에 포함된 물리적 위치의 중복을 없앤다.
2. 서로 다른 영역에 일련 ID를 부여하고 PNG만 한 번에 요청한다. 개수·순서·ID·형식을 확인한다.
3. 그림 생성에 실패한 영역은 빈 문자열로 두고 나머지는 PNG인지 확인한 뒤 Base64로 인코딩한다. 위치가 다르면 중단한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| 01 위치 | 같은 쪽의 다른 표와 병합된 반복 쪽 | 서로 다른 원문 위치만 일대일로 그림 생성 | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
| 02 원문 불일치 | 지문과 다른 PDF, 빈 표본 | ValueError이고 영역 생성 요청 없음 | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
| 03 생성 실패 | 한 쪽만 변환 실패 | 그 위치만 빈 문자열 | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
| 04 불완전한 그림 | PNG 서명만 있거나 잘린 결과 또는 bytes가 아닌 자료 | ValueError로 중단 | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
