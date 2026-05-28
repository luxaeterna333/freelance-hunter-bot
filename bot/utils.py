from database.models import Vacancy


def format_vacancy(v: Vacancy) -> str:
    budget = _format_budget(v.budget_min, v.budget_max, v.currency)
    hot = "🔥 " if v.is_hot else ""
    complexity_emoji = {"easy": "🟢", "medium": "🟡", "hard": "🔴"}.get(v.complexity, "⚪")

    lines = [
        f"{hot}<b>{v.title}</b>",
        f"💰 {budget}",
        f"📍 {v.source.upper()}",
        f"{complexity_emoji} Сложность: {v.complexity}",
        f"🎯 AI Score: {v.ai_score}/100",
    ]

    if v.technologies:
        lines.append(f"🛠 {v.technologies}")

    if v.ai_summary:
        lines.append(f"\n📝 {v.ai_summary}")

    if v.suggested_price:
        lines.append(f"💡 Рекоменд. цена: {v.suggested_price} {v.currency}")
    if v.suggested_days:
        lines.append(f"⏱ Рекоменд. срок: {v.suggested_days} дн.")
    if v.win_chance:
        lines.append(f"📈 Шанс получить: {int(v.win_chance * 100)}%")

    return "\n".join(lines)


def _format_budget(bmin: int | None, bmax: int | None, currency: str) -> str:
    if bmin and bmax and bmin != bmax:
        return f"{bmin:,} — {bmax:,} {currency}".replace(",", " ")
    if bmin:
        return f"{bmin:,} {currency}".replace(",", " ")
    if bmax:
        return f"до {bmax:,} {currency}".replace(",", " ")
    return "Не указан"
