# 🤖 Finanosint Analyzer

Простой Telegram-бот, который:

- Читает все посты из канала [@finanosint](https://t.me/finanosint)
- Сохраняет заголовки, чтобы не дублировать
- Каждый день в **21:00** отправляет сводку в [@time_n_John](https://t.me/time_n_John)

Токен хранится в **Render** — никаких секретов в коде.

## Как запустить?

1. Скопируйте репозиторий
2. Создайте бота через [@BotFather](https://t.me/BotFather)
3. Добавьте бота в каналы `@finanosint` (как читателя) и `@time_n_John` (как отправителя)
4. Загрузите код на GitHub
5. Разверните на Render как Background Worker
6. В переменных окружения Render добавьте `TELEGRAM_TOKEN`

Бот работает 24/7.
