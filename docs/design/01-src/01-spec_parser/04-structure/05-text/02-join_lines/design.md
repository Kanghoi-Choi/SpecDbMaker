# join_lines 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `join_lines`
- 구현 위치: [../../../../../../../src/spec_parser/structure/text.py](../../../../../../../src/spec_parser/structure/text.py)
- 역할: 읽기 순서의 줄을 공백으로 연결하고 원문 매핑을 보존한다.

- 호출 형태: 일반 함수; 암묵적 수신 객체는 없다.
- 실행 형태: 동기 호출; 제너레이터가 아니다.
- 분해 검토: 입력 매핑의 검증과 경계 공백 뒤 출력 위치·원문 조각 인덱스의 이동을 한 읽기 순서에서 확정한다. 중간 조각 배열과 누적 위치를 새 보조 인터페이스로 나누지 않고 한 함수에 유지한다.

## 참조 계약

- [../01-build_lines/design.md](../01-build_lines/design.md): 방향별 읽기 좌표.
- [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md): 줄.
- [../../../01-types/18-textmap/design.md](../../../01-types/18-textmap/design.md): 출력 코드 포인트 구간·원문 참조·삽입 공백.
- [../../../01-types/57-textrun/design.md](../../../01-types/57-textrun/design.md): 문자열·매핑 결과.
- [../../../01-types/51-structureerror/design.md](../../../01-types/51-structureerror/design.md): 입력 오류.

## 사용 조건과 보장

- 사용 전 조건: 아래 매개변수와 참조 자료형의 제약을 만족한다.
- 정상 완료 시 보장: 읽기 순서의 줄을 공백으로 연결한다. 반환 maps는 출력 순서로 정렬되며 text 전체를 겹침·빈틈 없이 덮고 원문 부분 문자열과 일치한다.
- 실패 시 보장: 입력·공유 설정을 바꾸지 않고 StructureError를 전달한다.
- 호출자 책임: 반환값을 후속 처리에 전달하고 구현 계약 오류를 정상 결과로 취급하지 않는다.

## 호출 정의

```python
def join_lines(lines: tuple[Line, ...], role: Literal["content", "caption", "repeated_header", "evidence"], field: Literal["text", "caption.text"]) -> TextRun:
    ...
```

모든 인자는 선언 순서의 위치 또는 이름으로 전달한다. 기본값·가변 인자는 없고 None 허용도 생략 허용이 아니다.

## 매개변수

### 필수 매개변수

- `lines`: `tuple[Line, ...]`. 동일 페이지·동일 확정 방향의 줄; 빈 값 허용.
- `role`: `Literal["content", "caption", "repeated_header", "evidence"]`. 출력 조각 역할.
- `field`: `Literal["text", "caption.text"]`. 출력 매핑 필드.

## 반환값

- 정확한 타입: `TextRun`.
- 상세 동작에서 정한 순서·값을 반환하며 파일이나 열린 자원을 포함하지 않는다.

## 상태·외부 변화

호출 지역 값만 생성한다. 파일·네트워크·시각·난수·전역 캐시를 사용하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../01-build_lines/design.md](../01-build_lines/design.md) | 방향별 읽기 좌표 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md) | 줄 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/18-textmap/design.md](../../../01-types/18-textmap/design.md) | 출력 구간·원문 참조·삽입 공백 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/57-textrun/design.md](../../../01-types/57-textrun/design.md) | 문자열·매핑 결과 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/51-structureerror/design.md](../../../01-types/51-structureerror/design.md) | 입력 오류 | 계약 확정·선언 준비 | 구현 착수 전 |

## 상세 동작

