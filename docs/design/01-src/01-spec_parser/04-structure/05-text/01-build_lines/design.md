# build_lines 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `build_lines`
- 구현 위치: [../../../../../../../src/spec_parser/structure/text.py](../../../../../../../src/spec_parser/structure/text.py)
- 역할: 문자 방향을 보존한 줄·원문 매핑을 생성한다.

- 호출 형태: 일반 함수; 암묵적 수신 객체는 없다.
- 실행 형태: 동기 호출; 제너레이터가 아니다.
- 분해 검토: 입력 검사부터 방향별 군집·분할·원문 오프셋 확정까지 같은 문자 배열의 지역 상태로 줄 하나를 결정한다. 별도 자료형·보조 호출에 중간 상태를 노출하지 않고 이 순서를 한 함수에 유지한다.

## 참조 계약

- [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md): 문자 방향.
- [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md): 줄 값.
- [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md): 원문 조각.
- [../../../01-types/18-textmap/design.md](../../../01-types/18-textmap/design.md): 대응.
- [../../../01-types/design.md](../../../01-types/design.md): H.
- [../../../01-types/51-structureerror/design.md](../../../01-types/51-structureerror/design.md): 입력 오류.

## 사용 조건과 보장

- 사용 전 조건: 아래 매개변수와 참조 자료형의 제약을 만족한다.
- 정상 완료 시 보장: 문자 방향을 보존한 줄·원문 매핑을 생성한다.
- 실패 시 보장: 입력·공유 설정을 바꾸지 않고 StructureError를 전달한다.
- 호출자 책임: 반환값을 후속 처리에 전달하고 구현 계약 오류를 정상 결과로 취급하지 않는다.

## 호출 정의

```python
def build_lines(page: int, chars: tuple[Char, ...]) -> tuple[Line, ...]:
    ...
```

모든 인자는 선언 순서의 위치 또는 이름으로 전달한다. 기본값·가변 인자는 없고 None 허용도 생략 허용이 아니다.

## 매개변수

### 필수 매개변수

- `page`: `int`. 물리 페이지 번호; 양의 정수, bool 불가.
- `chars`: `tuple[Char, ...]`. 한 페이지 또는 한 셀의 선택된 문자; 빈 값 허용.

## 반환값

- 정확한 타입: `tuple[Line, ...]`.
- 상세 동작에서 정한 순서·값을 반환하며 파일이나 열린 자원을 포함하지 않는다.

## 상태·외부 변화

호출 지역 값만 생성한다. 파일·네트워크·시각·난수·전역 캐시를 사용하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md) | 문자 방향 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md) | 줄 값 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md) | 원문 조각 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/18-textmap/design.md](../../../01-types/18-textmap/design.md) | 대응 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/design.md](../../../01-types/design.md) | H | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/51-structureerror/design.md](../../../01-types/51-structureerror/design.md) | 입력 오류 | 계약 확정·선언 준비 | 구현 착수 전 |

## 상세 동작

### 방향별 읽기 좌표

가시 페이지의 원래 좌표 (x,y)에 대해 각도 0은 (u,v)=(x,y), 90은 (-y,x), 180은 (-x,-y), 270은 (y,-x)다. bbox의 네 모서리를 변환한 min/max로 읽기 박스 (u0,v0,u1,v1)를 만든다. u가 글자 진행 방향, v가 줄 진행 방향이다. 계산은 직각 부호·축 교환만 사용하고 삼각함수 반올림을 더하지 않는다. 읽기 좌표는 일시적 계산값이며 출력 bbox·Fragment·그림 요청 좌표를 교체하지 않는다.

### 줄 구성 순서

1. page는 bool이 아닌 양의 정수, chars는 Char 튜플이어야 한다. ID 유일성·bbox의 양의 폭/높이·유한 양수 size·matrix/rotation 계약을 검사한다. 위반은 StructureError("INVALID_INPUT", {path:"chars",reason:"CHAR"})다. 빈 튜플이면 ()다.
2. rotation이 0/90/180/270인 문자를 방향별로 분리한다. 방향 안에서는 읽기 박스의 (v0,u0,v1,u1,id)순으로 방문한다. 첫 문자의 v0 차이≤2이고 v축 겹침이 작은 높이의 50% 이상인 기존 줄을 후보로 한다. 여러 후보면 v0 차이→생성 순서로 선택하며, 없으면 새 줄을 만든다. 방향이 다른 문자를 같은 줄에 넣지 않는다.
3. 각 줄의 문자를 (u0,v0,id)순으로 정렬하고 인접 빈 간격이 max(18,2×해당 줄 size 중앙값)를 초과하면 나눈다. 중앙값은 분할 전 줄 기준으로 한 번 계산한다. 동일 크기의 표 제목 한 단어를 페이지 x좌표로 정렬하지 않는다.
4. 각 분할 줄에서 원래 Char.text를 이어 붙여 raw_text를 만들고 같은 순서의 char_ids·chars를 둔다. 인접 읽기 박스 간격이 0.25×두 문자 size의 최소값보다 크고 양쪽 text가 비어 있지 않으며 경계가 공백이 아니면 출력 text에 공백 하나를 삽입한다. 빈 Char.text는 원문·ID에 보존하지만 길이 0의 TextMap은 생성하지 않는다. 출력의 문자마다가 아니라 원래 Char.text 문자열 한 개마다 매핑 하나를 만들며 합치지 않는다. 삽입 공백은 inserted=true, fragment/raw_start/raw_end=null이다. 나머지는 fragment=0, raw_text 안의 정확한 시작·끝, inserted=false, field="text"다.
5. bbox는 원문 Char.bbox의 합집합, size는 문자 size 중앙값, bold는 전체 문자 수의 절반 이상 font.lower()에 "bold"가 들어가는지다. Fragment(page,bbox,char_ids,raw_text,role="content",rotation=줄 방향), id="line:"+H({page,char_ids}), caption=false인 Line을 만든다.
6. rotation=None인 문자는 하나씩 별도 Line으로 만든다. text=Char.text이며 삽입 공백은 없다. 나머지 필드는 4~5단계와 같고 rotation=None이다. 방향을 추정하거나 서로 합치지 않는다.
7. 정상 줄은 (rotation,읽기 박스 v0,u0,id)순, None 줄은 그 뒤 (원문 top,left,id)순으로 반환한다. 유한 문자 배열만 순회하며 외부 자원을 열지 않는다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| build_lines-01 | 동일 bbox 영역의 가로 본문과 90도 표 제목 | 방향별 독립 Line; 세로 제목을 아래→위로 읽음 | 고정값·고정 하위 반환·오류를 주입해 대조한다. |
| build_lines-02 | 0/90/180/270도 각각 A,B 두 글자 | 읽기 축 순서대로 AB; 원문 bbox 불변 | 고정값·고정 하위 반환·오류를 주입해 대조한다. |
| build_lines-03 | 빈 chars / None 방향 두 문자 | () / 두 Line 보존, 임의 결합 없음 | 고정값·고정 하위 반환·오류를 주입해 대조한다. |
| build_lines-04 | 같은 문자·좌표를 입력 배열만 뒤집어 전달 | 동일 Line ID·text·순서 | 고정값·고정 하위 반환·오류를 주입해 대조한다. |
| build_lines-05 | 한 글자가 여러 코드 포인트 또는 빈 text | 코드 포인트 오프셋 정확; 0길이 맵 없음 | 고정값·고정 하위 반환·오류를 주입해 대조한다. |
