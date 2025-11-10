import os
import logging
from datetime import datetime
from telegram import Update
from telegram.ext import Application, MessageHandler, filters, ContextTypes, JobQueue
from pathlib import Path

# =================== НАСТРОЙКИ ===================
TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN")  # 📌 Хранится в Render как переменная окружения
if not TELEGRAM_TOKEN:
    raise ValueError("❌ TELEGRAM_TOKEN не установлен. Проверьте переменные окружения на Render.")

SOURCE_CHANNEL = "@finanosint"   # Откуда читать
TARGET_CHANNEL = "@time_n_John"  # Куда отправлять аналитику
SEEN_FILE = "seen.txt"           # Файл для хранения уже отправленных заголовков
LOG_FILE = "analyzer.log"

# =================== ЛОГИРОВАНИЕ ===================
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO,
    handlers=[
        logging.FileHandler(LOG_FILE, encoding='utf-8'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# =================== ЗАГРУЗКА УЖЕ ВИДЕННЫХ ЗАГОЛОВКОВ ===================
def load_seen():
    if not Path(SEEN_FILE).exists():
        return set()
    with open(SEEN_FILE, 'r', encoding='utf-8') as f:
        return set(line.strip() for line in f if line.strip())

def save_seen(seen):
    with open(SEEN_FILE, 'w', encoding='utf-8') as f:
        for title in seen:
            f.write(title + '\n')

seen_titles = load_seen()

# =================== ОБРАБОТЧИК НОВОСТЕЙ ===================
async def handle_new_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message or update.message.chat.username != SOURCE_CHANNEL[1:]:
        return

    title = update.message.text.strip()
    if not title:
        return

    # Пропускаем, если уже видели
    if title in seen_titles:
        return

    seen_titles.add(title)
    save_seen(seen_titles)
    logger.info(f"✅ Новость сохранена: {title[:50]}...")

# =================== ФОРМИРОВАНИЕ АНАЛИТИЧЕСКОЙ ЗАПИСКИ ===================
def generate_summary():
    if not seen_titles:
        return "📊 Аналитическая записка за сегодня:\n\nНовых релевантных новостей не обнаружено."

    count = len(seen_titles)
    summary = f"📊 **Аналитическая записка за {datetime.now().strftime('%d.%m.%Y')}**\n\n"
    summary += f"✅ За сегодня собрано **{count}** новостей из канала @{SOURCE_CHANNEL[1:]}\n\n"
    summary += "📌 Все новости — отфильтрованы в источнике. Ниже — полный список:\n\n"

    for i, title in enumerate(seen_titles, 1):
        summary += f"{i}. {title}\n"

    summary += "\n*Аналитика сформирована автоматически. Источник: @finanosint.*"

    return summary

# =================== ОТПРАВКА В 21:00 ===================
async def send_daily_summary(context: ContextTypes.DEFAULT_TYPE):
    logger.info("⏳ Запуск ежедневного анализа в 21:00...")
    summary = generate_summary()
    await context.bot.send_message(
        chat_id=TARGET_CHANNEL,
        text=summary,
        parse_mode="Markdown"
    )
    logger.info("✅ Аналитика отправлена в " + TARGET_CHANNEL)

    # Опционально: очистить список после отправки (если нужно — уберите, чтобы сохранять историю)
    # seen_titles.clear()
    # save_seen(seen_titles)

# =================== ЗАПУСК ===================
if __name__ == "__main__":
    app = Application.builder().token(TELEGRAM_TOKEN).build()

    # Слушаем все сообщения из канала
    app.add_handler(MessageHandler(filters.Chat(username=SOURCE_CHANNEL) & filters.TEXT, handle_new_message))

    # Отправка аналитики в 21:00 каждый день
    app.job_queue.run_daily(send_daily_summary, time=datetime.strptime("21:00", "%H:%M").time())

    logger.info("🚀 Бот запущен. Следит за @" + SOURCE_CHANNEL[1:] + " и отправляет сводку в " + TARGET_CHANNEL + " в 21:00")
    logger.info("💾 Заголовки сохраняются в " + SEEN_FILE)

    app.run_polling()
