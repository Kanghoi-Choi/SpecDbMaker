# feedback_html.py 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 소스 파일
- 이름: `spec_parser.review.feedback_html`의 `feedback_html.py`
- 구현 위치: [../../../../../../src/spec_parser/review/feedback_html.py](../../../../../../src/spec_parser/review/feedback_html.py)
- 역할: 원문별 의견과 대조 결과를 로컬에서 읽을 수 있는 한국어 HTML 한 문서로 만든다.
- 직접 구현하는 범위: 표준 라이브러리·보고서 자료형 참조와 함수 선언
- 하위가 담당하는 범위: 입력 출처 정리, 표시 데이터 직렬화, 허용할 표시 코드와 서식의 지문 계산, HTML 조립

## 범위·전제·실행 환경

[../../../../design.md](../../../../design.md)의 Python 3.12 가상환경을 사용한다. [../../../../../../pyproject.toml](../../../../../../pyproject.toml)에서 `spec_parser.review`의 패키지 자료로 [../../../../../../src/spec_parser/review/feedback_view.html](../../../../../../src/spec_parser/review/feedback_view.html)을 포함한다. 이 문서를 만드는 데 브라우저나 별도 서버는 필요하지 않다.

## 참조 계약

- [../09-feedback_report/design.md](../09-feedback_report/design.md)의 대상·의견·관계·수치와 [../08-feedback/design.md](../08-feedback/design.md)의 발행 항목, 파일 문제와 현재 판정 사유를 읽는다.
- [../11-feedback_view/design.md](../11-feedback_view/design.md)의 표시 틀에서 고정 서식·코드와 세 치환 위치만 사용한다.

## 사용 조건과 보장

- 사용 전 조건: 한 번의 집계를 마친 `FeedbackReport`와 표시할 안내 문구를 넘긴다. 호출 중 입력을 바꾸지 않는다.
- 정상 완료 시 보장: 출처와 원래 의견, 판정 근거를 별도로 읽을 수 있는 HTML 문자열을 반환한다. 정상 빈 파일과 제외 파일도 포함한다.
- 실패 시 보장: 패키지 자료 누락·해석·형식 오류, 값 표현 실패를 그대로 전달한다. 파일 쓰기나 부분 보고서 반환이 없다.
- 사용자 책임: 필요한 경우 반환값을 새 파일에 UTF-8로 저장한다. 보고서 안에는 원문 위치와 의견·메모·파일명이 있으므로 로컬 검토 자료로 관리한다.

## 공개 인터페이스

| 공개 이름 | 종류·역할 | 정의 위치·계약 | 공개 방식 |
| --- | --- | --- | --- |
| `render_feedback` | 보고서와 안내 문구로 HTML 문자열을 만든다. | 하위 01 | 직접 정의 |

패키지의 작업 API나 외부 검수 호출에서 이 기능을 자동 실행하지 않는다.

## import·참조

```python
from __future__ import annotations

import base64
import hashlib
import json
from dataclasses import fields
from importlib.resources import files

from spec_parser.review.feedback import FeedbackFile
from spec_parser.review.feedback_report import FeedbackReport
```

| 가져오는 대상 | 원본·경로 | 가져오는 조건·시점 | 용도 |
| --- | --- | --- | --- |
| `annotations, fields` | 위 표준 라이브러리 | 항상 선언 전 | 타입 평가 연기와 자료형 필드 읽기 |
| `base64, hashlib, json, files` | 위 표준 라이브러리 | 항상 선언 전 | 고정 표시 코드의 SHA-256과 JSON 준비, 패키지 자료 접근 |
| `FeedbackFile, FeedbackReport` | [../08-feedback/design.md](../08-feedback/design.md) · [../09-feedback_report/design.md](../09-feedback_report/design.md) | 항상 선언 전 | 파일과 보고서 계약 사용 |

## 초기화·진입점

호출자가 함수를 실행할 때만 설치된 패키지의 표시 틀을 읽는다. 직접 실행 경로와 모듈별 저장 상태는 없다.

## 상태·외부 변화

고정된 HTML 자료 하나만 UTF-8로 읽어 닫는다. 답변 파일·PDF·현재 저장본을 열지 않고 외부 요청, 브라우저 실행과 파일 저장을 하지 않는다. 기존 화면을 불러오거나 그 안의 스크립트를 복사하지 않는다.

## 외부 형식

### 표시 데이터

문서의 `id="data"`인 `application/json` 블록 하나에 다음 다섯 필드를 넣는다. 키는 아래 순서, 목록과 튜플은 원래 순서를 유지한다. 판정 필드에 새 의미를 부여하지 않는다.