1. role·field의 허용값, lines 튜플과 Line의 타입·ID 유일성·문자/매핑 계약을 순서대로 검사한다. role·field의 허용값 위반은 StructureError("INVALID_INPUT",{path:해당 인자명,reason:"VALUE"}), lines·Line·문자·매핑 계약 위반은 StructureError("INVALID_INPUT",{path:"lines",reason:"LINE"})다. 비어 있으면 TextRun("",(),())다. 여러 페이지·혼합 방향·rotation=None이 있으면 StructureError("INVALID_INPUT",{path:"lines",reason:"DIRECTION"})다.
2. build_lines의 방향별 읽기 좌표를 적용해 (읽기 박스 v0,u0,id)순으로 정렬한다. 원문 박스를 수정하지 않는다.
3. text="", fragments=[], maps=[]로 시작한다. 정렬한 각 line에 대해 4~7단계를 순서대로 모두 수행한 뒤 다음 줄로 진행한다. 길이·출력 구간·원문 구간은 Python 문자열의 코드 포인트 기준이다.
4. 누적 text와 line.text가 모두 비어 있지 않고 text[-1].isspace()와 line.text[0].isspace()가 모두 false일 때만 경계 공백을 추가한다. 이때 s=len(text)로 두고 TextMap(field=field,start=s,end=s+1,fragment=None,raw_start=None,raw_end=None,inserted=True)를 maps 끝에 추가한 뒤 text에 공백 한 칸을 붙인다. 조건을 만족하지 않으면 둘 다 추가하지 않는다.
5. **경계 공백 처리가 끝난 뒤** offset=len(text)를 확정한다. fragment_index=len(fragments)로 두고 line.fragment를 지정 role로 복사해 fragments 끝에 추가한다. 원문 문자열·문자 ID·방향·좌표는 보존한다.
6. line.maps를 (start,end)순으로 순회하며 새 TextMap을 maps 끝에 추가한다. field는 전달받은 field, start/end는 원래 값+offset이다. inserted=false이면 원래 fragment=0을 fragment_index로 바꾸고 raw_start/raw_end는 그대로 복사한다. inserted=true이면 fragment/raw_start/raw_end의 None과 inserted 값을 유지한다. 원래 매핑 객체는 변경하지 않는다.
7. line.text를 text 끝에 그대로 붙인다. 빈 line.text도 5단계의 원문 조각은 보존하며, 입력 maps=()이므로 길이 0의 맵은 만들지 않는다. 원문 공백·하이픈·구두점을 삭제하거나 정규화하지 않는다.
8. 모든 줄을 처리하면 TextRun(text,tuple(fragments),tuple(maps))를 반환한다. 이 함수는 입력 종류·소속·병합 여부를 결정하지 않는다. 후보 선택은 호출자가 끝내야 한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| join_lines-01 2·4~7단계 회전 줄 | 같은 페이지의 rotation=90 두 줄. A bbox=(10,20,20,30), B bbox=(25,20,35,30); 입력은 B,A 순서 | 읽기 좌표 v순 A,B; 아래 두 줄 기준과 같은 text·maps, fragments는 A,B 순서이며 원문 bbox·rotation 보존 | 문자열뿐 아니라 정확한 맵·조각 순서·입력 불변을 대조한다. |
| join_lines-02 4단계 원문 경계 공백 | 읽기 순서의 두 줄 "A ","B" 및 "A"," B". 각 줄은 전체 원문을 가리키는 맵 하나 | 모두 "A B". 전자는 출력 구간 (0,2),(2,3), 후자는 (0,1),(1,3); 원문 구간은 각 줄의 전체 길이, 새 inserted 맵 0개 | 원문 공백이 원문 매핑에 남고 모든 출력 위치가 한 번만 덮이는지 검사한다. |
| join_lines-03 1단계 방향 위반 | 0도와 90도 혼합 또는 rotation=None | DIRECTION 오류; 입력 불변 | 허용되지 않은 방향 입력을 주입해 오류와 입력 보존을 대조한다. |
| join_lines-04 4~7단계 공백과 위치 이동 | 같은 페이지·0도인 A,B 두 줄; role=content,field=text | 아래 JSON의 text·maps와 정확히 같음; fragments는 A,B 순서 | 각 출력 부분 문자열·원문 구간·공백의 None 참조를 대조한다. |
| join_lines-05 4~7단계 반복 연결 | 읽기 순서 A,B,C 세 줄; 각 줄은 문자 하나를 가리키는 맵 하나 | "A B C"; 원문 맵의 출력 구간은 (0,1),(2,3),(4,5), fragment는 0,1,2; 공백은 (1,2),(3,4) | 각 줄마다 공백 처리 후 offset을 다시 계산하는지 정확한 값으로 대조한다. |
| join_lines-06 5·7단계 빈 줄 보존 | 읽기 순서 "A","","B". 빈 줄은 유효 원문 조각과 maps=()를 가짐 | "A B"; 아래 JSON과 같되 B의 fragment=2; fragments 3개, 0길이 맵 없음 | 빈 줄 전후의 문자열·원문 참조와 입력 불변을 검사한다. |
| join_lines-07 1·7단계 빈 결과 | lines=() 및 빈 text·maps를 가진 유효한 두 줄 | 전자는 TextRun("",(),()), 후자는 text="",maps=(),fragments 2개 | 빈 입력과 원문 조각만 있는 입력을 각각 대조한다. |
| join_lines-08 6단계 기존 삽입 공백 | 첫 줄 text="A B",raw_text="AB", maps는 A·삽입 공백·B 세 개; 둘째 줄 C | "A B C". 기존 공백 (1,2), 경계 공백 (3,4)은 원문 참조가 모두 None; B는 출력 (2,3)→fragment=0,raw=(1,2), C는 출력 (4,5)→fragment=1,raw=(0,1) | 삽입 맵에 원문 fragment를 잘못 부여하지 않는지 대조한다. |
| join_lines-09 5~6단계 역할·필드 | 두 줄 A,B; role=caption,field=caption.text | 아래 JSON에서 모든 map.field만 caption.text로 바뀌며 두 Fragment.role은 caption | 본문 입력 객체를 바꾸지 않고 반환 필드·역할에만 인자가 반영되는지 검사한다. |
| join_lines-10 3·5~6단계 코드 포인트 | 첫 줄 text=raw_text="가😀"에 전체 구간 맵 하나, 둘째 줄 B | "가😀 B"; 출력 구간은 (0,2), 삽입 공백 (2,3), B (3,4); 첫 원문 구간 (0,2) | 바이트 수·UTF-16 길이가 아닌 Python len 기준의 구간과 원문 일치를 검사한다. |

