import asyncio
import sys
import aiohttp
from bs4 import BeautifulSoup

sys.stdout.reconfigure(encoding="utf-8")

CHANNELS = ["beauty_job", "nail_vakansii"]


async def check(session, ch):
    url = f"https://t.me/s/{ch}"
    async with session.get(url, headers={"User-Agent": "Mozilla/5.0"}, timeout=aiohttp.ClientTimeout(total=15)) as resp:
        html = await resp.text()
        soup = BeautifulSoup(html, "html.parser")
        extra = soup.select_one(".tgme_page_extra")
        print(f"\n@{ch} — {extra.get_text(strip=True) if extra else '?'}")
        msgs = soup.select(".tgme_widget_message_wrap")
        for msg in msgs[-5:]:
            date_el = msg.select_one(".tgme_widget_message_date time")
            date = date_el.get("datetime", "?")[:10] if date_el else "?"
            text_el = msg.select_one(".tgme_widget_message_text")
            text = text_el.get_text(strip=True)[:120] if text_el else ""
            print(f"  [{date}] {text}")


async def main():
    async with aiohttp.ClientSession() as session:
        for ch in CHANNELS:
            await check(session, ch)


if __name__ == "__main__":
    asyncio.run(main())
