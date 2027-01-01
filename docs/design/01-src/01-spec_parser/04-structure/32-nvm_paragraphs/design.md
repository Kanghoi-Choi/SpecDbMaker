# nvm_paragraphs.py 설계

상위는 [../design.md](../design.md)이다.

## 요약

- 종류는 소스 파일이다.
- 이름은 `spec_parser.structure.nvm_paragraphs`이고 구현 위치는 [../../../../../../src/spec_parser/structure/nvm_paragraphs.py](../../../../../../src/spec_parser/structure/nvm_paragraphs.py)이다.
- NVM Command 본문의 마침표 뒤에 쪽이 바뀌면 한 문단을 계속하는지, 앞 문단이 끝나고 새 문단을 시작하는지 구분한다. 대문자나 인용 번호도 한 문장 안에서 다음 쪽으로 이어지는 경우를 대조한다. 표지·공지의 앞부분은 본문과 다른 여백과 서체를 확인한다. 링크와 공지의 소제목 아래에 인쇄된 선의 위치 및 면책·상표·연락처의 경계를 대조한다. 이름공간 관리 설명에서는 꼬리선 아래의 공백도 따로 구분한다. 같은 문단 또는 목록에서 줄이나 쪽이 바뀌며 나뉜 용어의 붙임표도 확인한다.
- 원래 줄의 끝 공백도 근거로 쓰고 표시 내용, 줄과 글자 사이의 간격, 반복 구분선, 절 및 인쇄 위치를 확인한다.
- 필요한 표준 라이브러리와 자료형을 가져온 뒤 일반 함수를 선언한다.

## 범위·전제·실행 환경

[../design.md](../design.md)의 Python 3.12 가상환경과 NVM Command 1.0·1.0a~1.0e·1.1~1.3의 원문을 사용한다. 런타임에 다른 판을 열거나 검수 자료를 읽지 않는다. 앞쪽과 뒤쪽은 각각 현재 페이지와 바로 다음 페이지다.

## 참조 계약

[../../01-types/design.md](../../01-types/design.md)의 글자, 원문과 표시를 담은 한 줄, 원문 쪽 배치, 조립한 단일 문단의 자료형을 따른다. 좌표는 왼쪽 위부터 잰 포인트다. 인쇄된 본문과 해당 쪽에서 읽은 원문 글자 및 배치가 일치해야 한다.

## 사용 조건과 보장

- 호출자는 전체 범위에서 같은 쪽의 대상 문단 또는 두 쪽에 걸친 앞부분의 두 보조 문단이나 같은 절의 본문·목록을 고른다. 일반 조립 과정의 배경, 표, 열거, 단 분리와 실패 여부를 먼저 확인한다.
- 원문 지적을 직접 지우거나 검수·승인을 기록하지 않는다. 호출자가 문자와 출력 매핑을 보존해 조립할 수 있도록 독립·연결·보류 또는 합성 공백 위치를 반환한다. 공지에서는 밑줄의 위치와 원문 문자 번호 또는 문단이 시작되는 원래 줄 번호를 제공한다.
- 계약을 지킨 자료에서 근거가 부족하면 보류한다. 예기치 않은 예외는 호출자에게 전달한다.

## 공개 인터페이스