### 두 줄 기준 기대값

읽기 순서의 두 줄은 각각 text=raw_text="A"와 "B"이며 원문 전체 (0,1)를 참조하는 맵 하나씩을 가진다. role=content,field=text로 호출하면 fragments[0]은 A의 조각, fragments[1]은 B의 조각이다. 두 조각의 role은 content이고 나머지 원문 필드는 입력과 같아야 한다. 반환 text·maps를 JSON 값으로 표현하면 다음과 같다.

```json
{
  "text": "A B",
  "maps": [
    {"field": "text", "start": 0, "end": 1, "fragment": 0, "raw_start": 0, "raw_end": 1, "inserted": false},
    {"field": "text", "start": 1, "end": 2, "fragment": null, "raw_start": null, "raw_end": null, "inserted": true},
    {"field": "text", "start": 2, "end": 3, "fragment": 1, "raw_start": 0, "raw_end": 1, "inserted": false}
  ]
}
```

정상 사례는 출력 코드 포인트가 정확히 한 번씩 덮이고, inserted=false 맵의 출력 부분 문자열이 참조한 raw_text 부분 문자열과 같은지 함께 검사한다. 서로 다른 출력 위치에 같은 원문이 우연히 반복되어도 구간·참조 인덱스 자체를 정확히 대조한다.
