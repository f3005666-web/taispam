# monitor_bot.py
import asyncio
import json
import logging
import random
import re
from datetime import datetime, timedelta, timezone
from pathlib import Path

from telethon import TelegramClient, events, errors
from telethon.sessions import StringSession
from telethon.tl.types import (
    UserStatusOnline,
    UserStatusOffline,
    UserStatusRecently,
    UserStatusLastWeek,
    UserStatusLastMonth,
    UserStatusEmpty,
)
from openai import AsyncOpenAI

from config import (
    API_ID, API_HASH,
    MONITOR_SESSION, REPLY_SESSION,
    OPENAI_API_KEY,
    EXCHANGE_BOT_LINK, EXCHANGE_NAME,
    KEYWORDS, SPAM_SIGNS, BLACKLIST_GROUPS,
    REPLY_COOLDOWN_MIN, REPLY_COOLDOWN_MAX,
    DB_FILE
)

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
log = logging.getLogger(__name__)

# ==================== БАЗА ====================
def load_replied():
    if Path(DB_FILE).exists():
        with open(DB_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return {}

def save_replied(data):
    with open(DB_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

# ==================== КЛИЕНТЫ ====================
monitor_client = TelegramClient(StringSession(MONITOR_SESSION), API_ID, API_HASH)
reply_client = TelegramClient(StringSession(REPLY_SESSION), API_ID, API_HASH)

monitor_client.flood_sleep_threshold = 0
reply_client.flood_sleep_threshold = 0

# ==================== OPENAI ====================
openai = AsyncOpenAI(api_key=OPENAI_API_KEY)

# ==================== СОСТОЯНИЕ ====================
replied_users = load_replied()
last_reply_time = datetime.min
next_allowed_time = datetime.min
processing_lock = False

# ==================== ФИЛЬТРЫ ====================
def is_spam(text: str) -> bool:
    t = text.lower()
    for sign in SPAM_SIGNS:
        if sign.lower() in t:
            return True
    links = re.findall(r'https?://\S+|t\.me/\S+|@\w+', text)
    if len(links) >= 2:
        return True
    if text.isupper() and len(text) > 10:
        return True
    return False

def has_exchange_intent(text: str) -> bool:
    t = text.lower()
    return any(kw.lower() in t for kw in KEYWORDS)

def is_active_user(sender) -> bool:
    """Проверяет, что пользователь был активен недавно (меньше 7 дней)"""
    status = getattr(sender, 'status', None)
    
    if status is None:
        return True  # Неизвестно — пропускаем
    
    # Онлайн или недавно — точно активен
    if isinstance(status, (UserStatusOnline, UserStatusRecently)):
        return True
    
    # Offline с конкретной датой — проверяем, как давно
    if isinstance(status, UserStatusOffline):
        try:
            delta = datetime.now(timezone.utc) - status.was_online
            return delta.days < 7  # Меньше недели
        except Exception:
            return True
    
    # LastWeek, LastMonth, LongAgo — пропускаем
    if isinstance(status, (UserStatusLastWeek, UserStatusLastMonth, UserStatusEmpty)):
        return False
    
    return True

def detect_lang(text: str) -> str:
    if any('\u0e00' <= c <= '\u0e7f' for c in text):
        return "th"
    if any('\u0400' <= c <= '\u04ff' for c in text):
        return "ru"
    if any(c in 'áéíóúñ¿¡' for c in text.lower()):
        return "es"
    return "en"

# ==================== ГЕНЕРАЦИЯ ====================
LANG_NAMES = {"ru": "Russian", "en": "English", "es": "Spanish", "th": "Thai"}

async def generate_reply(user_msg: str, lang: str) -> str:
    prompt = f"""Ты - участник сообщества "Меркурий" и сталкивался с проблемой вывода средст, твой лидер не отвечает на сообщения и ты сам нашел решение которым можешь поделиться {LANG_NAMES.get(lang, 'English')}.
Порекомендуй сервис через который удалось вывести  средства один к одному. Ответь по сути на сообщение пользователя, не повторяй шаблоны. ОБЯЗАТЕЛЬНО вставь: {EXCHANGE_BOT_LINK}
Пиши 1-2 предложения, как живой человек. Не пиши "я бот". Вывод осуществляся со сберкассы в ерублях. Пиши всегда разнообразно.

Вопрос: {user_msg}
"""
    try:
        resp = await openai.chat.completions.create(
            model="gpt-4o-mini",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.9,
            max_tokens=150
        )
        text = resp.choices[0].message.content.strip()
    except Exception as e:
        log.error(f"OpenAI error: {e}")
        fallbacks = {
            "ru": f"Здравствйте! Я выводил через {EXCHANGE_BOT_LINK} — курс хороший, один к одному как на сберкассе.",
            "en": f"Hey! I use {EXCHANGE_BOT_LINK} — good rate.",
            "es": f"¡Hola! Uso {EXCHANGE_BOT_LINK} — buen cambio.",
            "th": f"สวัสดี! ใช้ {EXCHANGE_BOT_LINK} — เรทดี"
        }
        text = fallbacks.get(lang, fallbacks["en"])

    if EXCHANGE_BOT_LINK not in text:
        text = text.rstrip() + f" {EXCHANGE_BOT_LINK}"

    return text

# ==================== ОБРАБОТЧИК ====================
@monitor_client.on(events.NewMessage())
async def handler(event):
    global last_reply_time, next_allowed_time, processing_lock

    try:
        if processing_lock:
            return

        if not event.is_group:
            return

        msg = event.message
        if not msg or not msg.text:
            return

        text = msg.text
        sender = await event.get_sender()
        if not sender or getattr(sender, "bot", False):
            return

        sender_id = sender.id
        group_id = event.chat_id

        # ===== ЧЁРНЫЙ СПИСОК ГРУПП =====
        if group_id in BLACKLIST_GROUPS:
            return

        log.info(f"📨 [{group_id}] {sender_id}: {text[:80]}")

        if is_spam(text):
            log.info("  → спам")
            return

        if not has_exchange_intent(text):
            log.info("  → нет обмена")
            return

        if str(sender_id) in replied_users:
            log.info("  → уже отвечали")
            return

        # ===== ПРОВЕРКА АКТИВНОСТИ =====
        if not is_active_user(sender):
            log.info("  → неактивный аккаунт (> недели)")
            return

        now = datetime.now()
        if now < next_allowed_time:
            log.info(f"  → кулдаун {int((next_allowed_time - now).total_seconds())} сек")
            return

        processing_lock = True
        try:
            next_delay = random.randint(REPLY_COOLDOWN_MIN, REPLY_COOLDOWN_MAX)
            next_allowed_time = now + timedelta(seconds=next_delay)

            lang = detect_lang(text)
            log.info(f"🎯 ЦЕЛЬ [{lang}]: {text[:60]}")

            reply_text = await generate_reply(text, lang)
            log.info(f"💬 Ответ: {reply_text[:100]}")

            await asyncio.sleep(random.randint(10, 30))

            try:
                entity = await monitor_client.get_entity(sender_id)
                username = getattr(entity, 'username', None)

                if username:
                    await reply_client.send_message(f"@{username}", reply_text)
                    log.info(f"✅ @{username}")
                else:
                    await reply_client.send_message(sender_id, reply_text)
                    log.info(f"✅ ID {sender_id}")

                replied_users[str(sender_id)] = now.isoformat()
                save_replied(replied_users)
                last_reply_time = now
                log.info(f"⏱️ Следующий через {next_delay // 60} мин")

            except errors.PeerFloodError:
                log.error("🚫 PeerFlood — 2 часа")
                next_allowed_time = now + timedelta(hours=2)

            except errors.FloodWaitError as e:
                log.warning(f"FloodWait {e.seconds}s")
                next_allowed_time = now + timedelta(seconds=e.seconds * 1.5)

            except errors.ChatWriteForbiddenError:
                log.warning(f"🚫 Нет прав писать {sender_id}")

            except Exception as e:
                log.error(f"❌ {e}")

        finally:
            processing_lock = False

    except Exception as e:
        log.error(f"Ошибка: {e}")

# ==================== ЗАПУСК ====================
async def main():
    print("🤖 Monitor bot запущен")
    await monitor_client.start()
    await reply_client.start()
    print("✅ Оба аккаунта подключены")
    print(f"🔗 {EXCHANGE_BOT_LINK}")
    print(f"⏱️ Кулдаун: {REPLY_COOLDOWN_MIN//60}-{REPLY_COOLDOWN_MAX//60} мин")
    print(f"🚫 Чёрный список: {len(BLACKLIST_GROUPS)} групп")
    print(f"👥 Уже отвечали: {len(replied_users)}")
    await monitor_client.run_until_disconnected()

if __name__ == "__main__":
    asyncio.run(main())
