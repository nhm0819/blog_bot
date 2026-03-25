"""
Playwright를 이용한 네이버 블로그 자동 포스팅 스크립트.

사용법:
    python post_naver.py "data/posts/post_반도체_시황_2026-03-24.md"
"""

import argparse
import asyncio
import json
import random
import re
import sys
import traceback
from datetime import date, datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from playwright.async_api import async_playwright

from config import (
    DRY_RUN,
    HEADLESS,
    LOGS_DIR,
    MAX_RETRIES,
    NAVER_PASSWORD,
    NAVER_USERNAME,
    validate_env,
)


def random_delay() -> float:
    return random.uniform(0.5, 1.5)


def parse_post_file(filepath: str) -> tuple[str, str, list[str]]:
    """마크다운 파일에서 제목, 본문, 태그를 분리한다."""
    with open(filepath, "r", encoding="utf-8") as f:
        lines = f.readlines()

    if not lines:
        raise ValueError("포스트 파일이 비어 있습니다.")

    title = lines[0].strip().lstrip("# ")
    body_lines = []
    tags = []

    for line in lines[1:]:
        stripped = line.strip()
        if re.match(r"^#\S", stripped):
            found_tags = re.findall(r"#(\S+)", stripped)
            tags.extend(found_tags)
        else:
            body_lines.append(line)

    body = "".join(body_lines).strip()
    return title, body, tags


def update_history(filepath: str, success: bool, screenshot: str = ""):
    """logs/history.json에 포스팅 이력을 추가한다."""
    LOGS_DIR.mkdir(parents=True, exist_ok=True)
    history_path = LOGS_DIR / "history.json"

    history = []
    if history_path.exists():
        with open(history_path, "r", encoding="utf-8") as f:
            try:
                history = json.load(f)
            except json.JSONDecodeError:
                history = []

    history.append({
        "date": str(date.today()),
        "file": str(filepath),
        "success": success,
        "screenshot": screenshot,
    })

    with open(history_path, "w", encoding="utf-8") as f:
        json.dump(history, f, ensure_ascii=False, indent=2)


def _log_error(error: Exception):
    """에러 정보를 logs/error.log에 기록한다. 비밀번호 등 민감 정보는 제외한다."""
    LOGS_DIR.mkdir(parents=True, exist_ok=True)
    error_log_path = LOGS_DIR / "error.log"

    error_msg = traceback.format_exc()
    # 민감 정보 마스킹
    if NAVER_PASSWORD:
        error_msg = error_msg.replace(NAVER_PASSWORD, "****")
    if NAVER_USERNAME:
        error_msg = error_msg.replace(NAVER_USERNAME, "****")

    # str(error)도 동일하게 마스킹
    error_str = str(error)
    if NAVER_PASSWORD:
        error_str = error_str.replace(NAVER_PASSWORD, "****")
    if NAVER_USERNAME:
        error_str = error_str.replace(NAVER_USERNAME, "****")

    timestamp = datetime.now().isoformat()
    entry = f"[{timestamp}] {type(error).__name__}: {error_str}\n{error_msg}\n"

    with open(error_log_path, "a", encoding="utf-8") as f:
        f.write(entry)