| 키 | 값과 대응 |
| --- | --- |
| `counts` | [../09-feedback_report/design.md](../09-feedback_report/design.md)의 집계 수치 전체 |
| `files` | 각 파일의 `number, name, sha256, scope, bundle, screen_sha256s, entry_count, problem`이다. `name`에는 마지막 파일명만 둔다. 오류는 `code, row, field` 또는 `null`이다. |
| `targets` | 대상의 `scope, item, status, reasons, current, opinions, flags`와 내부 필드를 그대로 보존한다. 의견의 각 출처는 파일 번호와 행 번호의 쌍이다. |
| `relations` | 정렬한 관계를 `[종류, 판본, ID, 대상 번호 배열]`로 바꾼 배열이다. 대상 번호는 1부터 센다. |
| `notes` | 로컬 발행 기준과 제외한 화면 등 호출자가 명시한 문자열 배열이다. 기본값은 빈 배열이다. |

HTML 문맥에서는 U+003C, U+003E, U+0026, U+2028, U+2029를 JSON 유니코드 이스케이프로 쓴다. 의견의 줄바꿈과 공백·제어 문자까지 JSON 해석으로 원래 값을 얻는다. 사용자 입력은 서식·마크업·실행 코드·원본 경로에 넣지 않는다.

### 문서 조립

표시 틀에는 단독 `<style>`과 단독 `<script>` 블록 한 개씩, 치환 표식 `@@STYLE@@`, `@@SCRIPT@@`, `@@DATA@@`가 각각 한 번 있다. 코드·서식의 시작 태그 직후부터 종료 태그 직전까지의 UTF-8 바이트에서 SHA-256을 구하고 표준 Base64로 변환한다. 줄바꿈은 읽을 때 LF로 통일한다. 두 지문을 먼저 적용하고 마지막에 데이터만 한 번 치환한다. 데이터 속에 표식이 있어도 다시 처리하지 않는다.

## 하위 설계

| 번호·이름 | 종류 | 담당 범위 | 설계서 | 구현 위치 |
| --- | --- | --- | --- | --- |
| 01 `render_feedback` | 함수 | 집계 데이터와 표시 틀을 결합한 HTML 문자열 | [01-render_feedback/design.md](01-render_feedback/design.md) | `feedback_html.py` |
| 02 `_json_fields` | 함수 | 보고서에서 JSON으로 보일 자료형의 필드 열람 | [02-_json_fields/design.md](02-_json_fields/design.md) | `feedback_html.py` |
| 03 `_file_info` | 함수 | 원래 파일의 출처·제외 사유와 입력 수 | [03-_file_info/design.md](03-_file_info/design.md) | `feedback_html.py` |
| 04 `_payload` | 함수 | 표시할 원문·현재 판정·집계·관계와 안내를 안전한 JSON으로 변환 | [04-_payload/design.md](04-_payload/design.md) | `feedback_html.py` |
| 05 `_integrity` | 함수 | 인라인 서식과 표시 코드의 허용 지문 계산 | [05-_integrity/design.md](05-_integrity/design.md) | `feedback_html.py` |

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../09-feedback_report/03-feedbackreport/design.md](../09-feedback_report/03-feedbackreport/design.md) | 집계 결과를 표시 데이터로 바꾼다. | 필드 계약·선언, 연결 시 집계 구현 검증 | 구현 착수 전, 실제 집계 연결 검증 전 |
| [../11-feedback_view/design.md](../11-feedback_view/design.md) | 정해진 표식과 고정 코드를 사용한다. | 문서 구조 계약, 실제 렌더링에는 표시 틀 준비 | 구현 전, 연결 검증 전 |
| 하위 02~05 | 표시 데이터·지문 조립 | 계약 확정, 연결 시 해당 구현 검증 통과 | 호출부 구현 전, 연결 검증 전 |

## 상세 동작

1. 위 import를 차례대로 수행한다. 불러오기 오류는 호출자에게 전달한다.
2. 비공개 함수 02~05, 공개 함수 01 순으로 선언한다. 표시 틀 읽기를 시작하지 않는다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| FH-1 설치와 초기화 | 패키지 파일과 독립 설치본 | 표시 틀이 포함되고 모듈 import 때 입력과 표시 틀을 열지 않는다. | 배포 파일 목록과 실행 중 읽기 기록을 대조한다. |
| FH-2 내용과 경계 | 각 범위와 오류·빈 파일, 마크업·닫는 태그·치환 표식이 있는 의견 | 다섯 키가 원래 계약과 같다. 추가 스크립트·HTML 해석이 없다. | JSON 복원값과 화면에 표시한 문구를 대조한다. |
| FH-3 고정 코드 | 일반·긴 의견과 서로 다른 입력 | 허용한 스크립트와 서식 지문은 동일하다. 파일 저장·외부 요청은 없다. | 문서에서 독립 계산하고 격리 브라우저의 요청·오류를 관찰한다. |
