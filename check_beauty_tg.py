import asyncio
import sys
import aiohttp
from bs4 import BeautifulSoup

sys.stdout.reconfigure(encoding="utf-8")

CANDIDATES = [
    "beauty_vakansii",
    "beauty_job",
    "beautyrabota",
    "nail_vakansii",
    "beauty_masters",
    "nail_masters_job",
    "beauty_work",
    "beautyfreelance",
    "nailwork",
    "beautyjobs",
    "krasota_vakansii",
    "beauty_hiring",
    "nailmaster_vakansii",
    "beautymaster_work",
    "beauty_birzha",
    "nail_job_ru",
    "beauty_specialist",
    "beautyindustry_job",
    "nailists",
    "beauty_salon_job",
    "nail_studio_job",
    "beauty_staff",
    "beauty_recruiter",
    "beautyhr",
    "nail_career",
    "beauty_podrabotka",
    "beautywork_ru",
    "nail_master_work",
    "beauty_zarabotok",
    "beautymarket_job",
]


async def check(session, ch):
    url = f"https://t.me/s/{ch}"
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
                return (ch, len(msgs), date, text)
    except:
        pass
    return None


async def main():
    async with aiohttp.ClientSession(headers={
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/120.0.0.0"
    }) as session:
        results = await asyncio.gather(*[check(session, ch) for ch in CANDIDATES])

    alive = [r for r in results if r]
    if not alive:
        print("No active beauty TG channels found")
        return

    alive.sort(key=lambda x: x[2], reverse=True)
    for ch, count, date, text in alive:
        print(f"  @{ch:30s} msgs={count:2d}  last={date}  {text[:60]}")


if __name__ == "__main__":
    asyncio.run(main())