| 공개 이름 | 종류·역할 | 정의 위치·계약 | 공개 방식 |
| --- | --- | --- | --- |
| `paragraph_turn` | 두 쪽의 마침표에서 별개 문단과 한 문단의 계속을 구별하는 함수 | [10-paragraph_turn/design.md](10-paragraph_turn/design.md) | 직접 정의하고 패키지에서 재공개하지 않는다. |
| `word_space` | 같은 쪽에서 나뉜 용어의 삽입 공백 위치를 찾는 함수 | [13-word_space/design.md](13-word_space/design.md) | 직접 정의하고 패키지에서 재공개하지 않는다. |
| `limit_word` | 한도 항목을 쪽 경계에서 이을 때 한 단어의 경계인지 확인하는 함수 | [14-limit_word/design.md](14-limit_word/design.md) | 직접 정의하고 패키지에서 재공개하지 않는다. |
| `sentence_turn` | 쪽이 바뀌며 대문자나 번호에서 계속되는 문장을 확인하는 함수 | [18-sentence_turn/design.md](18-sentence_turn/design.md) | 직접 정의하고 패키지에서 재공개하지 않는다. |
| `front_turn` | 앞부분의 연락처 뒤에 시작하는 독립 문단을 확인하는 함수 | [22-front_turn/design.md](22-front_turn/design.md) | 직접 정의하고 패키지에서 재공개하지 않는다. |
| `footer_space` | 일반 본문에 붙기 전 꼬리선 아래의 원래 공백을 구별하는 함수 | [24-footer_space/design.md](24-footer_space/design.md) | 직접 정의하고 패키지에서 재공개하지 않는다. |
| `front_underlines` | 개정판 공지의 실제 밑줄과 그 위의 원문 문자 번호를 함께 구한다. | [31-front_underlines/design.md](31-front_underlines/design.md) | 직접 정의하고 패키지에서 재공개하지 않는다. |
| `front_starts` | 개정판 2쪽에서 서로 다른 공지 문단이 시작되는 원래 줄의 번호를 구한다. | [32-front_starts/design.md](32-front_starts/design.md) | 직접 정의하고 패키지에서 재공개하지 않는다. |

## import·참조

| 가져오는 대상 | 원본·경로 | 가져오는 조건·시점 | 용도 |
| --- | --- | --- | --- |
| annotations | Python 3.12의 `__future__` | 항상·선언 전 | 타입 표기 평가 연기 |
| hashlib, re | Python 3.12 표준 라이브러리 | 항상·실행용 | 원문 지문·글꼴·단어·문자 순번 |
| replace | Python 3.12 표준 라이브러리 dataclasses | 항상·실행용 | 본문의 그림 인용과 공지 제목이 가진 잠정 표제 표시의 지정 전후 비교 |
| build_lines | [../05-text/design.md](../05-text/design.md) | 항상·실행용 | 앞부분 인쇄 글자와 꼬리선 아래 공백을 이용한 원래 줄의 재구성 |
| Box, Edge, Element, Fragment, LayoutPage, Line, TextContent, TextMap | [../../01-types/design.md](../../01-types/design.md) | 항상·실행용 | 쪽 배치와 본문 조립 자료형 |

`from __future__ import annotations`, `import hashlib`, `import re`, `from dataclasses import replace`, `from spec_parser.structure.text import build_lines`, `from spec_parser.types import Box, Edge, Element, Fragment, LayoutPage, Line, TextContent, TextMap` 순으로 불러온다. 불러오지 못하면 예외를 전파한다.

## 초기화·진입점

가져오기와 직접 실행에서 하위 함수를 번호 순으로 선언한다. 원문이나 사용자 설정을 별도로 읽거나 쓰는 진입점이 없다.

## 하위 설계

