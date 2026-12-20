# spec_parser.structure.compose._registry_sequence 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose._registry_sequence`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: 등록 기관의 실제 머리글과 첫 ID부터 이어지는 기관 이름·길이를 대조한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출. 제너레이터가 아니다.

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md#범위전제실행-환경)의 Python 3.12 가상환경과 도구 버전을 적용한다.

## 사용 조건과 보장

- 사용 전 조건: 셀을 실제 표시 순서로 정리했으며 열·행에 걸친 칸이 없다.
- 정상 완료 시 보장: 머리글과 하나 이상의 연속한 기관 행이 모두 맞으면 참이다.
- 실패 시 보장: 근거가 하나라도 맞지 않으면 거짓이다. 예상하지 않은 내부 예외는 전달한다.
- 호출자 책임: 입력 계약을 지키고 결과와 입력의 내부 자료를 불변으로 취급한다.

## 호출 정의

```python
def _registry_sequence(rows: tuple[tuple[str, ...], ...]) -> bool:
    ...
```

암묵적인 수신 객체와 기본값·가변 인자가 없다. 모든 인자는 위치 또는 이름으로 제공한다.

## 매개변수

### 필수 매개변수

- `rows`
  - 타입: `tuple[tuple[str, ...], ...]`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 머리행과 첫 데이터 행부터 현재까지 읽은 각 칸

## 반환값

- 정확한 타입: `bool`
- 머리글과 하나 이상의 연속한 기관 행이 모두 맞으면 참이다.
- 근거가 하나라도 맞지 않으면 거짓이다. 예상하지 않은 내부 예외는 전달한다.

## 상태·외부 변화

입력의 내부 값까지 보존하고 지역 자료만 만든다. 파일·네트워크와 전역 상태에 영향을 주지 않는다.

## 상세 동작

1. 머리글은 ID, Vendor ID length (bytes), Registry or standards body name, Description 네 칸이다. 머리행을 제외하고 1~12행이어야 한다.
2. 각 행의 처음 세 칸은 0x0부터 한 자리 대문자 16진수로 하나씩 증가하는 ID, 길이, 기관 이름이다. 필드 뒤에 설명 열도 있어야 한다.
3. 기관 순서는 DMTF, TCG, USB, PCI-SIG, IANA, HDBaseT, MIPI, CXL, JEDEC, VESA, IANA CBOR, DMTF-DSP다. 길이는 0, 2, 2, 2, 4, 4, 2, 2, 2, 0, Variable, 2다. PCI-SIG·MIPI·CXL·JEDEC·VESA 뒤 ®, HDBaseT 뒤 ™도 허용한다. 표가 끝까지 이어지는지는 호출자가 확인한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| _registry_sequence-01 현재 쪽 | DMTF, JEDEC 또는 IANA CBOR까지 읽은 행들 | 정확한 접두 구간은 참이다. | 기관·길이·번호와 기호의 대응을 확인한다. |
| _registry_sequence-02 다른 표 | 머리만 있거나 ID가 빠진 경우, 기관 순서와 길이가 바뀐 경우 | 거짓이다. | 행 수와 각 열의 변형을 대조한다. |
