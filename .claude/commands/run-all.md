---
description: 수집 → 글쓰기 → 포스팅 전체 파이프라인을 실행합니다. 사용법: /run-all <주제>
disable-model-invocation: true
---

전체 파이프라인을 순서대로 실행한다:

1. $ARGUMENTS가 비어있으면 사용자에게 주제를 입력해달라고 안내하고 중단한다.

2. /collect $ARGUMENTS 실행 — 정보 수집

3. /write-post $ARGUMENTS 실행 — 블로그 글 작성

4. 작성된 글을 보여주고 "네이버에 포스팅할까요? (y/n)"를 사용자에게 확인한다.

5. 확인 시 /post-to-naver 실행 — 네이버에 포스팅

각 단계 실패 시 즉시 중단하고 원인을 알린다.
