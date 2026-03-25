# 네이버 블로그 자동 포스팅 봇

![Python](https://img.shields.io/badge/Python-3.13-blue?logo=python)
![Playwright](https://img.shields.io/badge/Playwright-automated-green?logo=playwright)
![License](https://img.shields.io/badge/License-MIT-yellow)

## 개요

- Claude Code가 주제를 받아 **뉴스 수집 -> 글 작성 -> 네이버 포스팅**까지 자동 수행
- 별도 LLM API 호출 불필요 -- Claude Code 자체가 글쓰기 주체

## 주요 기능

- 임의 주제 기반 구글 뉴스 RSS 수집
- Claude Code 직접 블로그 글 작성
- Playwright 네이버 자동 포스팅
- dry-run 모드 (포스팅 없이 테스트)
- 포스팅 재시도 로직

## 설치

### 사전 요구사항

- Python 3.11+
- `.venv` 가상환경 권장

### 설치 방법

```bash
python -m venv .venv

# Windows
.venv/Scripts/pip install -r requirements.txt
.venv/Scripts/playwright install chromium

# macOS / Linux
.venv/bin/pip install -r requirements.txt
.venv/bin/playwright install chromium
```

### 환경 변수 설정

`.env.example`을 `.env`로 복사한 뒤 값을 편집합니다.

```bash
cp .env.example .env
```

## 사용 방법

### 슬래시 커맨드 (Claude Code 내)

| 커맨드 | 설명 |
|--------|------|
| `/collect <주제>` | 구글 뉴스 RSS로 기사 수집 |
| `/write-post` | Claude Code가 블로그 글 작성 |
| `/post-to-naver` | 네이버 블로그 자동 포스팅 |
| `/run-all <주제>` | 전체 파이프라인 한 번에 |

### 직접 실행

```bash
# 뉴스 수집
.venv/Scripts/python scripts/collect_news.py "반도체 시황"

# 네이버 포스팅
.venv/Scripts/python scripts/post_naver.py data/posts/post_반도체_시황_2026-03-25.md
```

## 디렉토리 구조

```
blog_bot/
├── CLAUDE.md                        # Claude Code 행동 지침
├── README.md                        # 이 파일
│
├── .claude/
│   └── commands/                    # 슬래시 커맨드
│       ├── collect.md               # /collect
│       ├── write-post.md            # /write-post
│       ├── post-to-naver.md         # /post-to-naver
│       └── run-all.md               # /run-all
│
├── .env                             # 환경 변수 (Git 제외)
├── .env.example                     # 환경 변수 예시
├── .gitignore
├── requirements.txt
│
├── scripts/
│   ├── config.py                    # 중앙 설정 관리 (경로, 환경변수, 상수)
│   ├── collect_news.py              # 구글 뉴스 RSS 수집
│   └── post_naver.py                # Playwright 포스팅 자동화
│
├── data/
│   ├── raw/                         # 수집된 원본 데이터 (JSON)
│   └── posts/                       # Claude가 작성한 블로그 글 (Markdown)
│
└── logs/
    └── history.json                 # 포스팅 이력 (중복 방지)
```

## 환경 변수 전체 목록

| 변수명 | 기본값 | 설명 |
|--------|--------|------|
| `NAVER_USERNAME` | 필수 | 네이버 아이디 |
| `NAVER_PASSWORD` | 필수 | 네이버 비밀번호 |
| `HEADLESS` | `true` | 브라우저 headless 여부 |
| `DRY_RUN` | `false` | `true` 시 포스팅 없이 테스트 |
| `MAX_ARTICLES` | `10` | 수집할 최대 기사 수 |
| `MAX_RETRIES` | `2` | 포스팅 실패 시 재시도 횟수 |

## 주의사항

- 하루 **3건 이하** 포스팅 권장 (계정 제재 방지)
- `.env` 파일 절대 커밋 금지
- 네이버 UI 업데이트 시 셀렉터 재확인 필요
- CAPTCHA 발생 시 `HEADLESS=false`로 전환하여 수동 처리
