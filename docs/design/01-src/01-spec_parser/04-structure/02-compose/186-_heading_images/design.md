# _heading_images 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose._heading_images`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: 유일한 북마크와 확정된 절 경로, 여러 쪽의 반복된 위치로 절 번호 이미지를 구별한다.
- 호출 형태: 모듈 내부 일반 함수
- 실행 형태: 동기 일반 호출

## 범위·전제·실행 환경

[../design.md](../design.md)의 Python 3.12 가상환경을 사용한다.

## 참조 계약

- [../../../01-types/31-layout/design.md](../../../01-types/31-layout/design.md)의 원래 북마크·쪽과 배치 지적 계약을 따른다.
- [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md)의 배치 후 남은 줄·표·선·이미지 계약을 따른다.
- [../../../01-types/24-section/design.md](../../../01-types/24-section/design.md)의 제목 원문과 번호·상위 경로·미확정 표시 계약을 따른다.
- [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md)의 원문 문자·글꼴·위치와 표시 계약을 따른다.
- [../../../01-types/07-imagebox/design.md](../../../01-types/07-imagebox/design.md)의 원본 이미지의 식별자와 좌표 계약을 따른다.

## 사용 조건과 보장

- 사용 전 조건: 부모 경로를 연결한 직후의 절 전체와 원래 순서의 배치 자료 및 고유한 ID로 찾을 수 있는 줄을 전달한다.
- 정상 완료 시 보장: 배치와 제목 원문이 일치하고 이미지가 반복되는 위치에 있으면 해당 절 ID를 원본 이미지에 연결한다.
- 실패 시 보장: 입력을 수정하지 않는다. 계약 위반 등 예기치 않은 예외는 호출자에게 전달한다.
- 호출자 책임: 해당 이미지의 원래 ID·쪽·위치를 절에 직접 남기고 원본을 보존한다. 별도 그림으로 중복 출력하지 않는다. 근거가 약한 이미지는 원래 판독에 남긴다.

## 호출 정의

```python
def _heading_images(
    layout: Layout, sections: list[Section], lines: dict[str, Line],
) -> dict[str, ImageBox]:
    ...
```

## 매개변수

### 필수 매개변수

- `layout`
  - 타입: `Layout`
  - 전달 방식: 위치 또는 이름
  - 의미: 문서 전체 배치
  - 제약: 쪽 번호가 1부터 연속이고 줄 ID가 고유하다.
- `sections`
  - 타입: `list[Section]`
  - 전달 방식: 위치 또는 이름
  - 의미: 절 전체
  - 제약: 부모 경로를 확인하고 범위는 아직 선택하지 않았다.
- `lines`
  - 타입: `dict[str, Line]`
  - 전달 방식: 위치 또는 이름
  - 의미: 원문 ID별 줄
  - 제약: 배치의 실제 객체를 보존한다.

## 반환값

`dict[str, ImageBox]`. 제목을 확정한 절의 ID와 그 번호 위치에 있는 원문 이미지다. 없으면 빈 사전이다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/31-layout/design.md](../../../01-types/31-layout/design.md) | 원래 북마크·쪽과 배치 지적 | 계약·선언 | 구현 착수 전 |
| [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md) | 배치 후 남은 줄·표·선·이미지 | 계약·선언 | 구현 착수 전 |
| [../../../01-types/24-section/design.md](../../../01-types/24-section/design.md) | 제목 원문과 번호·상위 경로·미확정 표시 | 계약·선언 | 구현 착수 전 |
| [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md) | 원문 문자·글꼴·위치와 표시 | 계약·선언 | 구현 착수 전 |
| [../../../01-types/07-imagebox/design.md](../../../01-types/07-imagebox/design.md) | 원본 이미지의 식별자와 좌표 | 계약·선언 | 구현 착수 전 |
| [../../08-headings/01-number_image/design.md](../../08-headings/01-number_image/design.md) | 제목 직전 번호 이미지와 인접 문자·표·선을 대조한다. | 계약·선언 | 호출부 작성 전 |
| [../../08-headings/01-number_image/design.md](../../08-headings/01-number_image/design.md) | 제목 직전 번호 이미지와 인접 문자·표·선을 대조한다. | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |
| [../185-_image_family/design.md](../185-_image_family/design.md) | 다른 쪽의 동일한 번호 위치와 제목 글꼴을 확인한다. | 계약·선언 | 호출부 작성 전 |
| [../185-_image_family/design.md](../185-_image_family/design.md) | 다른 쪽의 동일한 번호 위치와 제목 글꼴을 확인한다. | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |

## 상세 동작

1. 배치의 TABLE_CANDIDATE_FAILED 지적 대상 쪽과 미확정 표시가 없는 절의 ID를 각각 집합으로 얻는다. 절을 배열 순서대로 확인한다.
2. 해당 쪽에 원문 이미지가 있고 쪽 실패와 표 판독 실패가 없어야 한다. 절 자체와 경로의 모든 ID가 미확정이 아닌 집합에 있어야 한다.
3. 이 쪽의 같은 번호 단서가 한 줄 ID에 모이고 outline 단서가 하나여야 한다. 모든 단서 제목은 절 제목과 양끝 공백을 뺀 값이 같고 이 줄에 다른 번호의 단서가 없어야 한다.
4. 줄이 있고 조각은 절의 원문 근거와 같으며 표시 문자열은 절 제목과 원래 공백까지 같아야 한다. 해당 번호의 북마크는 문서에서 하나이며 같은 쪽을 가리키고 양끝 공백을 뺀 제목이 일치해야 한다.
5. 줄·번호·쪽의 원래 이미지·표 후보·선·남은 전체 줄을 number_image에 넘긴다. 반환한 이미지가 있고 이 쪽 전체에서 ID가 유일하면 절, 줄, 이미지를 후보 배열에 더한다.
6. 모든 후보에 대해 같은 후보 배열로 _image_family를 적용한다. 참인 경우만 해당 절 ID에서 그 원본 이미지로 연결한 사전을 반환한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| image-anchors | 본문 제목과 반복되는 번호 이미지 위치 | 해당 절 ID에서 원래 이미지로의 대응 | Base·MI·NVM Command에서 이미지 위치와 책갈피 및 실제 제목의 문자를 대조한다. |
| image-anchors-stop | 상위 절·이미지 ID·원문 위치 충돌 또는 누락, 목차·제목·표 판독 불확실성 | 해당 절은 제외 | 절의 상위 경로, 제목 밖 그림과 손실된 북마크, 중복 ID를 독립적으로 변경한다. |
