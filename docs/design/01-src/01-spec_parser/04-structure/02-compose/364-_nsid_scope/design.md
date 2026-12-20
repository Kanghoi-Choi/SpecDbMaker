# spec_parser.structure.compose._nsid_scope 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose._nsid_scope`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: 표 후보로 겹친 두 NSID 적용 범위 예시의 표제·이미지·문자·도해를 확인한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출. 제너레이터가 아니다.

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md#범위전제실행-환경)의 Python 3.12 가상환경과 도구 버전을 적용한다.

## 참조 계약

- [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md)의 `LayoutPage` 한 페이지의 배치 분석 결과
- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)의 `Box` 가시 페이지 위치의 네 좌표
- [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md)의 `Char` PDF에서 직접 추출한 문자
- [../360-_nsid_words/design.md](../360-_nsid_words/design.md)의 NSID 적용 범위 그림의 범례·포트·예약 상태를 세 구간의 원문과 대조한다.
- [../361-_nsid_positions/design.md](../361-_nsid_positions/design.md)의 NSID 그림의 범례·제어기·예약과 네임스페이스 번호가 알맞은 인쇄 위치에 있는지 확인한다.
- [../362-_nsid_images/design.md](../362-_nsid_images/design.md)의 NSID 도해에 속한 배경 일곱 곳의 식별자와 인쇄 영역을 대조한다.
- [../363-_nsid_strokes/design.md](../363-_nsid_strokes/design.md)의 NSID 적용 범위 예시의 외곽·예약 타원 다섯 개와 명령 및 진행 범위 화살표를 확인한다.

## 사용 조건과 보장

- 사용 전 조건: 원본 선과 셀을 함께 담은 미확정 영역이며 다른 상위·하위 요소가 없다.
- 정상 완료 시 보장: 두 종류의 확인된 번호 그림 표제와 내용 및 인쇄 구성에만 참이다.
- 실패 시 보장: 근거가 하나라도 맞지 않으면 거짓이다. 예상하지 않은 내부 예외는 전달한다.
- 호출자 책임: 입력 계약을 지키고 결과와 입력의 내부 자료를 불변으로 취급한다.

## 호출 정의

```python
def _nsid_scope(
    page: LayoutPage, box: Box, title: str, chars: tuple[Char, ...], ids: tuple[str, ...], counts: tuple[int, ...],
) -> bool:
    ...
```

암묵적인 수신 객체와 기본값·가변 인자가 없다. 모든 인자는 위치 또는 이름으로 제공한다.

## 매개변수

### 필수 매개변수

- `page`
  - 타입: `LayoutPage`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 해당 쪽의 인쇄 배치 전체
- `box`
  - 타입: `Box`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 표와 도해 후보를 함께 감싼 원래 외곽
- `title`
  - 타입: `str`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 후보 바로 위의 단일 번호 그림 표제
- `chars`
  - 타입: `tuple[Char, ...]`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 제외 처리 뒤 쪽의 모든 문자
- `ids`
  - 타입: `tuple[str, ...]`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 한 도해 후보에 기록된 이미지 ID 목록
- `counts`
  - 타입: `tuple[int, ...]`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 겹친 격자 후보의 셀 수를 오름차순으로 모은 값

## 반환값

- 정확한 타입: `bool`
- 두 종류의 확인된 번호 그림 표제와 내용 및 인쇄 구성에만 참이다.
- 근거가 하나라도 맞지 않으면 거짓이다. 예상하지 않은 내부 예외는 전달한다.

## 상태·외부 변화

입력의 내부 값까지 보존하고 지역 자료만 만든다. 파일·네트워크와 전역 상태에 영향을 주지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md) | `LayoutPage` 한 페이지의 배치 분석 결과 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md) | `Box` 가시 페이지 위치의 네 좌표 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md) | `Char` PDF에서 직접 추출한 문자 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../360-_nsid_words/design.md](../360-_nsid_words/design.md) | NSID 적용 범위 그림의 범례·포트·예약 상태를 세 구간의 원문과 대조한다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../360-_nsid_words/design.md](../360-_nsid_words/design.md) | 원문 구간·서체 보존 대조 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../361-_nsid_positions/design.md](../361-_nsid_positions/design.md) | NSID 그림의 범례·제어기·예약과 네임스페이스 번호가 알맞은 인쇄 위치에 있는지 확인한다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../361-_nsid_positions/design.md](../361-_nsid_positions/design.md) | 원문 배치 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../362-_nsid_images/design.md](../362-_nsid_images/design.md) | NSID 도해에 속한 배경 일곱 곳의 식별자와 인쇄 영역을 대조한다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../362-_nsid_images/design.md](../362-_nsid_images/design.md) | 실제 일곱 영역 대조 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../363-_nsid_strokes/design.md](../363-_nsid_strokes/design.md) | NSID 적용 범위 예시의 외곽·예약 타원 다섯 개와 명령 및 진행 범위 화살표를 확인한다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../363-_nsid_strokes/design.md](../363-_nsid_strokes/design.md) | 타원과 화살표 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. 배치 실패 쪽과 현재 쪽에 속하지 않는 이미지 ID는 제외한다. 표제 공백을 정리한 뒤 그림 1의 Example: NSID Usage Scope (01b)와 그림 2의 같은 이름 (10b)만 확인한다. 폭 495~496pt와 높이 254~255pt의 경계는 제외한다. _nsid_images에 외곽·쪽 이미지·후보 ID를 전달한다.
2. 그림 안에 중심이 있는 문자를 공백까지 모아 원문 번호순으로 정렬한다. 모든 문자 번호가 현재 쪽에 속해야 한다. _nsid_words에 외곽, 두 번째 그림 여부와 모은 문자를 전달한다. ArialMT 원본은 내부 후보에 2·3·5칸이 있고 부분 서체에서는 2·3칸만 있다.
3. 같은 세 인자로 _nsid_positions를 호출한다. _nsid_strokes에는 문자 대신 전체 쪽의 선을 쓴다. 모든 단계가 통과해야 일치로 본다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| _nsid_scope-01 scope | 두 판본의 정상 예시와 숫자·표제·다른 그림을 섞은 변형 | 일치하는 두 종류만 참 | 동일한 쪽에서 두 그림과 표제의 조합을 모두 대조하고 후보를 더하거나 뺀다. |
