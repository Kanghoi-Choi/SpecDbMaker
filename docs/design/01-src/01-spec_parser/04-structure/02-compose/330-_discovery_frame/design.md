# spec_parser.structure.compose._discovery_frame 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose._discovery_frame`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: 장치 검색 순서도에서 위쪽 두 참여자와 원래 벡터 영역을 함께 담을 범위를 구한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출. 제너레이터가 아니다.

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md#범위전제실행-환경)의 Python 3.12 가상환경과 도구 버전을 적용한다.

## 참조 계약

- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)의 `Box` 가시 페이지 위치의 네 좌표
- [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md)의 `LayoutPage` 한 페이지의 배치 분석 결과
- [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md)의 `Line` 배치 분석의 줄
- [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md)의 `Char` PDF에서 직접 추출한 문자
- [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md)의 `Fragment` 출력과 연결하는 원문 조각
- [../14-_source_sequence/design.md](../14-_source_sequence/design.md)의 메시지부터 참여자까지 이어진 인쇄 순서를 확인한다.
- [../329-_discovery_paths/design.md](../329-_discovery_paths/design.md)의 장치 검색 순서도의 두 세로축, 왕복 화살표 여섯 개와 종료선이 인쇄 문구에 대응하는지 확인한다.

## 사용 조건과 보장

- 사용 전 조건: 단독 도형과 번호 그림의 한 줄 제목을 전달한다.
- 정상 완료 시 보장: 참여자 이름까지 포함한 외곽과 내부 줄 ID 집합을 반환한다.
- 실패 시 보장: 일치하지 않으면 None이다. 예상하지 않은 내부 예외는 전달한다.
- 호출자 책임: 입력 계약을 지키고 결과와 입력의 내부 자료를 불변으로 취급한다.

## 호출 정의

```python
def _discovery_frame(
    box: Box, title: Line, page: LayoutPage, excluded_ids: set[str],
) -> tuple[Box, set[str]] | None:
    ...
```

암묵적인 수신 객체와 기본값·가변 인자가 없다. 모든 인자는 위치 또는 이름으로 제공한다.

## 매개변수

### 필수 매개변수

- `box`
  - 타입: `Box`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 선만 있는 단독 그림의 원래 외곽
- `title`
  - 타입: `Line`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 바로 위의 번호 표제
- `page`
  - 타입: `LayoutPage`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 해당 쪽의 읽기 결과
- `excluded_ids`
  - 타입: `set[str]`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 본문에서 제외한 원문 문자 ID

## 반환값

- 정확한 타입: `tuple[Box, set[str]] | None`
- 참여자 이름까지 포함한 외곽과 내부 줄 ID 집합을 반환한다.
- 일치하지 않으면 None이다. 예상하지 않은 내부 예외는 전달한다.

## 상태·외부 변화

입력의 내부 값까지 보존하고 지역 자료만 만든다. 파일·네트워크와 전역 상태에 영향을 주지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md) | `Box` 가시 페이지 위치의 네 좌표 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md) | `LayoutPage` 한 페이지의 배치 분석 결과 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md) | `Line` 배치 분석의 줄 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md) | `Char` PDF에서 직접 추출한 문자 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md) | `Fragment` 출력과 연결하는 원문 조각 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../14-_source_sequence/design.md](../14-_source_sequence/design.md) | 메시지부터 참여자까지 이어진 인쇄 순서를 확인한다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../14-_source_sequence/design.md](../14-_source_sequence/design.md) | 호출 결과와 보류 조건 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../329-_discovery_paths/design.md](../329-_discovery_paths/design.md) | 장치 검색 순서도의 두 세로축, 왕복 화살표 여섯 개와 종료선이 인쇄 문구에 대응하는지 확인한다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../329-_discovery_paths/design.md](../329-_discovery_paths/design.md) | 왕복 화살촉과 문구 및 두 세로축의 위치를 확인한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. 추출한 쪽의 수평·굵은 번호 캡션은 Figure, 1~5자리 양의 십진수와 쌍점 뒤 Kickstart Discovery Request and Response Sequence이며 단어 사이에는 한 칸이 있다. 원래 그림까지 간격은 표제 크기의 3배 초과 3.3배 미만이다.
2. 양옆 15pt 확장 폭에서 표제 밑부터 그림 아래까지 비공백 줄을 위·왼쪽 순으로 본다. DDC·CDC, TCP SYN과 TCP SYN-ACK, NVMe/TCP의 ICReq·ICResp·KDReq·KDResp PDU, NVMe/TCP connection tear down 순이고 마지막 외에는 굵다. 본문과 원문 ID·수평 회전 및 쪽이 맞고 제외 문자와 겹치지 않는다.
3. _source_sequence로 첫 요청에서 종료 문구, 두 참여자 순서의 연속성을 확인한다. 문자 ID의 쪽 번호도 실제 쪽과 같아야 한다. 두 이름의 상하 오차는 0.1pt 이내이며 각각 원래 영역 위 5~7pt 열린 구간에 있고 중심이 각 축에서 1pt 이내다. 거리의 포함 경계에 1e-9pt 반올림 오차를 둔다.
4. _discovery_paths로 획을 대조한 뒤 두 이름의 외곽을 왼쪽·위·오른쪽으로 2pt씩 확장해 원래 그림 아래까지 포함한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| _discovery_frame-01 discovery | DDC와 CDC가 실제 도형 위에 인쇄됨 | 두 이름과 메시지 전체를 포함한다. | 인쇄 ID와 외곽 및 순서 대조 |
| _discovery_frame-02 guard | 다른 참여자, 분리된 번호, 방해 문자·회전·축 누락 | 보류 | 한 조건씩 변경한 반례를 확인한다. |
