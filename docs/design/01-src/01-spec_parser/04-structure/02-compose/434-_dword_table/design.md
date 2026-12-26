# spec_parser.structure.compose._dword_table 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose._dword_table`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: 원래 명령 표제와 두 후보의 전체 문자·격자가 하나의 명령과 두 값 표를 이루는지 확인한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출. 제너레이터가 아니다.

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md#범위전제실행-환경)의 Python 3.12 가상환경과 도구 버전을 적용한다.

## 참조 계약

- [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md)의 `LayoutPage` 쪽의 배치와 원문 후보
- [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md)의 `Line` 원문 문자와 줄의 배치
- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)의 `Box` 원문 좌표 네 개로 나타낸 영역
- [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md)의 `Char` PDF에서 직접 읽은 문자와 배치
- [../../../01-types/08-tablecandidate/design.md](../../../01-types/08-tablecandidate/design.md)의 `TableCandidate` 원문 격자와 표의 칸 후보
- [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md)의 `Fragment` 원문 조각과 문자 ID
- [../431-_dword_grid/design.md](../431-_dword_grid/design.md)의 두 후보에서 세 격자 구분
- [../14-_source_sequence/design.md](../14-_source_sequence/design.md)의 표제와 본문의 연속 원문 확인
- [../433-_dword_print/design.md](../433-_dword_print/design.md)의 설명과 코드 및 여백 문자 위치 확인

## 사용 조건과 보장

- 사용 전 조건: 모든 원문 자료는 한 문서에서 읽은 가시 좌표와 식별자를 유지한다.
- 정상 완료 시 보장: 외부·PSDT·FUSE 세 격자와 원문 여백 문자 하나를 순서대로 반환한다.
- 실패 시 보장: 근거가 조금이라도 부족하면 None이다. 예기치 않은 내부 예외는 호출자에게 전달한다.
- 호출자 책임: 대상 범위와 절·표제·이미지·다른 후보의 간섭을 확인하고 세 격자와 여백을 원문 위치에 보존한다.

## 호출 정의

```python
def _dword_table(
    page: LayoutPage, title: Line, table: TableCandidate, inner: TableCandidate, excluded: set[str],
) -> tuple[tuple[Box, ...], tuple[Box, ...], tuple[Box, ...], Char] | None:
    ...
```

모듈 함수이므로 암묵적인 수신 객체가 없다. 모든 인자는 선언 순서를 따르며 생략할 수 없다.

## 매개변수

### 필수 매개변수

- `page`
  - 타입: `LayoutPage`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 명령 표제를 확인할 현재 쪽의 배치
- `title`
  - 타입: `Line`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 명령 첫 더블워드의 한 줄 표제
- `table`
  - 타입: `TableCandidate`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 변경하지 않은 원래 바깥 후보
- `inner`
  - 타입: `TableCandidate`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 바깥 후보의 설명에 포함된 별도 후보
- `excluded`
  - 타입: `set[str]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 제외하거나 다른 자료에 이미 사용한 문자 번호

## 반환값

- 정확한 타입: `tuple[tuple[Box, ...], tuple[Box, ...], tuple[Box, ...], Char] | None`
- 외부·PSDT·FUSE 세 격자와 원문 여백 문자 하나를 순서대로 반환한다.
- 근거가 조금이라도 부족하면 None이다.

## 상태·외부 변화

입력과 그 내부 자료를 변경하지 않는다. 파일이나 네트워크에 접근하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md) | `LayoutPage` 쪽의 배치와 원문 후보 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md) | `Line` 원문 문자와 줄의 배치 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md) | `Box` 원문 좌표 네 개로 나타낸 영역 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md) | `Char` PDF에서 직접 읽은 문자와 배치 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/08-tablecandidate/design.md](../../../01-types/08-tablecandidate/design.md) | `TableCandidate` 원문 격자와 표의 칸 후보 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md) | `Fragment` 원문 조각과 문자 ID | 계약 확정·선언 준비 | 구현 착수 전 |
| [../431-_dword_grid/design.md](../431-_dword_grid/design.md) | 두 후보에서 세 격자 구분 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../431-_dword_grid/design.md](../431-_dword_grid/design.md) | 두 후보에서 세 격자 구분 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../14-_source_sequence/design.md](../14-_source_sequence/design.md) | 표제와 본문의 연속 원문 확인 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../14-_source_sequence/design.md](../14-_source_sequence/design.md) | 표제와 본문의 연속 원문 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../433-_dword_print/design.md](../433-_dword_print/design.md) | 설명과 코드 및 여백 문자 위치 확인 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../433-_dword_print/design.md](../433-_dword_print/design.md) | 설명과 코드 및 여백 문자 위치 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. 처리 실패가 없는 쪽에서 6~9포인트 위의 한 줄 표제가 굵은 가로 Arial이고 Figure 번호와 Command Dword 0으로 끝나야 한다. 번호는 양의 네 자리 이내이며 끝 공백까지 대조한다. 원문 조각은 현재 쪽의 수평 content로 글자·문구·영역이 같아야 한다. 표제 범위는 원래 문자를 모두 포함하는 최소 외곽과 같아야 한다.
2. 표제 아래와 바깥 표에 걸친 후보는 전달한 두 개뿐이어야 한다. [../431-_dword_grid/design.md](../431-_dword_grid/design.md)에 두 후보와 실제 선 전체를 주어 바깥 12칸과 두 값 표의 10칸씩을 확인한다.
3. 표제 시작부터 표 본체 끝까지 세로 중심이 있는 표제 외의 모든 문자를 원문 번호 순서로 모은다. 표제와 이 순서를 이어 [../14-_source_sequence/design.md](../14-_source_sequence/design.md)에서 문자 번호 연속성을 확인한다. 제외된 문자, 기울기와 낱글자가 아닌 경우는 허용하지 않는다.
4. [../433-_dword_print/design.md](../433-_dword_print/design.md)에 세 격자와 표제 외 원문을 준다. 여백 문자가 확인될 때에만 세 표와 공백 한 자를 반환한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| dword-region | 두 후보의 명령 더블워드 원문 | 표제부터 모든 칸과 마지막 작은 여백까지 확인할 때만 반환 | 서로 다른 쪽·문구·그림 번호·회전·누락과 다른 후보를 실물 및 변형으로 대조한다. |
