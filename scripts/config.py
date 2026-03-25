"""
중앙 설정 관리 모듈.
환경변수 로드 및 프로젝트 경로 상수를 한 곳에서 관리한다.
"""

import os
import sys
from pathlib import Path

from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_RAW_DIR = PROJECT_ROOT / "data" / "raw"
DATA_POSTS_DIR = PROJECT_ROOT / "data" / "posts"
LOGS_DIR = PROJECT_ROOT / "logs"

# .env 로드
load_dotenv(PROJECT_ROOT / ".env")

# 수집 설정
MAX_ARTICLES = int(os.getenv("MAX_ARTICLES", "10"))
SNIPPET_LENGTH = 500
REQUEST_DELAY = 1.0

# 포스팅 설정
MAX_RETRIES = int(os.getenv("MAX_RETRIES", "2"))
DRY_RUN = os.getenv("DRY_RUN", "false").lower() == "true"
HEADLESS = os.getenv("HEADLESS", "true").lower() != "false"

# 네이버 계정
NAVER_USERNAME = os.getenv("NAVER_USERNAME", "")
NAVER_PASSWORD = os.getenv("NAVER_PASSWORD", "")


def validate_env():
    """필수 환경변수가 설정되어 있는지 검증한다."""
    missing = []
    if not NAVER_USERNAME:
        missing.append("NAVER_USERNAME")
    if not NAVER_PASSWORD:
        missing.append("NAVER_PASSWORD")
    if missing:
        print(f"오류: .env 파일에 다음 환경변수를 설정하세요: {', '.join(missing)}")
        sys.exit(1)


# HTTP 요청 헤더
REQUEST_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/124.0.0.0 Safari/537.36"
    )
}
