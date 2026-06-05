import asyncio
import sys
import aiohttp

sys.stdout.reconfigure(encoding="utf-8")

CHANNELS = [
    # Current list
    "freelance_hunt_work",
    "freelancetaverna",
    "devjob",
    "thisisfreel",
    "webfreelancepro",
    "python_freelance",
    "zapros_it",
    "freelance_orders",
    "bot_jobs",
    "tg_freelance",
    "freelance_it_orders",
    "dev_freelance",
    "itfrilans",
    "it_freelancing",
    "freelancedevjobs",
    # New candidates
    "freelancerru",
    "freelance_zakazov",
    "fl_zakazchik",
    "web_freelancers",
    "devwork",
    "itjob_russia",
    "freelance_job_it",
    "bots_developers",
    "freelance_now",
    "rabota_it_freelance",
    "python_jobs",
    "telegram_bot_dev",
    "parsers_jobs",
    "freelance_dev",
    "remote_it_jobs",
    "remote_work_it",
    "fordev",
    "freelance_with_love",
    "behired",
    "jobs_in_it",
    "norussian_it",
    "getitdone_jobs",
    "upwork_ru",
    "frontend_jobs",
    "pycharm_jobs",
    "it_rabota",
    "freelance_ru",
    "devhunt",
    "workinit",
    "frilansim",
    "tproger_official",
    "freelance_challenge",
    "job_freelance",
    "webdev_jobs",
    "cod1ng",
]


async def check(session, channel):
    url = f"https://t.me/s/{channel}"
    try:
        async with session.get(url, timeout=aiohttp.ClientTimeout(total=10)) as resp:
            if resp.status != 200:
                return channel, "DEAD", 0, f"HTTP {resp.status}"
            html = await resp.text()
            if "tgme_page_description" in html and ("channel" in html.lower() or "subscribers" in html.lower()):
                # It's a valid channel but check if it has messages
                pass
            if "tgme_widget_message_wrap" in html:
                count = html.count("tgme_widget_message_wrap")
                return channel, "ALIVE", count, ""
            if "tgme_page_extra" in html:
                return channel, "ALIVE_EMPTY", 0, "No recent messages visible"
            if "If you have <strong>Telegram</strong>" in html:
                return channel, "PRIVATE", 0, "Private or doesn't exist"
            return channel, "UNKNOWN", 0, ""
    except Exception as e:
        return channel, "ERROR", 0, str(e)[:50]


async def main():
    async with aiohttp.ClientSession(headers={
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/120.0.0.0"
    }) as session:
        tasks = [check(session, ch) for ch in CHANNELS]
        results = await asyncio.gather(*tasks)

    alive = []
    dead = []
    for channel, status, count, note in sorted(results, key=lambda x: (-x[2], x[0])):
        if status == "ALIVE" and count > 0:
            print(f"  OK  @{channel:30s} messages: {count}")
            alive.append(channel)
        else:
            print(f"  --  @{channel:30s} {status} {note}")
            dead.append(channel)

    print(f"\n=== ALIVE: {len(alive)} | DEAD/EMPTY: {len(dead)} ===")
    print("\nWorking channels:")
    for ch in alive:
        print(f'    "{ch}",')


if __name__ == "__main__":
    asyncio.run(main())