async def post_to_naver(title: str, body: str, tags: list[str]):
    """Playwright로 네이버 블로그에 글을 발행한다."""
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=HEADLESS)
        context = await browser.new_context(
            user_agent=(
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/124.0.0.0 Safari/537.36"
            ),
            viewport={"width": 1280, "height": 900},
        )
        page = await context.new_page()

        try:
            # 1. 네이버 로그인
            await page.goto("https://nid.naver.com/nidlogin.login")
            await page.wait_for_load_state("networkidle")
            await page.wait_for_timeout(int(random_delay() * 1000))

            await page.fill("#id", NAVER_USERNAME)
            await page.wait_for_timeout(int(random_delay() * 1000))
            await page.fill("#pw", NAVER_PASSWORD)
            await page.wait_for_timeout(int(random_delay() * 1000))
            await page.click("#log\\.login")
            await page.wait_for_load_state("networkidle")
            await page.wait_for_timeout(3000)

            # CAPTCHA 대응: 로그인 페이지에 남아 있으면 사용자에게 알림
            if "nidlogin" in page.url:
                print("경고: 로그인에 실패했습니다. CAPTCHA가 필요할 수 있습니다.")
                print("브라우저에서 직접 로그인을 완료해 주세요. 30초 대기합니다...")
                await page.wait_for_timeout(30000)

            # 2. 블로그 글쓰기 페이지 이동
            write_url = f"https://blog.naver.com/{NAVER_USERNAME}/postwrite"
            await page.goto(write_url)
            await page.wait_for_load_state("networkidle")
            await page.wait_for_timeout(3000)

            # 3. 스마트에디터 4 - 제목 입력
            title_selector = "span.se-placeholder.__se_placeholder"
            await page.wait_for_selector(title_selector, timeout=10000)
            await page.click(title_selector)
            await page.wait_for_timeout(int(random_delay() * 1000))
            await page.keyboard.type(title, delay=50)
            await page.wait_for_timeout(int(random_delay() * 1000))

            # 4. 본문 영역으로 이동 후 입력
            await page.keyboard.press("Tab")
            await page.wait_for_timeout(int(random_delay() * 1000))

            # 본문을 줄 단위로 입력
            for line in body.split("\n"):
                await page.keyboard.type(line, delay=20)
                await page.keyboard.press("Enter")
                await page.wait_for_timeout(100)

            await page.wait_for_timeout(int(random_delay() * 1000))

            # 5. 태그 입력
            if tags:
                tag_input_selector = "input.tag_input.__tag_input"
                try:
                    await page.wait_for_selector(tag_input_selector, timeout=5000)
                    for tag in tags:
                        await page.fill(tag_input_selector, tag)
                        await page.wait_for_timeout(300)
                        await page.keyboard.press("Enter")
                        await page.wait_for_timeout(int(random_delay() * 1000))
                except Exception:
                    print("경고: 태그 입력 영역을 찾지 못했습니다. 태그 없이 발행합니다.")

            # 6. 발행 버튼 클릭
            publish_btn = "button.publish_btn__Y5mLP, button:has-text('발행')"
            await page.click(publish_btn)
            await page.wait_for_timeout(2000)

            # 발행 확인 (공개 설정 팝업)
            confirm_btn = (
                "button.confirm_btn, button:has-text('발행'), "
                "button:has-text('확인')"
            )
            try:
                await page.click(confirm_btn, timeout=5000)
            except Exception:
                pass

            await page.wait_for_load_state("networkidle")
            await page.wait_for_timeout(3000)

            # 7. 스크린샷 저장
            LOGS_DIR.mkdir(parents=True, exist_ok=True)
            screenshot_path = str(LOGS_DIR / f"screenshot_{date.today()}.png")
            await page.screenshot(path=screenshot_path)

            print("포스팅 완료!")
            print(f"스크린샷: {screenshot_path}")
            return True, screenshot_path

        except Exception as exc:
            print("포스팅 중 오류가 발생했습니다.")
            _log_error(exc)
            error_screenshot = str(LOGS_DIR / f"error_{date.today()}.png")
            try:
                await page.screenshot(path=error_screenshot)
            except Exception:
                pass
            return False, ""

        finally:
            await browser.close()


def post_with_retry(title: str, body: str, tags: list[str]):
    """post_to_naver를 MAX_RETRIES번까지 재시도한다."""
    for attempt in range(1, MAX_RETRIES + 2):  # 최초 1회 + 재시도 MAX_RETRIES회
        success, screenshot = asyncio.run(post_to_naver(title, body, tags))
        if success:
            return success, screenshot
        if attempt <= MAX_RETRIES:
            print(f"재시도 {attempt}/{MAX_RETRIES}...")
    return False, ""


def main():
    parser = argparse.ArgumentParser(description="네이버 블로그 자동 포스팅")
    parser.add_argument("filepath", help="포스트 마크다운 파일 경로")
    args = parser.parse_args()

    filepath = Path(args.filepath)
    if not filepath.exists():
        print(f"오류: 파일을 찾을 수 없습니다: {filepath}")
        sys.exit(1)

    title, body, tags = parse_post_file(str(filepath))
    print(f"제목: {title}")
    print(f"본문: {len(body)}자")
    print(f"태그: {', '.join(tags)}")

    if DRY_RUN:
        print("dry-run 모드: 포스팅을 건너뜁니다.")
        update_history(str(filepath), True)
        return

    validate_env()

    success, screenshot = post_with_retry(title, body, tags)
    update_history(str(filepath), success, screenshot)

    if not success:
        sys.exit(1)


if __name__ == "__main__":
    main()
