# Freelance Hunter Bot

Telegram-бот для автоматического поиска фриланс-заказов на разработку. Парсит заказы с нескольких площадок, оценивает их релевантность с помощью AI и отправляет уведомления о подходящих проектах.

## Возможности

- **Мульти-парсер** — FL.ru, Telegram-каналы (15+ каналов), HH.ru, Kwork, Freelancehunt
- **AI-скоринг** — каждый заказ оценивается нейросетью (1-100) по релевантности, сложности и потенциальной прибыльности
- **Умные уведомления** — push только по заказам с высоким скором (50+)
- **Генерация откликов** — AI создаёт персонализированный текст отклика на языке заказа
- **Фильтры** — бюджет, ключевые слова, чёрный список, режим "только горячие"
- **Избранное и скрытие** — сохраняй интересные заказы, скрывай нерелевантные
- **Ежедневный дайджест** — AI-сводка лучших заказов за день
- **Статистика** — аналитика по площадкам и откликам

## Стек

- **Python 3.12+**, asyncio
- **aiogram 3** — Telegram Bot API
- **SQLAlchemy 2 + aiosqlite** — async ORM + SQLite (WAL mode)
- **OpenAI-compatible API** — AI-анализ и генерация текста
- **BeautifulSoup + aiohttp** — парсинг веб-страниц
- **APScheduler** — периодический запуск парсеров
- **structlog** — структурированное логирование

## Архитектура

```
freelance_hunter/
├── bot/                  # Telegram-бот (aiogram 3)
│   ├── handlers/         # Обработчики команд и callback'ов
│   │   ├── start.py      # /start, главное меню
│   │   ├── vacancies.py  # Просмотр заказов, избранное, скрытие
│   │   ├── respond.py    # AI-генерация откликов
│   │   ├── filters.py    # Настройка фильтров (FSM)
│   │   ├── stats.py      # Статистика по площадкам
│   │   └── settings.py   # Настройки уведомлений
│   ├── keyboards/        # Inline-клавиатуры
│   ├── middlewares/      # Throttling middleware
│   └── states/           # FSM-состояния
├── parsers/              # Парсеры площадок
│   ├── base.py           # Базовый класс (retry, proxy, User-Agent rotation)
│   ├── fl.py             # FL.ru — HTML-парсинг проектов
│   ├── telegram_channels.py  # 15+ Telegram-каналов с заказами
│   ├── hh.py             # HeadHunter API
│   ├── kwork.py          # Kwork
│   └── freelancehunt.py  # Freelancehunt API
├── ai/                   # AI-модуль
│   ├── analyzer.py       # Скоринг заказов (score, complexity, win_chance)
│   └── responder.py      # Генерация откликов (авто-определение языка)
├── database/
│   ├── models.py         # SQLAlchemy модели (User, Vacancy, Favorite, Hidden)
│   ├── repo.py           # Репозитории (async CRUD)
│   └── session.py        # Async engine, WAL mode, connection pool
├── services/
│   └── vacancy_service.py  # Пайплайн: парсинг → фильтрация → AI-анализ → сохранение
├── notifications/
│   └── notifier.py       # Push-уведомления + ежедневный дайджест
├── scheduler/
│   └── jobs.py           # APScheduler: периодический парсинг + дайджест
├── filters/
│   └── vacancy_filter.py # Фильтрация по бюджету, словам, blacklist
├── config.py             # Конфигурация (pydantic-settings + .env)
└── main.py               # Точка входа
```

## Быстрый старт

```bash
git clone https://github.com/YOUR_USERNAME/freelance-hunter-bot.git
cd freelance-hunter-bot

python -m venv .venv
.venv\Scripts\activate        # Windows
# source .venv/bin/activate   # Linux/Mac

pip install -r requirements.txt

cp .env.example .env
# Заполнить BOT_TOKEN, AI_API_KEY, ADMIN_IDS

python main.py
```

## Конфигурация (.env)

| Переменная | Описание |
|---|---|
| `BOT_TOKEN` | Токен Telegram-бота от @BotFather |
| `ADMIN_IDS` | Telegram ID администраторов (через запятую) |
| `AI_API_KEY` | API-ключ для AI (OpenAI-совместимый провайдер) |
| `AI_BASE_URL` | Base URL AI API |
| `AI_MODEL` | Модель для анализа |
| `PARSE_INTERVAL_*` | Интервалы парсинга в секундах |
| `HOT_VACANCY_THRESHOLD` | Порог для "горячих" заказов (default: 70) |

## Команды бота

| Команда | Описание |
|---|---|
| `/start` | Главное меню |
| Новые заказы | Последние подходящие заказы с пагинацией |
| Горячие | Заказы с AI-score 70+ |
| Избранное | Сохранённые заказы |
| Откликнуться | AI генерирует текст отклика |
| Фильтры | Бюджет, ключевые слова, чёрный список |
| Статистика | Аналитика по площадкам за 7 дней |

## Как работает AI-скоринг

Каждый заказ оценивается по шкале 1-100:
- **80-100** — Telegram-боты, парсеры, скрипты автоматизации
- **60-80** — API-интеграции, backend-задачи
- **40-60** — Веб-разработка
- **0-10** — Вакансии на постоянную работу (отсеиваются)

Дополнительно AI определяет: сложность, технологии, рекомендуемую цену, срок выполнения и шанс получить заказ.

## Лицензия

MIT
