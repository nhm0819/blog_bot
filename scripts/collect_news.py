"""
주제 키워드 기반 구글 뉴스 RSS 수집 스크립트.

사용법:
    python collect_news.py "반도체 시황"
"""

import argparse
import ipaddress
import json
import re
import time
from datetime import date
from pathlib import Path
from urllib.parse import urlparse

import feedparser
import requests
from bs4 import BeautifulSoup

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_RAW_DIR = PROJECT_ROOT / "data" / "raw"

MAX_ARTICLES = 10
SNIPPET_LENGTH = 500
REQUEST_DELAY = 1.0

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/124.0.0.0 Safari/537.36"
    )
}


def make_safe_filename(topic: str) -> str:
    safe = re.sub(r"[^\w가-힣]", "_", topic)
    safe = re.sub(r"_+", "_", safe).strip("_")
    return safe


_PRIVATE_RANGES = [
    ipaddress.ip_network("10.0.0.0/8"),
    ipaddress.ip_network("172.16.0.0/12"),
    ipaddress.ip_network("192.168.0.0/16"),
    ipaddress.ip_network("127.0.0.0/8"),
    ipaddress.ip_network("169.254.0.0/16"),
    ipaddress.ip_network("::1/128"),
]


def _is_safe_url(url: str) -> bool:
    """http/https 스킴이고 사설 IP 대역이 아닌 URL인지 확인한다."""
    try:
        parsed = urlparse(url)
        if parsed.scheme not in ("http", "https"):
            return False
        host = parsed.hostname or ""
        addr = ipaddress.ip_address(host)
        return not any(addr in net for net in _PRIVATE_RANGES)
    except ValueError:
        # 호스트가 IP가 아닌 도메인이면 안전하다고 간주
        return True
    except Exception:
        return False


def fetch_content_snippet(url: str) -> str:
    """기사 URL에서 본문 텍스트 첫 500자를 추출한다. 실패 시 빈 문자열 반환."""
    if not _is_safe_url(url):
        return ""
    try:
        resp = requests.get(url, headers=HEADERS, timeout=10)
        resp.raise_for_status()
        soup = BeautifulSoup(resp.text, "html.parser")

        for tag in soup(["script", "style", "nav", "header", "footer", "aside"]):
            tag.decompose()

        article = soup.find("article") or soup.find("div", class_=re.compile(r"article|content|body"))
        target = article if article else soup.body
        if target is None:
            return ""

        text = target.get_text(separator=" ", strip=True)
        return text[:SNIPPET_LENGTH]
    except requests.exceptions.RequestException:
        return ""


def collect_news(keyword: str) -> dict:
    encoded_keyword = requests.utils.quote(keyword)
    rss_url = (
        f"https://news.google.com/rss/search?"
        f"q={encoded_keyword}&hl=ko&gl=KR&ceid=KR:ko"
    )

    feed = feedparser.parse(rss_url)
    articles = []

    for entry in feed.entries[:MAX_ARTICLES]:
        title = entry.get("title", "")
        summary = entry.get("summary", "")
        link = entry.get("link", "")
        published = entry.get("published", "")

        time.sleep(REQUEST_DELAY)
        snippet = fetch_content_snippet(link)

        articles.append({
            "title": title,
            "summary": summary,
            "link": link,
            "published": published,
            "content_snippet": snippet,
        })

    return {
        "topic": keyword,
        "date": str(date.today()),
        "articles": articles,
    }


def main():
    parser = argparse.ArgumentParser(description="주제 키워드로 구글 뉴스 RSS 수집")
    parser.add_argument("topic", help="검색할 주제 키워드 (예: '반도체 시황')")
    args = parser.parse_args()

    DATA_RAW_DIR.mkdir(parents=True, exist_ok=True)

    result = collect_news(args.topic)

    safe_topic = make_safe_filename(args.topic)
    today = date.today().isoformat()
    filename = f"{safe_topic}_{today}.json"
    filepath = DATA_RAW_DIR / filename

    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)

    print(f"수집 완료: {len(result['articles'])}건")
    print(f"저장 경로: {filepath}")


if __name__ == "__main__":
    main()
