# 네이버 블로그 자동 포스팅 봇

## 프로젝트 개요

Claude Code가 직접 뉴스/시장 데이터를 수집하고, 블로그 글을 작성한 뒤,
Playwright로 네이버 블로그에 자동 포스팅하는 워크플로우.

Claude API를 별도 호출하지 않고, Claude Code 자체가 글쓰기 주체가 된다.

---

## 프로젝트 구조

```
naver-blog-bot/
├── CLAUDE.md                        # 이 파일 — Claude Code 행동 지침
│
├── .claude/
│   └── commands/                    # 슬래시 커맨드 (워크플로우 자동화)
│       ├── collect.md               # /collect  — 뉴스·시장 데이터 수집
│       ├── write-post.md            # /write-post — 블로그 글 작성
│       ├── post-to-naver.md         # /post-to-naver — 네이버에 포스팅
│       └── run-all.md               # /run-all  — 전체 파이프라인 한 번에 실행
│
├── .env                             # 네이버 계정 정보 (Git 제외)
├── .env.example
├── requirements.txt
│
├── scripts/
│   ├── config.py                    # 중앙 설정 관리 (경로, 환경변수, 상수)
│   ├── collect_news.py              # RSS·NewsAPI로 오늘의 뉴스 수집
│   ├── collect_market.py            # 코스피·환율·주요 종목 수집
│   └── post_naver.py                # Playwright 포스팅 자동화
│
├── data/
│   ├── raw/                         # 수집된 원본 데이터 (JSON)
│   └── posts/                       # Claude가 작성한 블로그 글 (Markdown)
│
└── logs/
    └── history.json                 # 포스팅 이력 (중복 방지)
```

---

## 환경 변수 (.env)

```env
NAVER_USERNAME=네이버_아이디
NAVER_PASSWORD=네이버_비밀번호
NEWS_API_KEY=newsapi_키_선택사항
HEADLESS=true
DRY_RUN=false
MAX_ARTICLES=10
MAX_RETRIES=2
```

---

## 슬래시 커맨드 정의

### `/collect` → `.claude/commands/collect.md`

```markdown
---
description: 오늘의 뉴스와 시장 데이터를 수집합니다
disable-model-invocation: false
---

다음 작업을 순서대로 수행하세요.

1. `scripts/collect_news.py`를 실행해 오늘의 주요 경제·시장 뉴스를 수집한다.
   - 수집 결과는 `data/raw/news_YYYY-MM-DD.json`으로 저장
   - 수집할 뉴스: 주요 경제 뉴스 5~10건 (제목, 요약, 출처, URL)

2. `scripts/collect_market.py`를 실행해 오늘의 시장 데이터를 수집한다.
   - 수집 결과는 `data/raw/market_YYYY-MM-DD.json`으로 저장
   - 수집 항목: 코스피, 코스닥, USD/KRW 환율, 주요 종목 5개 (삼성전자 포함)

3. 수집 완료 후 간략한 수집 요약을 출력한다.
```

---

### `/write-post` → `.claude/commands/write-post.md`

```markdown
---
description: 수집된 데이터를 바탕으로 네이버 블로그 글을 작성합니다
disable-model-invocation: false
---

다음 작업을 수행하세요.

1. `data/raw/news_YYYY-MM-DD.json`과 `data/raw/market_YYYY-MM-DD.json`을 읽는다.
   (오늘 날짜 파일이 없으면 /collect를 먼저 실행하라고 안내)

2. 아래 형식의 네이버 블로그 글을 직접 작성한다:

   [작성 규칙]
   - 제목: 오늘 날짜 포함, 핵심 키워드 강조, 40자 이내
   - 분량: 본문 800~1200자
   - 구성: 도입 → 주요 뉴스 2~3건 분석 → 시장 데이터 해석 → 전망 및 한 줄 요약
   - 톤: 전문적이되 읽기 쉬운 한국어, 이모지 적절히 활용
   - 소제목은 ## 사용, 핵심 수치는 **굵게** 강조
   - 마지막에 해시태그 10개 포함 (예: #코스피 #주식 #경제뉴스)

3. 작성된 글을 `data/posts/post_YYYY-MM-DD.md`로 저장한다.

4. 작성된 글의 제목과 글자 수를 출력한다.
```

---

### `/post-to-naver` → `.claude/commands/post-to-naver.md`

```markdown
---
description: 작성된 글을 네이버 블로그에 포스팅합니다
disable-model-invocation: true
---

다음 작업을 수행하세요.

1. `data/posts/post_YYYY-MM-DD.md`를 읽어 제목, 본문, 해시태그를 분리한다.

2. `logs/history.json`을 확인해 오늘 이미 포스팅한 이력이 있으면 중단하고 알린다.

3. `scripts/post_naver.py`를 실행해 네이버 블로그에 포스팅한다.
   - 스크립트는 Playwright를 사용해 로그인 → 글쓰기 → 발행 순서로 동작
   - 포스팅 성공 시 스크린샷을 `logs/screenshot_YYYY-MM-DD.png`로 저장

4. 포스팅 결과(성공/실패, URL)를 `logs/history.json`에 기록한다.
```

---

### `/run-all` → `.claude/commands/run-all.md`

