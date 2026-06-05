import asyncio
import sys
import aiohttp
from bs4 import BeautifulSoup

sys.stdout.reconfigure(encoding="utf-8")

CHANNELS = [
    "freelancetaverna",
    "freelance_orders",
    "bot_jobs",
    "bots_developers",
    "it_freelancing",
    "python_freelance",
    "freelancerru",
    "remote_it_jobs",
    "remote_work_it",
    "webdev_jobs",
    "behired",
    "upwork_ru",
    "djinni_jobs",
    "freelance_daily",
    "kwork_orders",
    "udalenka_vacansii",
]


async def check(session, channel):
    url = f"https://t.me/s/{channel}"
    try:
        async with session.get(url, timeout=aiohttp.ClientTimeout(total=10)) as resp:
            html = await resp.text()
            soup = BeautifulSoup(html, "html.parser")

            msgs = soup.select(".tgme_widget_message_wrap")
            if not msgs:
                extra = soup.select_one(".tgme_page_extra")
                if extra:
                    return channel, "NO_MESSAGES", 0, extra.get_text(strip=True), ""
                return channel, "DEAD", 0, "", ""

            last_msg = msgs[-1]
            date_el = last_msg.select_one(".tgme_widget_message_date time")
            last_date = date_el.get("datetime", "") if date_el else "?"

            text_el = last_msg.select_one(".tgme_widget_message_text")
            preview = text_el.get_text(strip=True)[:60] if text_el else ""

            return channel, "ALIVE", len(msgs), last_date, preview
    except Exception as e:
        return channel, "ERROR", 0, str(e)[:40], ""


async def main():
    async with aiohttp.ClientSession(headers={
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/120.0.0.0"
    }) as session:
        tasks = [check(session, ch) for ch in CHANNELS]
        results = await asyncio.gather(*tasks)

    for channel, status, count, info, preview in results:
        if status == "ALIVE":
            print(f"  OK  @{channel:25s} msgs={count:2d}  last={info[:16]}  {preview[:50]}")
        else:
            print(f"  BAD @{channel:25s} {status}  {info}")


if __name__ == "__main__":
    asyncio.run(main())
