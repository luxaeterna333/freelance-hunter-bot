import asyncio
import sys
import aiohttp

sys.stdout.reconfigure(encoding="utf-8")

CHANNELS = [
    "freelancefind",
    "fl_ru_orders",
    "itjobsremote",
    "workanywhere",
    "devjobs_ru",
    "freelance_zakas",
    "botdev_jobs",
    "pythonist",
    "telegram_dev_jobs",
    "freelance_web_dev",
    "remotejobsru",
    "habr_career_bot",
    "kwork_orders",
    "web_job_freelance",
    "freelance_py",
    "zakazbot",
    "botmakers",
    "dev_zakas",
    "freelance_daily",
    "freelance_live",
    "freelancer_orders",
    "work_zilla_orders",
    "djinni_jobs",
    "proglib",
    "devs_hire",
    "distantsiya",
    "myresume_freelance",
    "freelance_finder",
    "jobsit",
    "habr_com",
    "we_need_dev",
    "udalenka_vacansii",
    "developers_hub",
    "coding_ru",
    "python_scripts",
    "remotework_ru",
    "workzilla_chat",
    "it_vakansii",
    "telegram_bot_chat",
    "ai_jobs_ru",
]


async def check(session, channel):
    url = f"https://t.me/s/{channel}"
    try:
        async with session.get(url, timeout=aiohttp.ClientTimeout(total=10)) as resp:
            if resp.status != 200:
                return channel, "DEAD", 0
            html = await resp.text()
            if "tgme_widget_message_wrap" in html:
                count = html.count("tgme_widget_message_wrap")
                return channel, "ALIVE", count
            if "tgme_page_extra" in html:
                return channel, "ALIVE_EMPTY", 0
            return channel, "PRIVATE", 0
    except Exception:
        return channel, "ERROR", 0


async def main():
    async with aiohttp.ClientSession(headers={
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/120.0.0.0"
    }) as session:
        tasks = [check(session, ch) for ch in CHANNELS]
        results = await asyncio.gather(*tasks)

    for channel, status, count in sorted(results, key=lambda x: (-x[2], x[0])):
        if status == "ALIVE" and count > 0:
            print(f"  OK  @{channel:30s} messages: {count}")
        else:
            print(f"  --  @{channel:30s} {status}")


if __name__ == "__main__":
    asyncio.run(main())
