---
description: 주제를 입력받아 관련 뉴스와 정보를 수집합니다. 사용법: /collect <주제>
---

다음 작업을 순서대로 수행하세요.

1. $ARGUMENTS가 비어있으면 사용자에게 주제를 입력해달라고 안내하고 중단한다.

2. `.venv/Scripts/python` (Windows) 또는 `.venv/bin/python`을 사용해 `scripts/collect_news.py "$ARGUMENTS"` 를 실행한다.
   - 실행 전 .venv가 있는지 확인하고, 없으면 `python -m venv .venv && .venv/Scripts/pip install -r requirements.txt` 실행

3. 수집된 JSON 파일을 읽어 수집된 기사 목록 (번호, 제목, 출처)을 표시한다.

4. "수집 완료: {건수}건의 기사를 수집했습니다. /write-post로 글을 작성할 수 있습니다."를 출력한다.
