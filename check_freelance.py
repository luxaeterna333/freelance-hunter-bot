import asyncio
import sys
import aiohttp
from bs4 import BeautifulSoup

sys.stdout.reconfigure(encoding="utf-8")

# Channels specifically for freelance ORDERS (not jobs)
CANDIDATES = [
    "fl_zakas",
    "freelance_zakazy",
    "freelance_zakaz",
    "fl_orders",
    "freelance_project",
    "zakazy_freelance",
    "frilans_zakazy",
    "zakaz_bot",
    "zakaz_it",
    "fl_projects",
    "freelance_proekty",
    "zakazy_it",
    "web_zakazy",
    "bot_zakazy",
    "freelancezakazyru",
    "itfreelance_zakas",
    "workfree_ru",
    "freelance_birzha",
    "freelance_exchange",
    "weblancer_ru",
    "freelanseru",
    "frilans_birzha",
    "freelanceforall",
    "freelance_na_zakaz",
    "web_orders_ru",
    "fl_ru",
    "fl_freelance",
    "freelance_chat_ru",
    "freelancers_chat",
    "webdev_freelance",
    "freelancetask",
    "frilans_chat",
    "it_zakazy",
    "kwork_channel",
    "freelance_board",
    "zakaz_freelance_ru",
    "dev_orders",
    "programmist_freelance",
    "freelance_rabota",
    "freelance_work_ru",
]


async def check(session, channel):
    url = f"https://t.me/s/{channel}"
    try:
        async with session.get(url, timeout=aiohttp.ClientTimeout(total=10)) as resp:
            html = await resp.text()
            soup = BeautifulSoup(html, "html.parser")
            msgs = soup.select(".tgme_widget_message_wrap")
            if not msgs:
                return None

            last = msgs[-1]
            date_el = last.select_one(".tgme_widget_message_date time")
            date = date_el.get("datetime", "")[:10] if date_el else "?"
            text_el = last.select_one(".tgme_widget_message_text")
            text = text_el.get_text(strip=True)[:80] if text_el else ""

            if date >= "2025":
                return (channel, len(msgs), date, text)
            return None
    except:
        return None


async def main():
    async with aiohttp.ClientSession(headers={
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/120.0.0.0"
    }) as session:
        results = await asyncio.gather(*[check(session, ch) for ch in CANDIDATES])

    alive = [r for r in results if r]
    alive.sort(key=lambda x: x[2], reverse=True)

    if not alive:
        print("No active freelance order channels found")
        return

    for ch, count, date, text in alive:
        print(f"  @{ch:30s} msgs={count:2d}  last={date}  {text[:60]}")


if __name__ == "__main__":
    asyncio.run(main())
