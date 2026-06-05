import asyncio
import sys
import aiohttp
from bs4 import BeautifulSoup

sys.stdout.reconfigure(encoding="utf-8")

CANDIDATES = [
    "freelance_tg",
    "myresume",
    "headzio",
    "jobgeeks",
    "devjobsonly",
    "getmatch_ru",
    "jobsforeveryone",
    "vas3k_jobs",
    "tgwork",
    "devjobshub",
    "freelance_zakazchik",
    "freelancejobru",
    "dou_jobs",
    "startupjobs",
    "workplacechat",
    "devtalks",
    "hrlead",
    "jobsfordevs",
    "remoteru",
    "devjobslist",
    "itremote",
    "freelancechat",
    "jobsdevops",
    "it_jobs_board",
    "job_lab",
    "finder_freelance",
    "freelanceworkru",
    "rabotadoma",
    "freelanceprojectss",
    "ithunter",
    "frontendwork",
    "jobsintech",
    "remotejob_ru",
    "dev_vacancies",
    "findafreelancer",
    "it_job_hub",
    "rabotaremote",
    "digitalfreelance",
    "jobs_hub_it",
    "devjobsnow",
]


async def check(session, channel):
    url = f"https://t.me/s/{channel}"
    try:
        async with session.get(url, timeout=aiohttp.ClientTimeout(total=10)) as resp:
            html = await resp.text()
            soup = BeautifulSoup(html, "html.parser")
            msgs = soup.select(".tgme_widget_message_wrap")
            if not msgs:
                return channel, "DEAD", 0, ""
            last = msgs[-1]
            date_el = last.select_one(".tgme_widget_message_date time")
            last_date = date_el.get("datetime", "")[:10] if date_el else "?"
            return channel, "ALIVE", len(msgs), last_date
    except:
        return channel, "ERROR", 0, ""


async def main():
    async with aiohttp.ClientSession(headers={
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/120.0.0.0"
    }) as session:
        results = await asyncio.gather(*[check(session, ch) for ch in CANDIDATES])

    for ch, status, count, date in sorted(results, key=lambda x: x[3], reverse=True):
        if status == "ALIVE" and count > 0 and date >= "2025":
            print(f"  OK  @{ch:30s} msgs={count:2d}  last={date}")
        elif status == "ALIVE" and count > 0:
            print(f"  OLD @{ch:30s} msgs={count:2d}  last={date}")


if __name__ == "__main__":
    asyncio.run(main())
