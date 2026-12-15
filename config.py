# config.py
import os

API_ID = int(os.getenv("API_ID", 0))
API_HASH = os.getenv("API_HASH", "")

MONITOR_SESSION = os.getenv("MONITOR_SESSION", "")
REPLY_SESSION = os.getenv("REPLY_SESSION", "")

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")

EXCHANGE_BOT_LINK = "@ExchangeInThailand_bot"
EXCHANGE_NAME = "Exchange in Thailand"

# ===== ЧЁРНЫЙ СПИСОК ГРУПП =====
BLACKLIST_GROUPS = [
    -1001416564740,   # SEO/CPA мусорка
]

# ===== КЛЮЧЕВЫЕ СЛОВА — только живые вопросы =====
KEYWORDS = [
    # --- Русский: человек ищет обмен ---
    "вывод", "когда вывод", "вывести", "ищу usdt", "куплю usdt", "нужен usdt",
    "покупаю usdt", "покупаем usdt", "обменяю usdt",
    "продаю usdt", "продам usdt", "отдам usdt",
    "usdt к покупке", "к покупке usdt",
    "usdt к продаже", "к продаже usdt",
    "рассмотрю покупку usdt", "интересует покупка usdt",
    "интересует usdt", "рассмотрю usdt",
    "ищу btc", "куплю btc", "нужен btc",
    "ищу eth", "куплю eth",
    "ищу usd", "куплю usd", "нужен usd",
    "ищу юсдт", "куплю юсдт", "покупаю юсдт", "обменяю юсдт",
    "покупаю u$dt", "u$dt",
    "продаю tether", "продаёт tether", "кто продаёт",
    "есть usdt", "есть крипта", "нужна крипта",
    
    # --- Живые вопросы про обмен ---
    "помочь с обменом", "помогите с обменом", "помощь с обменом",
    "подсказать по покупке", "подскажите по покупке",
    "кто может помочь с обменом", "кто поможет обменять",
    "нужна помощь с обменом", "помогите обменять",
    "подскажите где купить", "подскажите где обменять",
    "ищу крипто-комьюнити", "ищу крипто комьюнити",
    "где купить usdt", "где купить крипту",
    "как купить usdt", "как купить крипту",
    
    # --- Живые вопросы про курс (НОВОЕ) ---
    "какой курс", "какой сейчас курс", "курс обмена",
    "курс доллара", "курс бата", "курс валют",
    "где менять доллары", "где менять валюту",
    "где поменять доллары", "где поменять валюту",
    "подскажите курс", "узнать курс",
    
    # --- Русский: перевод на карту ---
    "перевод на карту", "перевести на карту",
    "перевод на счёт", "перевести на счёт",
    "перевод на кошелёк",
    "рубли на карту", "баты на карту", "евро на карту",
    "вывести в рубли", "вывести в баты", "получить рубли", "получить баты",
    "перевести в рубли", "перевести в баты",
    
    # --- Русский: где обменять ---
    "где обменять", "где поменять", "где можно обменять", "где можно поменять",
    "подскажите обмен", "посоветуйте обмен", "нужен обменник",
    "ищу обменник", "кто меняет",
    "обменять баты", "поменять баты", "меняю баты",
    "обменять доллары", "поменять доллары",
    "поменять крипту", "вывести крипту",
    
    # --- English ---
    "looking for usdt", "need usdt", "buy usdt", "sell usdt",
    "looking for btc", "need btc", "buy btc", "sell btc",
    "looking for usd", "need usd",
    "to card", "to my card", "bank transfer", "to my bank",
    "to my wallet", "transfer to wallet", "withdraw to",
    "where to exchange", "where can i exchange", "where to change",
    "looking for exchange", "need exchange",
    "exchange baht", "change baht", "exchange dollars",
    "cash out crypto", "withdraw crypto",
    "help with exchange", "help me exchange",
    "where to buy usdt", "where to buy crypto",
    "what is the rate", "current rate",
    
    # --- Español ---
    "busco usdt", "necesito usdt", "cambiar usdt", "vender usdt",
    "busco btc", "necesito btc",
    "dónde cambiar", "dónde puedo cambiar", "busco cambio",
    "necesito cambiar", "cambiar baht",
    "a la tarjeta", "transferencia bancaria",
    
    # --- Thai ---
    "หา usdt", "แลก usdt", "ขาย usdt", "หา btc",
    "แลกเงินที่ไหน", "แลกเงินได้ที่ไหน",
    "โอนเข้าบัตร", "โอนเข้าบัญชี",
]

# ===== ПРИЗНАКИ СПАМА =====
SPAM_SIGNS = [
    # Личные встречи, наличка, офис, курьер
    "наличн",
    
    # Названия конкурентов
    "1million",
    
    # Реклама — курсы и направления
    "выкуплю", "выкупаю", "выкупаем", "скупаю", "скупаем",
    
    # Реклама — работа, документы
    "права без проблем", 
    # Рекламные фразы
    "local b", "asia",
    
    # Ссылки и призывы
    "подпишись",
    
    # English spam
    "best rate", "best exchange", "crypto exchange", "crypto point",
    "exchange office", "24/7 support",
    
    # Español spam
    "mejor tasa", "mejor cambio",
    
    # Эмодзи рекламы
    "🛒",
]

REPLY_COOLDOWN_MIN = 300   # 5 минут
REPLY_COOLDOWN_MAX = 420   # 7 минут

DB_FILE = "replied_users.json"