```markdown
---
description: 수집 → 글쓰기 → 포스팅 전체 파이프라인을 한 번에 실행합니다
disable-model-invocation: true
---

전체 파이프라인을 순서대로 실행한다:

1. /collect 실행 — 뉴스·시장 데이터 수집
2. /write-post 실행 — 블로그 글 작성
3. 작성된 글을 보여주고 포스팅 여부를 사용자에게 확인한다.
4. 확인 시 /post-to-naver 실행 — 네이버에 포스팅

각 단계 실패 시 즉시 중단하고 원인을 알린다.
```

---

## 스크립트 구현 가이드

### `scripts/collect_news.py`
- 연합뉴스(`https://www.yonhapnewstv.co.kr/feed/`) 등 RSS 파싱
- `feedparser` 라이브러리 사용
- 경제·증권 카테고리 뉴스 필터링
- 결과를 JSON으로 저장

```python
# 핵심 로직 예시
import feedparser, json
from datetime import date

RSS_FEEDS = [
    "https://www.yonhapnewstv.co.kr/feed/",
    "https://rss.hankyung.com/economy.xml",
]

def collect():
    articles = []
    for url in RSS_FEEDS:
        feed = feedparser.parse(url)
        for entry in feed.entries[:5]:
            articles.append({
                "title": entry.title,
                "summary": entry.get("summary", ""),
                "link": entry.link,
                "published": entry.get("published", "")
            })
    
    path = f"data/raw/news_{date.today()}.json"
    with open(path, "w", encoding="utf-8") as f:
        json.dump(articles, f, ensure_ascii=False, indent=2)
    return path
```

### `scripts/collect_market.py`
- `yfinance`로 코스피(`^KS11`), 코스닥(`^KQ11`), 환율(`KRW=X`) 수집
- 전일 대비 등락률 계산 포함

```python
import yfinance as yf
from datetime import date
import json

TICKERS = {
    "코스피": "^KS11",
    "코스닥": "^KQ11",
    "USD/KRW": "KRW=X",
    "삼성전자": "005930.KS",
}

def collect():
    data = {}
    for name, ticker in TICKERS.items():
        t = yf.Ticker(ticker)
        hist = t.history(period="2d")
        if len(hist) >= 2:
            prev, curr = hist["Close"].iloc[-2], hist["Close"].iloc[-1]
            data[name] = {
                "price": round(curr, 2),
                "change_pct": round((curr - prev) / prev * 100, 2)
            }
    
    path = f"data/raw/market_{date.today()}.json"
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    return path
```

### `scripts/post_naver.py`
- Playwright로 네이버 로그인 → 스마트에디터 → 발행
- 환경변수에서 계정 정보 로드
- 사람처럼 보이도록 딜레이 필수 (`await page.wait_for_timeout(1000)`)

```python
import asyncio
from playwright.async_api import async_playwright
from dotenv import load_dotenv
import os, sys, json
from datetime import date

load_dotenv()

async def post(title: str, content: str, tags: list[str]):
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        context = await browser.new_context(
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
        )
        page = await context.new_page()

        # 1. 로그인
        await page.goto("https://nid.naver.com/nidlogin.login")
        await page.fill("#id", os.getenv("NAVER_USERNAME"))
        await page.wait_for_timeout(500)
        await page.fill("#pw", os.getenv("NAVER_PASSWORD"))
        await page.wait_for_timeout(500)
        await page.click(".btn_login")
        await page.wait_for_load_state("networkidle")

        # 2. 블로그 글쓰기 진입
        await page.goto("https://blog.naver.com/PostWriteForm.naver")
        await page.wait_for_load_state("networkidle")
        await page.wait_for_timeout(2000)

        # 3. 제목 입력 (iframe 내부)
        title_frame = page.frame_locator("iframe#titleIframe")
        await title_frame.locator("textarea, [contenteditable]").fill(title)
        await page.wait_for_timeout(800)

        # 4. 본문 입력
        content_frame = page.frame_locator("iframe#mainFrame")
        await content_frame.locator(".se-content [contenteditable]").first.fill(content)
        await page.wait_for_timeout(1000)

        # 5. 발행
        await page.click("button.publish_btn, button[data-action='publish']")
        await page.wait_for_timeout(1500)
        await page.click("button.confirm_btn, button:has-text('발행')")
        await page.wait_for_load_state("networkidle")

        # 6. 스크린샷 저장
        screenshot_path = f"logs/screenshot_{date.today()}.png"
        await page.screenshot(path=screenshot_path)
        print(f"포스팅 완료. 스크린샷: {screenshot_path}")

        await browser.close()
```

---

## 의존성

```txt
# requirements.txt
playwright>=1.44.0
feedparser>=6.0.0
yfinance>=0.2.40
python-dotenv>=1.0.0
requests>=2.31.0
```

설치:
```bash
pip install -r requirements.txt
playwright install chromium
```

---

## 실행 방법

```bash
# Claude Code 실행
claude

# 개별 단계 실행
/collect          # 데이터 수집만
/write-post       # 글 작성만
/post-to-naver    # 포스팅만

# 전체 파이프라인 한 번에
/run-all
```

---

## 주의사항

| 항목 | 내용 |
|------|------|
| 포스팅 빈도 | 하루 3건 이하 권장 (계정 제재 방지) |
| 딜레이 | 모든 Playwright 액션 사이 최소 500ms 이상 |
| 저작권 | 뉴스 원문 복붙 금지 — Claude가 반드시 재작성 |
| 스마트에디터 셀렉터 | 네이버 업데이트 시 `post_naver.py` 셀렉터 재확인 필요 |
| CAPTCHA | 봇 감지 시 headless=False로 전환해 수동 처리 |
| .env | 절대 Git에 커밋하지 않는다 |