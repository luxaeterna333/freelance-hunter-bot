import asyncio
import sys
import aiohttp
from bs4 import BeautifulSoup

sys.stdout.reconfigure(encoding="utf-8")

CHANNELS = [
    "freelancetaverna",
    "bot_jobs",
    "udalenka_vacansii",
    "dou_jobs",
    "it_jobs_board",
    "headzio",
    "it_job_hub",
    "remote_it_jobs",
    "remotejob_ru",
]


async def check(session, channel):
    url = f"https://t.me/s/{channel}"
    try:
        async with session.get(url, timeout=aiohttp.ClientTimeout(total=15)) as resp:
            html = await resp.text()
            soup = BeautifulSoup(html, "html.parser")

            # Check page info
            title_el = soup.select_one(".tgme_page_title span")
            title = title_el.get_text(strip=True) if title_el else "?"
            extra_el = soup.select_one(".tgme_page_extra")
            extra = extra_el.get_text(strip=True) if extra_el else ""

            msgs = soup.select(".tgme_widget_message_wrap")
            if not msgs:
                return channel, title, extra, "NO MESSAGES", []

            posts = []
            for msg in msgs[-5:]:
                date_el = msg.select_one(".tgme_widget_message_date time")
                date = date_el.get("datetime", "?")[:10] if date_el else "?"
                text_el = msg.select_one(".tgme_widget_message_text")
                text = text_el.get_text(strip=True)[:80] if text_el else "[no text]"
                posts.append((date, text))

            return channel, title, extra, f"{len(msgs)} msgs", posts
    except Exception as e:
        return channel, "?", "", f"ERROR: {e}", []


async def main():
    async with aiohttp.ClientSession(headers={
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/120.0.0.0"
    }) as session:
        results = await asyncio.gather(*[check(session, ch) for ch in CHANNELS])

    for channel, title, extra, status, posts in results:
        print(f"\n{'='*60}")
        print(f"@{channel} — {title}")
        print(f"  {extra}")
        print(f"  Status: {status}")
        if posts:
            for date, text in posts:
                print(f"    [{date}] {text}")


if __name__ == "__main__":
    asyncio.run(main())
