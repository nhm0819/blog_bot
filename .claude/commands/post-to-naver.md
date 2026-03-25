---
description: 작성된 글을 네이버 블로그에 포스팅합니다. 사용법: /post-to-naver [파일경로]
disable-model-invocation: true
---

다음 작업을 수행하세요.

1. $ARGUMENTS가 있으면 해당 경로의 파일을 사용하고, 없으면 오늘 날짜의 가장 최근 post 파일을 찾는다.
   - `data/posts/` 디렉토리에서 오늘 날짜 파일 탐색
   - 파일이 없으면 /write-post를 먼저 실행하라고 안내하고 중단

2. `logs/history.json`을 확인해 해당 파일이 이미 포스팅된 이력이 있으면 중단하고 알린다.

3. .env 파일이 있는지 확인한다. 없으면 .env.example을 참고해 .env 파일을 만들어달라고 안내하고 중단한다.

4. `.venv/Scripts/python scripts/post_naver.py "{파일경로}"` 를 실행한다.

5. 포스팅 결과를 출력한다.