| 번호·이름 | 종류 | 담당 범위 | 설계서 | 구현 위치 |
| --- | --- | --- | --- | --- |
| 01 `spec_parser.structure.nvm_paragraphs._body_rule` | 함수 | 연속한 본문의 판본·쪽에 맞는 반복 꼬리선을 확인한다. | [01-_body_rule/design.md](01-_body_rule/design.md) | [../../../../../../src/spec_parser/structure/nvm_paragraphs.py](../../../../../../src/spec_parser/structure/nvm_paragraphs.py) |
| 02 `spec_parser.structure.nvm_paragraphs._body_face` | 함수 | 본문에서 쓸 수 있는 문자 서체와 글자 크기 및 방향을 확인한다. | [02-_body_face/design.md](02-_body_face/design.md) | [../../../../../../src/spec_parser/structure/nvm_paragraphs.py](../../../../../../src/spec_parser/structure/nvm_paragraphs.py) |
| 03 `spec_parser.structure.nvm_paragraphs._body_line` | 함수 | 수평 본문 줄을 원래 문자·조각·표시·좌표와 대조한다. | [03-_body_line/design.md](03-_body_line/design.md) | [../../../../../../src/spec_parser/structure/nvm_paragraphs.py](../../../../../../src/spec_parser/structure/nvm_paragraphs.py) |
| 04 `spec_parser.structure.nvm_paragraphs._body_block` | 함수 | 문단의 줄 간격과 실제 쪽에서 읽은 글자·출력 매핑·양쪽 맞춤을 대조한다. | [04-_body_block/design.md](04-_body_block/design.md) | [../../../../../../src/spec_parser/structure/nvm_paragraphs.py](../../../../../../src/spec_parser/structure/nvm_paragraphs.py) |
| 05 `spec_parser.structure.nvm_paragraphs._end_space` | 함수 | 끝줄의 단어 간격 평균을 원문 글자의 시작점에서 구한다. | [05-_end_space/design.md](05-_end_space/design.md) | [../../../../../../src/spec_parser/structure/nvm_paragraphs.py](../../../../../../src/spec_parser/structure/nvm_paragraphs.py) |
| 06 `spec_parser.structure.nvm_paragraphs._open_end` | 함수 | 본문 끝의 여백과 뒤쪽 첫 단어가 들어갈 위치의 원래 배치를 검사한다. | [06-_open_end/design.md](06-_open_end/design.md) | [../../../../../../src/spec_parser/structure/nvm_paragraphs.py](../../../../../../src/spec_parser/structure/nvm_paragraphs.py) |
| 07 `spec_parser.structure.nvm_paragraphs._tight_break` | 함수 | 첫 단어의 공간이 부족할 때 압축된 끝줄과 독립된 조건 또는 설명의 조합을 확인한다. | [07-_tight_break/design.md](07-_tight_break/design.md) | [../../../../../../src/spec_parser/structure/nvm_paragraphs.py](../../../../../../src/spec_parser/structure/nvm_paragraphs.py) |
| 08 `spec_parser.structure.nvm_paragraphs._printed_join` | 함수 | 다른 판에서 한 문단으로 확인한 두 문장 쌍의 인쇄 근거를 대조한다. | [08-_printed_join/design.md](08-_printed_join/design.md) | [../../../../../../src/spec_parser/structure/nvm_paragraphs.py](../../../../../../src/spec_parser/structure/nvm_paragraphs.py) |
| 09 `spec_parser.structure.nvm_paragraphs._body_sentences` | 함수 | 앞 문장의 끝과 다음 문단의 도입이 독립된 영문 본문인지 확인한다. | [09-_body_sentences/design.md](09-_body_sentences/design.md) | [../../../../../../src/spec_parser/structure/nvm_paragraphs.py](../../../../../../src/spec_parser/structure/nvm_paragraphs.py) |
| 10 `spec_parser.structure.nvm_paragraphs.paragraph_turn` | 함수 | 마침표에서 쪽이 바뀐 본문이 별개의 문단인지 계속되는 문단인지 확인한다. | [10-paragraph_turn/design.md](10-paragraph_turn/design.md) | [../../../../../../src/spec_parser/structure/nvm_paragraphs.py](../../../../../../src/spec_parser/structure/nvm_paragraphs.py) |
| 11 `spec_parser.structure.nvm_paragraphs._page_end` | 함수 | 문단 끝의 물리 영역에 남은 원문과 방해물이 없는지 확인한다. | [11-_page_end/design.md](11-_page_end/design.md) | [../../../../../../src/spec_parser/structure/nvm_paragraphs.py](../../../../../../src/spec_parser/structure/nvm_paragraphs.py) |
| 12 `spec_parser.structure.nvm_paragraphs._word_lines` | 함수 | 붙임표에서 나뉜 본문 두 줄이 같은 합성어를 이루는지 확인한다. | [12-_word_lines/design.md](12-_word_lines/design.md) | [../../../../../../src/spec_parser/structure/nvm_paragraphs.py](../../../../../../src/spec_parser/structure/nvm_paragraphs.py) |
| 13 `spec_parser.structure.nvm_paragraphs.word_space` | 함수 | 문단의 표시에서 두 줄 사이에 추가한 공백 한 글자의 위치를 찾는다. | [13-word_space/design.md](13-word_space/design.md) | [../../../../../../src/spec_parser/structure/nvm_paragraphs.py](../../../../../../src/spec_parser/structure/nvm_paragraphs.py) |
| 14 `spec_parser.structure.nvm_paragraphs.limit_word` | 함수 | 두 쪽에 걸쳐 이미 연결한 한도 항목의 non-zero 안에 합성 공백이 들어가지 않도록 판별한다. | [14-limit_word/design.md](14-limit_word/design.md) | [../../../../../../src/spec_parser/structure/nvm_paragraphs.py](../../../../../../src/spec_parser/structure/nvm_paragraphs.py) |
| 15 `spec_parser.structure.nvm_paragraphs._limit_side` | 함수 | 한도 항목의 한쪽 부분을 이루는 인쇄 줄과 표시 근거를 확인한다. | [15-_limit_side/design.md](15-_limit_side/design.md) | [../../../../../../src/spec_parser/structure/nvm_paragraphs.py](../../../../../../src/spec_parser/structure/nvm_paragraphs.py) |
| 16 `spec_parser.structure.nvm_paragraphs._word_source` | 함수 | 붙임표가 있는 문단의 같은 쪽 원문 전체를 대조한다. | [16-_word_source/design.md](16-_word_source/design.md) | [../../../../../../src/spec_parser/structure/nvm_paragraphs.py](../../../../../../src/spec_parser/structure/nvm_paragraphs.py) |
| 17 `spec_parser.structure.nvm_paragraphs._sentence_parts` | 함수 | 대문자나 인용 번호에서 쪽이 바뀐 문장을 문구와 두 쪽의 원문으로 식별한다. | [17-_sentence_parts/design.md](17-_sentence_parts/design.md) | [../../../../../../src/spec_parser/structure/nvm_paragraphs.py](../../../../../../src/spec_parser/structure/nvm_paragraphs.py) |
| 18 `spec_parser.structure.nvm_paragraphs.sentence_turn` | 함수 | 대문자나 번호로 이어지는 한 문장을 쪽 경계에서 연결할 근거를 확인한다. | [18-sentence_turn/design.md](18-sentence_turn/design.md) | [../../../../../../src/spec_parser/structure/nvm_paragraphs.py](../../../../../../src/spec_parser/structure/nvm_paragraphs.py) |
| 19 `spec_parser.structure.nvm_paragraphs._front_line` | 함수 | 표지·규격 소개·연락처·공지의 원문 한 줄과 서식·식별자를 확인한다. | [19-_front_line/design.md](19-_front_line/design.md) | [../../../../../../src/spec_parser/structure/nvm_paragraphs.py](../../../../../../src/spec_parser/structure/nvm_paragraphs.py) |
| 20 `spec_parser.structure.nvm_paragraphs._front_block` | 함수 | 보조 문단의 모든 줄과 원문 조각·출력 글자의 직접 대응을 확인한다. | [20-_front_block/design.md](20-_front_block/design.md) | [../../../../../../src/spec_parser/structure/nvm_paragraphs.py](../../../../../../src/spec_parser/structure/nvm_paragraphs.py) |
| 21 `spec_parser.structure.nvm_paragraphs._front_space` | 함수 | 표지나 우편 주소가 끝난 자리와 다음 쪽의 시작 위치 및 여백을 확인한다. | [21-_front_space/design.md](21-_front_space/design.md) | [../../../../../../src/spec_parser/structure/nvm_paragraphs.py](../../../../../../src/spec_parser/structure/nvm_paragraphs.py) |
| 22 `spec_parser.structure.nvm_paragraphs.front_turn` | 함수 | 표지와 규격 소개, 우편 주소와 다음 쪽 공지가 별개의 문단인지 확인한다. | [22-front_turn/design.md](22-front_turn/design.md) | [../../../../../../src/spec_parser/structure/nvm_paragraphs.py](../../../../../../src/spec_parser/structure/nvm_paragraphs.py) |
| 23 `spec_parser.structure.nvm_paragraphs._front_words` | 함수 | 판본에 맞는 표지와 규격 소개 또는 주소와 별도 공지인지 확인한다. | [23-_front_words/design.md](23-_front_words/design.md) | [../../../../../../src/spec_parser/structure/nvm_paragraphs.py](../../../../../../src/spec_parser/structure/nvm_paragraphs.py) |
| 24 `spec_parser.structure.nvm_paragraphs.footer_space` | 함수 | 이름공간 관리 문단의 끝줄에 붙은 꼬리선 아래 공백을 식별한다. | [24-footer_space/design.md](24-footer_space/design.md) | [../../../../../../src/spec_parser/structure/nvm_paragraphs.py](../../../../../../src/spec_parser/structure/nvm_paragraphs.py) |
| 25 `spec_parser.structure.nvm_paragraphs._namespace_break` | 함수 | 이름공간 관리의 두 문단 경계에서 실제 글자와 꼬리선의 위치를 확인한다. | [25-_namespace_break/design.md](25-_namespace_break/design.md) | [../../../../../../src/spec_parser/structure/nvm_paragraphs.py](../../../../../../src/spec_parser/structure/nvm_paragraphs.py) |
| 26 `spec_parser.structure.nvm_paragraphs._footer_gap` | 함수 | 겹친 본문 끝줄 부근에서 원래 꼬리선 외의 방해물을 찾는다. | [26-_footer_gap/design.md](26-_footer_gap/design.md) | [../../../../../../src/spec_parser/structure/nvm_paragraphs.py](../../../../../../src/spec_parser/structure/nvm_paragraphs.py) |
| 27 `spec_parser.structure.nvm_paragraphs._notice_key` | 함수 | 개정판 공지와 기능 종료 예고의 원문 인쇄 및 획 지문을 구한다. | [27-_notice_key/design.md](27-_notice_key/design.md) | [../../../../../../src/spec_parser/structure/nvm_paragraphs.py](../../../../../../src/spec_parser/structure/nvm_paragraphs.py) |
| 28 `spec_parser.structure.nvm_paragraphs._notice_source` | 함수 | 공지면의 실제 줄·글자와 밑줄·꼬리선의 원래 인쇄를 대조한다. | [28-_notice_source/design.md](28-_notice_source/design.md) | [../../../../../../src/spec_parser/structure/nvm_paragraphs.py](../../../../../../src/spec_parser/structure/nvm_paragraphs.py) |
| 29 `spec_parser.structure.nvm_paragraphs._notice_words` | 함수 | 밑줄로 표시한 공지 문구를 판과 쪽에 따라 인쇄 순서로 구한다. | [29-_notice_words/design.md](29-_notice_words/design.md) | [../../../../../../src/spec_parser/structure/nvm_paragraphs.py](../../../../../../src/spec_parser/structure/nvm_paragraphs.py) |
| 30 `spec_parser.structure.nvm_paragraphs._notice_characters` | 함수 | 밑줄의 네 변과 맞닿은 문자들의 원문 번호와 서체를 확인한다. | [30-_notice_characters/design.md](30-_notice_characters/design.md) | [../../../../../../src/spec_parser/structure/nvm_paragraphs.py](../../../../../../src/spec_parser/structure/nvm_paragraphs.py) |
| 31 `spec_parser.structure.nvm_paragraphs.front_underlines` | 함수 | 개정판 공지의 실제 밑줄과 그 위의 원문 문자 번호를 함께 구한다. | [31-front_underlines/design.md](31-front_underlines/design.md) | [../../../../../../src/spec_parser/structure/nvm_paragraphs.py](../../../../../../src/spec_parser/structure/nvm_paragraphs.py) |
| 32 `spec_parser.structure.nvm_paragraphs.front_starts` | 함수 | 개정판 2쪽에서 서로 다른 공지 문단이 시작되는 원래 줄의 번호를 구한다. | [32-front_starts/design.md](32-front_starts/design.md) | [../../../../../../src/spec_parser/structure/nvm_paragraphs.py](../../../../../../src/spec_parser/structure/nvm_paragraphs.py) |

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../01-types/design.md](../../01-types/design.md) | 원문과 조립 자료형을 참조한다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../05-text/01-build_lines/design.md](../05-text/01-build_lines/design.md) | 앞부분의 각 줄과 꼬리선 아래의 공백을 원래 문자로 재조립한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../05-text/01-build_lines/design.md](../05-text/01-build_lines/design.md) | 앞부분의 각 줄과 꼬리선 아래의 공백을 원래 문자로 재조립한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| nvm-paragraphs-load | 모듈 가져오기와 직접 실행 | 선언 완료, 외부 상태 변경 없음 | 가상환경에서 공개 이름과 참조·순환 및 예외 전파를 확인한다. |
| nvm-paragraphs-break | 원문 끝줄 길이와 단어 간격이 다른 두 문단 | 별개 설명과 독립 조건은 유지 | 원문 줄·쪽·인쇄 구분선, 표시와 매핑의 불일치 및 다른 배치를 시험한다. |
| nvm-paragraphs-join | 두 쪽에 걸친 같은 문단의 두 문장 | 1.0e와 1.3의 해당 문장 쌍을 이어 읽음 | 원래 문단과 이웃 문단, 다른 판본의 해당 위치, 한 쪽과 다른 쪽의 글자 매핑 및 재개봉을 대조한다. |
| nvm-paragraphs-words | 줄 끝 붙임표 또는 한도 목록의 쪽을 넘긴 붙임표에 합성 공백이 들어감 | 세 문맥 일곱 곳과 한 항목에서 한 글자씩 공백 제거 | 실제 원문, 직접 대응, 첫머리와 뒤의 용어, 그 외 삽입·문장·범위를 대조한다. |
| nvm-paragraphs-source | 붙임표가 든 문단의 다른 줄에서 원문과 표시가 불일치 | 문단 전체 보류 | 나머지 줄의 쪽·표식·문자·매핑·좌표와 두 등록상표의 크기를 확인한다. |
| nvm-paragraphs-sentence | 다음 쪽의 첫 글자가 대문자나 숫자인 미완성 문장 | 일곱 판 열네 곳의 원문 그대로 연결 | 두 쪽의 접속 표현, 같은 문단 안의 다른 단어와 인쇄 줄을 바꾸어 보고 기존 단락과 지적도 비교한다. |
| nvm-paragraphs-front | 여덟 판의 표지와 별도 주소·고지 | 서로 독립된 두 문단으로 유지 | 실제 아홉 곳의 여백·서체·주소·매핑, 한 문자 변경과 인접 쪽 오류를 대조한다. |
| nvm-paragraphs-footer | 1.0a 93쪽의 이름공간 관리 설명과 바로 아래쪽의 공백 | 별도 한 글자 보존 후 94쪽과의 경계에서 별개 문단 확인 | 실제 두 줄의 매핑과 구분선, 여백 글자·행과 다음 쪽의 보존 및 재개봉을 대조한다. |
| nvm-paragraphs-notice | 여덟 판 공지의 제목·링크와 주소, 기능 종료 예고 | 아홉 쪽 밑줄 40개와 해당 문자 1,312자 | 제목의 콜론, 주소의 괄호와 마침표, 두 번 인쇄된 주소, 서체·위치·선 중복·원문·쪽 손상, 새 문단 및 간섭을 대조한다. |
